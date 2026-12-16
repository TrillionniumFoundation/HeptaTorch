#!/usr/bin/env python3
"""Whole source, caller, reference and workflow admission; no native or Torch execution."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "tools/current_runtime/dtype_properties_runtime_v1/build.py"
LEDGER_SHA = "26946ef03b126a43f263f12aca66e739527255a2369b88a545e9e2ea2e980ccc"
PYTHON_FILES = ("native_cases.py","native_reference.py","cases.py","controls.py","loader.py",
                "property_reference.py","readback.py","check.py")


def need(ok,reason):
    if not ok:
        raise ValueError("dtype properties runtime source: "+reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def census(raw, path):
    tree = ast.parse(raw, filename=path)
    compile(raw, path, "exec", dont_inherit=True, optimize=0)
    lines = raw.splitlines(keepends=True)
    definitions, torch_imports = [], []
    def visit(node, owners):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owners = (*owners, node.name)
            start = min([node.lineno] + [item.lineno for item in node.decorator_list])
            body = b"".join(lines[start-1:node.end_lineno]).rstrip(b"\n") + b"\n"
            definitions.append(dict(name=".".join(owners), kind=type(node).__name__, **identity(body)))
        if isinstance(node, ast.Import) and any(item.name == "torch" or item.name.startswith("torch.")
                                               for item in node.names):
            torch_imports.append(list(owners))
        if isinstance(node, ast.ImportFrom) and node.module is not None and (
                node.module == "torch" or node.module.startswith("torch.")):
            torch_imports.append(list(owners))
        for child in ast.iter_child_nodes(node):
            visit(child, owners)
    visit(tree, ())
    return dict(source=identity(raw), complete_definitions=definitions,
                direct_Torch_import_owners=torch_imports)


def definition(raw,name,c_source=False):
    if c_source:
        selected = re.findall(rb"^static [^\n]*\b"+re.escape(name.encode())+
            rb"\([^\n]*\) \{\n[\s\S]*?^\}\n",raw,re.M)
        need(len(selected) == 1,"one complete C helper: "+name)
        return selected[0]
    tree = ast.parse(raw)
    selected = [node for node in ast.walk(tree)
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))
                and node.name == name]
    need(len(selected) == 1,"one entire Python definition across all AST containers: "+name)
    node = selected[0]
    start = min([node.lineno]+[item.lineno for item in node.decorator_list])
    return b"".join(raw.splitlines(keepends=True)[start-1:node.end_lineno]).rstrip(b"\n")+b"\n"


def module(path,raw,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(Path(path).read_bytes() == raw,"entire loaded ordinary source remains unchanged")
    return value


def inverse(original,edits,wanted):
    current,journal = original,[]
    for edit in edits:
        before,after,count = edit["before"].encode("ascii"),edit["after"].encode("ascii"),edit.get("count",1)
        need(before and after and before != after and type(count) is int and count > 0
             and current.count(before) == count,"positive exact complete literal edit")
        positions,cursor = [],0
        for index in range(count):
            at = current.index(before,cursor)
            positions.append(at)
            cursor = at+len(before)
        changed = current.replace(before,after)
        journal.append(dict(before=edit["before"],after=edit["after"],count=count,
            positions_before=positions,
            positions_after=[at+index*(len(after)-len(before)) for index,at in enumerate(positions)],
            input=identity(current),output=identity(changed)))
        current = changed
    need(current == wanted,"whole literal edits produce exactly the complete receiving source")
    positioned,globally = current,current
    for edit in reversed(journal):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        for at in reversed(edit["positions_after"]):
            need(positioned[at:at+len(after)] == after,"entire original recorded-position inverse span")
            positioned = positioned[:at]+before+positioned[at+len(after):]
        need(globally.count(after) == edit["count"],"whole global inverse multiplicity")
        globally = globally.replace(after,before)
    need(positioned == original == globally,"both whole-source inverses recover every original byte")
    return journal


def retained(original,current,rows,c_source=False):
    for row in rows:
        old,new = definition(original,row["name"],c_source),definition(current,row["name"],c_source)
        need(old == new and identity(old) == {key:row[key] for key in ("bytes","sha256")},
             "entire retained helper body: "+row["name"])
    return rows


def workflow_check(read,ledger):
    original_path = ".github/workflows/hia-public-dtype-shared.yml"
    workflow_path = ".github/workflows/hia-dtype-properties-runtime.yml"
    inverse_path = HERE / "workflow-edits.json"
    record = json.loads(read(inverse_path))
    original,current = read(ROOT / original_path),read(ROOT / workflow_path)
    need(record["schema"] == "heptatorch.dtype-properties.runtime-workflow-source-inverse.v1"
         and record["original_path"] == original_path and record["current_path"] == workflow_path
         and identity(original) == record["original"] and identity(current) == record["current"]
         and original == record["complete_original_text"].encode("ascii"),
         "entire fixed original and new workflow identities")
    need(inverse(original,record["edits"],current) == record["whole_journal"],
         "every complete workflow forward, positioned inverse and global inverse")
    old_text,text = original.decode("ascii"),current.decode("ascii")
    for variable,count in (("pins",39),("shared_pins",9)):
        pattern = r"^          "+variable+r" = (\{[^\n]+\})$"
        old,new = re.findall(pattern,old_text,re.M),re.findall(pattern,text,re.M)
        need(len(old) == len(new) == 1 and old == new and len(json.loads(new[0])) == count,
             "all complete original source pin bytes remain unchanged: "+variable)
    groups = re.findall(r"^          properties_runtime_pins = (\{[^\n]+\})$",text,re.M)
    need(len(groups) == 1,"one full source and reference pin census for this distinct route")
    declared = json.loads(groups[0])
    expected = {path:fact["sha256"] for group in ("files","documents","frozen_support")
                for path,fact in ledger[group].items()}
    expected[Path(__file__).resolve().relative_to(ROOT).as_posix()] = identity(read(Path(__file__)))["sha256"]
    expected[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = identity(read(HERE / "source-edits.json"))["sha256"]
    need(declared == expected == record["complete_runtime_pins"],
         "all current/runtime/original/core/reference/document source pins are complete")
    for path,digest in declared.items():
        read(ROOT / path,dict(sha256=digest))
    labels = (
        "Bind all exact source identities and parse every direct Python entry",
        "Bind every new shared source and whole original scalar gate before native execution",
        "Authenticate the entire original30186 ZIP and re-evaluate its complete frozen pure qualifier",
        "First fresh stock native compiler chain and real HIA-linked C11 and C++17 callers",
        "Second independent cold compiler chain and all13456 actual foreign calls again",
        "Re-read every native byte and original raw reference after both cold C and C++ executions",
        "Compile both complete HIA shared linkers and load their outputs through real C and C++ symbols",
        "Read all shared bytes and actual loader lifetimes and repeat the whole original parent gate",
    )
    def steps(value):
        matches = list(re.finditer(r"^      - name: ([^\n]+)\n",value,re.M))
        result = {}
        for index,match in enumerate(matches):
            need(match.group(1) not in result,"every actual workflow step name is unique")
            end = matches[index+1].start() if index+1 < len(matches) else len(value)
            result[match.group(1)] = value[match.start():end]
        return result
    old_steps,new_steps = steps(old_text),steps(text)
    need(all(old_steps[label] == new_steps[label] for label in labels)
         and list(labels) == record["complete_original_gate_steps"],
         "all eight complete old source/reference/native/reader steps remain byte-identical")
    prep = ledger["complete_private_preparation_step"]
    prep_label = "Prepare and verify every private Python support file, locked dependency and original wheel member"
    need(steps(read(ROOT / prep["original_workflow"]).decode("ascii"))[prep_label] == prep["complete_original_step"]
         and new_steps[prep_label] == prep["complete_current_step"]
         and inverse(prep["complete_original_step"].encode("ascii"),prep["edits"],
                     prep["complete_current_step"].encode("ascii")) == prep["whole_journal"],
         "entire original private-preparation step with only the declared temp-root replacement")
    includes = []
    for raw in re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",text,re.M):
        includes.extend(json.loads(raw))
    initial = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout = [line.strip().strip("/") for line in initial.splitlines()]
    extra = re.findall(r"^          git sparse-checkout add --stdin <<'PROPERTY_PATHS'\n([\s\S]*?)^          PROPERTY_PATHS$",text,re.M)
    need(len(extra) == 1,"one explicit additive sparse source closure")
    checkout.extend(line.strip().strip("/") for line in extra[0].splitlines() if line.strip())
    required = set(declared)|{workflow_path,inverse_path.relative_to(ROOT).as_posix()}
    def covers(path,entries):
        return any(path == item or path.startswith(item.rstrip("/")+"/") for item in entries)
    need(all(covers(path,checkout) and covers(path,includes) for path in required)
         and record["checkout_and_archive_complete"] is True,
         "all exact original/new sources and reports are both checked out and wholly archived")
    need(text.count("tools/current_runtime/dtype_properties_runtime_v1/build.py \\") == 1
         and text.count("tests/dtype_properties_qualification_v1/readback.py \\") == 1
         and text.count("tests/dtype_properties_qualification_v1/check.py \\") == 1
         and text.count("tests/dtype_properties_v1/upstream.py \\") == 1
         and text.count("tests/dtype_properties_v1/collect.py \\") == 1
         and text.count("tests/dtype_native_domain_v1/reference.py \\") == 1,
         "each actual new source/capture/collector/producer/reader entry is reachable exactly once")
    need(text.count('            --property-reference "$RUNNER_TEMP/hia-dtype-properties-runtime/evidence/property-reference"') == 2
         and text.count('            --native-reference "$RUNNER_TEMP/hia-dtype-properties-runtime/evidence/native-reference"') == 2
         and text.count('            --output "$RUNNER_TEMP/hia-dtype-properties-runtime/application"') == 1
         and text.count('            --application "$RUNNER_TEMP/hia-dtype-properties-runtime/application"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-dtype-properties-runtime/qualification.json"') == 1
         and '          includes += ["runner-temp/hia-dtype-properties-runtime"]' in text
         and '            --source-evidence "$root/evidence/upstream-sources/original"' in text
         and '            --source-evidence "$root/evidence/upstream-sources"' in text,
         "exact full source-capture, both fresh references, actual application and final output paths")
    need(record["original_deadlines_and_native_gates_unchanged"] is True
         and record["core_six_files_unchanged"] is True
         and record["old_qualification_transferred"] is False,
         "whole original execution limits and public scope remain explicit")
    return dict(workflow=identity(current),whole_inverse=identity(read(inverse_path)),
        complete_original_steps=len(labels),complete_runtime_pins=len(declared),
        original_scalar_pins=39,original_shared_pins=9,required_paths=len(required),
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        checkout_and_archive_complete=True)


def check(upstream=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "isolated unoptimized CPython3.12 source admission")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source admission imports no Torch")
    inputs = {}
    def read(path,expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()
                                    if key in ("bytes","sha256")),
             "entire fixed source identity: "+str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,"every whole repeated source is stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    ledger = json.loads(read(HERE / "source-edits.json",dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.dtype-properties.runtime-source-inverse.v1"
         and len(ledger["files"]) == 9 and len(ledger["documents"]) == 2
         and len(ledger["frozen_support"]) == 95 and len(ledger["whole_source_inverses"]) == 5
         and ledger["scope_flags"]["core_six_modified"] is False
         and ledger["scope_flags"]["compiler_or_supervisor_modified"] is False
         and ledger["scope_flags"]["old_image_qualification_transferred"] is False,
         "the complete distinct nine-source route and unchanged original/core support closure")
    sources = {}
    for group in ("files","documents","frozen_support"):
        for path,fact in ledger[group].items():
            sources[path] = read(ROOT / path,fact)
    core_path = ROOT / "tests/dtype_properties_v1/check.py"
    core = module(core_path,read(core_path),"properties_runtime_complete_immutable_core_gate")
    core_result = core.check()
    need(core_result["status"] == "PASS_COMPLETE_PROPERTY_AND_REFERENCE_SOURCE_ONLY"
         and core_result["complete_source_proof"]["current_functions"] == 25
         and core_result["complete_source_proof"]["unchanged_original_functions"] == 18
         and core_result["complete_source_proof"]["added_functions"] == 7
         and core_result["planned_actual_public_observations"] == 329,
         "the whole immutable18-plus7 HIA source proof and independent329 reference source gate")
    for path,fact in core_result["complete_inputs"].items():
        read(path,fact)
    shared_path = ROOT / "tests/public_dtype_shared_linker_v1/check.py"
    shared = module(shared_path,read(shared_path),"properties_runtime_complete_original_shared_gate")
    shared_result = shared.check(upstream)
    need(shared_result["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_SOURCE_ONLY"
         and shared_result["current_Python_files"] == 6
         and shared_result["unchanged_parent_helpers"] == 8
         and len(shared_result["source_decoder_controls"]) == 3
         and shared_result["whole_original_source"]["raw_cases_per_language"] == 6728,
         "every complete original scalar/shared source, raw-reader, process and workflow predicate")
    for path,fact in shared_result["inputs"].items():
        read(path,fact)

    records = []
    retained_count = 0
    for row in ledger["whole_source_inverses"]:
        inherited = row["inherited_full_inverse"]
        original = read(ROOT / inherited["original_path"],inherited["original"])
        middle = row["original_text"].encode("ascii")
        current = read(ROOT / row["current_path"],row["current"])
        need(original == inherited["original_text"].encode("ascii")
             and identity(middle) == row["original"] == inherited["derived"]
             and current == sources[row["current_path"]],
             "complete original, intermediate and physical receiving source identities")
        ancestor_journal = inverse(original,inherited["edits"],middle)
        current_journal = inverse(middle,row["edits"],current)
        need(current_journal == row["whole_journal"],"complete recorded receiving source journal")
        is_c = row["current_path"].endswith(".c")
        ancestors = retained(original,middle,inherited["complete_retained_definitions"],is_c)
        receiving = retained(middle,current,row["complete_retained_definitions"],is_c)
        retained_count += len(receiving)
        records.append(dict(path=row["current_path"],original_path=inherited["original_path"],
            original=identity(original),intermediate=identity(middle),current=identity(current),
            inherited_edits=len(ancestor_journal),receiving_edits=len(current_journal),
            inherited_complete_helpers=ancestors,current_complete_helpers=receiving,
            whole_forward=True,whole_position_inverse=True,whole_global_inverse=True))
    need(retained_count == 22 and len(records) == 5,
         "all22 full original helper bodies, including the three nested process helpers")
    need(len(ledger["complete_copied_sources"]) == 2,"both independent frozen source copies")
    for row in ledger["complete_copied_sources"]:
        raw = read(ROOT / row["path"],row["source"])
        need(raw == row["complete_source"].encode("ascii")
             and row["source_only_no_parent_qualification_transfer"] is True,
             "whole copied seven-export fixture and corrected pure C++ reference source")
    old_fixture = read(HERE / "native_cases.py")
    current_fixture = read(HERE / "cases.py")
    retained(old_fixture,current_fixture,ledger["complete_new_fixture_retained_helpers"])
    dependency = ledger["complete_CPP_dependency_function_inverse"]
    old_dependency = definition(read(ROOT / dependency["original_path"]),dependency["name"])
    current_dependency = definition(read(ROOT / dependency["current_path"]),dependency["name"])
    need(old_dependency == dependency["complete_original_text"].encode("ascii")
         and current_dependency == dependency["complete_current_text"].encode("ascii")
         and identity(old_dependency) == dependency["original"]
         and identity(current_dependency) == dependency["derived"]
         and inverse(old_dependency,dependency["edits"],current_dependency) == dependency["whole_journal"],
         "the complete original compiler dependency body with only copy-to-readback operations")
    property_main = ledger["property_reference_original_full_main"]
    read(ROOT / property_main["path"],property_main)
    need(property_main["physical_source_and_all_main_predicates_preserved"] is True
         and property_main["argv_restored_in_finally"] is True and property_main["verify_only_required"] is True,
         "complete original329 pure main is the sole property custody reader")

    need({path.name for path in HERE.glob("*.py")} == set(PYTHON_FILES)
         and {path.name for path in BUILD.parent.glob("*.py")} == {"build.py"},
         "exact eight test Python files and one distinct runtime builder")
    parsed = {}
    for path in [HERE / name for name in PYTHON_FILES]+[BUILD]:
        raw = read(path)
        parsed[path.relative_to(ROOT).as_posix()] = census(raw,str(path))
        tree = ast.parse(raw)
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords,"each complete precondition includes its reason")
        if path in (HERE / "check.py",HERE / "readback.py",BUILD):
            guards = [node for node in tree.body if isinstance(node,ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node,ast.Call)
                and isinstance(node.func,ast.Name) and node.func.id == "main" for node in ast.walk(guards[0])),
                "each new actual CLI invokes its real main")
    need(all(not row["direct_Torch_import_owners"] for row in parsed.values()),
         "no runtime/source/pure-reader module imports Torch")
    modules = {name:module(HERE / (name+".py"),read(HERE / (name+".py")),
                           "properties_runtime_source_"+name)
               for name in ("native_cases","native_reference","cases","controls","loader","property_reference","readback")}
    builder = module(BUILD,read(BUILD),"properties_runtime_complete_builder_definitions")
    cases = modules["cases"]
    need(cases.SYMBOLS[:7] == modules["native_cases"].SYMBOLS
         and cases.ARITIES == (2,2,7,2,3,2,2,3)
         and cases.SYMBOLS[7] == "heptatorch_dtype_property" and cases.MAGIC == b"HIADPR01",
         "all seven original signatures plus the exact three-u64 property signature")
    base = builder.bootstrap()
    need(builder.BASE == modules["readback"].BASE and builder.BASE_SHA == modules["readback"].BASE_SHA
         and builder.BASE_SHA == identity(read(builder.BASE))["sha256"]
         and list(inspect.signature(base.Inputs.json).parameters) == ["self","path"],
         "producer and reader retain the exact complete original Inputs and process implementation")
    need(modules["native_reference"].COLLECTOR_PIN ==
             {key:ledger["frozen_support"]["tests/dtype_native_domain_v1/reference.py"][key]
              for key in ("bytes","sha256")}
         and modules["property_reference"].COLLECTOR_PIN ==
             {key:property_main[key] for key in ("bytes","sha256")},
         "both actual reference readers load their complete immutable physical collectors")

    parent_path = ROOT / "tests/public_dtype_arguments_v1/parent.py"
    parent = module(parent_path,read(parent_path),"properties_runtime_original_parent_receipt_variants")
    parent_records = []
    for phase in parent.PHASES:
        scalar,scalar_proof = parent.derive_scalar(phase)
        full,full_proof = parent.derive_shared(phase)
        for source,proof,path in ((scalar,scalar_proof,parent.SCALAR),(full,full_proof,parent.SHARED)):
            original = read(path)
            need(identity(source) == proof["receiving"] and proof["whole_inverse"] is True,
                 "complete original parent receipt-only source identity")
            inverse(original,proof["edits"],source)
            ast.parse(source)
            compile(source,str(path),"exec",dont_inherit=True,optimize=0)
        parent_records.append(full_proof)
    specialized,control_proof = modules["controls"].derive()
    control_record = next(row for row in ledger["whole_source_inverses"]
                          if row["current_path"].endswith("/controls.py"))
    need(specialized == control_record["complete_receiving_41_control_body"].encode("ascii")
         and control_proof["original_controls"] == 41 and control_proof["actual_export_count"] == 8
         and modules["controls"].LEDGER == control_record["metadata"],
         "every original41 object control is retained with exact eight-export metadata")
    inverse(control_record["complete_original_41_control_body"].encode("ascii"),
            modules["controls"].LEDGER["edits"],specialized)

    property_contract = json.loads(read(ROOT / "tools/current_runtime/dtype_properties_v1/source-contract.json"))
    lengths = {row["id"]:row["abbr_length"] for row in property_contract["numerical_table"]}
    controls = cases.property_controls(lengths)
    need(len(controls) == 11500 and len({tuple(row["args"]) for row in controls}) == 11500
         and all(row["symbol"] == 7 and row["actual_public_observation"] is None
                 and row["property_reference_index"] is None and row["expected"] & 0xffffffff == 0
                 and all(type(word) is int and 0 <= word < 2**64 for word in row["args"])
                 for row in controls),
         "all11500 distinct raw64-bit ABI controls remain separate from actual public observations")
    counts = {kind:sum(row["kind"] == "property/raw-"+kind for row in controls)
              for kind in ("operation","dtype","scalar-index","abbreviation-index")}
    need(counts == {"operation":6032,"dtype":1144,"scalar-index":3948,"abbreviation-index":376},
         "complete declared raw operation/dtype/index boundary classes")
    synthetic = b"".join(struct.pack("<3Q",phase,index,row["expected"])
                         for phase in range(2) for index,row in enumerate(controls))
    need(cases.decode(synthetic,controls) == [[row["expected"] for row in controls]]*2,
         "source-only complete decoder framing on all11500 raw controls, without actual numerical claims")
    changed = bytearray(synthetic)
    changed[-1] ^= 1
    refusals = []
    for label,raw in (("missing-load",synthetic[:len(synthetic)//2]),
                      ("partial-word",synthetic[:-1]),("changed-full-word",bytes(changed))):
        try:
            cases.decode(raw,controls)
        except ValueError:
            refusals.append(label)
        else:
            raise ValueError("property raw reader accepted changed source-control stream: "+label)
    need(len(refusals) == 3,"all complete raw-reader source controls reject")
    caller = read(HERE / "caller.c")
    need(b"typedef uint64_t (*function3)(uint64_t,uint64_t,uint64_t);" in caller
         and b"case 7: actual=property(row[1],row[2],row[3]); break;" in caller
         and b"memcpy(&property,&symbols[7],sizeof(property));" in caller
         and b"for (unsigned phase=0;phase<2;++phase)" in caller
         and all(name.encode("ascii") in caller for name in cases.SYMBOLS),
         "eight actual typed calls, exact symbol origins and both full unload/reload phases remain reachable")
    for a,b,wanted in (({"value":2**64-1,"rows":(1,2)},{"value":2**64-1,"rows":[1,2]},True),
                       ({"value":True},{"value":1},False),({"a":1},{"b":1},False)):
        need(modules["readback"].same(a,b) is wanted,"complete exact JSON values/types/fields")
    workflow = workflow_check(read,ledger)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact,"every complete admitted source remains unchanged")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "entire runtime source admission executed no Torch")
    return dict(schema="heptatorch.dtype-properties.runtime-source.v1",
        status="PASS_COMPLETE_DTYPE_PROPERTIES_RUNTIME_SOURCE_ONLY",
        complete_immutable_property_source=core_result,complete_original_shared_source=shared_result,
        complete_source_inverses=records,complete_current_retained_helpers=retained_count,
        complete_copied_source_count=2,complete_parent_receipt_inverses=parent_records,
        complete_object_control_inverse=control_proof,complete_Python_census=parsed,
        current_Python_files=9,actual_export_arities=list(cases.ARITIES),
        raw_property_controls=11500,raw_property_control_groups=counts,
        source_raw_decoder_controls=refusals,
        planned_original_seven_export_calls=592576,planned_actual_public_observations=329,
        planned_actual_CPP_reference_calls=4608,actual_public_property_expectations_generated_here=0,
        workflow=workflow,inputs=inputs,native_executed=False,Torch_executed=False,
        shared_library_qualified=False,property_ABI_runtime_qualified=False,
        old_image_qualification_transferred=False,public_acceptance_promoted=False,
        public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in
        ("status","current_Python_files","raw_property_controls","planned_actual_public_observations")}),
        flush=True)


if __name__ == "__main__":
    main()
