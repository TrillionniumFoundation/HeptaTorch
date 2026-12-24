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



def local_module(C, root, pin, name):
    module = C.load_module(name, root / pin["path"], pin)
    sys.modules.pop(name, None)
    return module


def load_core(C, F, root, W):
    I = F.document(C, root, W["inputs"]["core"])
    C.need(I["schema"] == "heptatorch.truth-owner.readonly.input.v1"
           and I["programs"]["apply"] == W["programs"]["apply"],
           "whole exact current Owner core input")
    A = local_module(C, root, W["programs"]["apply"], "truth_owner_stopped_core")
    A.need(A.same(I["authority"], A.AUTHORITY), "original source-only core authority")
    custody = A.Custody()
    custody.read(root / W["inputs"]["core"]["path"], W["inputs"]["core"], 1 << 20)
    for pin in I["fixed_dependencies"]:
        custody.read(root / pin["path"], pin, 1 << 20)
    return A, custody, I


def read_recovery(C, F, root, W, directory):
    module = local_module(C, root, W["programs"]["original_cold"], "truth_original_recovery_reader")
    cold_input = F.document(C, root, W["inputs"]["original_cold"])
    expected = F.document(C, root, W["inputs"]["recovery"])
    restored, proof = module.require_recovery(cold_input, root, directory)
    C.need(restored == expected, "complete original86 recovery readback and fixed retained contract")
    module.stable()
    return proof


def read_repair(C, F, root, W, repair):
    A, custody, I = load_core(C, F, root, W)
    Q = local_module(C, root, W["programs"]["cold"], "truth_owner_stopped_cold_reader")
    contract, candidate, client, source, pin = Q.source_state(A, custody, root, I, repair)
    C.need(source["status"] == "PASS_COMPLETE_SOURCE70_TRUTH_READONLY_OWNER_ONLY"
           and source["unchanged_functions"] == 4211 and source["added_functions"] == 0
           and source["changed_owner_units"] == ["owners"]
           and source["external_calls"] == 22176 and source["added_calls"] == 22
           and source["complete_readonly_owner_source"]["source_control_total"] == 400
           and source["hardsigmoid_client14_is_not_the_separate_truth79_client"] is True,
           "complete current400 SOURCE and exact support-only source70 repair")
    custody.stable()
    return {"report": pin, "complete_recomputed_source": source,
            "original_contract": I["original_contract"]}


