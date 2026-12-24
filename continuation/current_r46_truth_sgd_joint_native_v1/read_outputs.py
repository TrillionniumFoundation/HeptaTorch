"""Whole stopped outputs for the current r46 truth and SGD experiment.
This module starts no process, sends no signal, and never grants a larger scope.
"""
import lzma
from pathlib import Path
import sys


def read_json(C, path, expected=None):
    raw, fact = C.physical(path, track=False)
    if expected is not None:
        C.need(fact == expected, "complete original physical JSON fact")
    return C.decode(raw), fact


def two_pin(C, path, expected):
    C.need(type(expected) is dict and set(expected) == {"bytes", "sha256"}
           and type(expected["bytes"]) is int and expected["bytes"] >= 0,
           "exact original two-field content identity")
    raw, fact = C.physical(path, track=False)
    C.need({k: fact["identity"][k] for k in ("bytes", "sha256")} == expected,
           "whole original bytes and digest")
    return raw, fact


def complete_tree(C, root):
    C.need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
           "complete stopped output root")
    files, directories = {}, []
    for path in sorted(root.rglob("*")):
        C.need(not path.is_symlink(), "no symbolic stopped output")
        name = path.relative_to(root).as_posix()
        if path.is_file():
            files[name] = C.physical(path, track=False)[1]
        else:
            C.need(path.is_dir(), "ordinary stopped output member")
            directories.append(name)
    return {"root": str(root), "files": files, "directories": directories,
            "complete_files": len(files), "complete_bytes": sum(x["identity"]["bytes"] for x in files.values())}


