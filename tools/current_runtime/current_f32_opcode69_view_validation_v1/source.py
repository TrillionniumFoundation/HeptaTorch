#!/usr/bin/env python3
"""Reexecute the exact registered3128 -> current3204 -> bounded3205 -> opcode69 view3206 source chain."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = {"bytes":9237,"sha256":"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}
BASELINE = "efc7dff6c52bcc0021f2aaa618b54f226c55f02d"
REGISTERED = "tools/current_runtime/registered3128_v1"
CURRENT = "tools/current_runtime/rankn_leaf_matmul_ad3204_v4"
PRODUCER = "tools/current_runtime/current_f32_small_reduce_order_v1"
BRIDGE = "tools/current_runtime/current_f32_opcode69_view_v1"
PROCESS = "tools/current_runtime/combined_matmul2806_v1/leaf/process.py"


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)):
        raise ValueError("actual isolated non-optimized CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    baseline = args.baseline.resolve(strict=True)
    output = args.output.resolve()
    if baseline == ROOT or output.is_relative_to(baseline) or output.is_relative_to(ROOT):
        raise ValueError("separate fixed checkout and fresh evidence outside all source trees")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.current-f32-opcode69-view.fresh-source-validation.v1",
                  status="FAIL_SOURCE_VALIDATION", baseline_commit=BASELINE, source_only=True,
                  compiler_executed=False, native_executed=False, Torch_executed=False,
                  numerical_qualified=False, runtime_qualified=False, qualification="HOLD",
                  previous_qualification_transferred=False, full_pytorch_rewrite_complete=False,
                  complete_original_source_stages_reexecuted=False)
    C = custody = None
    try:
        common_path = HERE / "common.py"
        common_raw = common_path.read_bytes()
        if dict(bytes=len(common_raw), sha256=hashlib.sha256(common_raw).hexdigest()) != COMMON:
            raise ValueError("whole fixed custody helper")
        spec = importlib.util.spec_from_file_location("smallreduce_validation_common", common_path)
        C = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(C)
        C.need(C.read(common_path)[0] == common_raw, "whole imported custody helper reread")
        custody = C.Custody(output)
        contract_raw = custody.bind(HERE / "source-validation-contract.json")
        contract = C.parse(contract_raw)
        C.need(contract["schema"] == "heptatorch.current-f32-opcode69-view.source-validation-contract.v1"
               and contract["baseline_commit"] == BASELINE
               and contract["qualification"] == "HOLD"
               and contract["compiler_executed"] is False
               and contract["native_executed"] is False and contract["Torch_executed"] is False,
               "fixed source-only validation contract")
        C.need(set(contract["local_inputs"]) == {"common.py", "source.py", "seal.py",
                                               "fixed-source-inputs.json", "README.md"},
               "complete five non-self local inputs")
        for name, fact in sorted(contract["local_inputs"].items()):
            custody.bind(HERE / name, fact)
        fixed_raw = custody.bind(HERE / "fixed-source-inputs.json", contract["local_inputs"]["fixed-source-inputs.json"])
        fixed = C.parse(fixed_raw)
        C.need(fixed["schema"] == "heptatorch.current-f32-small-reduce.fixed-baseline-inputs.v1"
               and fixed["commit"] == BASELINE and len(fixed["files"]) == 518,
               "entire fixed original source inventory")
        for relative, fact in sorted(fixed["files"].items()):
            path = Path(relative)
            C.need(not path.is_absolute() and ".." not in path.parts
                   and path.as_posix() == relative, "canonical fixed relative source")
            custody.bind(baseline / path, fact)
        producer_root = ROOT / PRODUCER
        C.need(len(contract["producer_inputs"]) == 10
               and {path.name for path in producer_root.iterdir()} == set(contract["producer_inputs"]),
               "exact unchanged ten-file producer package")
        for name, fact in sorted(contract["producer_inputs"].items()):
            custody.bind(producer_root / name, fact)
        bridge_root = ROOT / BRIDGE
        C.need(len(contract["bridge_inputs"]) == 10
               and {path.name for path in bridge_root.iterdir()} == set(contract["bridge_inputs"]),
               "exact complete ten-file opcode69 source component")
        for name, fact in sorted(contract["bridge_inputs"].items()):
            custody.bind(bridge_root / name, fact)
        supervisor_path = baseline / PROCESS
        supervisor, code_proof = C.load_actual(supervisor_path, "smallreduce_original_process",
                                               fixed["files"][PROCESS])
        report["actual_original_supervisor_19_field_CodeType"] = code_proof
        C.stage(supervisor, baseline, output, "fixed-checkout",
                ["/usr/bin/git", "rev-parse", "HEAD"], 20)
        C.need(C.read(output / "processes/fixed-checkout/runner.stdout")[0]
               == (BASELINE + "\n").encode("ascii"), "actual separate fixed checkout commit")

        def admitted_inputs(rows, roots):
            C.need(type(rows) is dict, "whole reported source input map")
            for encoded, fact in sorted(rows.items()):
                path = Path(encoded)
                C.need(path.is_absolute() and path == path.resolve(strict=True)
                       and any(path.is_relative_to(root) for root in roots),
                       "actual admitted input belongs to exact checkout or reconstructed source")
                custody.bind(path, fact)

        python = [sys.executable, "-I", "-S", "-B"]
        C.stage(supervisor, baseline, output, "registered3128",
                python + [str(baseline / REGISTERED / "compose.py"), "--output",
                          str(output / "registered3128")], contract["supervision_seconds"]["registered3128"])
        parent3128_raw = custody.bind(output / "registered3128/aggregate.hepta", contract["parent3128"])
        parent3128_proof_raw = custody.bind(output / "registered3128/source-admission.json")
        parent3128_proof = C.parse(parent3128_proof_raw)
        C.need(parent3128_proof["schema"] == "heptatorch.registered3128.complete-source-lineage.v1"
               and parent3128_proof["status"] == "PASS_REGISTERED3128_COMPLETE_SOURCE_LINEAGE"
               and parent3128_proof["functions"] == 3128
               and parent3128_proof["source"] == C.identity(parent3128_raw)
               and parent3128_proof["complete_parent_inverse"] is True
               and parent3128_proof["complete_predecessor_inverse"] is True
               and parent3128_proof["all_original_source_stages_reexecuted"] is True
               and parent3128_proof["source_from_complete_checkout_only"] is True
               and parent3128_proof["native_executed"] is False,
               "entire actual original registered3128 source gate")
        admitted_inputs(parent3128_proof["inputs"], (baseline,))
        admitted_inputs(parent3128_proof["parent_inputs"], (output / "registered3128",))

        C.stage(supervisor, baseline, output, "current3204",
                python + [str(baseline / CURRENT / "compose.py"), "--parent",
                          str(output / "registered3128/aggregate.hepta"), "--output",
                          str(output / "current3204")], contract["supervision_seconds"]["current3204"])
        parent3204_raw = custody.bind(output / "current3204/aggregate.hepta", contract["parent3204"])
        parent3204_proof_raw = custody.bind(output / "current3204/report.json")
        parent3204_proof = C.parse(parent3204_proof_raw)
        C.need(parent3204_proof["schema"] == "heptatorch.rankn-leaf-matmul-ad.integrated-source.v4"
               and parent3204_proof["status"] == "PASS_COMPLETE_SOURCE_SSA_DAG_ARITY_AND_INVERSE_ONLY"
               and parent3204_proof["functions"] == 3204
               and parent3204_proof["parent"] == C.identity(parent3128_raw)
               and parent3204_proof["source"] == C.identity(parent3204_raw)
               and parent3204_proof["whole_parent_inverse"] is True
               and parent3204_proof["all_new_and_changed_SSA_blocks_checked"] is True
               and parent3204_proof["all_call_arities_and_DAG_checked"] is True
               and parent3204_proof["native_built"] is False
               and parent3204_proof["native_executed"] is False
               and parent3204_proof["numerical_qualified"] is False,
               "entire actual unmodified3204 source producer")
        C.need(parent3204_proof["source_inputs"]
               == C.parse(custody.bind(baseline / CURRENT / "source-index.json")),
               "complete actual original3204 physical source manifest")

        C.stage(supervisor, ROOT, output, "candidate3205",
                python + [str(producer_root / "compose.py"), "--parent",
                          str(output / "current3204/aggregate.hepta"), "--output",
                          str(output / "candidate3205")], contract["supervision_seconds"]["candidate3205"])
        candidate_raw = custody.bind(output / "candidate3205/aggregate.hepta")
        candidate_proof_raw = custody.bind(output / "candidate3205/source-admission.json")
        candidate_proof = C.parse(candidate_proof_raw)
        C.need(candidate_proof["schema"] == "heptatorch.current-f32-small-reduce.source-admission.v1"
               and candidate_proof["status"] == "PASS_COMPLETE_BOUNDED_SOURCE_STRUCTURE_ONLY"
               and candidate_proof["source_only"] is True
               and candidate_proof["parent"] == C.identity(parent3204_raw)
               and candidate_proof["source"] == C.identity(candidate_raw)
               and len(candidate_raw) == 10447236 and candidate_proof["functions"] == 3205
               and candidate_proof["unchanged_original_functions"] == 3202
               and candidate_proof["whole_parent_global_inverse"] is True
               and candidate_proof["whole_parent_positional_inverse"] is True
               and candidate_proof["complete_call_DAG_and_arities"] is True
               and candidate_proof["qualification"] == "HOLD"
               and all(candidate_proof[key] is False for key in
                       ("compiler_executed", "native_executed", "Torch_executed",
                        "runtime_qualified", "numerical_qualified", "previous_qualification_transferred",
                        "full_pytorch_rewrite_complete")), "complete actual bounded successor gate")
        C.need(custody.bind(output / "candidate3205/parent3204.hepta") == parent3204_raw,
               "whole unchanged actual3204 parent copy")
        admitted_inputs(candidate_proof["inputs"], (producer_root, output / "current3204"))
        C.stage(supervisor, ROOT, output, "candidate3206",
                python + [str(bridge_root / "compose.py"), "--parent",
                          str(output / "candidate3205/aggregate.hepta"), "--output",
                          str(output / "candidate3206")], contract["supervision_seconds"]["candidate3206"])
        view_raw = custody.bind(output / "candidate3206/aggregate.hepta", contract["candidate_source"])
        view_proof = C.parse(custody.bind(output / "candidate3206/source-admission.json"))
        bridge_contract = C.parse(custody.bind(bridge_root / "source-contract.json",
                                              contract["bridge_inputs"]["source-contract.json"]))
        C.need(view_proof["schema"] == "heptatorch.current-f32-opcode69-view.source-admission.v1"
               and view_proof["status"] == "PASS_COMPLETE_OPCODE69_F32_VIEW_SOURCE_ONLY"
               and view_proof["source_only"] is True
               and view_proof["parent"] == C.identity(candidate_raw) == contract["parent3205"]
               and view_proof["source"] == C.identity(view_raw) == contract["candidate_source"]
               and view_proof["parent_functions"] == 3205 and view_proof["functions"] == 3206
               and view_proof["changed_functions"] == ["rng_command"]
               and view_proof["added_functions"] == ["owner69_f32_strided_view"]
               and view_proof["unchanged_original_functions"] == 3204
               and len(view_proof["complete_untouched_function_identities"]) == 3204
               and view_proof["whole_parent_global_inverse"] is True
               and view_proof["whole_parent_positional_inverse"] is True
               and view_proof["complete_call_DAG_and_arities"] is True
               and view_proof["complete_typed_SSA"] == bridge_contract["strict_affected"]
               and view_proof["complete_existing_call_substitution"] == bridge_contract["exact_call_bridge"]
               and view_proof["qualification"] == "HOLD"
               and all(view_proof[key] is False for key in
                       ("compiler_executed", "native_executed", "Torch_executed",
                        "runtime_qualified", "numerical_qualified", "previous_qualification_transferred",
                        "full_pytorch_rewrite_complete")),
               "complete strict opcode69 bridge source gate after the unchanged original3205 gate")
        C.need(custody.bind(output / "candidate3206/parent3205.hepta") == candidate_raw,
               "whole unchanged actual3205 construction parent")
        admitted_inputs(view_proof["inputs"], (bridge_root, output / "candidate3205"))
        report.update(status="PASS_FRESH_EXACT3204_THROUGH_OPCODE69_VIEW3206_SOURCE_ONLY",
                      complete_original_source_stages_reexecuted=True,
                      parent3128=C.identity(parent3128_raw), parent3204=C.identity(parent3204_raw),
                      source=C.identity(view_raw), functions=3206,
                      complete_opcode69_source_stage_reexecuted=True,
                      complete_registered3128_admission=parent3128_proof,
                      complete_original3204_admission=parent3204_proof,
                      complete_bounded3205_admission=candidate_proof,
                      complete_opcode69_view3206_admission=view_proof,
                      original_input_custody=custody.unchanged())
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        if C is not None:
            observed = {}
            for path in sorted((output / "processes").glob("*/runner.json")):
                raw, _ = C.read(path)
                observed[path.parent.name] = dict(identity=C.identity(raw), receipt=C.parse(raw))
            report["actual_outer_process_receipts"] = observed
            report["Python_source_processes_started"] = any(
                name != "fixed-checkout" and row["receipt"].get("started") is True
                for name, row in observed.items())
            if custody is not None:
                report["captured_input_custody"] = dict(sorted(custody.rows.items()))
            C.dump(output / "validation.json", report)
        else:
            raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
            with (output / "validation.json").open("xb") as stream:
                stream.write(raw)
        print(json.dumps({key: report[key] for key in
                          ("schema", "status", "qualification", "source_only",
                           "compiler_executed", "native_executed", "Torch_executed")}), flush=True)


if __name__ == "__main__":
    main()
