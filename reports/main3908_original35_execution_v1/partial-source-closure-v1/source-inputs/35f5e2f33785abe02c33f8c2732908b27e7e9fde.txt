#!/usr/bin/env python3
"""Read complete source-only receipts for the independent original35 gate.

The frozen402 result qualifies its original source, never a later manifest.
Every active data change needs a separate complete reversible derivation.
No compiler, linker, runtime, Torch, archive decoder, or historical module runs
here. Python JSON integers remain exact, including all seven physical fields.
"""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat

SCHEMA = "heptatorch.main3908.original35.actual-source-receipt-input.v1"
PARENT_CONTRACT = {"bytes":111707,"sha256":"4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16"}
PARENT_CONTRACT_GIT = "7491f9d6965f390247fc2c674c46315b8d0e097f"
PARENT_CHECKER = {"bytes":38349,"sha256":"22c7580946bc3d6d164e021df545763ee22bf71211d216cd66745370c5328e39"}
NS = "tests/main3908_original35_candidate_v1"
CHECKER = "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py"
SOURCE_WORKFLOW = ".github/workflows/hia-main3908-original35-complete-source-preflight.yml"
GENERATOR_NS = "tools/current_runtime/main3908_generator131_v1"
GENERATOR_COMMON = {"bytes":14643,"sha256":"dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SOURCE = {"bytes":12839315,"sha256":"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}
NATIVE = {"bytes":14401536,"sha256":"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"}
GROUPS = ("bool27", "original76", "integral24", "sum_f32_17", "current35", "base270",
          "sum32", "live32", "logical147", "resource7", "asstrided16", "cat4", "metadata10",
          "generator131", "public_f64_logical192", "f64_48", "half47", "half_logical264",
          "half_transactions12", "numeric_predicates", "bf16_copy", "half_mul", "half_neg",
          "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic",
          "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32",
          "forward_nograd", "join_forward", "spatial_forward")
COUNTS = (27,76,24,17,35,270,32,32,147,7,16,4,10,131,192,48,47,264,12,485,
          280,312,371,1006,405,1196,2541,5088,776,97,866,331,462,414,344)


def need(value, message):
    if not value:
        raise ValueError("original35 actual source receipt: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete original bytes")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":"))


def decode(raw):
    need(type(raw) is bytes, "whole UTF-8 JSON bytes")
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON: " + value)
    return json.loads(raw.decode("utf-8", "strict"),
                      object_pairs_hook=pairs, parse_constant=invalid)


def whole_pin(pin):
    need(type(pin) is dict and set(pin) == {"bytes", "sha256"}
         and type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]),
         "complete whole identity")
    return pin


def relative(repository, name):
    need(type(name) is str and name and "\\" not in name, "relative source path")
    value = PurePosixPath(name)
    need(not value.is_absolute() and str(value) == name
         and all(part not in ("", ".", "..") for part in value.parts), "canonical relative path")
    root = Path(repository)
    need(root.is_absolute() and root.resolve(strict=True) == root, "physical repository")
    result = root
    for part in value.parts:
        result = result / part
        need(not result.is_symlink(), "no symlink component")
    return result


def original_pin(repository, pin, inputs, maximum):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]),
         "complete immutable original locator")
    expected = whole_pin({key: pin[key] for key in ("bytes", "sha256")})
    need(expected["bytes"] <= maximum, "complete fixed input exceeds its explicit bound")
    filename = relative(repository, pin["path"])
    raw = inputs.bind(filename, expected["sha256"])
    need(identity(raw) == expected and git_blob(raw) == pin["blob_sha"],
         "entire original input and Git identity: " + pin["path"])
    return raw


def original_parts(repository, entry, inputs, maximum):
    need(type(entry) is dict and set(entry) == {"identity", "parts"},
         "whole identity and ordered storage parts")
    expected = whole_pin(entry["identity"])
    need(expected["bytes"] <= maximum and type(entry["parts"]) is list and entry["parts"],
         "bounded nonempty complete part index")
    output = bytearray()
    seen = set()
    for ordinal, part in enumerate(entry["parts"]):
        need(type(part) is dict
             and set(part) == {"index", "byte_offset", "path", "blob_sha", "bytes", "sha256"}
             and type(part["index"]) is int and part["index"] == ordinal
             and type(part["byte_offset"]) is int and part["byte_offset"] == len(output)
             and part["path"] not in seen, "ordered contiguous unique storage range")
        raw = original_pin(repository, {key:part[key] for key in
                           ("path", "blob_sha", "bytes", "sha256")}, inputs, 900000)
        need(len(raw) > 0 or (len(entry["parts"]) == 1 and expected["bytes"] == 0),
             "no empty interior storage part")
        output.extend(raw)
        seen.add(part["path"])
        need(len(output) <= expected["bytes"], "part ranges exceed whole")
    raw = bytes(output)
    need(identity(raw) == expected, "complete part reconstruction SHA and length")
    return raw


