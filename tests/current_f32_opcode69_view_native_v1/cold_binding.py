#!/usr/bin/env python3
"""Pure complete same-execution binding to the original source and cold gates."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "ba85b7dd3769b5b4ea1b6057149e5b41e248010646243a85d5c57a528e9c9873"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import stat


COLD = "tools/current_runtime/current_f32_opcode69_view_cold_v1"
SOURCE = "tools/current_runtime/current_f32_small_reduce_order_v1/compose.py"
BRIDGE = "tools/current_runtime/current_f32_opcode69_view_v1/compose.py"


def bind(producer_root, baseline, upstream, source_root, cold_root, output):
    value = G.contract()
    reads = G.Reads()
    G.source_inventory(reads)
    for relative, fact in value["producer_inputs"].items():
        reads.bind(producer_root / relative, fact)
    cold, cold_code = G.load(producer_root / COLD / "cold.py", "smallreduce_native_original_cold",
                             value["producer_inputs"][COLD + "/cold.py"])
    C = cold.load_common()
    common_code = G.verify_actual(C, producer_root / G.COMMON, G.COMMON_IDENTITY)
    custody = C.Custody(output)
    original = C.parse(custody.bind(cold_root / "cold-validation.json"))
    source = C.parse(custody.bind(source_root / "validation.json"))
    cold_contract = C.parse(custody.bind(producer_root / COLD / "contract.json",
                                       value["producer_inputs"][COLD + "/contract.json"]))
    fixed = C.parse(custody.bind(producer_root / COLD / "fixed-inputs.json",
                                value["producer_inputs"][COLD + "/fixed-inputs.json"]))
    C.need(fixed["commit"] == G.BASELINE and len(fixed["files"]) == 625,
           "all original fixed-main cold source inputs")
    C.need(original["schema"] == "heptatorch.current-f32-opcode69-view.cold-validation.v1"
           and original["status"] == "PASS_FRESH_PARENT3204_AND_PAIRED3206_NATIVE_BUILD_ONLY"
           and original["qualification"] == "HOLD"
           and all(original[name] is False for name in
                   ("native_application_executed", "Torch_executed", "runtime_qualified", "numerical_qualified",
                    "previous_qualification_transferred", "full_pytorch_rewrite_complete")),
           "complete fresh cold success without transferred application qualification")
    C.need(source["status"] == "PASS_FRESH_EXACT3204_THROUGH_OPCODE69_VIEW3206_SOURCE_ONLY"
           and source["qualification"] == "HOLD"
           and source["complete_original_source_stages_reexecuted"] is True
           and source["complete_opcode69_source_stage_reexecuted"] is True,
           "actual complete original fresh source gate")
    for relative, fact in fixed["files"].items():
        custody.bind(baseline / relative, fact)
    for report, root, key in ((source, source_root, "original_input_custody"),
                              (original, cold_root, "original_input_custody")):
        for path, record in report[key].items():
            raw = custody.bind(Path(path), record["identity"])
            C.need(C.read(Path(path))[1] == record["physical"]
                   and C.read(root / record["snapshot"])[0] == raw
                   and stat.S_IMODE(C.read(root / record["snapshot"])[1]["st_mode"]) == 0o400,
                   "whole same-execution source and cold physical custody without path/stat projection")
    host_rows = {}
    for path, record in original["original_host_input_custody"].items():
        raw = cold.original_host_input(C, custody, host_rows, Path(path),
                                     dict(**record["identity"], mode=stat.S_IMODE(record["physical"]["st_mode"])))
        C.need(host_rows[path]["identity"] == record["identity"] and host_rows[path]["physical"] == record["physical"]
               and C.read(cold_root / record["snapshot"])[0] == raw
               and stat.S_IMODE(C.read(cold_root / record["snapshot"])[1]["st_mode"]) == 0o400,
               "original actual host file and its whole readonly cold snapshot")
    producer, producer_code = C.load_actual(producer_root / SOURCE, "smallreduce_application_original_source",
                                            value["producer_inputs"][SOURCE])
    candidate3205, parent, proof = producer.compose(source_root / "current3204/aggregate.hepta")
    C.need(proof == source["complete_bounded3205_admission"]
           == C.parse(custody.bind(source_root / "candidate3205/source-admission.json"))
           and parent == custody.bind(source_root / "candidate3205/parent3204.hepta")
           and candidate3205 == custody.bind(source_root / "candidate3205/aggregate.hepta")
           and C.identity(parent) == original["parent_source"] == cold_contract["parent_source"],
           "whole original3204/3205 source and complete unchanged original admission")
    bridge, bridge_code = C.load_actual(producer_root / BRIDGE, "opcode69_application_actual_source",
                                        value["producer_inputs"][BRIDGE])
    candidate, retained_candidate, view_proof = bridge.compose(source_root / "candidate3205/aggregate.hepta")
    C.need(retained_candidate == candidate3205
           and retained_candidate == custody.bind(source_root / "candidate3206/parent3205.hepta")
           and candidate == custody.bind(source_root / "candidate3206/aggregate.hepta")
           and view_proof == source["complete_opcode69_view3206_admission"]
           == C.parse(custody.bind(source_root / "candidate3206/source-admission.json"))
           and C.identity(candidate) == original["source"] == cold_contract["candidate_source"],
           "whole exact3206 candidate and complete strict bridge admission reexecuted")
    parent_decoder = G.original_observer_source(parent)
    C.need(parent_decoder == G.original_observer_source(candidate),
           "all four complete unchanged source bodies underlying the original Owner decoder")
    roots = (baseline, upstream, cold_root)
    host_paths = {Path(path) for path in original["original_host_input_custody"]}
    tools = {}
    for kind, name in (("bootstrap", "toolchain"), ("input32", "input32"), ("image16", "image16")):
        tools[kind] = cold.tool_reports(C, custody, cold_root / name, kind, roots, host_paths, host_rows, cold_contract)
    C.need(tools == original["complete_tool_reports"], "all original tools, all complete channels, every tool source and snapshot")
    wrapper, wrapper_code = C.load_actual(baseline / cold.PORTABLE, "smallreduce_bound_image16_wrapper",
                                          fixed["files"][cold.PORTABLE])
    builder, derived, derivation = wrapper.module()
    filename = str(baseline / "tools/current_runtime/linker_input32_v1/portable.py") + ":explicit-image16-linker"
    builder_code = cold.derived_code(C, builder, derived, filename)
    C.need(custody.bind(cold_root / "derived-portable.py") == derived
           and C.parse(custody.bind(cold_root / "actual-portable-code.json"))
               == dict(wrapper=wrapper_code, complete_actual_derived_code=builder_code, derivation=derivation),
           "actual exact wrapper, full derived builder source and complete 19-field code")
    inspector, inspector_code = C.load_actual(baseline / cold.INSPECTOR, "smallreduce_bound_stack_inspector",
                                              fixed["files"][cold.INSPECTOR])
    supervisor, supervisor_code = C.load_actual(baseline / cold.PROCESS, "smallreduce_bound_original_supervisor",
                                                fixed["files"][cold.PROCESS])
    C.need(original["actual_original_CodeType"] ==
           dict(supervisor=supervisor_code, producer=producer_code, bridge_producer=bridge_code,
                inspector=inspector_code),
           "all original actually executed source/helper module code")
    partitions = {}
    for name, runtime, fact, functions in (
        ("parent", source_root / "current3204/aggregate.hepta", C.identity(parent), 3204),
        ("candidate", source_root / "candidate3206/aggregate.hepta", C.identity(candidate), 3206)):
        partitions[name] = cold.partition_readback(C, custody, cold_root / ("partition-" + name),
                                                   runtime, baseline, builder, fact, functions)
    C.need(partitions == original["complete_partition_reports"], "whole original current partition reports")
    builds, products = {}, {}
    for label, name, fact, functions in (
        ("parent", "parent", C.identity(parent), 3204),
        ("candidate-a", "candidate", C.identity(candidate), 3206),
        ("candidate-b", "candidate", C.identity(candidate), 3206)):
        report, complete, views = cold.native_readback(C, custody, cold_root / ("native-" + label),
            cold_root / ("partition-" + name), builder, inspector, cold_contract, fact, functions)
        cold.bind_report_inputs(C, custody, report, roots, host_paths, host_rows, False)
        C.need(C.parse(custody.bind(cold_root / ("complete-native-stack-" + label + ".json"))) == views,
               "whole original source/native stack graph and every decoded frame")
        builds[label], products[label] = report, complete
    C.need(builds == original["complete_native_build_reports"], "all actual complete cold build reports")

    paired = C.parse(custody.bind(baseline / "reports/rankn_leaf_matmul_ad3204_v4/paired-cold.json"))
    old_parent = C.parse(custody.bind(baseline / "reports/rankn_leaf_matmul_ad3204_v4/cold-first-build.json"))
    C.need({name: C.identity(raw) for name, raw in products["parent"].items()} == paired["all_artifacts"]
           and len(products["parent"]) == 187 and builds["parent"]["units"] == old_parent["units"]
           and builds["parent"]["stack"] == old_parent["stack"],
           "all historical3204 187 actual complete products and original60 objects reproduced")
    C.need({key: value for key, value in builds["candidate-a"].items() if key != "processes"}
           == {key: value for key, value in builds["candidate-b"].items() if key != "processes"},
           "every original paired build field except independent process timing")
    pair_rows = {}
    for name, raw in products["candidate-a"].items():
        left = C.read(cold_root / "native-candidate-a" / name)
        right = C.read(cold_root / "native-candidate-b" / name)
        C.need(raw == products["candidate-b"][name] == left[0] == right[0]
               and (left[1]["st_dev"], left[1]["st_ino"]) != (right[1]["st_dev"], right[1]["st_ino"]),
               "all current independently built paired bytes and distinct inodes")
        pair_rows[name] = dict(identity=C.identity(raw), first_physical=left[1], second_physical=right[1])
    C.need(pair_rows == original["paired_actual_products"]
           and len(pair_rows) == original["actual_candidate_products"]
           and builds["candidate-a"]["units_planned"] == original["candidate_units"],
           "complete actual paired product and original physical custody")
    outer = {}
    required = {
        "source": {"fixed-checkout": 20, "registered3128": 1800, "current3204": 900,
                   "candidate3205": 900, "candidate3206": 900},
        "cold": {"fixed-main": 20, "fixed-Hepta": 20, "bootstrap": 7200, "input32": 900, "image16": 900,
                 "partition-parent": 900, "partition-candidate": 900,
                 "native-parent": 1800, "native-candidate-a": 1800, "native-candidate-b": 1800}}
    for label, root, report in (("source", source_root, source), ("cold", cold_root, original)):
        actual = {}
        C.need({path.parent.name for path in (root / "processes").glob("*/runner.json")} == set(required[label]),
               "all original outer stages and no omitted failed stage")
        for name, seconds in required[label].items():
            directory = root / "processes" / name
            request = C.parse(custody.bind(directory / "request.json"))
            raw = custody.bind(directory / "runner.json")
            receipt = C.parse(raw)
            C.need(receipt == C.parse(custody.bind(directory / "terminal.json"))
                   and receipt["argv"] == request["argv"]
                   and receipt["timeout_seconds"] == request["timeout_seconds"] == seconds
                   and receipt["started"] is True and receipt["exit_code"] == 0
                   and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                   and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                   and not any(receipt.get(key) for key in
                               ("timed_out", "execution_error", "cleanup_errors",
                                "running_descendants_after_cleanup", "terminated_process_groups")),
                   "complete original successful supervised stage and unchanged budget")
            for channel in ("stdout", "stderr"):
                data = custody.bind(directory / ("runner." + channel))
                C.need(C.identity(data) == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                       "every entire original outer process stream")
            actual[name] = dict(identity=C.identity(raw), receipt=receipt) if label == "source" else receipt
        C.need(actual == report["actual_outer_process_receipts"], "complete actual original outer process receipt set")
        outer[label] = actual
    for path, record in host_rows.items():
        cold.original_host_input(C, custody, host_rows, Path(path),
                                 dict(**record["identity"], mode=stat.S_IMODE(record["physical"]["st_mode"])))
    result = dict(schema="heptatorch.current-f32-small-reduce.actual-cold-binding.v1",
                  status="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING",
                  source_only_reader=True, compiler_executed_by_reader=False, native_executed_by_reader=False,
                  Torch_executed_by_reader=False, native_application_qualified=False, qualification="HOLD",
                  complete_source_admission=source, complete_cold_admission=original,
                  complete_original_decoder_bodies=parent_decoder,
                  complete_actual_cold_reader_code=cold_code, complete_actual_common_code=common_code,
                  complete_original_outer_receipts=outer,
                  images={
                      "parent": dict(source_path=str(source_root / "current3204/aggregate.hepta"), source=C.identity(parent),
                                     runtime_path=str(cold_root / "native-parent/heptatorch"), native=original["parent_native"]),
                      "candidate": dict(source_path=str(source_root / "candidate3206/aggregate.hepta"), source=C.identity(candidate),
                                        runtime_path=str(cold_root / "native-candidate-a/heptatorch"), native=original["native"])},
                  all_original_inputs=custody.unchanged(), all_original_host_inputs=host_rows,
                  application_source_custody=reads.unchanged())
    for image in result["images"].values():
        C.need(C.identity(C.read(Path(image["runtime_path"]))[0]) == image["native"], "entire exact actual selected ELF")
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root", "baseline", "upstream", "source", "cold", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.current-f32-small-reduce.actual-cold-binding.v1",
                  status="FAIL_ACTUAL_SOURCE_AND_COLD_BINDING", native_executed_by_reader=False,
                  Torch_executed_by_reader=False, qualification="HOLD")
    try:
        result = bind(args.producer_root.resolve(strict=True), args.baseline.resolve(strict=True),
                      args.upstream.resolve(strict=True), args.source.resolve(strict=True),
                      args.cold.resolve(strict=True), output)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        G.dump(output / "binding.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
