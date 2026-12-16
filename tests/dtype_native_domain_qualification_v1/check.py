#!/usr/bin/env python3
"""Admit complete native-domain sources, original gates and full workflow inverses only."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "tools/current_runtime/dtype_native_domain_v1"
BUILD = ROOT / "tools/current_runtime/dtype_native_domain_runtime_v1/build.py"
PYTHON_FILES = ("cases.py","controls.py","loader.py","reference.py","readback.py","check.py")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def inverse(original, edits):
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(count == 1 and before and after and before != after and current.count(before) == count,
             "one exact complete literal source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    positioned = current
    for edit, at in reversed(list(zip(edits, positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(positioned[at:at+len(after)] == after, "complete recorded-position source inverse")
        positioned = positioned[:at] + before + positioned[at+len(after):]
    global_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_inverse.count(after) == edit["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "whole original source recovered both ways")
    return current


def module(path,raw,name):
    specification = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(Path(path).read_bytes() == raw,"every complete source remains stable while definitions load")
    return result


def definition(raw,name):
    selected = [node for node in ast.walk(ast.parse(raw))
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.name == name]
    need(len(selected) == 1,"one complete original/current named definition: "+name)
    node = selected[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def check(upstream=None):
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete original/current bound source: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "whole repeated source remains stable")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    ledger_path = HERE / "source-edits.json"
    ledger = json.loads(read(ledger_path))
    need(ledger["schema"] == "heptatorch.dtype-native-domain.runtime-source-inverse.v1"
         and ledger["base_commit"] == "fde668f658a8dd4329da85b9d08fe321edbbe3a2",
         "complete native-domain source and original repaired-parent ledger")
    for group in ("current", "original", "frozen_core"):
        for path, expected in ledger[group].items():
            read(ROOT / path, expected)
    need(len(ledger["current"]) == 9 and len(ledger["frozen_core"]) == 11,
         "all nine new source files and all eleven unchanged native core/reference files")
    inverse_proofs = []
    for path, row in ledger["whole_source_inverses"].items():
        original = read(ROOT / row["original_path"], row["original"])
        current = read(ROOT / path, row["derived"])
        need(original == row["original_text"].encode() and inverse(original, row["edits"]) == current,
             "all original and current source bytes are present in both complete inverses")
        protected = ledger["preserved_definitions"][path]
        for name, field in protected.items():
            if field["kind"] == "C-function":
                body = field["text"].encode()
                need(original.count(body) == current.count(body) == 1 and identity(body) == field["identity"],
                     "complete original actual C caller helper retained: " + name)
            else:
                before, after = definition(original, name), definition(current, name)
                need(before == after and identity(after) == field["identity"],
                     "complete original reader/control/native-process helper retained: " + name)
        inverse_proofs.append(dict(path=path, original=row["original"], current=row["derived"],
            edits=len(row["edits"]), protected=list(protected), whole_forward=True,
            whole_position_inverse=True, whole_global_inverse=True))
    need(len(inverse_proofs) == 5 and sum(len(row["protected"]) for row in inverse_proofs) == 22,
         "five complete harness inverses and all twenty-two protected helper occurrences")
    copied_proofs = []
    for row in ledger["complete_copied_helpers"]:
        original = read(ROOT / row["original_path"])
        current = read(ROOT / row["current_path"])
        before, after = definition(original, row["name"]), definition(current, row["name"])
        need(before == after and identity(after) == row["identity"],
             "complete unchanged original helper copied to the new pure route")
        copied_proofs.append(row)
    need(len(copied_proofs) == 8, "all eight complete fixture/reference helper copies")
    dependency = ledger["reference_dependency_inverse"]
    collector_path = ROOT / "tests/dtype_native_domain_v1/reference.py"
    original = definition(read(collector_path), "dependencies")
    current = definition(read(HERE / "reference.py"), "dependencies")
    need(identity(original) == dependency["original"] and identity(current) == dependency["derived"]
         and inverse(original, dependency["edits"]) == current,
         "whole compiler dependency predicate retained while only writes become required copy reads")
    old_path = ROOT / "tests/public_dtype_shared_linker_v1/check.py"
    old = module(old_path, read(old_path), "native_domain_complete_original_shared_source")
    inherited = old.check(upstream)
    need(inherited["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_SOURCE_ONLY"
         and inherited["current_Python_files"] == 6
         and inherited["original_complete_native_helpers"] == 6
         and inherited["unchanged_parent_helpers"] == 8
         and len(inherited["source_decoder_controls"]) == 3,
         "the whole original shared/SysV/source/control gate remains required")
    for path, expected in inherited["inputs"].items():
        read(path, expected)
    composer = module(CORE / "compose.py", read(CORE / "compose.py"), "native_domain_complete_core_source")
    source, native = composer.compose()
    need(source == read(CORE / "exports.hepta")
         and native["status"] == "PASS_COMPLETE_DTYPE_NATIVE_DOMAIN_SOURCE_ONLY"
         and native["unchanged_original_functions"] == 16 and native["added_functions"] == 2
         and native["current_functions"] == 18
         and native["complete_original_public_ABI_unchanged"] is True
         and native["original_public_raw_invalid_controls_unchanged"] is True
         and native["planned_native_semantic_calls"] == 4608
         and native["planned_additional_undefined_calls"] == 190
         and native["planned_raw_invalid_calls"] == 2120
         and native["planned_new_entry_calls_per_load"] == 6728,
         "every complete original HIA body and all new enum/raw populations remain source-bound")
    for path, expected in native["inputs"].items():
        read(path, expected)
    need({path.name for path in HERE.glob("*.py")} == set(PYTHON_FILES)
         and {path.name for path in BUILD.parent.glob("*.py")} == {"build.py"}
         and {path.name for path in CORE.glob("*.py")} == {"compose.py"},
         "exact seven new runtime Python sources and unchanged core composer")
    direct = {HERE / "check.py", HERE / "readback.py", BUILD}
    for path in [*(HERE / name for name in PYTHON_FILES), BUILD]:
        raw = read(path)
        tree = ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every complete precondition carries its reason")
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
                    and node.func.attr == "json"):
                need(len(node.args) == 1 and not node.keywords,
                     "the whole original runtime Inputs.json interface accepts one path")
        if path in direct:
            guards = [node for node in tree.body if isinstance(node, ast.If)
                and ast.dump(node.test) == ast.dump(ast.parse("__name__ == '__main__'", mode="eval").body)]
            need(len(guards) == 1 and any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "main" for node in ast.walk(guards[0])),
                "every actual direct subprocess invokes its full main")
    modules = {name: module(HERE / (name + ".py"), read(HERE / (name + ".py")),
        "native_domain_source_" + name) for name in ("cases", "controls", "loader", "reference", "readback")}
    builder = module(BUILD, read(BUILD), "native_domain_complete_producer_definitions")
    cases, controls, reference, reader = (modules[name] for name in ("cases", "controls", "reference", "readback"))
    need(builder.BASE == reader.BASE and builder.BASE_SHA == reader.BASE_SHA
         and builder.BASE_SHA == identity(read(builder.BASE))["sha256"]
         and builder.TESTS == HERE and builder.CORE == reader.CORE == CORE,
         "producer and pure reader share the complete original input/process implementation")
    base_tree = ast.parse(read(builder.BASE))
    original_inputs = [node for node in base_tree.body if isinstance(node, ast.ClassDef) and node.name == "Inputs"]
    need(len(original_inputs) == 1, "one complete original Inputs class")
    methods = {node.name: node for node in original_inputs[0].body if isinstance(node, ast.FunctionDef)}
    need([arg.arg for arg in methods["json"].args.args] == ["self", "path"]
         and [arg.arg for arg in methods["read"].args.args] == ["self", "path", "expected"],
         "pinned JSON data must use complete Inputs.read before json.loads")
    need(reference.COLLECTOR == collector_path
         and reference.COLLECTOR_PIN == ledger["frozen_core"][collector_path.relative_to(ROOT).as_posix()]
         and reference.CONTRACT_PIN == ledger["frozen_core"]["tests/dtype_native_domain_v1/reference-contract.json"],
         "the independent C++ reader binds the exact complete collector and contract")

    argument_cases, native_cases = cases.originals()
    original_reference, scalar_cases = argument_cases.originals()
    recipes = original_reference.recipes()
    need(len(recipes) == 30186 and original_reference.counts(recipes) ==
         dict(pair=29768, **{"bad-value":256,"arity-keywords":26,"mode":56,"override":72,"mode-bad-value":8})
         and len(scalar_cases.requests()) == 6728,
         "every original actual-reference recipe and original scalar raw boundary remains required")
    domain_rows = native_cases.requests()
    valid = [row for row in domain_rows if row["kind"] == "actual-Cpp-native-reference"]
    invalid = [row for row in domain_rows if row["kind"] == "independent-raw-ABI-control"]
    need(len(domain_rows) == 6728 and len(valid) == 4608 and len(invalid) == 2120
         and {tuple(row["request"]) for row in valid} ==
             {(api,left,right) for api in range(2) for left in range(48) for right in range(48)}
         and sum(47 in row["request"][1:] for row in valid) == 190,
         "the full native48 Cartesian domain and all separate raw invalid pairs are source-bound")
    need(cases.SYMBOLS == (*argument_cases.SYMBOLS, *native_cases.SYMBOLS)
         and cases.ARITIES == (2,2,7,2,3,2,2)
         and list(native["exports"]) == list(cases.SYMBOLS)
         and list(native["exports"].values()) == list(cases.ARITIES)
         and cases.MAGIC == b"HIANDM01",
         "all seven actual foreign ABI names, arities and complete new wire framing")
    original_raw = argument_cases.raw_controls()
    need(len(original_raw) == 522 and len({row["label"] for row in original_raw}) == 522,
         "every complete original raw binding/keyword/finish boundary control")
    raw_controls = list(original_raw)
    raw_controls.extend(dict(label="source-native-raw-"+str(row["index"]),
        symbol=5+row["request"][0], args=row["request"][1:], expected=1<<32,
        kind="independent-raw-ABI-control") for row in invalid)
    synthetic = b"".join(struct.pack("<3Q",phase,index,row["expected"])
        for phase in range(2) for index,row in enumerate(raw_controls))
    need(len(raw_controls) == 2642 and cases.decode(synthetic,raw_controls) ==
         [[row["expected"] for row in raw_controls]]*2,
         "source-only complete framing check for all original and added raw controls")
    altered = bytearray(synthetic)
    altered[-1] ^= 1
    rejected = []
    for label, payload in (("missing-load",synthetic[:len(synthetic)//2]),
            ("partial-word",synthetic[:-1]),("changed-full-word",bytes(altered))):
        try:
            cases.decode(payload,raw_controls)
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("source-only native-domain decoder accepted corrupt input: "+label)
    need(len(rejected) == 3, "all complete raw stream framing/corruption source controls")
    specialized, control_proof = controls.derive()
    original_controls = definition(read(controls.ORIGINAL), "refused_objects")
    control_edits = [dict(**row, count=1) for row in controls.LEDGER["edits"]]
    need(inverse(original_controls,control_edits) == specialized
         and control_proof["whole_inverse"] is True
         and control_proof["original_controls"] == 41
         and control_proof["actual_export_count"] == 7
         and control_proof["literal_edits"] == 3,
         "all original object refusal predicates retain every actual seven-export field except the target mutation")
    parent_path = ROOT / "tests/public_dtype_arguments_v1/parent.py"
    parent = module(parent_path, read(parent_path), "native_domain_whole_original_parent_adapter")
    parent_proofs = []
    for phase in parent.PHASES:
        scalar, scalar_proof = parent.derive_scalar(phase)
        shared, shared_proof = parent.derive_shared(phase)
        for raw, proof, original_path in ((scalar,scalar_proof,parent.SCALAR),
                                          (shared,shared_proof,parent.SHARED)):
            original = read(original_path)
            edits = [dict(**row, count=1) for row in proof["edits"]]
            need(identity(raw) == proof["receiving"] and inverse(original,edits) == raw
                 and proof["whole_inverse"] is True,
                 "entire original scalar/shared predicate preserved at every receipt-only phase")
            ast.parse(raw, filename=str(original_path))
            compile(raw, str(original_path), "exec", dont_inherit=True, optimize=0)
        parent_proofs.append(shared_proof)
    need(parent.PHASES == ("before","after","final"), "all three whole original parent qualifications retained")
    caller = read(HERE / "caller.c").decode()
    names = re.findall(r'static const char \*names\[7\] = \{([^}]+)\};',caller,re.S)
    arities = re.findall(r'static const unsigned arities\[7\] = \{([^}]+)\};',caller)
    need(len(names) == len(arities) == 1
         and tuple(re.findall(r'"([^"]+)"',names[0])) == cases.SYMBOLS
         and tuple(int(value) for value in arities[0].split(",")) == cases.ARITIES
         and "typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);" in caller
         and "dlopen(library,RTLD_LOCAL|RTLD_NOW)" in caller
         and "for (unsigned phase=0;phase<2;++phase)" in caller
         and 'memcmp(raw,"HIANDM01",8)' in caller,
         "complete C/C++ seven-symbol loader and real seven-argument call interface")
    original_caller = read(ROOT / "tests/public_dtype_arguments_v1/caller.c").decode()
    for case in range(5):
        rows = re.findall(r"^                case "+str(case)+r": [^\n]+\n",original_caller,re.M)
        need(len(rows) == 1 and caller.count(rows[0]) == 1,
             "every complete original typed foreign invocation remains byte-identical")
    retained = ('    retained = [path.relative_to(application).as_posix() for path in sorted(application.rglob("*"))\n'
        '        if path.is_file() and path != application / "report.json" and not path.name.endswith(".tmp")]\n').encode()
    need(read(HERE / "readback.py").count(retained) == 1
         and read(ROOT / "tests/public_dtype_arguments_v1/readback.py").count(retained) == 1,
         "complete retained inventory follows the original producer Path order and keeps all file filters")
    need(reader.same({"value":2**64-1,"rows":(1,2)},{"value":2**64-1,"rows":[1,2]})
         and not reader.same({"value":2**64-1},{"value":2**64-2})
         and not reader.same({"value":True},{"value":1})
         and not reader.same({"a":1},{"b":1}),
         "complete report comparison preserves every field, exact integer and boolean type")
    expected_populations = dict(original_public_recipes=30186, original_scalar_requests=6728,
        original_raw_argument_controls=522, original_argument_calls_per_load=67344,
        added_native_calls_per_load=6728, added_native_semantic_calls_per_load=4608,
        added_native_raw_ABI_controls_per_load=2120, total_calls_per_load=74072,
        total_loads=8, original_foreign_calls=538752, added_native_foreign_calls=53824,
        added_native_semantic_foreign_calls=36864, added_native_raw_ABI_foreign_calls=16960,
        total_foreign_calls=592576, independent_actual_CPP_calls=4608,
        original_materialized_pairs=4418, added_Undefined_pairs=190,
        original_shared_calls=53824, original_scalar_calls=26912,
        flat_native_calls=100, owned_native_stages=14, independent_CPP_owned_stages=3)
    need(ledger["planned_populations"] == expected_populations,
         "every original and additive denominator remains explicit and separate")
    workflow = workflow_check(read,ledger,inputs)
    for path, expected in inputs.items():
        need(identity(Path(path).read_bytes()) == expected, "every complete input remains unchanged")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source admission executes no Torch or retained native image")
    return dict(schema="heptatorch.dtype-native-domain.runtime-source.v1",
        status="PASS_COMPLETE_NATIVE_DTYPE_DOMAIN_RUNTIME_SOURCE_ONLY",
        whole_original_source=inherited, native=native, whole_source_inverses=inverse_proofs,
        complete_copied_helpers=copied_proofs, whole_reference_dependency_inverse=dependency,
        whole_original_parent_receipt_inverses=parent_proofs, complete_object_control_inverse=control_proof,
        current_Python_files=7, unchanged_HIA_functions=16, added_HIA_functions=2,
        current_HIA_functions=18, actual_export_arities=list(cases.ARITIES),
        original_public_recipes=30186, original_scalar_requests=6728,
        source_only_raw_decoder_controls=len(raw_controls), source_decoder_rejections=rejected,
        planned_populations=expected_populations, workflow=workflow, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        actual_CPP_reference_executed=False, actual_shared_library_executed=False,
        public_bridge_runtime_qualified=False, native_schema_promoted=False,
        public_acceptance_promoted=False, full_PyTorch_qualified=False)


def workflow_check(read, ledger, source_inputs):
    original_path = ROOT / ".github/workflows/hia-public-dtype-shared.yml"
    original = read(original_path, ledger["original"][original_path.relative_to(ROOT).as_posix()])
    inverse_path = HERE / "workflow-edits.json"
    proof = json.loads(read(inverse_path))
    need(proof["schema"] == "heptatorch.dtype-native-domain.workflow-inverse.v1"
         and proof["original_path"] == original_path.relative_to(ROOT).as_posix()
         and proof["current_path"] == ".github/workflows/hia-dtype-native-domain.yml"
         and proof["original"] == identity(original),
         "entire original successful shared workflow is the source input")
    path = ROOT / proof["current_path"]
    current = read(path)
    need(identity(current) == proof["current"] and inverse(original, proof["edits"]) == current,
         "all native-domain workflow bytes recover the complete original workflow")
    old_text, text = original.decode(), current.decode()
    for name, count in (("pins",39), ("shared_pins",9)):
        pattern = r"^          "+name+r" = (\{[^\n]+\})$"
        before, after = (re.findall(pattern, value, re.M) for value in (old_text,text))
        need(len(before) == len(after) == 1 and before[0] == after[0]
             and len(json.loads(before[0])) == count,
             "every complete original workflow pin remains unchanged: "+name)
    maps = re.findall(r"^          native_domain_pins = (\{[^\n]+\})$", text, re.M)
    need(len(maps) == 1, "one complete current native-domain workflow pin population")
    declared = json.loads(maps[0])
    expected = {name: fact["sha256"] for group in ("current","original","frozen_core")
                for name,fact in ledger[group].items()}
    expected["tests/dtype_native_domain_qualification_v1/source-edits.json"] = identity(read(HERE / "source-edits.json"))["sha256"]
    need(declared == expected, "every complete new, frozen and original source has its exact workflow pin")
    for name,digest in declared.items():
        read(ROOT / name, dict(sha256=digest))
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
    preserved = {}
    for label in labels:
        rows = [block for block in old_text.split("\n      - name: ") if block.startswith(label+"\n")]
        need(len(rows) == 1 and "\n      - name: "+rows[0] in text,
             "every original complete cold/source/native/reference gate remains byte-identical")
        preserved[label] = identity(("\n      - name: "+rows[0]).encode())
    reference_workflow_path = ROOT / ".github/workflows/hia-public-dtype-reference.yml"
    reference_text = read(reference_workflow_path).decode()
    preparation = {}
    for label in (
        "Capture both fixed upstream versions and compare all fifteen complete files",
        "Prepare and verify every private Python support file, locked dependency and original wheel member",
    ):
        rows = [block for block in reference_text.split("\n      - name: ") if block.startswith(label+"\n")]
        need(len(rows) == 1, "one complete original private/source preparation step")
        original_step = "\n      - name: "+rows[0]
        receiving_step = original_step.replace("hia-public-dtype-reference","hia-dtype-native-domain")
        need(receiving_step in text, "whole original fresh private/reference preparation with only its separate root changed")
        preparation[label] = dict(original=identity(original_step.encode()),
                                  receiving=identity(receiving_step.encode()), root_replacement_only=True)
    checkout = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout_paths = [line.strip().strip("/") for line in checkout.splitlines()]
    archive_rows = re.findall(r'^          includes \+= \["workspace/"\+name for name in (\[[^\n]+\])\]$',text,re.M)
    need(len(archive_rows) == 3, "all old and additive complete source archive lists")
    archived = [name for raw in archive_rows for name in json.loads(raw)]
    required = set(declared) | {proof["current_path"],inverse_path.relative_to(ROOT).as_posix()}
    for name in ("pins","shared_pins"):
        required.update(json.loads(re.findall(r"^          "+name+r" = (\{[^\n]+\})$",text,re.M)[0]))
    for absolute in source_inputs:
        path = Path(absolute)
        if path.is_relative_to(ROOT) and not path.is_relative_to(ROOT / "upstream"):
            required.add(path.relative_to(ROOT).as_posix())
    def covers(name, population):
        return any(name == entry or name.startswith(entry.rstrip("/")+"/") for entry in population)
    need(all(covers(name,checkout_paths) and covers(name,archived) for name in required),
         "every complete inherited/current source input and its full inverse is checked out and archived")
    for name in ("tools/current_runtime/dtype_native_domain_runtime_v1/build.py",
                 "tests/dtype_native_domain_qualification_v1/check.py",
                 "tests/dtype_native_domain_qualification_v1/readback.py",
                 "tests/dtype_native_domain_v1/reference.py"):
        need(text.count(name+" \\") == 1, "one complete directly executed gate: "+name)
    need(text.count('            --output "$RUNNER_TEMP/hia-dtype-native-domain/application"') == 1
         and text.count('            --application "$RUNNER_TEMP/hia-dtype-native-domain/application"') == 1
         and text.count('            --output "$RUNNER_TEMP/hia-dtype-native-domain/qualification.json"') == 1
         and text.count('            --native-reference "$RUNNER_TEMP/hia-dtype-native-domain/native-reference"') == 2
         and '          includes += ["runner-temp/hia-dtype-native-domain"]' in text
         and "    timeout-minutes: 360\n" in text
         and proof["original_native_process_budgets_unchanged"] is True,
         "all new actual execution/reference/readback paths and complete private evidence are reachable")
    return dict(whole_original_workflow_inverse=True, workflow=identity(current),
        original_scalar_pins=39, original_shared_pins=9, current_pins=len(declared),
        complete_original_steps=preserved, complete_fresh_reference_steps=preparation,
        complete_ledger=identity(read(inverse_path)), required_source_paths=len(required),
        checkout_and_archive_complete=True, original_native_process_budgets_unchanged=True,
        job_timeout_minutes=360)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete native-domain source admission")
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in ("status","current_Python_files",
        "current_HIA_functions","actual_export_arities","original_public_recipes")}), flush=True)


if __name__ == "__main__":
    main()