def truth_source(C, root, pin, value, directory, suite, public):
    report, fact = read_json(C, directory / "report.json")
    C.need(report["schema"] == "heptatorch.tensor-truth-value.source-report.v1"
           and report["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY"
           and report["primary"] is None and report["retention"] == []
           and report["cases_passed"] == 79 and report["truth_operations_passed"] == 395
           and report["original_mismatches_reproduced"] == 24
           and report["protocol_fixture_only"] is True
           and report["native_execution_performed"] is False
           and report["full_PyTorch_qualification"] is False
           and report["complete_package_namespace_cleanup"] is True,
           "whole actual truth SOURCE success")
    _, actual_input = C.physical(root / pin["path"], pin)
    C.need(report["input"] == actual_input
           and report["public_job"] == {k: public[k] for k in
                ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")},
           "same current complete truth input and real job")
    cases = suite.fixed_cases(root, value)
    C.need([x["id"] for x in report["cases"]] == [x["id"] for x in cases],
           "all 79 actual SOURCE cases in their original order")
    for specification, observed in zip(cases, report["cases"]):
        C.need(observed["status"] == "PASS_SOURCE_FRONTEND_PROTOCOL_FIXTURE"
               and [x["operation"] for x in observed["operations"]] == list(suite.OPERATIONS),
               "all five real Python truth contexts")
        pattern = [[13, 96]] * 3 + [[98]] if specification["expected"]["kind"] == "return" else [[13, 96]]
        for row in observed["operations"]:
            C.need(row["result"] == suite.expected_operation(specification, row["operation"])
                   and [x["opcodes"] for x in row["complete_calls"]] == pattern
                   and all(x["lock_depth"] >= 2 for x in row["complete_calls"]),
                   "whole SOURCE metadata/item interface and gate")
        expected_old = specification["expected"] if specification["expected"]["kind"] == "return" else {
            "kind": "raise", "type": "ValueError", "message": "item() requires exactly one Tensor element"}
        C.need(observed["old_method"] == expected_old, "all original defect observations retained")
    controls = report["negative_protocol_controls"]
    C.need([x["mode"] for x in controls] == ["metadata", "values", "released", "closed"]
           and all(x["result"]["kind"] == "raise" and x["result"]["type"] == "ProtocolError" for x in controls),
           "all original protocol and lifetime refusals")
    facts = {x["path"]: x for x in report["all_inputs_after"]}
    C.need(len(facts) == len(report["all_inputs_after"]), "unique complete SOURCE source receipts")
    for expected in [pin] + value["files"]:
        path = root / expected["path"]
        C.need(facts.get(str(path)) == C.physical(path, expected)[1], "every original truth input remains complete")
    return {"fact": fact, "value": report}


def native_trace(C, directory, expected_pid, image, suite):
    report, fact = read_json(C, directory / "transport.json")
    C.need(type(report["pid"]) is int and report["pid"] > 0
           and (expected_pid is None or report["pid"] == expected_pid)
           and report["exit_code"] == 0 and report["process_stopped"] is True
           and report["clean_eof"] is True and report["error"] is None
           and report["cleanup_errors"] == [] and report["automatic_request_retry"] is False
           and report["binary_before"] == report["binary_after"] == image
           and report["attempted_frames"] == report["completed_frames"],
           "whole original native termination and binary identity")
    files, bodies = {}, {}
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl", "stderr.bin", "stdout-after-responses.bin"):
        expected = report[name] if name in report else report["stderr" if name == "stderr.bin" else "stdout_after_responses"]
        bodies[name], files[name] = two_pin(C, directory / name, expected)
    C.need(bodies["stderr.bin"] == bodies["stdout-after-responses.bin"] == b"",
           "complete successful native extra streams are empty")
    frames = suite.parse_requests(bodies["requests.frames.bin"])
    C.need(len(frames) == report["completed_frames"], "all original request frames consumed")
    return {"fact": fact, "value": report, "complete_files": files}, bodies, frames


def truth_owners(C, owner, directory, case):
    root = directory / "native/owners"
    rows, index_fact = read_json(C, root / "index.json")
    summary, summary_fact = read_json(C, root / "SUMMARY.json")
    labels = ["root-created", "before-five-truth-operations", "after-five-truth-operations",
              "after-independent-item-control", "after-full-input-readback", "all-public-handles-released"]
    C.need([x["label"] for x in rows] == labels and summary == case["complete_release"]
           and summary["full_owner_reads"] == 6 and summary["independent_field_checks"] == 0
           and summary["only_descriptor_pages_remain"] is True and summary["all_eight_tables_checked"] is True,
           "all six original Owner checkpoints and complete release")
    two_pin(C, root / "index.json", summary["index"])
    captures, raw_images, memory0 = [], [], None
    for index, row in enumerate(rows):
        C.need(type(row["length"]) is int and 0 < row["length"] <= 64 * (1 << 20)
               and row["raw"] == row["sha256"] + ".owner.xz"
               and row["census"]["path"] == "census-%04d.json" % index,
               "exact original bounded Owner checkpoint paths")
        compressed, compressed_fact = C.physical(root / row["raw"], track=False)
        decoder = lzma.LZMADecompressor()
        raw = decoder.decompress(compressed, max_length=row["length"] + 1)
        C.need(decoder.eof and not decoder.unused_data and len(raw) == row["length"]
               and C.identity(raw)["sha256"] == row["sha256"], "entire original Owner memory decoded")
        memory = owner.Memory(raw)
        tables = {str(kind): {str(token): list(values) for token, values in owner.live_rows(memory, kind).items()}
                  for kind in range(1, 9)}
        nodes = {}
        for number in range(1, memory.q(8)):
            values = owner.indexed_node(memory, number)
            C.need(values[38] in (0, 1), "original descriptor live domain")
            if values[38]:
                nodes[str(number)] = list(values)
        census_raw, census_fact = two_pin(C, root / row["census"]["path"],
                                           {k: row["census"][k] for k in ("bytes", "sha256")})
        census = C.decode(census_raw)
        C.need(census == {"frame": row["frame"], "label": row["label"], "slots": memory.slots,
                         "next_node": memory.q(8), "live_counts": memory.live_counts(),
                         "all_eight_live_tables": tables, "all_live_descriptors84": nodes},
               "all original eight tables and 84-word descriptors redecoded")
        captures.append({"record": row, "compressed": compressed_fact,
                         "census": census_fact, "complete_raw_identity": C.identity(raw)})
        raw_images.append(raw)
        if index == 0:
            memory0 = memory
    C.need(raw_images[1] == raw_images[2] == raw_images[3] == raw_images[4]
           and len({rows[i]["pointer"] for i in (1, 2, 3, 4)}) == 1,
           "all original truth, item and metadata Owner bytes and pointer are identical")
    roots = owner.live_rows(memory0, 1)
    C.need(len(roots) == 1, "original root-only first checkpoint")
    root_row = next(iter(roots.values()))
    node = owner.indexed_node(memory0, root_row[6])
    owner.descriptor_only_contract(raw_images[-1], root_row[6], node[27], node[28])
    return {"index": index_fact, "summary": summary_fact, "captures": captures,
            "original_descriptor_only_contract_reexecuted": True}, rows

def truth_native(C, root, pin, value, directory, suite, owner, image, public):
    report, fact = read_json(C, directory / "report.json")
    C.need(report["schema"] == "heptatorch.tensor-truth-value.native-report.v1"
           and report["status"] == "PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH"
           and report["primary"] is None and report["retention"] == []
           and report["native_cases_passed"] == 79 and report["truth_operations_passed"] == 395
           and report["complete_original_and_fresh_native_processes"] == 158
           and report["native_execution_performed"] is True
           and report["complete_Owner_and_wire_replay"] is True
           and report["full_PyTorch_qualification"] is False, "complete actual bounded truth qualification")
    C.need(report["input"] == C.physical(root / pin["path"], pin)[1]
           and report["actual_native_image"]["identity"]["bytes"] == image["bytes"]
           and report["actual_native_image"]["identity"]["sha256"] == image["sha256"],
           "same complete current truth input and exact image")
    source = truth_source(C, root, pin, value, directory / "source", suite, public)
    C.need(source["fact"] == report["actual_same_run_source"], "whole same-process SOURCE retained")
    plan = suite.fixed_cases(root, value)
    C.need([x["id"] for x in report["cases"]] == [x["id"] for x in plan], "complete native case order")
    results, pids = [], []
    for specification, reference in zip(plan, report["cases"]):
        case_root = directory / "cases" / specification["id"]
        case, case_fact = read_json(C, case_root / "result.json", reference["report"])
        C.need(case["id"] == reference["id"] == specification["id"]
               and reference["status"] == case["status"] == "PASS_NATIVE_TRUTH_OBSERVATION"
               and reference["primary"] is None and case["primary"] is None
               and reference["retention"] == case["retention"] == []
               and case["native_execution_performed"] is True
               and case["complete_owner_bytes_and_pointer_unchanged"] is True,
               "whole original successful native case")
        C.need(case["metadata_before"] == case["metadata_after"]
               and case["metadata_before"]["shape"] == specification["shape"]
               and case["metadata_before"]["strides"] == specification["stride"]
               and case["metadata_before"]["dtype"] == specification["dtype"]
               and case["metadata_before"]["requires_grad"] is specification["requires_grad"]
               and case["logical_raw_before"] == case["logical_raw_after"] == case["logical_raw"] == specification["logical_raw"],
               "all original native metadata and value bytes")
        C.need([x["operation"] for x in case["operations"]] == list(suite.OPERATIONS)
               and [x["operation"] for x in case["frame_intervals"]] == list(suite.OPERATIONS),
               "all five actual truth operations")
        original, body, frames = native_trace(C, case_root / "native", case["native_pid"], image, suite)
        replay, replay_body, replay_frames = native_trace(C, case_root / "replay", None, image, suite)
        C.need(original["value"]["pid"] != replay["value"]["pid"]
               and body["requests.frames.bin"] == replay_body["requests.frames.bin"]
               and body["responses.frames.bin"] == replay_body["responses.frames.bin"]
               and frames == replay_frames, "whole independent native wire replay")
        pids.extend([original["value"]["pid"], replay["value"]["pid"]])
        pattern = [[13, 96]] * 3 + [[98]] if specification["expected"]["kind"] == "return" else [[13, 96]]
        for observation, interval in zip(case["operations"], case["frame_intervals"]):
            C.need(observation["result"] == suite.expected_operation(specification, observation["operation"])
                   and type(interval["start"]) is int and type(interval["end"]) is int
                   and frames[interval["start"]:interval["end"]] == pattern,
                   "whole actual truth response and exact native frame interval")
        if specification["expected"]["kind"] == "raise":
            C.need(case["item_behavior"] == {"type": "ValueError", "message": "item() requires exactly one Tensor element"},
                   "unchanged independent native item error")
        else:
            C.need(case["item_behavior"]["truth"] is specification["expected"]["value"], "unchanged native scalar decoder")
        owners, rows = truth_owners(C, owner, case_root, case)
        replay_owner, replay_owner_fact = read_json(C, case_root / "replay/full-owner-replay.json")
        C.need(replay_owner["status"] == "PASS" and replay_owner["reads"] == replay_owner["expected_reads"] == 6
               and replay_owner["records"] == [{"frame": x["frame"], "sha256": x["sha256"],
                                               "bytes": x["length"], "equal": True} for x in rows],
               "all original complete fresh Owner replay records")
        C.need(case["cold_replay"] == {"frames": len(frames), "complete_owner_reads": 6,
                                      "all_wire_bytes_equal": True, "complete_replay_report": replay_owner_fact},
               "whole original case replay reference")
        results.append({"case": case_fact, "original": original, "replay": replay,
                        "complete_original_owners": owners, "complete_replay_owner": replay_owner_fact})
    C.need(len(pids) == len(set(pids)) == 158, "158 actual distinct stopped native processes")
    return {"fact": fact, "value": report, "complete_same_process_source": source,
            "complete_case_readbacks": results, "native_pids": pids,
            "complete_output_tree": complete_tree(C, directory)}


def sgd_source(C, support, root, pin, value, directory):
    report, fact = read_json(C, directory / "source-report.json")
    C.need(report["schema"] == "heptatorch.sgd-closure-grad-mode.actual-source-controls.v1"
           and report["status"] == "PASS_ACTUAL_CPYTHON_CLOSURE_SOURCE_ONLY"
           and report["completed_source_controls"] == 34
           and report["actual_threads_used"] is True and report["actual_native_processes"] == 0
           and report["numerical_HIA_qualification"] is False and report["full_PyTorch_complete"] is False,
           "whole actual SGD SOURCE result")
    C.need([x["profile"] for x in report["profiles"]] == ["main", "r46"]
           and [len(x["controls"]) for x in report["profiles"]] == [16, 18]
           and len(report["original_defects"]) == 2
           and all(x["original_defect_observed"] is True and x["observed_closure_enabled"] is False
                   for x in report["original_defects"]), "all original and candidate SGD SOURCE cases")
    for profile in report["profiles"]:
        C.need(profile["before"] == value["profiles"][profile["profile"]]["before"]
               and profile["after"] == value["profiles"][profile["profile"]]["after"]
               and all(x["status"] == "PASS" for x in profile["controls"]), "exact complete SGD profile")
    C.need(report["complete_compiled_python"] == [p for p in value["files"] if p["path"].endswith(".py")],
           "every whole current SGD Python program compiled")
    C.need(set(report["complete_bound_input_facts"]) == {p["path"] for p in value["files"]},
           "complete SGD fixed source domain")
    for p in value["files"]:
        C.need(report["complete_bound_input_facts"][p["path"]] == support.whole(root / p["path"], p)[1],
               "all original nine-field SGD source facts")
    return {"fact": fact, "value": report}


def sgd_native(C, root, pin, value, directory, controller, image):
    report, fact = read_json(C, directory / "qualification.json")
    C.need(report["schema"] == "heptatorch.sgd-closure-grad-mode.complete-native-qualification.v1"
           and report["status"] == "PASS_ACTUAL_HIA_SGD_CLOSURE_SCOPE"
           and report["original_native_defect_cases"] == 2 and report["candidate_native_functional_cases"] == 26
           and report["actual_native_processes"] == 28
           and report["complete_native_traces_and_Owners_retained"] is True
           and report["default_runtime_promoted"] is False and report["full_PyTorch_complete"] is False
           and report["actual_Torch_reference_executed"] is False,
           "whole current HIA SGD bounded qualification")
    inputs = controller.C.Inputs(root, root / pin["path"], pin["sha256"])
    source = sgd_source(C, controller.C, root, pin, value, directory / "source-controls")
    C.need(source["value"] == report["complete_source_report"], "whole same-process SGD SOURCE")
    worker = controller.module_from(inputs, value["programs"]["native_worker"], "joint_stopped_sgd_worker")
    owner = controller.module_from(inputs, value["programs"]["owner_observer"], "joint_stopped_sgd_owner")
    try:
        C.need([p["phase"] for p in report["phases"]] == ["before", "after"], "both actual SGD phases")
        phases = []
        for p in report["phases"]:
            saved, original_fact = controller.saved_json(directory / (p["phase"] + "-process/runner.json"))
            C.need(saved == p["process"]["value"] and original_fact == p["process"]["fact"]
                   and saved["exit_code"] == 0 and saved["started"] is True
                   and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
                   and saved["cleanup_errors"] == [] and saved["running_descendants_after_cleanup"] == []
                   and saved["forced_cleanup"] is False and not saved.get("timed_out", False),
                   "whole original successful native SGD supervision")
            for name in ("stdout", "stderr"):
                body, stream_fact = controller.C.whole(directory / (p["phase"] + "-process") / ("runner." + name))
                C.need(stream_fact == p["streams"][name]
                       and stream_fact["identity"]["bytes"] == saved[name + "_bytes"]
                       and stream_fact["identity"]["sha256"] == saved[name + "_sha256"], "full native SGD original stream")
                if name == "stderr":
                    C.need(body == b"", "original native SGD empty error stream")
            fresh = controller.stopped_worker(inputs, worker, owner, directory / p["phase"], p["phase"])
            C.need(fresh == p["complete_stopped_readback"], "whole original worker/Owner/trace readback repeated")
            phases.append(fresh)
        C.need(report["complete_native_image"]["identity"]["bytes"] == image["bytes"]
               and report["complete_native_image"]["identity"]["sha256"] == image["sha256"],
               "same exact current HIA image")
        inputs.verify_unchanged()
        return {"fact": fact, "value": report, "source": source, "complete_phases": phases,
                "complete_output_tree": complete_tree(C, directory)}
    finally:
        sys.modules.pop("joint_stopped_sgd_worker", None)
        sys.modules.pop("joint_stopped_sgd_owner", None)
