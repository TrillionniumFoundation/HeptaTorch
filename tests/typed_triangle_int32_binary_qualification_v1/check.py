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
DERIVE_SHA = "ff8ab372e7e54ba7d19505198665394ec1887c8d3c2b22f0b4c3b4a27d2c7deb"
BINARY_EXECUTE_SHA = "e21302e78501e31b5ed226cbe11be8b54691c318b0f8e162512c99b90db493b2"
ORIGINAL_WORKFLOW_SHA = "5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205"
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-binary.yml"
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
    constructor = load(HERE / "derive.py","binary2440_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    binary_path = ROOT / "tests/typed_triangle_int32_binary_v1/execute.py"
    binary = load(binary_path,"binary2440_whole_numerical_population_preflight",BINARY_EXECUTE_SHA)
    numerical = binary.source_check()
    source = load(ROOT / "tests/typed_triangle_int32_binary_v1/sources.py","binary2440_code_comparison")
    launcher = load(HERE / "run.py","binary2440_actual_nonmain_launcher_preflight")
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
    previous = load(ROOT / proof["original_path"],"binary2440_original_coordinator",constructor.ORIGINAL_SHA)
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
    receiving_path = HERE / "receiver-edits.json"
    receiving_ledger = json.loads(receiving_path.read_bytes())
    need(receiving_ledger["schema"] == "heptatorch.binary2440.complete-coordinator-receiving-inverses.v1"
         and receiving_ledger["original_ref"] == "8816c3672d62c2e82fb4003282b48fc81e215145"
         and receiving_ledger["original_package"] == "tests/capacity_layout_int32_binary_qualification_v1/"
         and receiving_ledger["derived_package"] == "tests/typed_triangle_int32_binary_qualification_v1/"
         and set(receiving_ledger["files"]) == OWN_PYTHON | {"source-edits.json","README.md"}
         and receiving_ledger["complete_original_numerical_Owner_resource_and_private_predicates_preserved"]
         and receiving_ledger["complete_original_launcher_and_JSON_value_controls_preserved"]
         and not receiving_ledger["old_numerical_qualification_transferred"],
         "all six complete frozen coordinator sources have explicit receiving inverses")
    receiving, receiving_rejected, receiving_paths = {}, [], set()
    for name, item in receiving_ledger["files"].items():
        path = ROOT / item["path"]
        need(item["path"] == receiving_ledger["original_package"] + name,
             "exact original receiving coordinator source location")
        before, after = path.read_bytes(), (HERE / name).read_bytes()
        receiving[name] = source.verify_derivation(before,after,item)
        receiving_paths.add(path)
        for side in ("original","derived"):
            try:
                source.verify_derivation(before + (b"\n" if side == "original" else b""),
                                         after + (b"\n" if side == "derived" else b""),item)
            except (AssertionError,ValueError,KeyError,SyntaxError):
                receiving_rejected.append(name + ":" + side)
            else:
                raise AssertionError("changed complete receiving coordinator admitted: " + name)
    need(len(receiving) == 6 and len(set(receiving_rejected)) == len(receiving_rejected) == 12,
         "six whole receiver inverses and all twelve changed-source controls")

    old_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original explicit-acquire2440 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-public-ad-acquire","hia-typed-triangle-int32-binary")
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
        "hia-nested-options-int32-public-ad-acquire","hia-typed-triangle-int32-binary") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    recovered = current_raw.decode()
    for name in ["Parse all twenty-four binary numerical and independent coordinator sources","Install the pinned reference and copy a complete private interpreter","Execute both complete original I64 and Int32 binary populations with all private custody","Recheck complete dependencies and every original binary process raw replay geometry receipt and cold build"]:
        block = current_steps[name]
        need(recovered.count(block) == 1,"one whole added numerical or private custody step")
        recovered = recovered.replace(block,"",1)
    workflow_edits = [
    {
        "before": "hia-nested-options-int32-public-ad-acquire",
        "after": "hia-typed-triangle-int32-binary",
        "count": 59
    },
    {
        "before": "name: Complete2440 explicit public acquire with all typed AD, clone reserve and binary layout ancestry",
        "after": "name: Complete original I64 and Int32 binary numerical and Owner populations on public-acquire2440",
        "count": 1
    },
    {
        "before": "  cold-build-and-complete-source-inverses:",
        "after": "  complete-binaries-and-custody:",
        "count": 1
    },
    {
        "before": "  workflow_dispatch: {}",
        "after": "      - tests/typed_triangle_int32_binary_v1/**\n      - tests/typed_triangle_int32_binary_qualification_v1/**\n      - tests/capacity_layout_int32_binary_v1/**\n      - tests/capacity_layout_int32_binary_qualification_v1/**\n      - tests/rankn_int32_binary_empty_layout_v1/**\n      - tests/rankn_int32_binary_layout_v1/**\n      - tests/rankn_int32_binary_v1/**\n      - tests/rankn_i64_default_binary/**\n      - .github/workflows/hia-nested-options-int32-public-ad-acquire.yml\n      - reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json\n  workflow_dispatch: {}",
        "count": 1
    },
    {
        "before": "for part in application toolchain linker32 linker16 evidence; do",
        "after": "for part in application toolchain linker32 linker16 installed-reference private-reference evidence; do",
        "count": 1
    },
    {
        "before": "--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847",
        "after": "--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847 --include workspace/reports/rankn_i64_empty_contract_diagnostic_v1/success49682329160.report.json",
        "count": 1
    },
    {
        "before": "      - name: Upload the complete source and cold-build artifact",
        "after": "      - name: Upload the complete binary private source and cold-build evidence",
        "count": 1
    },
    {
        "before": "Complete2440 explicit public acquire and whole typed/clone/layout source/cold evidence: artifact %s, SHA-256 %s.",
        "after": "Complete2440 I64 and Int32 binary private source numerical and cold evidence: artifact %s, SHA-256 %s.",
        "count": 1
    },
    {
        "before": "          printf 'Scope requires every prior step: all1284 original typed2440 source/cold assertions, every original workflow, the complete frozen typed2440 source/admission, and all new explicit-acquire inverses. The original clone planner, all private Int32 binary layouts, full reduction/true225 views, typed direct-origin Version semantics, all10 Owner definitions and19 imports remain bound. This successor changes only the complete F32 version2 dispatcher and adds0 functions: opcode221/version2/action12 acquires one real additional public reference for an already-public rank2-to4 F32 Tensor. Generic91, both F32 getters, typed v1/v3 getters and existing acquire/drop policies are unchanged; original invalid action11 remains refused. The strict original720 count3/three-release/whole-Owner rollback gates must use real explicit acquisition, and temporary getter checks must preserve preexisting user holds. Full720/5436 and all original2440 populations,4944/12 and906/3624/12 at20MiB/128MiB remain required on this image. Noncontiguous typed direct leaves remain an explicit open implementation. Two independent new cold builds and full archived native bytes are required. This workflow grants source/cold evidence only, transfers no old numeric qualification, and does not close the PyTorch rewrite.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "after": "          printf 'Numerical scope: all1420 original explicit-acquire2440 source/cold assertions remain, with the complete typed2440 parent and all clone/capacity/layout2379 ancestry inverses. Both full original I64 and Int32 binary populations,2559 pairs and7677 calls each, complete raw/Owner replay,14 geometry fixtures,12 fresh actual huge-empty references,166 actual native children, six real56MiB allocation failures and six same-process recoveries must run on this exact image. All private oracle before/after, complete final process/input/cold readback and archive byte/mode checks remain required. Frozen2379 boundary expectations remain Int32 B2^60/C262144 and I64 B262144/C0; both comparisons require12 matches,3 matching refusals,zero narrower cases and1 constructor refusal. Historical1396 supplies semantics only. Typed/720/acquire/5436, triangle, training and reduction populations need their own same-image gates; this binary workflow does not qualify them. Broader binary and full PyTorch compatibility remain HOLD. Prior failures remain failures.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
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
    need(recovered.encode() == old_raw,"the entire complete2440 explicit-acquire cold workflow is restored byte for byte")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b",old_raw.decode()))
    need(original_assertions == 1420,"all1420 original source/cold assertions survive the full numerical workflow")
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
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md","receiver-edits.json")}
    paths |= receiving_paths
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in numerical["complete_source_proof"]["complete_inputs"]}
    checkout = current_steps["Check out the complete source constructors and inherited qualification code"]
    need(checkout.count("          sparse-checkout: |\n") == 1,"one exact repository cone checkout")
    checkout_roots = [line.strip() for line in checkout.split("          sparse-checkout: |\n",1)[1].splitlines()
                      if line.strip()]
    need(checkout_roots == ["tools","tests","compatibility","validation",".github/workflows",
                           "reports/rankn_i64_empty_contract_diagnostic_v1",
                           "reports/f32_public_ad_lifecycle_v3/public-reference49704851847"],
         "all explicit source and historical-report checkout roots")
    archive_commands = [line for line in current_raw.decode().splitlines()
                        if "tools/archive_evidence.py --output" in line]
    need(len(archive_commands) == 1,"one complete original source archive")
    archive_roots = re.findall(r"--include workspace/([^\s\"]+)",archive_commands[0])
    need(archive_roots == ["tools","tests","compatibility","validation",".github/workflows",
                          "reports/f32_public_ad_lifecycle_v3/public-reference49704851847",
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
    return dict(schema="heptatorch.binary2440.independent-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2440_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=20,total_new_python_source_count=24,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        complete_actual_run_entry_source_admission=launcher_proof,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        complete_receiving_coordinator_inverses=receiving,
        receiving_coordinator_controls_rejected=receiving_rejected,
        complete_JSON_receipt_value_comparison=dict(original_tuple_recipe_count=6,
            all_fields_compared=True,integer_bits_preserved=True,
            rejected_counterexamples=json_rejected,complete_reader_callable_CodeTypes=receipt_code),
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,sources=sources,
        complete_original_cold_workflow_inverse=True,original_cold_workflow_assertions=1420,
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
