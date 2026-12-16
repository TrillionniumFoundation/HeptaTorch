#!/usr/bin/env python3
"""Preflight all binary producers and the independent complete-custody coordinator."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DERIVE_SHA = "39a4c2f653b77ece5baef9461f564be5367f893ea71572bc8d7db4aaccb2341a"
BINARY_EXECUTE_SHA = "bca6620e741558a0458c4c82ac11d2917f87dbc7cef35fc19e664498286434a3"
ORIGINAL_WORKFLOW_SHA = "a2cecb7e0fd67f41222e4f25b9148120c8f535286849f5606f8b7e92cf7ed664"
WORKFLOW = ROOT / ".github/workflows/hia-capacity-layout-int32-binary.yml"
OWN_PYTHON = {"derive.py","run.py","check.py","verify.py"}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin,"complete fixed source: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw,"producer unchanged during import")
    return value


def normalized(value):
    if isinstance(value,dict):
        return {key:normalized(item) for key,item in value.items()
                if key not in ("co_firstlineno","co_linetable")}
    if isinstance(value,(tuple,list)):
        return [normalized(item) for item in value]
    return value


def codes(raw, filename):
    root = compile(raw,str(filename),"exec",dont_inherit=True,optimize=0)
    found = {}
    def visit(code):
        if code.co_name != "<module>":
            found[code.co_qualname.replace(".<locals>","")] = code
        for child in code.co_consts:
            if isinstance(child,types.CodeType):
                visit(child)
    visit(root)
    return found


def steps(text):
    matches = list(re.finditer(r"(?m)^      - name: (.+)\n",text))
    answer = {}
    for index,item in enumerate(matches):
        name = item.group(1)
        need(name not in answer,"unique original workflow step names")
        end = matches[index+1].start() if index+1 < len(matches) else len(text)
        answer[name] = text[item.start():end]
    return answer


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "host Python -I -S -B without optimization")
    need({path.name for path in HERE.glob("*.py")} == OWN_PYTHON,
         "all four complete independent coordinator Python files")
    for name in sorted(OWN_PYTHON):
        raw = (HERE / name).read_bytes()
        ast.parse(raw,filename=str(HERE / name))
        compile(raw,str(HERE / name),"exec",dont_inherit=True,optimize=0)
    constructor = load(HERE / "derive.py","binary2413_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    binary_path = ROOT / "tests/capacity_layout_int32_binary_v1/execute.py"
    binary = load(binary_path,"binary2413_whole_numerical_population_preflight",BINARY_EXECUTE_SHA)
    numerical = binary.source_check()
    source = load(ROOT / "tests/capacity_layout_int32_binary_v1/sources.py","binary2413_code_comparison")
    launcher = load(HERE / "run.py","binary2413_actual_nonmain_launcher_preflight")
    need(launcher.__name__ != "__main__"
         and launcher.path.resolve(strict=True) == (HERE / "derive.py").resolve(strict=True)
         and launcher.raw == (HERE / "derive.py").read_bytes()
         and identity(launcher.raw)["sha256"] == DERIVE_SHA
         and launcher.helper.derive() == (original,derived,proof),
         "the actual run.py entry admits this exact complete constructor without invoking its CLI")
    launcher_constructor_code = source.live_code(launcher.helper,HERE / "derive.py")
    need(launcher_constructor_code["source"] == identity(launcher.raw)
         and launcher_constructor_code["entire_callable_CodeTypes_equal"],
         "every actually imported launcher-constructor callable equals its complete physical source")
    launcher_proof = dict(
        entry=identity((HERE / "run.py").read_bytes()),
        constructor=identity(launcher.raw),constructor_code=launcher_constructor_code,
        complete_driver_inverse_equal=True,entry_imported_without_main=True,native_invoked=False)
    need(numerical["Python_sources"] == 20
         and numerical["complete_source_proof"]["complete_original_inverse_count"] == 15
         and len(numerical["source_controls_rejected"]) == 32
         and numerical["complete_source_proof"]["complete_receiving_inverse_count"] == 21
         and len(numerical["receiving_source_controls_rejected"]) == 42
         and len(numerical["complete_CLI_main_guards"]) == 15
         and numerical["complete_source_proof"]["historical_readonly_archive_decode_receipt_verified"]
         and len(numerical["complete_frozen2378_source_preflight"]["source_controls_rejected"]) == 32
         and len(numerical["complete_frozen2378_source_preflight"]["receiving_source_controls_rejected"]) == 42
         and len(numerical["complete_frozen2379_source_preflight"]["source_controls_rejected"]) == 32
         and len(numerical["complete_frozen2379_source_preflight"]["receiving_source_controls_rejected"]) == 42
         and numerical["complete_source_proof"]["frozen2379_numeric_Owner_geometry_and_resource_predicates_preserved"],
         "the complete twenty-source binary numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"binary2413_original_coordinator",constructor.ORIGINAL_SHA)
    actual = {}
    for name in proof["unchanged_complete_functions"]:
        if "." in name:
            continue
        a = normalized(source.code_record(getattr(previous,name).__code__))
        b = normalized(source.code_record(getattr(current,name).__code__))
        need(a == b,"actual original top-level coordinator callable preserved: "+name)
        actual[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    need(current_proof == proof and len(comparable) == 9 and len(actual) == 5,
         "complete declared function and actual callable census")
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    rejected = []
    def reject(label,call):
        try:
            call()
        except (ValueError,AssertionError,KeyError,SyntaxError):
            rejected.append(label)
        else:
            raise AssertionError("changed complete source was admitted: "+label)
    reject("changed-original",lambda:constructor.apply(original+b"\n",ledger))
    reject("truncated-original",lambda:constructor.apply(original[:-1],ledger))
    changed = copy.deepcopy(ledger)
    changed["derived"]["sha256"] = "0"*64
    reject("changed-complete-target",lambda:constructor.apply(original,changed))
    changed = copy.deepcopy(ledger)
    changed["preserved_complete_functions"].remove("main.stage")
    reject("removed-original-stage-preservation",lambda:constructor.apply(original,changed))
    for index in range(len(ledger["edits"])):
        changed = copy.deepcopy(ledger)
        changed["edits"][index]["before"] += "\n# absent whole original context"
        reject("changed-whole-edit-"+str(index),lambda changed=changed:constructor.apply(original,changed))
    need(len(rejected) == 11 and len(set(rejected)) == 11,
         "all eleven complete independent-driver source controls rejected")
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original2413 capacity/layout cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-public-ad-capacity-layout","hia-capacity-layout-int32-binary")
        if name == "Check out the complete source constructors and inherited qualification code":
            sparse_before = "            .github/workflows\n"
            sparse_after = sparse_before + "            reports/rankn_i64_empty_contract_diagnostic_v1\n"
            need(expected.count(sparse_before) == 1,"one original cone-checkout dependency insertion")
            expected = expected.replace(sparse_before,sparse_after)
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-public-ad-capacity-layout","hia-capacity-layout-int32-binary") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    recovered = current_raw.decode()
    for name in ["Parse all twenty-four binary numerical and independent coordinator sources","Install the pinned reference and copy a complete private interpreter","Execute both complete original I64 and Int32 binary populations with all private custody","Recheck complete dependencies and every original binary process raw replay geometry receipt and cold build"]:
        block = current_steps[name]
        need(recovered.count(block) == 1,"one whole added numerical or private custody step")
        recovered = recovered.replace(block,"",1)
    workflow_edits = [
    {
        "before": "hia-nested-options-int32-public-ad-capacity-layout",
        "after": "hia-capacity-layout-int32-binary",
        "count": 53
    },
    {
        "before": "name: Complete2413 capacity and private Int32 binary empty layout over both original full parents",
        "after": "name: Complete original I64 and Int32 binary numerical and Owner populations on capacity-layout2413",
        "count": 1
    },
    {
        "before": "  cold-build-and-complete-source-inverses:",
        "after": "  complete-binaries-and-custody:",
        "count": 1
    },
    {
        "before": "  workflow_dispatch: {}",
        "after": "      - tests/capacity_layout_int32_binary_v1/**\n      - tests/capacity_layout_int32_binary_qualification_v1/**\n      - tests/rankn_int32_binary_empty_layout_v1/**\n      - tests/rankn_int32_binary_layout_v1/**\n      - tests/rankn_int32_binary_v1/**\n      - tests/rankn_i64_default_binary/**\n      - .github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml\n      - reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json\n  workflow_dispatch: {}",
        "count": 1
    },
    {
        "before": "for part in application toolchain linker32 linker16 evidence; do",
        "after": "for part in application toolchain linker32 linker16 installed-reference private-reference evidence; do",
        "count": 1
    },
    {
        "before": "--include workspace/validation --include workspace/.github/workflows",
        "after": "--include workspace/validation --include workspace/.github/workflows --include workspace/reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json",
        "count": 1
    },
    {
        "before": "      - name: Upload the complete source and cold-build artifact",
        "after": "      - name: Upload the complete binary private source and cold-build evidence",
        "count": 1
    },
    {
        "before": "Complete2413 capacity and private binary layout source/cold evidence: artifact %s, SHA-256 %s.",
        "after": "Complete2413 I64 and Int32 binary private source numerical and cold evidence: artifact %s, SHA-256 %s.",
        "count": 1
    },
    {
        "before": "          printf 'Scope requires every prior step: the complete original790-assertion capacity2409 workflow and all original receiving source, allocator, Owner10/19, training/AD/true225/Int32 ancestors; the complete original2379 and2378 preflights, their whole workflow and source inverses, all12 empty and12 private-layout controls plus original7 binary and7 unary controls; both entire receiving2409 and donor2379 source/admission reconstructions over identical fixed2375; exactly four full donor private helpers and one tensor layout callee, with all2408 other receiving native bodies unchanged; all dependency bodies and complete call/ABI/SSA audits; the full original capacity planner and20MiB requirement; complete original builder and artifact reader inverses, two fresh whole native builds and native/archive byte readback. No tensor or Torch execution occurs here. Every original capacity2409 population, full binary I64/Int32 populations, actual B/C empty boundary evidence, all allocation/rollback/recovery/resource controls and each full physical Owner replay must run on this exact2413 image. Earlier2379,2409 or2366 evidence and earlier partial successes do not qualify this image. Full PyTorch remains unqualified.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "after": "          printf 'Numerical scope: all913 original2413 source/cold assertions and complete capacity2409 plus binary2379 parent inverses remain. Both complete original I64 and Int32 binary populations,2559 pairs and7677 calls each, full raw/Owner replay,14 original geometry fixtures,12 actual huge-empty references,166 actual native children, six real56MiB allocation failures and six same-process recoveries run on this exact current image. Full private oracle before/after, all final process/input/cold readback and archive native byte/mode checks remain required. Frozen2379 boundary expectations are unchanged: Int32 B2^60/C262144 and I64 B262144/C0; both comparisons require12 matches,3 matching refusals,zero narrower cases and1 constructor refusal. Historical1396 supplies semantics only, never current qualification. Other capacity2413 AD, training and reduction populations need their own same-image gates. Broader binary and full PyTorch compatibility remain HOLD. Prior failures remain failures.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "count": 1
    },
    {
        "before": "            .github/workflows\n",
        "after": "            .github/workflows\n            reports/rankn_i64_empty_contract_diagnostic_v1\n",
        "count": 1
    }
]
    for item in reversed(workflow_edits):
        before,after,count = item["before"],item["after"],item["count"]
        need(recovered.count(after) == count,"whole explicit workflow inverse context")
        recovered = recovered.replace(after,before)
    need(recovered.encode() == old_raw,"the entire complete2413 capacity/layout cold workflow is restored byte for byte")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b",old_raw.decode()))
    need(original_assertions == 913,"all913 original source/cold assertions survive the full numerical workflow")
    receipt_reader = load(HERE / "verify.py","complete_binary_json_receipt_reader")
    receipt_code = source.live_code(receipt_reader,HERE / "verify.py")
    original_rows = numerical["huge_empty_inputs_preserved"]
    need(len(original_rows) == 6 and all(type(row) is tuple for row in original_rows),
         "the six complete original huge-empty recipes retain their actual tuple representation")
    recorded_numerical = json.loads(receipt_reader.json_record(numerical))
    need(numerical != recorded_numerical
         and all(type(row) is list for row in recorded_numerical["huge_empty_inputs_preserved"])
         and receipt_reader.json_record(numerical) == receipt_reader.json_record(recorded_numerical),
         "the entire fresh preflight equals its recorded JSON value without discarding any field")
    json_rejected = []
    def reject_json_change(label,left,right):
        need(receipt_reader.json_record(left) != receipt_reader.json_record(right),
             "changed complete recorded JSON value must be rejected: "+label)
        json_rejected.append(label)
    changed = copy.deepcopy(recorded_numerical)
    del changed["huge_empty_inputs_preserved"]
    reject_json_change("removed-complete-field",numerical,changed)
    changed = copy.deepcopy(recorded_numerical)
    changed["huge_empty_inputs_preserved"][1][1][1] += 1
    reject_json_change("changed-original-geometry-value",numerical,changed)
    changed = copy.deepcopy(recorded_numerical)
    changed["complete_frozen2378_source_preflight"]["huge_empty_inputs_preserved"][2][2][4] += 1
    reject_json_change("changed-complete-inherited-geometry-value",numerical,changed)
    wide = {"value":(1 << 63)-1}
    need(json.loads(receipt_reader.json_record(wide)) == wide,
         "all signed64bit integer bits survive the actual Python JSON round trip")
    reject_json_change("changed-integer-beyond-binary64-precision",wide,{"value":(1 << 63)-2})
    reject_json_change("changed-boolean-to-integer",{"native_executed":True},{"native_executed":1})
    need(len(json_rejected) == len(set(json_rejected)) == 5,
         "all five complete JSON field/value/inherited/integer/type counterexamples rejected")
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md")}
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in numerical["complete_source_proof"]["complete_inputs"]}
    checkout = current_steps["Check out the complete source constructors and inherited qualification code"]
    need(checkout.count("          sparse-checkout: |\n") == 1,"one exact repository cone checkout")
    checkout_roots = [line.strip() for line in checkout.split("          sparse-checkout: |\n",1)[1].splitlines()
                      if line.strip()]
    need(checkout_roots == ["tools","tests","compatibility","validation",".github/workflows",
                           "reports/rankn_i64_empty_contract_diagnostic_v1"],
         "all explicit source and historical-report checkout roots")
    archive_commands = [line for line in current_raw.decode().splitlines()
                        if "tools/archive_evidence.py --output" in line]
    need(len(archive_commands) == 1,"one complete original source archive")
    archive_roots = re.findall(r"--include workspace/([^\s\"]+)",archive_commands[0])
    need(archive_roots == ["tools","tests","compatibility","validation",".github/workflows",
                          "reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json"],
         "complete source directories and exact historical report remain archived")
    coverage = {}
    for path in sorted(paths):
        relative = path.resolve(strict=True).relative_to(ROOT).as_posix()
        checked = [root for root in checkout_roots if relative == root or relative.startswith(root + "/")]
        archived = [root for root in archive_roots if relative == root or relative.startswith(root + "/")]
        need(checked and archived,"every complete fixed producer is both checked out and archived: "+relative)
        coverage[relative] = dict(checkout=checked,archive=archived)
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.binary2413.independent-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2413_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=20,total_new_python_source_count=24,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        complete_actual_run_entry_source_admission=launcher_proof,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        complete_JSON_receipt_value_comparison=dict(original_tuple_recipe_count=6,
            all_fields_compared=True,integer_bits_preserved=True,
            rejected_counterexamples=json_rejected,complete_reader_callable_CodeTypes=receipt_code),
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,sources=sources,
        complete_original_cold_workflow_inverse=True,original_cold_workflow_assertions=913,
        complete_literal_workflow_edits=workflow_edits,
        complete_fixed_source_checkout_and_archive_coverage=coverage,
        full_binary_compatibility_contract="HOLD",
        other_parent_numerical_qualification_transferred=False,
        native_executed=False,actual_Torch_executed=False,full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in
        ("status","own_python_source_count","numerical_python_source_count",
         "total_new_python_source_count","native_executed","actual_Torch_executed")},sort_keys=True))


if __name__ == "__main__":
    main()