def read_cold(C, F, root, W, repair, directory):
    A, custody, I = load_core(C, F, root, W)
    Q = local_module(C, root, W["programs"]["cold"], "truth_owner_stopped_cold_reader")
    contract, candidate, client, source, source_pin = Q.source_state(A, custody, root, I, repair)
    raw, fact = C.physical(directory / "REPORT.json", track=False)
    report = C.decode(raw)
    C.need(report["schema"] == "heptatorch.truth-owner.actual-two-cold.v1"
           and report["status"] == "PASS_ACTUAL_TRUTH_OWNER_TWO_COLD_BUILD_ONLY"
           and report["actual_HIA_compilation"] is True
           and report["actual_native_application_executed"] is False
           and report["native_numeric_qualification_granted"] is False
           and report["full_pytorch_rewrite_complete"] is False
           and report["source_report"] == source_pin and report["source_summary"] == source["summary"]
           and report["two53_processes_executed"] is True
           and report["all56_products_identical_between_colds"] is True
           and report["all14_original_limits_unchanged"] is True
           and report["all51_unchanged_original_objects_exact_each"] is True
           and report["all22176_external_relocations_exact_each"] is True
           and report["old_native_image_identity_used_as_acceptance"] is False
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True
           and "error" not in report and "retention_error" not in report,
           "whole original current two-cold result")
    interpreter = Path(report["actual_interpreter"]["path"])
    custody.read(interpreter, report["actual_interpreter"], 32 << 20)
    S = local_module(C, root, W["programs"]["supervisor"], "truth_original_cold_supervisor_reader")
    results = []
    for label, saved in zip(("cold-a", "cold-b"), report["cold_builds"]):
        D = directory / label
        actual = Q.verify_cold(A, custody, contract, candidate, D / "native", source)
        argv = [str(interpreter), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(repair.parent / "recovery/toolchain/stack-module-compiler"),
                "--linker", str(repair.parent / "recovery/toolchain/stack-linker-session"),
                "--output", str(D / "native")]
        checked = F.read_phase(C, S, D / "supervisor", argv, 330)
        original_raw = custody.read(D / "supervisor/runner.json", limit=4 << 20)
        original = A.decode(original_raw)
        streams = {}
        for name in ("stdout", "stderr"):
            stream = custody.read(D / "supervisor" / ("runner." + name), limit=64 << 20)
            streams[name] = dict(path=str(D / "supervisor" / ("runner." + name)), **A.identity(stream))
        A.need(custody.read(D / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
               == custody.read(D / "supervisor/runner.stdout", limit=64 << 20),
               "all original cold mirror stdout bytes remain identical")
        actual["outer_original_supervisor"] = dict(
            receipt=dict(path=str(D / "supervisor/runner.json"), **A.identity(original_raw)),
            value=original, complete_streams=streams)
        A.need(A.same(actual, saved), "complete current stopped cold readback equals saved original")
        results.append(actual)
    A.need(len(report["cold_builds"]) == len(results) == 2,
           "exact two independent complete current colds")
    for name in results[0]["products"]:
        left, right = results[0]["products"][name], results[1]["products"][name]
        A.need(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
               "all56 whole current products agree between independent colds")
    A.need(A.same(results[0]["stack"], results[1]["stack"])
           and A.same(report["observed_patched_native"], results[0]["products"]["heptatorch"]),
           "both actual stack analyses and exact new native image")
    for name, expected in report["complete_output_tree_before_terminal_report"]["files"].items():
        custody.read(directory / name, expected, 64 << 20)
    A.need(A.inventory(directory) == sorted(
        list(report["complete_output_tree_before_terminal_report"]["files"]) + ["REPORT.json"]),
        "complete stopped cold tree without unreported members")
    for name, expected in report["complete_input_custody"].items():
        custody.read(Path(name), expected["identity"], max(32 << 20, expected["identity"]["bytes"]))
        A.need(A.same(custody.files[name], expected), "all original cold physical input receipts stable")
    custody.stable()
    return {"fact": fact, "value": report, "complete_current_colds": results,
            "image": results[0]["products"]["heptatorch"], "source_report": source_pin}



def current_source_receipts(C, root, W, rows, own):
    C.need(type(rows) is list, "complete current source receipts")
    facts = {row["path"]: row for row in rows}
    C.need(len(facts) == len(rows), "unique complete current source receipts")
    actual_input = C.physical(root / W["self_path"])[1]
    C.need(own == actual_input and facts.get(actual_input["path"]) == actual_input,
           "whole exact current workflow input and its original physical receipt")
    for pin in W["files"]:
        fact = C.physical(root / pin["path"], pin)[1]
        C.need(facts.get(fact["path"]) == fact, "every whole fixed current source remains identical")
    return facts


def read_source(C, F, root, W, directory, public):
    report, fact = read_json(C, directory / "report.json")
    C.need(report["schema"] == "heptatorch.truth-owner.actual-source.v1"
           and report["status"] == "PASS_ACTUAL_TRUTH79_AND_COMPLETE_ORIGINAL_ENCODER_SOURCE_ONLY"
           and report["primary"] is None and report["retention"] == []
           and report["actual_CPython"] is True and report["actual_HIA"] is False
           and report["actual_Torch"] is False and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False and report["actual_public_job"] == public,
           "whole same-job actual truth79 and parser SOURCE")
    current_source_receipts(C, root, W, report["all_fixed_inputs_after"], report["workflow_input"])
    Tpin, T = W["inputs"]["truth"], F.document(C, root, W["inputs"]["truth"])
    old_suite = local_module(C, root, T["programs"]["suite"], "truth_stopped_old_suite")
    new_suite = local_module(C, root, W["programs"]["suite"], "truth_stopped_new_suite")
    original = truth_source(C, root, Tpin, T, directory / "original-source", old_suite, public)
    C.need(original == report["complete_original_source"], "whole original79 SOURCE retained")
    module = local_module(C, root, W["programs"]["source"], "truth_stopped_parser_controls")
    package, name, old_path = C.load_package(root, T)
    try:
        fresh = module.parser_controls(C, root, W, package, old_suite, new_suite)
        again = new_suite.source_cases(root, T, package)
        C.need(fresh == report["complete_parser_source"] and again == report["complete_successor_source"],
               "all actual original encoder32 and unchanged79 frontend results rechecked")
    finally:
        C.unload_package(name, old_path)
    C.need(report["complete_compiled_python"] == [p for p in W["files"] if p["path"].endswith(".py")],
           "complete current source compilation roster")
    return {"fact": fact, "value": report, "original_source": original}


def read_native(C, F, root, W, repair, cold, directory, public):
    actual_cold = read_cold(C, F, root, W, repair, cold)
    image_pin = actual_cold["image"]
    image = {key: image_pin[key] for key in ("bytes", "sha256")}
    Tpin, T = W["inputs"]["truth"], F.document(C, root, W["inputs"]["truth"])
    suite = local_module(C, root, W["programs"]["suite"], "truth_native_stopped_suite")
    owner = local_module(C, root, T["owner_observer"], "truth_native_stopped_owner")
    proof = truth_native(C, root, Tpin, T, directory, suite, owner, image, public)
    report = proof["value"]
    facts = current_source_receipts(C, root, W, report["all_fixed_inputs_after"], report["workflow_input"])
    C.need(report["actual_public_job"] == public
           and report["original_truth_input"] == Tpin and report["original_truth_client14"] == T["client"]
           and report["complete_compiled_python"] == [p for p in W["files"] if p["path"].endswith(".py")]
           and facts.get(image_pin["path"]) == report["actual_native_image"],
           "complete current job/source/compiler roster and original truth14 bound to new native image")
    C.need(report["native_image_modified"] is True and report["native_image_recompiled_here"] is False
           and report["image_source_contract"] == actual_cold["fact"]
           and report["current_source_repair"] == actual_cold["source_report"]
           and report["current_two_cold_image"] == image_pin
           and report["original_image_identity_used_as_acceptance"] is False
           and report["original_native_functions_called_unchanged"] is True
           and report["current_suite"] == W["programs"]["suite"],
           "actual truth79 bound to this job's entire new source and two-cold image")
    for case in proof["complete_case_readbacks"]:
        rows = [row["record"] for row in case["complete_original_owners"]["captures"]]
        C.need(all(type(row["live"]) is int and row["live"] == 1 for row in rows)
               and len({(rows[i]["pointer"], rows[i]["length"], rows[i]["live"])
                        for i in (1, 2, 3, 4)}) == 1,
               "all original truth/item/metadata whole Owner pointer length and live values preserved")
    return proof
