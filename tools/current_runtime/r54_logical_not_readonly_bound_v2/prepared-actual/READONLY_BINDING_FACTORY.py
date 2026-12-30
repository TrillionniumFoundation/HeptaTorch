"""Bind the unchanged readonly machine verifier to one genuine complete execution.

All external bytes arrive through read(row).  This factory validates recorded
authority and the complete archived proof; it does not execute the native image,
compiler, linker, SOURCE model, or the readonly physical replay itself.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import types
import zlib


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}


def unique(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(AssertionError("nonfinite JSON")))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def exact_row(row, path=None):
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256"}
         and type(row["path"]) is str and Path(row["path"]).is_absolute()
         and ".." not in Path(row["path"]).parts and type(row["bytes"]) is int
         and row["bytes"] >= 0 and type(row["sha256"]) is str
         and re.fullmatch("[0-9a-f]{64}", row["sha256"]) is not None,
         "exact complete artifact row")
    if path is not None:
        need(row["path"] == path, "one explicit actual artifact path")
    return row


def module(raw, path):
    ast.parse(raw)
    value = types.ModuleType("_smallint_readonly_binding_input")
    value.__file__ = path
    exec(compile(raw, path, "exec"), value.__dict__)
    return value


def whole_inverse(before, after, inverse, expected_count):
    need(inverse["before"] == dict(**pin(before), whole_utf8=before.decode())
         and inverse["after"] == dict(**pin(after), whole_utf8=after.decode())
         and len(inverse["edits"]) == expected_count and inverse["whole_forward_and_reverse"] is True,
         "entire original readonly inverse endpoints and population")
    current = before
    for edit in inverse["edits"]:
        old, new, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(current) == edit["input"] and current[at:at + len(old)] == old,
             "complete readonly forward input")
        current = current[:at] + new + current[at + len(old):]
        need(pin(current) == edit["output"], "complete readonly forward output")
    need(current == after, "complete readonly forward bytes")
    for edit in reversed(inverse["edits"]):
        old, new, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(current) == edit["output"] and current[at:at + len(new)] == new,
             "complete readonly reverse input")
        current = current[:at] + old + current[at + len(new):]
        need(pin(current) == edit["input"], "complete readonly reverse output")
    need(current == before, "every original readonly byte recovered")


def strict_proof(packed, expected):
    limit = expected["bytes"]
    need(type(limit) is int and 0 < limit <= 8 * 1024 * 1024, "bounded complete machine proof")
    stream = zlib.decompressobj()
    raw = stream.decompress(packed, limit + 1)
    need(len(raw) <= limit and stream.eof and not stream.unused_data
         and not stream.unconsumed_tail, "one bounded complete zlib stream")
    raw += stream.flush()
    need(pin(raw) == expected, "complete decoded machine proof identity")
    need(len(packed) >= 6 and int.from_bytes(packed[-4:], "big") == zlib.adler32(raw) & 0xffffffff,
         "complete zlib Adler32")
    raw.decode("utf-8", "strict")
    return raw


LOCKS = {'machine_factory': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2/MACHINE_BINDING_FACTORY.py', 'bytes': 19499, 'sha256': 'f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81'}, 'readonly_original': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2/ORIGINAL_READONLY_MACHINE_BINDING.py', 'bytes': 9546, 'sha256': '45ffaf2d797df9f2423f09b643ddc2225500cec2a4401a7fbaabe7057ff45bd2'}, 'readonly_unbound': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2/CURRENT_READONLY_MACHINE_BINDING.unbound.py', 'bytes': 9461, 'sha256': '06b20ba64dd445bf7bcbd8259ba93935e7ca0b686ab396c60023f3b3a250d15e'}, 'readonly_inverse': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2/READONLY_WHOLE_INVERSE.unbound.json', 'bytes': 30425, 'sha256': '1365135fed6c565a1be56ab62994044f48b562d69d10568067a192b3379ae10b'}, 'readonly_request': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2/READONLY_REQUEST.unbound.json', 'bytes': 1259, 'sha256': '49bfce6e628ee41da946fa4534d3c97f14b23168951981fcba07886d055c653d'}, 'machine_controller': {'bytes': 58905, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1/CURRENT_MACHINE_READBACK.py', 'sha256': 'c492224e86d41342c711ee177499784301db408593d81310c470d6751a44bb07'}, 'machine_request': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1/REQUEST.ready.json', 'bytes': 5880, 'sha256': '91fb7374f0ab68fa53ddd03dd7ee5dadf0df475355a348b699065af977a12a42'}, 'machine_adaptation': {'bytes': 281328, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1/MACHINE_ADAPTATION.json', 'sha256': 'd762b98b7101849d3ffcb12179907f86a699f085a03825e124a4b59f1626934e'}, 'machine_original': {'bytes': 23945, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1/ORIGINAL_MACHINE_READBACK.py', 'sha256': 'cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06'}, 'machine_launch': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1/LAUNCH.ready.json', 'bytes': 68899, 'sha256': '5d376ef12a88ab1789c84c51dbb70b370e3a19f48f670d6fc26e9b9adff924d3'}, 'original_build': {'bytes': 108775, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-actual-v1/cold/build.json', 'sha256': 'ead63188bd6bd7c46ab889e512c9fc4f3e7402663de803efcf970c1e1a5b5fa9'}, 'original_inspector': {'bytes': 4962, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/candidate/source82/tools/stack_budget/inspect_stack.py', 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}}
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
MCONTROL = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1'
MACTUAL = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-actual-v1'
OUTPUT_ROOT = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-readonly-machine-controls-v2'
JOB_ID = '1a2c85d6857-49c7-268a2'
WATCHED_INPUT_COUNT = 792
PASS = "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
SCHEMA = "r54.logical-not.genuine-readonly-binding-factory-request.v1"


def bind(read, request):
    need(type(JOB_ID) is str and JOB_ID and type(WATCHED_INPUT_COUNT) is int and WATCHED_INPUT_COUNT > 0,
         "genuine complete machine records must bind this factory")
    need(type(request) is dict and request.get("ready") is True,
         "genuine complete machine execution must bind the readonly factory")
    need(set(request) == {"schema", "ready", "inputs", "complete_machine_proof", "job_id",
                          "output_root", "full_SOURCE_admission", "numerical_qualification"}
         and request["schema"] == SCHEMA and request["job_id"] == JOB_ID
         and request["output_root"] == OUTPUT_ROOT
         and request["full_SOURCE_admission"] is None and request["numerical_qualification"] is None,
         "exact readonly factory scope")
    rows = request["inputs"]
    actual_names = {"actual_report", "actual_handoff", "actual_start", "actual_status", "actual_streams"}
    need(set(rows) == set(LOCKS) | actual_names, "complete fixed readonly factory input population")
    for name, expected in LOCKS.items():
        need(rows[name] == expected, "fixed source input identity: " + name)
    expected_proof = request["complete_machine_proof"]
    need(type(expected_proof) is dict and set(expected_proof) == {"compressed", "decoded"},
         "complete compressed and decoded proof rows")
    exact_row(expected_proof["compressed"], MACTUAL + "/COMPLETE64_MACHINE_STACK_PROOF.json.zlib")
    need(set(expected_proof["decoded"]) == {"bytes", "sha256"}, "exact full decoded proof row")
    for name, target in (("actual_report", MACTUAL + "/REPORT.json"),
                         ("actual_handoff", MACTUAL + "/HANDOFF.json"),
                         ("actual_start", OUTPUT_ROOT + "/MACHINE_START.raw.json"),
                         ("actual_status", OUTPUT_ROOT + "/MACHINE_STATUS.raw.json"),
                         ("actual_streams", OUTPUT_ROOT + "/MACHINE_STREAMS.raw.json")):
        exact_row(rows[name], target)
    watched, raw_inputs = {}, {}

    def complete(row):
        exact_row(row)
        raw = read(row)
        need(type(raw) is bytes and pin(raw) == ident(row), "whole factory input: " + row["path"])
        old = watched.get(row["path"])
        need(old is None or old == row, "one factory identity per input path")
        watched[row["path"]] = dict(row)
        return raw

    for name, row in rows.items():
        raw_inputs[name] = complete(row)
    previous = module(raw_inputs["machine_factory"], rows["machine_factory"]["path"])
    original, unbound = raw_inputs["readonly_original"], raw_inputs["readonly_unbound"]
    old_inverse = parse(raw_inputs["readonly_inverse"])
    whole_inverse(original, unbound, old_inverse, 9)
    U = module(unbound, rows["readonly_unbound"]["path"])
    need(parse(raw_inputs["readonly_request"]) == U.FROZEN
         and U.FROZEN["actual_report"] is None and U.FROZEN["actual_proof"] is None,
         "both genuine readonly endpoints initially unbound")
    controller = raw_inputs["machine_controller"]
    Q = parse(raw_inputs["machine_request"])
    change = parse(raw_inputs["machine_adaptation"])
    previous.replay_adaptation(raw_inputs["machine_original"], controller, change)
    need(len(change["replacements"]) == 129, "all129 original machine adaptation edits")
    need(U.FROZEN["controller"] == Q["readback_controller"] == rows["machine_controller"]
         and U.FROZEN["machine_request"] == rows["machine_request"]
         and U.FROZEN["source_index"] == Q["source_index"]
         and U.FROZEN["native"] == Q["native"] and Q["ready"] is True
         and Q["output"] == MACTUAL and Q["full_SOURCE_admission"] is None
         and Q["numerical_qualification"] is None, "same complete machine and readonly endpoints")
    prefix = controller[:U.PREFIX["bytes"]]
    need(pin(prefix) == U.PREFIX and controller[len(prefix):].startswith(b"need(sys.flags.isolated and sys.flags.no_site"),
         "entire original machine definition prefix")
    for span in U.SPANS:
        need(pin(controller[span["start"]:span["end"]]) == ident(span), "whole original readonly computational span")
    launch = parse(raw_inputs["machine_launch"])
    need(set(launch) == {"host", "executable", "args", "cwd", "env", "stdin", "timeout_seconds",
                         "memory_max_bytes", "nice", "idempotency_key"}
         and launch["host"] == "ai395" and launch["executable"] == "/usr/bin/python3"
         and launch["args"] == ["-I", "-S", "-B", "-c", controller.decode()]
         and launch["cwd"] == H and launch["env"] == {}
         and launch["stdin"].encode() == raw_inputs["machine_request"]
         and launch["timeout_seconds"] == 600 and launch["memory_max_bytes"] == 4294967296
         and launch["nice"] == 19
         and launch["idempotency_key"] == "r54-logical-not-original64-machine-readback-v1",
         "original complete machine launch and resource profile")
    start, status, streams = [parse(raw_inputs[name]) for name in ("actual_start", "actual_status", "actual_streams")]
    need(set(start) == {"audit_recorded", "job", "launch", "local_record_pending", "reused"}
         and start["audit_recorded"] is True and start["reused"] is False
         and start["local_record_pending"] is False, "genuine first machine start")
    job = start["job"]
    need(job["id"] == JOB_ID and job["host"] == launch["host"]
         and job["executable"] == launch["executable"] and job["args"] == launch["args"]
         and job["cwd"] == launch["cwd"] and job["env_keys"] == []
         and job["idempotency_key"] == launch["idempotency_key"]
         and job["launch_state"] == "launched" and job["launch_error"] is None
         and job["execution_mode"] == "operator" and job["system_jobctl"] is False
         and job["unit"] == "hepta-runtime-job-" + JOB_ID
         and type(job["created_unix_ms"]) is int and type(job["request_fingerprint"]) is int,
         "actual machine argv cwd environment and launch identity")
    need(start["launch"] == {"backend": "systemd", "launcher_pid": None, "ok": True,
                              "unit": job["unit"]}, "actual systemd launch receipt")
    need(status["job_id"] == JOB_ID and status["state"] == "succeeded"
         and type(status["exit_code"]) is int and status["exit_code"] == 0
         and status["timed_out"] is False and status["cancelled"] is False
         and status["automatic_retry"] is False and status["audit_recorded"] is True
         and status["output_complete"] is True and status["output_durable"] is True
         and status["terminal_publication_confirmed"] is True
         and type(status["terminal_publication_protocol"]) is int and status["terminal_publication_protocol"] == 1
         and type(status["at_unix_ms"]) is int
         and 0 <= status["at_unix_ms"] - job["created_unix_ms"] <= 600000,
         "durable complete successful machine terminal within original budget")
    need(streams["job_id"] == JOB_ID and streams["audit_recorded"] is True,
         "same machine stream authority")
    complete_streams = {}
    for channel in ("stdout", "stderr"):
        row = streams[channel]
        need(type(row["bytes_hex"]) is str and re.fullmatch("(?:[0-9a-f]{2})*", row["bytes_hex"]) is not None,
             "complete stream hexadecimal bytes")
        raw = bytes.fromhex(row["bytes_hex"])
        need(raw.decode("utf-8", "strict") == row["text"] and row["eof"] is True
             and type(row["offset"]) is int and row["offset"] == 0
             and type(row["next_offset"]) is int and row["next_offset"] == len(raw)
             and type(row["size"]) is int and row["size"] == len(raw)
             and status["log_bytes"][channel] == {"seen": len(raw), "stored": len(raw)}
             and status["log_errors"][channel] is None and status["log_synced"][channel] is True
             and status["log_truncated"][channel] is False, "entire machine stream EOF and durable counters")
        complete_streams[channel] = raw
    need(complete_streams["stderr"] == b"" and len(complete_streams["stdout"].splitlines()) == 1,
         "complete one-line machine result and empty stderr")
    terminal = parse(complete_streams["stdout"])
    report, handoff = parse(raw_inputs["actual_report"]), parse(raw_inputs["actual_handoff"])
    need(terminal["status"] == report["status"] == handoff["status"] == PASS
         and terminal["error"] is None and terminal["units_decoded"] == report["units_decoded"] == 64
         and terminal["report"] == rows["actual_report"] and terminal["handoff"] == rows["actual_handoff"]
         and terminal["stack"] == report["stack"], "whole terminal report handoff cross-binding")
    need(handoff == dict(status=PASS, report=rows["actual_report"], native=Q["native"],
                         source_index=Q["source_index"], complete_machine_proof=expected_proof,
                         full_SOURCE_admission=None, numerical_qualification=None),
         "entire actual handoff shape and endpoints")
    need(report["schema"] == "r54.logical-not.h-original65-all64-diagnostic-machine-readback.v1"
         and report["complete_machine_proof"] == expected_proof
         and report["source_index"] == Q["source_index"] and report["native"] == Q["native"]
         and report["original65"] == Q["build"]
         and report["expected_source_counts"] == Q["expected_source_counts"]
         and report["original_limits"] == Q["limits"] and len(Q["limits"]) == 14,
         "complete actual machine report source native population and limits")
    for key in ("all110_files_fully_read", "all65_products_fully_read", "all64_call_matrices_recomputed",
                "all64_machine_frames_decoded", "whole_stack_longest_path_recomputed", "all14_limits_unchanged",
                "original65_process_records_fully_verified", "original65_child_argv_cwd_env_runtime_observed",
                "all_inputs_unchanged"):
        need(report[key] is True, "complete actual machine predicate: " + key)
    for key in ("compiler_executed", "linker_executed", "native_executed", "torch_executed",
                "original_source_semantic_admission_inherited"):
        need(report[key] is False, "preserved diagnostic nonexecution: " + key)
    for key in ("full_SOURCE_admission", "numerical_qualification", "cgroup_qualification"):
        need(report[key] is None, "no unearned qualification: " + key)
    observed = report["observed_execution"]
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cwd"] == H and observed["environment"] == {"LC_ALL": "C", "PATH": ""}
         and observed["isolated"] == observed["no_site"] == observed["dont_write_bytecode"] == 1
         and observed["assertions_enabled"] is True and type(observed["pid"]) is int and observed["pid"] > 0
         and type(observed["process_group"]) is int and observed["process_group"] == observed["pid"]
         and type(report["elapsed_seconds"]) in (int, float) and 0 < report["elapsed_seconds"] <= 600
         and type(report["cpu_seconds"]) in (int, float) and 0 <= report["cpu_seconds"] <= 600,
         "actual original isolated process and resource observation")
    need(type(report["watched_inputs"]) is dict and len(report["watched_inputs"]) == WATCHED_INPUT_COUNT,
         "complete fixed actual watched inputs")
    for path, row in report["watched_inputs"].items():
        exact_row(row, path)
    packed = complete(expected_proof["compressed"])
    raw_proof = strict_proof(packed, expected_proof["decoded"])
    proof = parse(raw_proof)
    build = parse(raw_inputs["original_build"])
    need(rows["original_build"] == Q["build"] and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["all_inputs_unchanged"] is True and build["objects_reused"] is False
         and build["limits"] == Q["limits"] and len(build["units"]) == 64
         and build["units_planned"] == 64 and len(build["processes"]) == 65,
         "entire original64 build and65 process population")
    need(proof["schema"] == "r54.logical-not.h-original65-complete64-decoded-machine-stack.v1"
         and proof["source_index"] == Q["source_index"] and proof["native"] == Q["native"]
         and proof["original_build"] == Q["build"] and proof["original_inspector"] == rows["original_inspector"]
         and proof["original_limits"] == Q["limits"] and proof["original_processes"] == build["processes"]
         and proof["original65_child_argv_cwd_env_runtime_observed"] is True
         and proof["cold_resource_profile"] == report["original_cold_authority"]["resource_profile"]
         and proof["full_SOURCE_admission"] is None and proof["native_executed"] is False
         and proof["all64_call_matrices_recomputed"] is True and proof["all64_machine_frames_decoded"] is True,
         "entire archived machine proof authority and original process records")
    need(proof["page_stack_authority"] == report["original_cold_authority"]["page_stack_authority"]
         and proof["logical_not_fresh65_product_relation"] == report["logical_not_fresh65_product_relation"],
         "complete current linker and new product relations retained")
    relation = proof["logical_not_fresh65_product_relation"]
    authority = proof["page_stack_authority"]
    need(relation["schema"] == "r54.logical-not.machine-complete-current-products-and-startup.v1"
         and relation["current_source_index"] == Q["source_index"] and relation["current_native"] == Q["native"]
         and relation["whole_current64_decoder_completed"] is True
         and relation["all64_current_products_checked"] is True and relation["whole_current_link_checked"] is True
         and relation["old_object_equality_required"] is False and relation["old_native_equality_required"] is False
         and relation["native_executed"] is False and relation["previous_qualification_inherited"] is False
         and all(relation[key] is None for key in ("full_SOURCE_admission", "original32_qualification", "full3043_qualification"))
         and relation["actual_relation"] == authority["whole_image_relation"]
         and relation["complete_relation"] == authority["whole_image"]
         and relation["complete_relation"]["current_native"] == ident(Q["native"])
         and relation["complete_relation"]["whole_actual_HIA_header_executed"] is True
         and relation["complete_relation"]["complete64_machine_replay_required"] is True
         and authority["old_object_equality_required"] is False and authority["old_native_equality_required"] is False
         and authority["all_original_builder_algorithms_unchanged"] is True
         and authority["original24MiB_resource_test_qualification"] is None,
         "complete newly compiled current products and exact HIA startup without an old equality assumption")
    need(len(proof["units"]) == 64, "all64 complete archived machine units")
    counts = dict(functions=0, blocks=0, instructions=0)
    imported = 0
    cold = str(Path(Q["build"]["path"]).parent)
    for i, (unit, built, process) in enumerate(zip(proof["units"], build["units"], build["processes"][:64])):
        name = unit["name"]
        need(name == built["name"] == process["name"] and unit["counts"] == {k: built[k] for k in counts},
             "complete original unit order and counts")
        need(type(process["exit_code"]) is int and process["exit_code"] == 0 and process["started"] is True
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and not process.get("timed_out", False), "entire original unit terminal")
        exact_row(unit["original_source"])
        exact_row(unit["cold_source"], cold + "/" + name + ".hepta")
        exact_row(unit["object"], cold + "/" + name + ".o")
        exact_row(unit["stderr"], cold + "/" + name + ".stderr")
        view = unit["decoded"]
        need(ident(unit["original_source"]) == ident(unit["cold_source"])
             == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
             and unit["original_source"]["sha256"] == built["source_sha256"] == view["source_sha256"]
             and ident(unit["object"]) == {"bytes": built["object_bytes"], "sha256": built["object_sha256"]}
             == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
             and view["object_sha256"] == built["object_sha256"]
             and ident(unit["stderr"]) == pin(b"")
             == {"bytes": process["stderr_bytes"], "sha256": process["stderr_sha256"]},
             "entire source object stream and decoded-machine pairing")
        tool = cold + "/toolchain/stack-module-compiler"
        need(unit["pinned_builder_launch_contract"] == dict(argv=[tool], executable=tool, cwd=cold,
             env={"PATH": ""}, basis="pinned_original_builder_source", runtime_observed=False),
             "original unit pinned builder launch contract")
        need(type(view["function_count"]) is int and view["function_count"] == len(view["records"])
             and len(view["records"]) <= Q["limits"]["functions"], "complete decoded unit function records")
        for ordinal, record in enumerate(view["records"]):
            need(record["ordinal"] == ordinal and type(record["imported"]) is bool
                 and type(record["decoded_frame"]) is int and record["decoded_frame"] >= 0
                 and record["calls_from_source"] == sorted(set(record["calls_from_source"]))
                 and all(type(v) is int and 0 <= v < len(view["records"]) for v in record["calls_from_source"]),
                 "all decoded frame and call record domains")
        for key in counts:
            counts[key] += unit["counts"][key]
        need(type(unit["imported_call_occurrences"]) is int and unit["imported_call_occurrences"] >= 0,
             "exact imported call count")
        imported += unit["imported_call_occurrences"]
    need(counts == report["whole_machine_counts"] and imported == report["imported_call_occurrences"]
         == Q["expected_source_counts"]["external_calls"] == 26479,
         "all64 complete counts and imported-call census")
    inspector = module(raw_inputs["original_inspector"], rows["original_inspector"]["path"])
    stack = inspector.longest([unit["decoded"] for unit in proof["units"]])
    need(stack == proof["complete_stack"] and len(stack["per_function_path_bytes"]) == 8361,
         "all8361 current archived call paths independently recomputed")
    need({k: v for k, v in stack.items() if k != "per_function_path_bytes"} == report["stack"] == build["stack"]
         and stack["maximum_path_bytes"] <= Q["limits"]["stack_path_bytes"]
         and stack["required_stack_bytes"] <= Q["limits"]["stack_bytes"]
         and stack["reserved_helper_and_startup_bytes"] == Q["limits"]["stack_reserve_bytes"],
         "complete original machine stack budgets")
    need(report["source_summary"] == {k: build[k] for k in report["source_summary"]}
         and all(report["source_summary"][k] == Q["expected_source_counts"][k]
                 for k in ("functions", "blocks", "instructions")), "complete original source summary")
    linker = build["processes"][-1]
    need(linker["name"] == "link" and type(linker["exit_code"]) is int and linker["exit_code"] == 0
         and linker["started"] is True and linker["stdout_EOF"] is True and linker["stderr_EOF"] is True
         and not linker.get("timed_out", False)
         and proof["complete_link_payload"] == {"bytes": linker["input_bytes"], "sha256": linker["input_sha256"]}
         and proof["complete_link_payload"]["bytes"] <= Q["limits"]["link_bytes"]
         and ident(Q["native"]) == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]}
         == {"bytes": linker["stdout_bytes"], "sha256": linker["stdout_sha256"]}
         and Q["native"]["bytes"] <= Q["limits"]["image_bytes"]
         and report["image_headroom_bytes"] == Q["limits"]["image_bytes"] - Q["native"]["bytes"],
         "complete original linked image and16MiB bound")
    tool = cold + "/toolchain/stack-linker-session"
    need(proof["pinned_builder_linker_launch_contract"] == dict(argv=[tool], executable=tool, cwd=cold,
         env={"PATH": ""}, basis="pinned_original_builder_source", runtime_observed=False),
         "original complete linker launch contract")
    for row in list(watched.values()):
        complete(row)
    frozen = copy.deepcopy(U.FROZEN)
    frozen["actual_report"] = rows["actual_report"]
    frozen["actual_proof"] = expected_proof
    lines = [line for line in unbound.splitlines(keepends=True) if line.startswith(b"FROZEN=parse(")]
    need(len(lines) == 1, "one exact readonly frozen binding line")
    new_line = ("FROZEN=parse(" + repr(json.dumps(frozen, sort_keys=True, separators=(",", ":"))) + ")\n").encode()
    ready, edit = previous.replacement(unbound, lines[0], new_line, "only genuine machine report and complete proof")
    inverse = previous.source_inverse(original, ready, old_inverse["edits"] + [edit],
        "r54.logical-not.readonly-machine.complete-actual-binding.v1")
    direct = previous.source_inverse(unbound, ready, [edit],
        "r54.logical-not.readonly-machine.actual-endpoint-edit.v1")
    whole_inverse(original, ready, inverse, 10)
    tail = b"def verify_machine_only(read,request):\n"
    need(original.count(tail) == unbound.count(tail) == ready.count(tail) == 1,
         "unique complete readonly verifier tail")
    need(ready[ready.index(tail):] == unbound[unbound.index(tail):],
         "all readonly predicates and computational replay unchanged")
    ast.parse(ready)
    need(module(ready, OUTPUT_ROOT + "/CURRENT_READONLY_MACHINE_BINDING.py").FROZEN == frozen,
         "ready readonly constant equals complete request")
    request_raw = encode(frozen)
    request_inverse = previous.metadata_inverse(raw_inputs["readonly_request"], request_raw,
        "r54.logical-not.readonly-request.actual-endpoint-edit.v1")
    need({tuple(row["path"]) for row in request_inverse["semantic_edits"]}
         == {("actual_report",), ("actual_proof",)}, "only two actual readonly request leaves")
    fact = dict(schema="r54.logical-not.complete-readonly-binding-factory-fact.v1",
                status="PASS_GENUINE_MACHINE_RECORDS_AND_ARCHIVED_PROOF_BINDING_ONLY",
                original_job_id=JOB_ID, original_machine_launch=rows["machine_launch"],
                original_start=rows["actual_start"], original_status=rows["actual_status"],
                original_streams=rows["actual_streams"], complete_report=rows["actual_report"],
                complete_handoff=rows["actual_handoff"], complete_machine_proof=expected_proof,
                all64_archived_units_checked=True, all8361_archived_stack_paths_recomputed=True,
                actual_watched_input_rows_checked=WATCHED_INPUT_COUNT, archived_original65=Q["build"],
                stack=report["stack"], native=Q["native"], source_index=Q["source_index"],
                original14_limits=Q["limits"], original_readonly_eight_edits=8, actual_binding_edits=1,
                complete_readonly_nine_edit_inverse=True, unchanged_readonly_tail=pin(ready[ready.index(tail):]),
                raw_process_record_lexemes_preserved=True, inputs=[watched[path] for path in sorted(watched)],
                complete_streams={name: pin(raw) for name, raw in complete_streams.items()},
                readonly_physical_replay_executed=False, H_process_started=False,
                compiler_executed=False, linker_executed=False, native_executed=False,
                full_SOURCE_admission=None, numerical_qualification=None)
    return {"CURRENT_READONLY_MACHINE_BINDING.py": ready, "READONLY_REQUEST.ready.json": request_raw,
            "READONLY_WHOLE_INVERSE.json": encode(inverse), "READONLY_ACTUAL_ENDPOINT_INVERSE.json": encode(direct),
            "READONLY_REQUEST_WHOLE_INVERSE.json": encode(request_inverse), "BINDING_FACT.json": encode(fact)}
