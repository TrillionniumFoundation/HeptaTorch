#!/usr/bin/env python3
"""Read one already-failed Oracle artifact; never rerun its computation."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tarfile
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN_ID = 50982854464
RUN_ATTEMPT = 1
HEAD = "e1efbc78174d26d1e406beb2001d0662e050c895"
WORKFLOW = ".github/workflows/hia-f64-binary-deep-saved-reference.yml"
ARTIFACT_ID = 17515444438
ARTIFACT_NAME = "fixed-torch-deep-saved-reference-50982854464-1"
ZIP_BYTES = 3337275021
ZIP_SHA256 = "7c1822e6345d81b60421a7dca5131fbadee7f42b75842fc063b76acc757b3d80"
TAR_SHA256 = "a08ec106b7a7aeca22df3140cf6b261b3af0fcd62869e88c8517d54b2f796114"
MEMBERS = 50795
PAYLOAD_BYTES = 3227027429
SCOPE = "hia-binary-deep-saved-reference-50982854464-1"
ARCHIVE_SCOPE = "hia-binary-deep-saved-reference-archive-50982854464-1"
ORIGINAL_RUNNER_TEMP = "/home/runner/work/_temp"
ORIGINAL_WORKSPACE = "/home/runner/work/HeptaTorch/HeptaTorch"
ORIGINAL_CONTRACT = dict(bytes=8366, sha256="8630e636a30e1f816228ccb70eec9b09096b5ee1785e8798a820103188a18284")
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
UPDATES = {"ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
BLOCK = 1 << 20
API = "https://api.github.com/repos/" + REPOSITORY
SELECTED = {
    "reference-inputs.json": "actual/reference/private-reference-custody/reference-inputs.json",
    "worker-report.json": "actual/reference/report.json",
    "intent.json": "actual/execution/intent.json",
    "runner.json": "actual/execution/runner.json",
    "process.json": "actual/execution/process.json",
    "runner.stdout": "actual/execution/runner.stdout",
    "runner.stderr": "actual/execution/runner.stderr",
    "driver-report.json": "actual/report.json",
    "archive-source-custody.json": "archive-source-custody.json",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pair(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def object_pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "duplicate JSON object field")
            value[key] = item
        return value
    def invalid(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs, parse_constant=invalid)


def error(exc):
    return dict(type=type(exc).__name__, message=str(exc),
                complete_traceback="".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))


def relative(value):
    path = PurePosixPath(value)
    need(type(value) is str and value and "\x00" not in value
         and not path.is_absolute() and str(path) == value
         and all(part not in (".", "..") for part in path.parts),
         "canonical original archive member path")
    return path


def write_raw(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete recovered file readback")
    return pair(raw)


def stream_copy(source, destination, maximum, expected=None):
    digest = hashlib.sha256()
    size = 0
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as target:
        while True:
            block = source.read(BLOCK)
            if not block:
                break
            size += len(block)
            need(size <= maximum, "bounded complete transport length")
            digest.update(block)
            target.write(block)
        target.flush()
        os.fsync(target.fileno())
    result = dict(bytes=size, sha256=digest.hexdigest())
    if expected is not None:
        need(result == expected, "entire transport identity")
    return result


def file_pair(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(BLOCK)
            if not block:
                break
            digest.update(block)
            size += len(block)
    return dict(bytes=size, sha256=digest.hexdigest())


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


def api_raw(suffix, token):
    request = urllib.request.Request(API + suffix, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "heptatorch-fixed-oracle-artifact-recovery"})
    with urllib.request.build_opener(NoRedirect).open(request, timeout=60) as response:
        need(response.status == 200, "successful exact GitHub metadata read")
        raw = response.read((4 << 20) + 1)
        need(len(raw) <= (4 << 20), "bounded complete GitHub metadata")
    return raw


def download(token, destination):
    request = urllib.request.Request(API + "/actions/artifacts/" + str(ARTIFACT_ID) + "/zip",
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "User-Agent": "heptatorch-fixed-oracle-artifact-recovery"})
    try:
        response = urllib.request.build_opener(NoRedirect).open(request, timeout=60)
    except urllib.error.HTTPError as exc:
        if exc.code != 302:
            raise
        location = exc.headers["Location"]
        exc.close()
    else:
        response.close()
        raise ValueError("expected one explicit GitHub artifact redirect")
    parsed = urllib.parse.urlsplit(location)
    need(parsed.scheme == "https" and parsed.hostname and parsed.username is None
         and parsed.password is None and not parsed.fragment,
         "HTTPS artifact redirect without embedded credentials")
    # The API token is not forwarded to the signed storage URL or recorded.
    storage = urllib.request.Request(location, headers={
        "User-Agent": "heptatorch-fixed-oracle-artifact-recovery"})
    with urllib.request.urlopen(storage, timeout=60) as response:
        need(response.status == 200, "successful exact artifact read")
        result = stream_copy(response, destination, ZIP_BYTES,
                             dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256))
    return result


def recover_zip(zip_path, work, recovered, report):
    with zipfile.ZipFile(zip_path, "r") as archive:
        members = archive.infolist()
        names = [row.filename for row in members]
        need(len(names) == len(set(names)) == 7, "original exact seven ZIP files")
        archive_names = {ARCHIVE_SCOPE + "/" + name
                         for name in ("native-evidence.tar", "manifest.json", "SHA256SUMS")}
        extra_names = {SCOPE + "/" + name for name in
                       ("actual/report.json", "oracle-driver.console", "archive-source-custody.json")}
        source_names = set(names) - archive_names - extra_names
        need(len(source_names) == 1 and
             next(iter(source_names)).startswith(SCOPE + "/SOURCE/")
             and set(names) == archive_names | extra_names | source_names,
             "original least-common-ancestor ZIP member layout")
        records = []
        tar_path = work / "native-evidence.tar"
        for row in members:
            relative(row.filename)
            need(not row.is_dir() and not (row.flag_bits & 1)
                 and row.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                 and not stat.S_ISLNK(row.external_attr >> 16),
                 "original unencrypted ordinary ZIP payload with supported lossless method")
            need(type(row.file_size) is int and row.file_size >= 0
                 and row.file_size <= ZIP_BYTES, "bounded original ZIP member")
            if row.filename == ARCHIVE_SCOPE + "/native-evidence.tar":
                destination = tar_path
            else:
                destination = recovered / "zip-members" / row.filename
            with archive.open(row, "r") as stream:
                identity = stream_copy(stream, destination, row.file_size)
            need(identity["bytes"] == row.file_size, "entire original ZIP member and CRC")
            records.append(dict(path=row.filename, identity=identity,
                                crc32=format(row.CRC, "08x"), compression_method=row.compress_type))
        report["complete_zip_members"] = records
    manifest_path = recovered / "zip-members" / ARCHIVE_SCOPE / "manifest.json"
    manifest_raw = manifest_path.read_bytes()
    manifest = decode(manifest_raw)
    checksums = (recovered / "zip-members" / ARCHIVE_SCOPE / "SHA256SUMS").read_bytes()
    need(checksums == (TAR_SHA256 + "  native-evidence.tar\n" +
                       pair(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
         "original complete SHA256SUMS covers exact manifest and PAX bytes")
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only"
         and manifest["source_roots"] == {
             "runner-temp": ORIGINAL_RUNNER_TEMP, "workspace": ORIGINAL_WORKSPACE}
         and manifest["missing_inputs"] == [],
         "original PAX manifest identity, real roots and complete selections")
    tar_identity = file_pair(tar_path)
    need(tar_identity["sha256"] == TAR_SHA256
         and manifest["archive"] == dict(path="native-evidence.tar",
                                         size=tar_identity["bytes"], sha256=TAR_SHA256),
         "complete PAX identity, no rewritten manifest")
    report["original_manifest_identity"] = pair(manifest_raw)
    report["original_archive_identity"] = tar_identity
    return tar_path, manifest


def verify_pax(tar_path, manifest, recovered, report):
    sequence = manifest["members"]
    need(type(sequence) is list and len(sequence) == MEMBERS, "complete original PAX population")
    selected = {"runner-temp/" + SCOPE + "/" + name: label for label, name in SELECTED.items()}
    contract_member = "workspace/tools/f64_binary_dag_retained_saved_reference_v1/contract.json"
    selected[contract_member] = "original-contract.json"
    seen, selected_rows, payload_bytes = {}, {}, 0
    with tarfile.open(tar_path, "r:") as archive:
        for index, member in enumerate(archive):
            need(index < len(sequence), "no extra PAX member")
            row = sequence[index]
            relative(member.name)
            need(member.name not in seen and row["path"] == member.name
                 and row["mode"] == format(member.mode, "04o")
                 and row["uid"] == member.uid and row["gid"] == member.gid
                 and type(row["mtime_ns"]) is int
                 and row["mtime_ns"] == int(Decimal(member.pax_headers["mtime"]) * Decimal(1000000000)),
                 "complete PAX name/order/mode/ownership/nanosecond timestamp")
            if member.isreg():
                need(row["kind"] == "file" and member.size == row["size"]
                     and "hardlink_to" not in row, "original regular PAX member")
                digest, size = hashlib.sha256(), 0
                with archive.extractfile(member) as stream:
                    selected_file = None
                    try:
                        if member.name in selected:
                            path = recovered / "selected" / selected[member.name]
                            path.parent.mkdir(parents=True, exist_ok=True)
                            selected_file = path.open("xb")
                        while True:
                            block = stream.read(BLOCK)
                            if not block:
                                break
                            digest.update(block)
                            size += len(block)
                            need(size <= row["size"], "bounded complete PAX payload")
                            if selected_file is not None:
                                selected_file.write(block)
                        if selected_file is not None:
                            selected_file.flush()
                            os.fsync(selected_file.fileno())
                    finally:
                        if selected_file is not None:
                            selected_file.close()
                need(size == row["size"] and digest.hexdigest() == row["sha256"],
                     "every whole PAX payload matches the original manifest")
                payload_bytes += size
            elif member.isdir():
                need(row["kind"] == "directory" and member.size == 0,
                     "original PAX directory")
            elif member.issym():
                need(row["kind"] == "symlink" and member.size == 0
                     and row["target"] == member.linkname
                     and row["target_sha256"] == hashlib.sha256(os.fsencode(member.linkname)).hexdigest(),
                     "original PAX symlink target, never followed")
            elif member.islnk():
                need(row["kind"] == "file" and member.size == 0
                     and row["hardlink_to"] == member.linkname and member.linkname in seen
                     and all(row[key] == seen[member.linkname][key] for key in ("size", "sha256")),
                     "original PAX hardlink to an already verified whole payload")
                if member.name in selected:
                    with archive.extractfile(member) as stream:
                        stream_copy(stream, recovered / "selected" / selected[member.name],
                                    row["size"], dict(bytes=row["size"], sha256=row["sha256"]))
            else:
                raise ValueError("unsupported original PAX member")
            seen[member.name] = row
            if member.name in selected:
                need(row["kind"] == "file", "selected original evidence is a file")
                path = recovered / "selected" / selected[member.name]
                need(file_pair(path) == dict(bytes=row["size"], sha256=row["sha256"]),
                     "whole selected evidence readback")
                selected_rows[selected[member.name]] = row
    need(len(seen) == len(sequence) == MEMBERS and payload_bytes == PAYLOAD_BYTES,
         "all original PAX members and payload bytes verified")
    need(set(selected_rows) == set(selected.values()), "all requested original evidence recovered")
    contract_raw = (recovered / "selected/original-contract.json").read_bytes()
    need(pair(contract_raw) == ORIGINAL_CONTRACT, "exact original immutable Oracle declaration")
    contract = decode(contract_raw)
    requested = ["runner-temp/" + SCOPE, "workspace/.fixed-torch-basis/build",
                 contract_member, "workspace/" + WORKFLOW]
    need(len(contract["basis_files"]) == 19 and len(contract["production_files"]) == 5,
         "original complete source census")
    for field, prefix in (("basis_files", "workspace/.fixed-torch-basis/"),
                          ("production_files", "workspace/")):
        for pin in contract[field]:
            name = prefix + pin["path"]
            relative(name)
            requested.append(name)
            row = seen[name]
            need(row["kind"] == "file" and row["size"] == pin["bytes"]
                 and row["sha256"] == pin["sha256"], "all original whole bound source members")
    need(manifest["requested_inputs"] == requested, "exact original complete requested source roots")
    report["complete_selected_members"] = selected_rows
    report["whole_archive_verified"] = True
    report["verified_members"] = len(seen)
    report["verified_payload_bytes"] = payload_bytes
    return contract


def observations(recovered, contract):
    def read(name):
        raw = (recovered / "selected" / name).read_bytes()
        need(len(raw) <= (16 << 20), "bounded complete diagnostic JSON, never truncated")
        return decode(raw)
    receipt = read("reference-inputs.json")
    worker = read("worker-report.json")
    intent = read("intent.json")
    runner = read("runner.json")
    process = read("process.json")
    custody = read("archive-source-custody.json")
    need(receipt["schema"] == "heptatorch.rng-consumer.reference-inputs.v2"
         and worker["schema"] == "heptatorch.f64-binary-deep-saved.reference-worker.v1"
         and worker["status"] == "FAIL" and worker["contract"] == ORIGINAL_CONTRACT
         and worker["native_executed"] is False and worker["HIA_qualification_granted"] is False,
         "original failed worker and original recorded process")
    need(intent["environment"] == BASE_ENV
         and contract["process_contract"]["initial_environment"] == BASE_ENV
         and contract["process_contract"]["declared_child_updates"] == UPDATES,
         "exact original launch and declared update maps")
    actual = receipt["actual_process"]
    expected_environment = dict(BASE_ENV, **UPDATES)
    actual_environment = actual["environment"]
    need(type(actual_environment) is dict, "complete original process environment map")
    differences = [dict(key=key, actual_present=key in actual_environment,
                        expected_present=key in expected_environment,
                        actual=actual_environment.get(key), expected=expected_environment.get(key))
                   for key in sorted(set(actual_environment) | set(expected_environment))
                   if (key in actual_environment) != (key in expected_environment)
                   or actual_environment.get(key) != expected_environment.get(key)]
    return dict(
        complete_reference_inputs=receipt,
        complete_worker_report=worker,
        complete_launch_intent=intent,
        complete_runner_receipt=runner,
        complete_supervisor_return=process,
        complete_archive_source_custody=custody,
        complete_recorded_actual_process=actual,
        exact_expected_environment_from_original_launch_and_declared_updates=expected_environment,
        exact_environment_differences=differences,
        recorded_argv_equals_launch=(actual["argv"] == intent["argv"]),
        recorded_cwd_equals_launch=(actual["cwd"] == intent["cwd"]),
        original_initial_process_snapshot_available=False,
        original_post_receipt_process_snapshot_available=False,
        absence_reason="The unchanged failing begin() did not serialize either of these two in-memory snapshots.",
        original_failed_compound_predicate_reclassified=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical recovery output")
    output.mkdir(parents=True)
    work, recovered = output / "work", output / "recovered"
    work.mkdir()
    recovered.mkdir()
    report = dict(schema="heptatorch.fixed-oracle.original-artifact-recovery.v1", status="FAIL",
                  original_repository=REPOSITORY, original_run_id=RUN_ID,
                  original_run_attempt=RUN_ATTEMPT, original_head=HEAD,
                  original_artifact_id=ARTIFACT_ID, original_artifact_name=ARTIFACT_NAME,
                  required_zip=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256),
                  qualification="transport-only", original_run_restarted=False,
                  Torch_executed=False, native_executed=False, HIA_qualification_granted=False,
                  complete_secondary_failures=[])
    primary = None
    try:
        token = os.environ.get("GITHUB_TOKEN", "")
        need(bool(token) and os.environ.get("GITHUB_REPOSITORY") == REPOSITORY,
             "same repository read-only Actions token")
        need(shutil.disk_usage(work).free >= 2 * ZIP_BYTES + (1 << 30),
             "space for one exact ZIP and original PAX without deleting other evidence")
        run_raw = api_raw("/actions/runs/" + str(RUN_ID), token)
        run = decode(run_raw)
        write_raw(recovered / "original-run-metadata.json", run_raw)
        need(run["id"] == RUN_ID and run["run_attempt"] == RUN_ATTEMPT
             and run["head_sha"] == HEAD and run["path"] == WORKFLOW
             and run["repository"]["full_name"] == REPOSITORY
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "exact original completed failed Oracle run")
        artifact_raw = api_raw("/actions/artifacts/" + str(ARTIFACT_ID), token)
        artifact = decode(artifact_raw)
        write_raw(recovered / "original-artifact-metadata.json", artifact_raw)
        need(artifact["id"] == ARTIFACT_ID and artifact["name"] == ARTIFACT_NAME
             and artifact["size_in_bytes"] == ZIP_BYTES and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == RUN_ID
             and artifact["workflow_run"]["head_sha"] == HEAD,
             "exact original same-run artifact identity")
        if artifact.get("digest") is not None:
            need(artifact["digest"] == "sha256:" + ZIP_SHA256, "original service ZIP digest")
        zip_path = work / "original-artifact.zip"
        report["actual_zip_identity"] = download(token, zip_path)
        del token
        tar_path, manifest = recover_zip(zip_path, work, recovered, report)
        contract = verify_pax(tar_path, manifest, recovered, report)
        details = observations(recovered, contract)
        report["complete_process_diagnostics"] = details
        write_raw(recovered / "complete-process-diagnostics.json", encode(details))
        report["status"] = "RECOVERED_COMPLETE_ORIGINAL_FAILED_ARTIFACT_ONLY"
    except BaseException as exc:
        primary = exc
        report["complete_primary_failure"] = error(exc)
    finally:
        try:
            write_raw(recovered / "recovery-report.json", encode(report))
        except BaseException as exc:
            report["complete_secondary_failures"].append(
                dict(stage="save-complete-recovery-report", error=error(exc)))
            if primary is None:
                primary = exc
        # Exact process dictionaries and original primary/secondary errors are
        # visible. All selected raw files and the whole manifest are uploaded.
        print(encode(report).decode("utf-8"), flush=True)
        if primary is not None:
            raise primary.with_traceback(primary.__traceback__)


if __name__ == "__main__":
    main()