def physical(row, expected):
    need(type(row) is dict and set(row) == {"identity", "physical", "mode"}
         and row["identity"] == whole_pin(expected), "complete original source fact")
    value = row["physical"]
    need(type(value) is dict and set(value) == set(FIELDS)
         and all(type(value[key]) is int for key in FIELDS)
         and value["st_size"] == expected["bytes"]
         and value["st_nlink"] == 1 and stat.S_ISREG(value["st_mode"])
         and type(row["mode"]) is int and row["mode"] == stat.S_IMODE(value["st_mode"]),
         "all seven exact original physical integers and file mode")
    return row


def false_scope(report):
    for key in ("native_executed", "Torch_executed", "reference_programs_executed",
                "archive_decoded", "original35_complete_numerical_qualification"):
        need(report.get(key) is False, "source-only observed scope: " + key)
    need(report.get("CPython_executed") is True and report.get("runtime_qualification") == "HOLD"
         and report.get("error") is None, "actual complete CPython source-only success")


def admit_original402(repository, qualification, parent_contract_raw, inputs):
    """Read complete original receipt only after its real Root publication."""
    q = qualification
    need(type(q) is dict and set(q) == {"schema", "publication", "source_publication",
         "run", "job", "workflow", "attempt", "official_files", "complete_report",
         "complete_parent_contract", "native_qualified", "semantic_ready"}
         and q["schema"] == SCHEMA and q["native_qualified"] is False,
         "complete original402 actual qualification; pending is rejected")
    for key in ("publication", "source_publication"):
        need(type(q[key]) is str and re.fullmatch(r"[0-9a-f]{40}", q[key]),
             "published real receipt/source commit: " + key)
    need(q["source_publication"] == "31e2b01c57b1965f75beb2e89fbe2c5c35129cee"
         and q["run"] == 50580806652 and q["job"] == 156073327693 and q["attempt"] == 1,
         "one original complete402 source run; later runs require an explicit source revision")
    for key in ("run", "job", "workflow", "attempt"):
        need(type(q[key]) is int and q[key] > 0, "actual official identity: " + key)
    need(identity(parent_contract_raw) == PARENT_CONTRACT
         and git_blob(parent_contract_raw) == PARENT_CONTRACT_GIT,
         "unaltered frozen402 parent contract")
    recorded_contract = original_pin(repository, q["complete_parent_contract"], inputs, 1048576)
    need(recorded_contract == parent_contract_raw, "whole published actual parent manifest")
    semantic_ready_raw = original_pin(repository, q["semantic_ready"], inputs, 1048576)
    spec = decode(parent_contract_raw)
    original, package = spec["original_files"], spec["package_files"]
    expected = {**original, **package}
    need(len(original) == 285 and len(package) == 117 and len(expected) == 402
         and sum(row["bytes"] for row in expected.values()) == 39991408
         and spec["candidate_profile"] == "main3908"
         and spec["candidate_source"] == SOURCE and spec["candidate_native"] == NATIVE
         and spec["original_groups"] == list(GROUPS)
         and spec["original_comparisons"] == dict(zip(GROUPS, COUNTS))
         and spec["original_comparison_total"] == sum(COUNTS) == 16365
         and spec["separate_F64_view_comparisons"] == 1124
         and spec["separate_F64_view_native_sessions"] == 1175
         and {key:package[CHECKER][key] for key in ("bytes", "sha256")} == PARENT_CHECKER,
         "complete original402 source manifest and unchanged numerical obligations")
    need(set(q["official_files"]) == {"run", "jobs", "artifacts", "whole_log"},
         "all four complete official inputs")
    officials = {name: original_pin(repository, pin, inputs, 16 * 1048576)
                 for name, pin in q["official_files"].items()}
    run, jobs, artifacts = (decode(officials[name]) for name in ("run", "jobs", "artifacts"))
    need(run["id"] == q["run"] and run["run_attempt"] == q["attempt"]
         and run["workflow_id"] == q["workflow"]
         and run["head_sha"] == q["source_publication"] and run["path"] == SOURCE_WORKFLOW
         and run["status"] == "completed" and run["conclusion"] == "success",
         "complete actual source workflow identity and official terminal")
    need(type(jobs["jobs"]) is list and type(jobs["total_count"]) is int
         and jobs["total_count"] == len(jobs["jobs"])
         and len({job["id"] for job in jobs["jobs"]}) == len(jobs["jobs"]),
         "complete distinct official jobs population")
    selected = [job for job in jobs["jobs"] if job["id"] == q["job"]]
    need(len(selected) == 1, "one exact actual source job")
    job = selected[0]
    need(job["run_id"] == q["run"] and job["run_attempt"] == q["attempt"]
         and job["head_sha"] == q["source_publication"]
         and job["status"] == "completed" and job["conclusion"] == "success",
         "complete successful same-run/source job")
    need(type(artifacts["artifacts"]) is list and type(artifacts["total_count"]) is int
         and artifacts["total_count"] == len(artifacts["artifacts"]),
         "complete official artifact metadata; no ZIP custody claim")
    report_raw = original_parts(repository, q["complete_report"], inputs, 1048576)
    report = decode(report_raw)
    need(report.get("schema") == "heptatorch.main3908.original35.complete-source-preflight.v1"
         and report.get("status") == "PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY",
         "complete actual402 report terminal")
    false_scope(report)
    prefix = "MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT "
    original_log = officials["whole_log"].decode("utf-8", "strict")
    exported = []
    for line in original_log.splitlines():
        position = line.find(prefix)
        if position >= 0:
            before = line[:position]
            need(before == "" or re.fullmatch(
                r"\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ", before),
                "only intact official timestamp precedes the original report")
            exported.append(decode(line[position + len(prefix):].encode("utf-8", "strict")))
    need(len(exported) == 1 and canonical(exported[0]) == canonical(report),
         "whole report equals the single complete original log payload with exact integers")
    custody = report["complete_source_custody"]
    need(custody["schema"] == "heptatorch.main3908.original35.complete-source-custody.v1"
         and custody["original_file_count"] == 285 and custody["current_package_file_count"] == 117
         and custody["complete_file_count"] == 402 and custody["complete_source_bytes"] == 39991408
         and custody["candidate_profile"] == "main3908" and custody["source"] == SOURCE
         and custody["native"] == NATIVE and custody["original_groups"] == 35
         and custody["original_comparisons"] == 16365
         and custody["separate_F64_view_comparisons"] == 1124
         and custody["canonical800_changed"] is False
         and custody["native_executed_by_source_binder"] is False
         and custody["Torch_executed_by_source_binder"] is False
         and custody["runtime_qualified_by_source_binder"] is False,
         "complete402 actual source custody and exact non-native scope")
    physical(custody["contract"], PARENT_CONTRACT)
    need(set(custody["complete_files"]) == set(expected), "all402 source facts without omissions")
    for path, pin in expected.items():
        row = custody["complete_files"][path]
        need(set(row) == {"role", "identity", "physical", "mode"}
             and row["role"] == ("original" if path in original else "package"),
             "complete original versus candidate role")
        physical({key: row[key] for key in ("identity", "physical", "mode")},
                 {key: pin[key] for key in ("bytes", "sha256")})
    compiled = report["compiled_complete_sources"]
    need(set(compiled) == {path for path in expected if path.endswith(".py")},
         "every complete Python source compiled without execution")
    checker_filename = compiled[CHECKER]["co_filename"]
    need(type(checker_filename) is str and checker_filename.endswith("/" + CHECKER),
         "actual fixed checker compilation path")
    original_repository = checker_filename[:-len(CHECKER)-1]
    need(PurePosixPath(original_repository).is_absolute(), "original source repository absolute")
    all_inputs = report["complete_inputs"]
    rechecks = report["all_input_rechecks"]
    need(type(all_inputs) is dict and set(rechecks) == set(all_inputs)
         and all(value is True for value in rechecks.values()), "all complete original input rechecks")
    for path, pin in expected.items():
        absolute = original_repository + "/" + path
        row = custody["complete_files"][path]
        need(all_inputs.get(absolute) == {key:row[key] for key in ("identity", "physical", "mode")},
             "whole physical source facts agree across actual report populations")
        if path.endswith(".py"):
            value = compiled[path]
            need(set(value) == {"identity", "co_filename", "complete_compilation", "executed_by_compile"}
                 and value["identity"] == {key:pin[key] for key in ("bytes", "sha256")}
                 and value["co_filename"] == absolute and value["complete_compilation"] is True
                 and value["executed_by_compile"] is False, "whole actual compilation identity")
    need(all_inputs[original_repository + "/" + NS + "/coordinator-contract.json"] == custody["contract"],
         "whole caller-bound parent contract is itself rechecked")
    for absolute, row in all_inputs.items():
        need(type(absolute) is str and PurePosixPath(absolute).is_absolute(),
             "complete actual physical source path")
        physical(row, row["identity"])
    audit = report["audit_counts"]
    need(type(audit) is dict and set(audit) ==
         {"process_starts", "Torch_imports", "network_connections", "FFI_calls"}
         and all(type(value) is int and value == 0 for value in audit.values()),
         "all original source audit counters remain zero")
    need(report["complete_original_groups"] == 35
         and report["original_comparison_obligations"] == 16365
         and report["separate_F64_view_obligations"] == 1124
         and report["separate_F64_view_sessions"] == 1175
         and report["all_original_source_bytes_unchanged"] is True
         and report["candidate_provider_and_explicit_context_only"] is True
         and report["original_numeric_and_resource_predicates_preserved"] is True
         and report["canonical800_qualification_transferred"] is False
         and report["Generator_actual_source_and_nine_process_preparation_still_required"] is True,
         "all source postconditions without numerical qualification transfer")
    return {"schema":"heptatorch.main3908.original35.complete-actual-source-admission.v1",
            "status":"PASS_COMPLETE_ORIGINAL402_ACTUAL_SOURCE_ONLY",
            "qualification":q, "complete_report":report,
            "complete_report_identity":identity(report_raw),
            "complete_official_identities":{name:identity(raw) for name,raw in officials.items()},
            "independently_published_semantic_ready":identity(semantic_ready_raw),
            "original_repository":original_repository, "complete_source_inputs":402,
            "current_activation_same_bytes_claimed":False,
            "native_qualified":False, "numeric_qualified":False}


