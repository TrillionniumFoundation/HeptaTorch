#!/usr/bin/env python3
"""Stream-read the complete original branch252 Actions archive; never execute Torch."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import traceback
import zipfile

BASE = "HeptaTorch_Branch252_OriginalArtifactTransport_Evidence_v1.tar.gz"
COMMIT = "d80ec6ea79865c441080059d50150b98319ddb4e"
WORKFLOW_SHA = "502ab2464b5fce237f94e4c08fc702e2daf7280d92933cdd2d38e11b874f2503"
LOCK_SHA = "8ab2aaa40f20c2debdaa645453207984d47fcaed5a61734dd60c9a674182c1fb"
API_SHA = "985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c"
ENVROOT = "/tmp/heptatorch-fixed-python312-install-c10d-v1"
TEST = "tests/typed_overlap_branch252_reference_v1"
BLOCK = 1 << 20

def need(value, message):
    if not value:
        raise ValueError(message)

def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()

def stream_digest(stream, destination=None):
    total = 0
    digest = hashlib.sha256()
    while True:
        block = stream.read(BLOCK)
        if not block:
            break
        total += len(block)
        digest.update(block)
        if destination is not None:
            destination.write(block)
    return {"bytes": total, "sha256": digest.hexdigest()}

def stable(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular artifact file")
    with path.open("rb") as stream:
        identity = stream_digest(stream)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, name) == getattr(after, name) for name in fields),
         "entire artifact remained physically unchanged during read")
    return identity, {name: getattr(after, name) for name in fields}

def safe_name(name):
    need(name == "." or (
        isinstance(name, str) and name and not PurePosixPath(name).is_absolute()
        and ".." not in PurePosixPath(name).parts and PurePosixPath(name).as_posix() == name),
        "exact canonical relative archived name")
    return name

def json_bytes(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def save(path, value):
    raw = json_bytes(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
    need(path.read_bytes() == raw, "complete local reader record")

def selected(name):
    # The separate six parts contain the original ZIP; this archive is bounded evidence.
    return True

def load(root, name):
    return json.loads((root / name).read_bytes())

def verify_original_selected_reference(selected_root, manifest, expected_run):
    qualification = load(selected_root, "execution/qualification.json")
    need(qualification["github_run_id"] == str(expected_run)
         and qualification["github_run_attempt"] == "1", "original unique hosted run and first attempt")
    output = {
        "producer_status": qualification["status"],
        "candidate2962_qualified": qualification["candidate2962_qualified"],
        "HIA_executed": qualification["HIA_executed"],
        "native_executed": qualification["native_executed"],
        "full_private17467_environment_qualified": qualification["full_private17467_environment_qualified"],
        "reference_full_reader_passed": False,
    }
    need(output["candidate2962_qualified"] is False and output["HIA_executed"] is False
         and output["native_executed"] is False
         and output["full_private17467_environment_qualified"] is False,
         "reference-only scope unchanged")
    if qualification["status"] != "PASS_FIXED_TORCH_BRANCH252_HOSTED_REFERENCE_AND_COMPLETE_READBACK":
        return output
    need((qualification["cases"], qualification["backward_calls"]) == (252, 756),
         "all original cases and backwards")
    lock_raw = (selected_root / "execution/input-lock.json").read_bytes()
    need(digest_bytes(lock_raw) == LOCK_SHA, "whole original fixed19 source lock")
    lock = json.loads(lock_raw)
    need(len(lock["files"]) == 19, "all original19 fixed inputs")
    for name, expected in lock["files"].items():
        record = manifest["execution/repository/" + name]
        need({key: record[key] for key in ("bytes", "sha256")} == expected,
             "every original locked project source in full archive " + name)
    stages = {"source-check": (120, 536870912), "fixed-environment": (7500, 2147483648),
              "reference252": (600, 2147483648), "readback252": (600, 2147483648)}
    need(len(qualification["processes"]) == 4, "all four original resource-bounded stages")
    for number, (stage, (seconds, memory)) in enumerate(stages.items()):
        prefix = "execution/processes/" + stage + "/"
        request = load(selected_root, prefix + "request.json")
        terminal = load(selected_root, prefix + "terminal.json")
        admission = load(selected_root, prefix + "resource-admission.json")
        need(terminal == qualification["processes"][number], "whole terminal binding")
        need(terminal["exit_code"] == 0 and terminal["timed_out"] is False
             and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
             and terminal["capture_error"] is None
             and terminal["enforced_runtime_seconds"] == seconds, "clean original stage terminal")
        limits = dict(timeout_seconds=seconds, memory_max_bytes=memory, cpu_quota_percent=100, nice=10)
        need(request["limits"] == terminal["limits"] == admission["limits"] == limits,
             "unchanged exact source and numerical resource limits")
        need(admission["argv"] == request["argv"] and admission["unit"] == request["unit"]
             and admission["same_pid_exec_follows"] is True
             and admission["request_sha256"] == manifest[prefix + "request.json"]["sha256"],
             "whole launch request and same-PID resource admission")
        need(admission["nice"] == 10 and admission["affinity"] == [request["cpu"]]
             and int(admission["memory_max"]) == memory
             and len(admission["cpu_max"]) == 2
             and int(admission["cpu_max"][0]) == int(admission["cpu_max"][1]) > 0,
             "recorded actual resource settings")
        need(admission["complete_input_pins"] == request["input_pins"],
             "whole immediate actual interpreter and script")
        for stream_name in ("stdout", "stderr"):
            actual = manifest[prefix + stream_name]
            need({key: actual[key] for key in ("bytes", "sha256")} == terminal[stream_name],
                 "entire terminal stream bytes")
        need(terminal["stderr"]["bytes"] == 0, "original clean stderr")
    reference_path = selected_root / "execution/original-reference252-output/report.json"
    reference_identity = stable(reference_path)[0]
    need(reference_identity == qualification["reference_report"], "whole actual reference report")
    report = json.loads(reference_path.read_bytes())
    population = load(selected_root, "execution/repository/" + TEST + "/complete-population.json")
    api_path = selected_root / "execution/repository/" / TEST / "reference_reader.py"
    need(stable(api_path)[0]["sha256"] == API_SHA, "original pure complete reader source")
    spec = importlib.util.spec_from_file_location("original_branch252_pure_reader", api_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows = module.verify(report, population)
    need(rows is report["cases"] and len(rows) == 252, "unchanged original complete252 API")
    for path, record in report["selected_complete_core_files"].items():
        need(path.startswith(ENVROOT + "/"), "core under original fixed environment")
        archived = "execution/original-fixed-reference-environment/" + path[len(ENVROOT) + 1:]
        actual = manifest[archived]
        need(actual["type"] == "file" and actual["bytes"] == record["bytes"]
             and actual["sha256"] == record["sha256"], "entire loaded core in complete environment archive")
    need(manifest["execution/original-fixed-reference-environment/prefix/bin/python3.12"]["sha256"]
         == "e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f",
         "entire fixed Python in archive")
    reader = load(selected_root, "execution/complete-reader/report.json")
    need(reader["status"] == "PASS_ALL252_COMPLETE_REFERENCE_OBSERVATIONS_AND_IDENTITIES_READBACK_ONLY"
         and reader["cases"] == 252 and reader["backward_observations"] == 756
         and reader["all_None_states_and_identity_matrices_preserved"] is True,
         "original hosted full nullable identity reader")
    output.update(reference_full_reader_passed=True, cases=252, backwards=756,
                  reference_report=reference_identity, seven_whole_loaded_core_members_bound=True)
    return output


def verify_reference(selected_root, manifest, expected_run):
    prefix = "actual/evidence/"
    q = load(selected_root, prefix + "qualification.json")
    expected = dict(bytes=698953419,
        sha256="8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946")
    need(q["schema"] == "heptatorch.branch252.existing-artifact-transport.v1"
         and q["status"] == "PASS_EXISTING_BRANCH252_ARTIFACT_AND_REFERENCE_TRANSPORT"
         and q["original_reference_run"] == 50251042279
         and q["original_reference_commit"] == "38964dd5b1c2bb69e2bb860b7fa15644c9799719"
         and q["original_artifact_id"] == 17206034707
         and q["original_artifact"] == expected
         and q["transport_run_id"] == str(expected_run),
         "the one completed file transport of the unchanged original reference")
    for key in ("new_Torch_executed", "new_HIA_native_executed",
                "original_reference_restarted", "candidate2962_qualified"):
        need(q[key] is False, "no numerical qualification added by artifact transport")
    need(q["whole_original_artifact_verified"] is True
         and q["parts_verified"] is True and q["part_source_matches_original"] is True
         and q["parts"] == 6 and q.get("error") is None and q.get("preservation_error") is None,
         "all transport and original-source acceptance fields")
    source_lock_path = selected_root / prefix / "input-lock.json"
    need(stable(source_lock_path)[0] == dict(bytes=904,
        sha256="9bf57dcc270e089fcbf7af1caf23334752952e338b715ea3109063e045fd6d9c"),
        "exact transport source lock")
    source_lock = json.loads(source_lock_path.read_bytes())
    need(len(source_lock["files"]) == 3, "all three immutable transport inputs")
    for name, wanted in source_lock["files"].items():
        need(stable(selected_root / prefix / "source" / name)[0] == wanted,
             "every complete transport source " + name)
    stages = (
        ("processes/natural-rate", 30),
        ("processes/original-job", 60),
        ("processes/original-job-log", 60),
        ("processes/metadata", 60),
        ("download-process", 600),
        ("processes/complete-readback", 600),
    )
    need(len(q["processes"]) == len(stages), "all six actual read-only processes")
    for index, (name, seconds) in enumerate(stages):
        relative = prefix + name + "/"
        terminal = load(selected_root, relative + "terminal.json")
        request = load(selected_root, relative + "request.json")
        need(terminal == q["processes"][index]
             and terminal["argv"] == request["argv"]
             and request["timeout_seconds"] == seconds
             and terminal["exit_code"] == 0 and terminal["timed_out"] is False
             and terminal["error"] is None
             and terminal["file_streams_closed_after_wait"] is True,
             "whole successful process/request and original transport limit")
        need(len(request["inherited_CPU_affinity"]) == 1 and request["nice"] >= 10,
             "one CPU and lowered priority")
        if name == "download-process":
            need(terminal["stdout"] == expected and request["RLIMIT_FSIZE"] == expected["bytes"],
                 "unmodified original ZIP was the complete download output")
        else:
            need(stable(selected_root / relative / "stdout")[0] == terminal["stdout"],
                 "whole actual process stdout")
        need(stable(selected_root / relative / "stderr")[0] == terminal["stderr"],
             "whole actual process stderr")
    need(load(selected_root, prefix + "processes/complete-readback/request.json")["RLIMIT_AS"] == 2147483648,
         "original two-GiB file reader limit")
    join_path = selected_root / prefix / "complete-join-index.json"
    need(stable(join_path)[0] == q["parts_index"], "whole complete six-part index")
    join = json.loads(join_path.read_bytes())
    need(join["source"] == join["expected_source"] == expected
         and join["source_matches_expected"] is True
         and join["artifact_id"] == 17206034707 and join["reference_run"] == 50251042279
         and join["chunk_limit"] == 134217728 and len(join["parts"]) == 6
         and join["numerical_execution_added"] is False,
         "exact original artifact partition lineage")
    offset = 0
    for number, part in enumerate(join["parts"]):
        length = min(134217728, expected["bytes"] - offset)
        need(part["number"] == number and part["offset"] == offset and part["bytes"] == length
             and part["directory"] == "part-%02d" % number
             and part["file"] == "original-artifact.zip.part-%02d.bin" % number
             and re.fullmatch("[0-9a-f]{64}", part["sha256"]),
             "all original contiguous byte ranges and complete part pins")
        offset += length
    need(offset == expected["bytes"], "full original ZIP is covered exactly once")
    rb_path = selected_root / prefix / "complete-readback/report.json"
    need(stable(rb_path)[0] == q["complete_readback"], "whole hosted complete-original reader result")
    rb = json.loads(rb_path.read_bytes())
    need(rb["status"] == "PASS_COMPLETE_HOSTED252_ARCHIVE_READBACK"
         and rb["artifact"] == expected and rb["original_entries"] == 19041
         and rb["original_files"] == 17540 and rb["original_bytes"] == 1434176770
         and rb["reference"]["reference_full_reader_passed"] is True
         and rb["reference"]["seven_whole_loaded_core_members_bound"] is True
         and (rb["reference"]["cases"], rb["reference"]["backwards"]) == (252,756),
         "whole original archive and fixed pure252 reader were consumed on the runner")
    for key in ("all_original_manifest_fields_equal", "full_ZIP_and_gzip_CRC_EOF",
                "source_artifact_physical_unchanged", "physical_ZIP_EOF_verified",
                "full_tar_zero_ending_verified"):
        need(rb[key] is True, "original complete readback acceptance " + key)
    original_prefix = prefix + "complete-readback/selected/"
    original_root = selected_root / original_prefix
    original_manifest = {name[len(original_prefix):]: row for name,row in manifest.items()
                         if name.startswith(original_prefix)}
    snapshots = load(original_root, "execution/complete-original-snapshots.json")
    need(set(snapshots) == {"original-source-root", "original-fixed-reference-environment",
                           "original-reference252-output"}, "all three complete original snapshots")
    for root_name, snapshot in snapshots.items():
        records = snapshot["complete_manifest"]
        need(snapshot["all_original_paths_bytes_modes_links_retained"] is True
             and snapshot["entries"] == len(records)
             and snapshot["files"] == sum(row["type"] == "file" for row in records.values()),
             "entire original snapshot record census")
        for relative, row in records.items():
            safe_name(relative)
            archived_name = "execution/" + root_name + ("/" + relative if relative != "." else "")
            if archived_name in original_manifest and row["type"] == "file":
                need(original_manifest[archived_name] == row,
                     "copied original file equals its full source snapshot record")
            # Original directory modes come from the authenticated full snapshot,
            # not the current reader's newly-created temporary directory modes.
            original_manifest[archived_name] = row
    need((original_root / "ci-bootstrap/checkout-sha.txt").read_text()
         == "38964dd5b1c2bb69e2bb860b7fa15644c9799719\n", "original reference checkout unchanged")
    need(stable(original_root / "ci-bootstrap/workflow.yml")[0]["sha256"]
         == "d81aecb766a02eb75346364b9345eab8b9a9f5b5925741f2a9357ee626a00b19",
         "original reference workflow unchanged")
    pure = verify_original_selected_reference(original_root, original_manifest, 50251042279)
    need(pure["reference_full_reader_passed"] is True
         and (pure["cases"], pure["backwards"]) == (252,756),
         "actual complete original252 JSON passed the original pure API locally")
    raw_report = original_root / "execution/original-reference252-output/report.json"
    need(stable(raw_report)[0] == q["actual_reference_report"] == pure["reference_report"],
         "complete actual reference JSON identity")
    gz = selected_root / prefix / "actual-reference252-report.json.gz"
    need(stable(gz)[0] == q["actual_reference_gzip"], "whole actual reference gzip")
    with gzip.open(gz, "rb") as stream:
        need(stream_digest(stream) == q["actual_reference_report"],
             "full gzip CRC/EOF and byte-identical original JSON")
    return dict(reference_full_reader_passed=True,cases=252,backwards=756,
        actual_report=q["actual_reference_report"],actual_gzip=q["actual_reference_gzip"],
        original_reference_run=50251042279,transport_run=expected_run,
        complete_original_ZIP_read_on_runner=True,complete_original_ZIP_read_locally=False,
        actual_original_ZIP_parts_read_locally=0,
        fixed_original_loaded_library_binaries_copied_into_small_artifact=False,
        all_original_core_pins_and_hosted_whole_binary_readback_preserved=True,
        original_numerical_qualification_unchanged=True,candidate2962_qualified=False)

def verify_failed_transport(selected_root, manifest, expected_run):
    need(expected_run == 50257926347, "exact failed first transport run")
    prefix = "actual/evidence/"
    q = load(selected_root, prefix + "qualification.json")
    need(q["status"] == "FAIL_EXISTING_ARTIFACT_TRANSPORT_PRESERVED"
         and q["transport_run_id"] == str(expected_run)
         and q["original_reference_run"] == 50251042279
         and q["original_reference_commit"] == "38964dd5b1c2bb69e2bb860b7fa15644c9799719"
         and q["original_artifact_id"] == 17206034707
         and q["original_artifact"] == dict(bytes=698953419,
             sha256="8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946"),
         "exact original failed transport and immutable successful reference")
    for key in ("new_Torch_executed", "new_HIA_native_executed",
                "original_reference_restarted", "candidate2962_qualified",
                "whole_original_artifact_verified"):
        need(q[key] is False, "no new numerical execution or unobserved artifact claim")
    need("parts" not in q and "parts_index" not in q and "actual_reference_report" not in q
         and q.get("preservation_error") is None
         and q["error"].endswith("AssertionError: clean bounded ordinary file process original-job-log\n"),
         "failure preserved before original ZIP download")
    expected_lock = dict(bytes=904,
        sha256="9bf57dcc270e089fcbf7af1caf23334752952e338b715ea3109063e045fd6d9c")
    for stage, status in (("plan", "PASS_TRANSPORT_SOURCE_PLAN_ONLY"),
                          ("controls", "PASS_TRANSPORT_SMALL_FILE_CONTROLS_ONLY"),
                          ("actual", "FAIL_EXISTING_ARTIFACT_TRANSPORT_PRESERVED")):
        at = stage + "/evidence/"
        need(load(selected_root, at + "qualification.json")["status"] == status,
             "complete actual source and control terminal " + stage)
        need(stable(selected_root / at / "input-lock.json")[0] == expected_lock,
             "exact original three-input lock " + stage)
        lock = load(selected_root, at + "input-lock.json")
        need(len(lock["files"]) == 3, "all immutable source inputs")
        for name, identity in lock["files"].items():
            need(stable(selected_root / at / "source" / name)[0] == identity,
                 "complete original source " + stage + "/" + name)
    need(len(q["processes"]) == 2, "exact two successful calls before the failed log read")
    actual = []
    for index, (name, seconds, maximum) in enumerate(
            (("natural-rate", 30, 1 << 20), ("original-job", 60, 1 << 20),
             ("original-job-log", 60, 4 << 20))):
        at = prefix + "processes/" + name + "/"
        terminal = load(selected_root, at + "terminal.json")
        request = load(selected_root, at + "request.json")
        need(terminal["argv"] == request["argv"]
             and request["timeout_seconds"] == seconds and request["RLIMIT_FSIZE"] == maximum
             and request["RLIMIT_AS"] is None and request["Torch_HIA_executed"] is False
             and request["environment_values_recorded"] is False
             and len(request["inherited_CPU_affinity"]) == 1 and request["nice"] >= 10
             and terminal["timed_out"] is False and terminal["error"] is None
             and terminal["file_streams_closed_after_wait"] is True,
             "complete fixed request and clean stream closure " + name)
        for stream in ("stdout", "stderr"):
            need(stable(selected_root / at / stream)[0] == terminal[stream],
                 "entire original process stream " + name + "/" + stream)
        if index < 2:
            need(terminal == q["processes"][index] and terminal["exit_code"] == 0,
                 "successful actual preliminary API read")
        else:
            need(terminal["exit_code"] == 1
                 and terminal["argv"] == ["/usr/bin/gh", "api", "--method", "GET",
                     "repos/TrillionniumFoundation/HeptaTorch/actions/jobs/154986201490/logs"]
                 and terminal["stdout"]["bytes"] == 0
                 and (selected_root / at / "stderr").read_bytes()
                 == b"the response contains terminal escape sequences; pass --allow-escape-sequences to output it anyway\n",
                 "exact observed terminal-escape refusal, not a numerical failure")
        actual.append(terminal)
    original = load(selected_root, prefix + "processes/original-job/stdout")
    need(original["id"] == 154986201490 and original["run_id"] == 50251042279
         and original["status"] == "completed" and original["conclusion"] == "success",
         "the original reference succeeded independently")
    need(not any(name.startswith("actual/download-process") or name.startswith("actual/parts")
                 for name in manifest), "no unobserved original ZIP or parts")
    return dict(transport_failed=True, failure_stage="original-job-log",
        failure_exit_code=1, failure_stderr=actual[-1]["stderr"],
        all_three_original_process_streams_read=True,
        original_reference_run=50251042279, original_reference_job=154986201490,
        original_reference_authoritative_success=True,
        actual_original_reference_report_consumed=False, actual_original_ZIP_consumed=False,
        candidate2962_qualified=False, no_numerical_execution_added=True)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--artifact", required=True, type=Path)
    parser.add_argument("--expected-bytes", required=True, type=int)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--run-id", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh reader output")
    args.output.mkdir(parents=True)
    result = {"status": "FAIL_BRANCH252_FAILED_TRANSPORT_ARCHIVE_READBACK",
              "Torch_executed_by_reader": False, "native_HIA_executed_by_reader": False}
    error = None
    try:
        expected_artifact = {"bytes": args.expected_bytes, "sha256": args.expected_sha256}
        need(re.fullmatch("[0-9a-f]{64}", args.expected_sha256), "fixed complete artifact SHA256")
        before, physical_before = stable(args.artifact)
        need(before == expected_artifact, "whole official artifact identity")
        selected_root = args.output / "selected"
        selected_root.mkdir()
        with zipfile.ZipFile(args.artifact) as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            with args.artifact.open("rb") as physical_zip:
                need(before["bytes"] >= 22 + len(archive.comment), "complete ZIP end record")
                physical_zip.seek(-(22 + len(archive.comment)), os.SEEK_END)
                end_record = physical_zip.read(22)
                need(end_record[:4] == b"PK\x05\x06"
                     and int.from_bytes(end_record[20:22], "little") == len(archive.comment)
                     and physical_zip.read() == archive.comment,
                     "ZIP end record reaches physical EOF")
            required = {BASE, BASE + ".manifest.jsonl.gz", BASE + ".verification.json"}
            need(len(names) == len(set(names)) and set(names) in (required, required | {BASE + ".failure.json"}),
                 "exact complete packaging artifact members")
            outer = {}
            for info in infos:
                need(not info.is_dir() and not (info.flag_bits & 1), "ordinary complete outer member")
                with archive.open(info) as stream:
                    outer[info.filename] = stream_digest(stream)
                need(outer[info.filename]["bytes"] == info.file_size, "complete ZIP member and CRC")
            verification = json.loads(archive.read(BASE + ".verification.json"))
            need(verification["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
                 and verification["exclusions"] == ["actual/download-process/stdout", "actual/parts"]
                 and verification["all_original_paths_bytes_modes_and_links_retained"] is True
                 and verification["full_gzip_crc_read"] is True
                 and verification["original_inputs_unchanged"] is True, "entire original packaging acceptance")
            need({key: verification["archive"][key] for key in ("bytes", "sha256")} == outer[BASE],
                 "whole inner original archive")
            need({key: verification["manifest"][key] for key in ("bytes", "sha256")}
                 == outer[BASE + ".manifest.jsonl.gz"], "whole compressed original manifest")
            manifest = {}
            with archive.open(BASE + ".manifest.jsonl.gz") as raw:
                with gzip.GzipFile(fileobj=raw) as stream:
                    for line in stream:
                        record = json.loads(line)
                        name = safe_name(record.pop("path"))
                        need(name not in manifest, "one manifest entry per path")
                        manifest[name] = record
            observed = {}
            last_tar_payload_end = 0
            with archive.open(BASE) as raw:
                with gzip.GzipFile(fileobj=raw) as decompressed:
                    with tarfile.open(fileobj=decompressed, mode="r|") as inner:
                        for member in inner:
                            name = safe_name(member.name)
                            need(name in manifest and name not in observed, "one original tar member")
                            row = {"mode": member.mode}
                            if member.isfile():
                                destination = None
                                if selected(name):
                                    path = selected_root / name
                                    path.parent.mkdir(parents=True, exist_ok=True)
                                    destination = path.open("xb")
                                try:
                                    with inner.extractfile(member) as stream:
                                        record = stream_digest(stream, destination)
                                finally:
                                    if destination is not None:
                                        destination.close()
                                row.update(type="file", **record)
                                need(record["bytes"] == member.size, "entire original member")
                                if selected(name):
                                    (selected_root / name).chmod(member.mode)
                            elif member.isdir():
                                row.update(type="directory")
                            elif member.issym():
                                row.update(type="symlink", target=member.linkname)
                            else:
                                raise ValueError("unrecognized original tar member type " + name)
                            need(row == manifest[name], "whole original bytes/mode/link " + name)
                            observed[name] = row
                            last_tar_payload_end = max(last_tar_payload_end,
                                ((member.offset_data + member.size + 511) // 512) * 512)
                    while decompressed.read(BLOCK):
                        pass
            need(observed == manifest, "complete original archive population")
            # TarFile may buffer past its end blocks. Independently read the entire
            # remaining decompressed suffix so no buffered nonzero tail is ignored.
            with archive.open(BASE) as raw:
                with gzip.GzipFile(fileobj=raw) as decompressed:
                    left = last_tar_payload_end
                    while left:
                        block = decompressed.read(min(BLOCK, left))
                        need(block, "complete tar payload before end blocks")
                        left -= len(block)
                    tar_padding_bytes = 0
                    while True:
                        block = decompressed.read(BLOCK)
                        if not block:
                            break
                        need(not any(block),
                             "only standard zero tar padding follows the last member")
                        tar_padding_bytes += len(block)
            need(tar_padding_bytes >= 1024
                 and (last_tar_payload_end + tar_padding_bytes) % 512 == 0,
                 "complete two tar end blocks and record alignment")
            files = sum(row["type"] == "file" for row in observed.values())
            total = sum(row.get("bytes", 0) for row in observed.values())
            need((len(observed), files, total) == (
                verification["entries"], verification["files"], verification["original_bytes"]),
                "entire original packaging census")
        need((selected_root / "ci-bootstrap/checkout-sha.txt").read_text() == COMMIT + "\n",
             "the one approved first-reference checkout")
        need(stable(selected_root / "ci-bootstrap/workflow.yml")[0]["sha256"] == WORKFLOW_SHA,
             "exact approved workflow")
        numerical = verify_failed_transport(selected_root, manifest, args.run_id)
        after, physical_after = stable(args.artifact)
        need(after == before and physical_after == physical_before,
             "entire official artifact unchanged after all reads")
        result.update(status="PASS_BRANCH252_FAILED_TRANSPORT_ARCHIVE_READBACK",
                      artifact=before, outer_members=outer, original_entries=len(observed),
                      original_files=files, original_bytes=total,
                      all_original_manifest_fields_equal=True,
                      full_ZIP_and_gzip_CRC_EOF=True, source_artifact_physical_unchanged=True,
                      physical_ZIP_EOF_verified=True, full_tar_zero_ending_verified=True,
                      tar_uncompressed_bytes=last_tar_payload_end+tar_padding_bytes,
                      tar_payload_end=last_tar_payload_end,
                      failure=numerical)
        save(args.output / "original-verification.json", verification)
    except BaseException:
        error = traceback.format_exc()
        result["error"] = error
    save(args.output / "report.json", result)
    print(json.dumps({key: result.get(key) for key in ("status", "original_files", "failure", "error")},
                     sort_keys=True), flush=True)
    return 0 if error is None else 1

if __name__ == "__main__":
    raise SystemExit(main())