def admit_Generator64(repository, active_contract_raw, common, inputs, qualification,
                      semantic_evidence):
    """Use the unchanged original11-report consumer and the full source-semantic outcome."""
    need(qualification is not None and type(semantic_evidence) is dict
         and set(semantic_evidence) == {"report", "required_schema", "required_status",
                                     "root_admission", "publication"}
         and type(semantic_evidence["required_schema"]) is str
         and type(semantic_evidence["required_status"]) is str
         and semantic_evidence["required_status"].startswith("PASS_"),
         "complete independently reviewed Generator64 source semantics are required")
    common_path = relative(repository, GENERATOR_NS + "/common.py")
    need(identity(inputs.bind(common_path, GENERATOR_COMMON["sha256"])) == GENERATOR_COMMON,
         "entire unchanged original Generator actual-source consumer")
    active = decode(active_contract_raw)
    need(active["actual_source_qualification"] == qualification
         and active["native_execution_enabled"] is True,
         "explicit whole activation contract without a global profile mutation")
    result = common.actual_source_gate(repository, active, inputs)
    # These exact fields are filled from the published real semantic result.
    # They remain null in a pending contract; this reader does not manufacture
    # a successful schema or outcome for an unfinished independent review.
    raw = original_pin(repository, semantic_evidence["report"], inputs, 16 * 1048576)
    semantic = decode(raw)
    need(type(semantic) is dict
         and semantic.get("schema") == semantic_evidence["required_schema"]
         and semantic.get("status") == semantic_evidence["required_status"],
         "complete fixed successful source-semantic outcome")
    need(identity(raw) == {"bytes":563510,
         "sha256":"a9a2c66cc0d8a0c6ccd861b8abd84afa858fac7fab7259ec4fd228b2e148ef20"}
         and git_blob(raw) == "cc135f4fbc651456f0faf4cf95dbceddf25722ac"
         and semantic["schema"] == "heptatorch.main3908.generator64.actual-independent-source-semantics.v1"
         and semantic["status"] == "PASS_COMPLETE_ACTUAL_CPYTHON_GENERATOR64_SOURCE_SEMANTICS_ONLY"
         and semantic["source_publication"] == "f47a10a14a56d94739ee0e7d3570b08c2a1d01bf"
         and semantic["original_run"] == 50569940649
         and semantic["original_job"] == 156039285540
         and semantic["attempt"] == 1 and semantic["workflow"] == 460951084,
         "whole concrete independent source review and original official tuple")
    need(all(value is True for value in semantic["source_scope_qualified"].values())
         and len(semantic["source_scope_qualified"]) == 7
         and semantic["complete_audit"]["check_count"] == 563950
         and semantic["source_call_prediction"] == {
             "actual_ELF_rows_received":False, "all_calls":43591,
             "external_calls":32739, "strict_limit":32768}
         and semantic["complete_original64_audit"]["source_call_prediction"] == {
             "actual_ELF_rows_received":False, "all_calls":43583,
             "external_calls":32732, "strict_limit":32768}
         and semantic["complete_joint64_audit"]["total_native_defined_functions"] == 3937
         and semantic["complete_original64_audit"]["total_native_defined_functions"] == 3936
         and semantic["complete_joint_source"] == {
             "bytes":28887, "sha256":"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d"},
         "original and joint64 complete source counts remain distinct predictions")
    rows = semantic["complete_original_reports"]
    need(type(rows) is list and len(rows) == 11
         and len({row["name"] for row in rows}) == 11
         and {row["name"] for row in rows} == set(qualification["complete_original_files"]),
         "all eleven original report identities in independent semantics")
    for row in rows:
        need({key:row[key] for key in ("bytes", "sha256")} ==
             qualification["complete_original_files"][row["name"]]["identity"],
             "independent source semantics use precisely the consumed complete originals")
    bounds = semantic["qualification_boundaries"]
    for key in ("native_qualified", "compiler_executed", "linker_executed", "HIA_executed",
                "Torch_executed", "original_generator131_qualified",
                "original64_cold_objects_reused_or_modified",
                "Generator131_activation_performed_here", "actual_ELF_or_stack_rows_received_here",
                "original11_or71_processes_executed_here"):
        need(bounds[key] is False, "original source-only boundary: " + key)
    for key in ("actual_object_bytes", "actual_image", "actual_ELF_relocations", "actual_stack"):
        need(bounds[key] is None, "source review does not supply native observations")
    need(bounds["required_future_probe_protocol"] == "HIASTKR1"
         and bounds["future_image16_probe_tool_qualification"] == "HOLD"
         and bounds["HIACGS01_launcher_is_not_a_probe_ABI"] is True
         and bounds["original_probe_compile_required"] is True
         and bounds["original11_compile_ledger_preserved"] is True
         and bounds["original71_tool_probe_ledger_preserved"] is True
         and bounds["joint_compile_requires_separate_preparation_ledger"] is True
         and bounds["reordered_service_uses_original64_objects"] is True,
         "unchanged native tool, original process and reordered object obligations")
    root_raw = original_pin(repository, semantic_evidence["root_admission"], inputs, 1048576)
    root = decode(root_raw)
    need(identity(root_raw) == {"bytes":24829,
         "sha256":"7d9c75b0fcc67a451771683f5a53c1638768c52f1c2a803b15c7d395fd675c79"}
         and git_blob(root_raw) == "f45d1236c7404477b06f62878ba939a2458538c0"
         and semantic_evidence["publication"] == "1c841c659a2c95dd944c1e2703ce4dea126af606"
         and root["schema"] == "heptatorch.main3908.generator64.root-actual-source-admission.v1"
         and root["status"] == "PASS_ROOT_REPLAY_ACTUAL_GENERATOR64_SOURCE_PREREQUISITE_ONLY"
         and root["source_publication"] == qualification["source_publication"]
         and root["original_run"] == qualification["source_run_id"]
         and root["original_job"] == qualification["source_job_id"]
         and root["workflow_id"] == semantic["workflow"]
         and root["attempt"] == semantic["attempt"]
         and root["entire_result_byte_equal"] is True
         and root["all11_reports_joined_to_Root_original_byte_reception"] ==
             [{key:row[key] for key in ("name", "blob_sha", "bytes", "sha256")}
              for row in semantic["complete_original_reports"]]
         and root["native_activation_performed"] is False,
         "published Root whole source replay, exact official tuple and eleven-report joins")
    joint = result["joint_source"]
    need(type(joint) is bytes and identity(joint) == semantic["complete_joint_source"],
         "unchanged consumer returns the complete independently admitted joint source bytes")
    joint_text = joint.decode("utf-8", "strict")
    need(joint_text.encode("utf-8", "strict") == joint, "lossless complete source text for JSON only")
    serialized = dict(result)
    serialized["joint_source"] = joint_text
    return {"schema":"heptatorch.main3908.original35.Generator64-source-admission.v1",
            "complete_original_admission":serialized,
            "complete_original_admission_bytes_fields":{
                "joint_source":{"representation":"complete lossless UTF-8 text",
                                "original_identity":identity(joint),
                                "complete_reencoding_byte_equal":True}},
            "complete_Root_admission":root,
            "independently_reviewed_semantic_identity":identity(raw),
            "complete_independently_reviewed_semantic_result":semantic,
            "native_or_Torch_executed_by_this_reader":False,
            "Generator131_numerical_qualified":False}
