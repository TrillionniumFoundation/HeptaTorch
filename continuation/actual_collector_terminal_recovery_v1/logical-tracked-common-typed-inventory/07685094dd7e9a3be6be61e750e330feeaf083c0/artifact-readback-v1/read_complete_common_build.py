#!/usr/bin/env python3
"""Read complete stopped common-build streams and SOURCE reports from one immutable PAX artifact."""
import argparse
import base64
import hashlib
import json
import os
import stat
import sys
import tarfile
import traceback
import urllib.request
from decimal import Decimal
from pathlib import Path, PurePosixPath

TAG = "TYPED_COMMON_READBACK"
CHUNK = 24576

def need(ok, message):
    if not ok:
        raise ValueError("fixed stopped common-build readback: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def same_stat(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def ordinary(path, root):
    path = path.absolute()
    relative = path.relative_to(root)
    cursor = root
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical evidence root")
    for component in relative.parts:
        need(component not in ("", ".", ".."), "ordinary path component")
        cursor /= component
        need(not cursor.is_symlink(), "no evidence symlink traversal")
    need(stat.S_ISREG(path.lstat().st_mode), "ordinary evidence file")
    return path

def whole(path, root, limit):
    path = ordinary(path, root)
    before = path.lstat()
    need(before.st_size <= limit, "complete file within explicit bound")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        need(same_stat(os.fstat(stream.fileno())) == same_stat(before), "whole input opened unchanged")
        raw = stream.read(limit + 1)
        need(len(raw) == before.st_size and not stream.read(1), "whole input length and EOF")
        need(same_stat(os.fstat(stream.fileno())) == same_stat(before), "whole input unchanged while read")
    need(same_stat(path.lstat()) == same_stat(before), "whole input unchanged after read")
    return raw, dict(path=str(path), identity=identity(raw))

def sha_file(path, root, expected_size):
    path = ordinary(path, root)
    before = path.lstat()
    need(before.st_size == expected_size, "complete PAX physical size")
    state, total = hashlib.sha256(), 0
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        need(same_stat(os.fstat(stream.fileno())) == same_stat(before), "complete PAX opened unchanged")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            total += len(block)
        need(same_stat(os.fstat(stream.fileno())) == same_stat(before), "complete PAX unchanged while hashed")
    need(total == expected_size and same_stat(path.lstat()) == same_stat(before), "complete PAX hash reaches exact EOF")
    return dict(bytes=total, sha256=state.hexdigest()), same_stat(before)

def api(suffix):
    token = os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(
        "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch" + suffix,
        headers={"Accept": "application/vnd.github+json", "Authorization": "Bearer " + token,
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-stopped-artifact-readback"})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read((4 << 20) + 1)
    need(len(raw) <= 4 << 20, "complete bounded API response")
    return json.loads(raw)

def frames(role, raw):
    raw.decode("utf-8", "strict")
    count = max(1, (len(raw) + CHUNK - 1) // CHUNK)
    head = dict(role=role, identity=identity(raw), parts=count)
    rows = [TAG + "-COMPLETE " + json.dumps(head, sort_keys=True, separators=(",", ":"))]
    for index in range(count):
        part = raw[index * CHUNK:(index + 1) * CHUNK]
        value = dict(role=role, index=index, bytes=len(part), sha256=hashlib.sha256(part).hexdigest(),
                     base64=base64.b64encode(part).decode("ascii"))
        rows.append(TAG + "-PART " + json.dumps(value, sort_keys=True, separators=(",", ":")))
    return rows

def save(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete diagnostic output write")
    need(path.read_bytes() == raw, "whole diagnostic output readback")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    source_raw, source_fact = whole(args.input, workspace, 1 << 20)
    need(identity(source_raw)["sha256"] == args.input_sha256, "fixed entire input digest")
    I = json.loads(source_raw)
    need(I["schema"] == "heptatorch.stopped-typed-common-readback.input.v1", "fixed reader schema")
    self_raw, self_fact = whole(Path(__file__), workspace, 1 << 20)
    need(identity(self_raw) == {k: I["program"][k] for k in ("blob_sha", "bytes", "sha256")}, "whole actual diagnostic program")
    root = args.artifact_root.absolute()
    output = args.output.absolute()
    root.relative_to(runner)
    output.relative_to(runner)
    need(root.resolve(strict=True) == root and not output.exists() and not output.is_symlink()
         and root not in output.parents and output not in root.parents, "isolated immutable archive and fresh output")
    output.mkdir()
    report = dict(schema="heptatorch.stopped-typed-common-readback.v1", status="STARTED",
        source_input=source_fact, program=self_fact, original_run=I["run"], original_job=I["job"],
        original_head=I["head"], original_failed_run_reclassified=False,
        actual_native=False, actual_Torch=False, native_requests_sent=0,
        full_PyTorch_qualification=False, qualification_granted=False,
        downloaded_ZIP_bytes_locally_rehashed=False, archive_payloads_extracted_to_original_paths=False,
        selected_complete_records=[], complete_original_body_roles=[], retention_errors=[])
    original_control_files, unique_bodies = [], {}
    primary = None
    try:
        run = api("/actions/runs/" + str(I["run"]))
        job = api("/actions/jobs/" + str(I["job"]))
        artifact = api("/actions/artifacts/" + str(I["artifact"]["id"]))
        need(run["head_sha"] == I["head"] and run["path"] == I["workflow_path"]
             and run["status"] == "completed" and run["conclusion"] == "failure"
             and run["run_attempt"] == I["run_attempt"], "exact completed original failed run")
        need(job["run_id"] == I["run"] and job["head_sha"] == I["head"]
             and job["status"] == "completed" and job["conclusion"] == "failure", "exact completed failed native job")
        for key in ("id", "name", "size_in_bytes", "digest"):
            need(artifact[key] == I["artifact"][key], "exact immutable artifact " + key)
        need(artifact["expired"] is False and artifact["workflow_run"]["id"] == I["run"]
             and artifact["workflow_run"]["head_sha"] == I["head"], "same immutable artifact origin")
        report["complete_API_artifact"] = artifact
        report["original_run_state"] = {k: run[k] for k in ("id", "head_sha", "path", "status", "conclusion", "run_attempt")}
        report["original_job_state"] = {k: job[k] for k in ("id", "run_id", "head_sha", "name", "status", "conclusion")}
        targets = list(root.rglob("native-evidence.tar"))
        need(len(targets) == 1 and targets[0].parent.name == I["bundle_directory"], "one fixed original complete PAX bundle")
        tar_path = ordinary(targets[0], root)
        manifest_raw, manifest_fact = whole(tar_path.parent / "manifest.json", root, I["manifest_limit"])
        sums_raw, sums_fact = whole(tar_path.parent / "SHA256SUMS", root, 8192)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == [], "original full archive declaration")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and type(archive["size"]) is int
             and 0 < archive["size"] <= I["archive_limit"], "bounded full archive identity")
        expected_sums = archive["sha256"] + "  native-evidence.tar\n" + identity(manifest_raw)["sha256"] + "  manifest.json\n"
        need(sums_raw == expected_sums.encode("ascii"), "both complete original checksum entries")
        archive_id, archive_stat = sha_file(tar_path, root, archive["size"])
        need(archive_id["sha256"] == archive["sha256"], "all PAX bytes match original whole archive digest")
        original_control_files += [("original-archive-manifest.json", manifest_raw),
                                   ("original-archive-SHA256SUMS.txt", sums_raw)]
        reports = list(root.rglob("archive-report.json"))
        need(len(reports) == 1 and reports[0].parent.name == I["status_directory"], "one original archive readback report")
        archive_report_raw, archive_report_fact = whole(reports[0], root, I["manifest_limit"])
        prior = json.loads(archive_report_raw)
        need(prior["schema"] == "heptatorch.tracked-common.build-complete-archive.v1"
             and prior["status"] == "PASS_COMMON_BUILD_COMPLETE_ORIGINAL_PAX_READBACK_TRANSPORT_ONLY"
             and prior["complete_archive"] == archive
             and prior["complete_readback"]["archive_sha256"] == archive["sha256"],
             "entire original archive result joins manifest and full bytes")
        original_control_files.append(("original-archive-report.json", archive_report_raw))
        report.update(complete_PAX=archive_id, original_manifest=manifest_fact,
                      original_checksum_file=sums_fact, original_archive_readback=archive_report_fact)
        requests = {}
        for request in I["requests"]:
            name = request["member"]
            path = PurePosixPath(name)
            need(not path.is_absolute() and ".." not in path.parts and any(name.startswith(scope + "/") for scope in I["exact_original_scopes"]),
                 "exact original selected scope")
            need(name not in requests, "no duplicate selected path")
            requests[name] = request
        need(len(requests) == 7, "both complete original build streams and all five original indexed SOURCE reports requested")
        rows = manifest["members"]
        need(len({row["path"] for row in rows}) == len(rows), "closed unique whole archive member table")
        found, total = set(), 0
        with tarfile.open(tar_path, mode="r:") as container:
            count = 0
            for n, member in enumerate(container):
                need(n < len(rows), "no extra PAX header")
                row = rows[n]
                need(row["path"] == member.name and row["mode"] == format(member.mode, "04o")
                     and row["uid"] == member.uid and row["gid"] == member.gid
                     and row["mtime_ns"] == int(Decimal(member.pax_headers["mtime"]) * Decimal(1000000000)),
                     "entire original ordered PAX member metadata")
                count += 1
                if member.name not in requests:
                    continue
                need(row["kind"] == "file" and (member.isreg() or member.islnk()), "ordinary selected archive payload")
                if member.islnk():
                    need(row.get("hardlink_to") == member.linkname and member.linkname in {r["path"] for r in rows},
                         "closed original hardlink payload")
                else:
                    need(member.size == row["size"], "selected original member size")
                need(0 <= row["size"] <= I["selected_file_limit"], "complete selected file size bound, including empty original streams")
                with container.extractfile(member) as stream:
                    body = stream.read(I["selected_file_limit"] + 1)
                    need(not stream.read(1), "complete selected payload EOF")
                body.decode("utf-8", "strict")
                fact = identity(body)
                need(fact["bytes"] == row["size"] and fact["sha256"] == row["sha256"], "whole selected payload matches original manifest")
                request = requests[member.name]
                if request["expected_identity"] is not None:
                    need(fact == request["expected_identity"], "previous independently captured whole selected identity")
                total += len(body)
                need(total <= I["selected_total_limit"], "all complete selected files within fixed total bound")
                key = (fact["blob_sha"], fact["bytes"], fact["sha256"])
                if key not in unique_bodies:
                    unique_bodies[key] = ("original-body-" + str(len(unique_bodies)), body)
                body_role = unique_bodies[key][0]
                save(output / (request["role"] + ".raw"), body)
                report["selected_complete_records"].append(dict(role=request["role"], member=member.name,
                    original_member=row, identity=fact, body_role=body_role,
                    whole_original_read_independently=True, complete_file_saved=True))
                found.add(member.name)
        need(count == len(rows) and found == set(requests), "all original headers and all seven selected whole bodies")
        need(same_stat(tar_path.lstat()) == archive_stat, "complete immutable archive unchanged after selected reads")
        report.update(status="PASS_COMPLETE_STOPPED_TYPED_COMMON_READBACK", complete_archive_headers=count,
                      complete_selected_files=7, complete_selected_bytes=total, complete_unique_bodies=len(unique_bodies),
                      complete_original_body_roles=[role for role, _ in unique_bodies.values()])
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_STOPPED_TYPED_COMMON_READBACK"
        report["primary"] = dict(type=type(error).__qualname__, message=str(error),
                                traceback="".join(traceback.format_exception(error)))
    finally:
        try:
            after_input, after_input_fact = whole(args.input, workspace, 1 << 20)
            after_self, after_self_fact = whole(Path(__file__), workspace, 1 << 20)
            need(after_input == source_raw and after_self == self_raw, "entire fixed diagnostic sources unchanged")
            report["complete_fixed_inputs_unchanged"] = True
            report["complete_fixed_inputs_after"] = [after_input_fact, after_self_fact]
        except BaseException as error:
            report["complete_fixed_inputs_unchanged"] = False
            report["retention_errors"].append(dict(type=type(error).__qualname__, message=str(error)))
        for filename, body in original_control_files:
            try:
                save(output / filename, body)
            except BaseException as error:
                report["retention_errors"].append(dict(path=filename, type=type(error).__qualname__, message=str(error)))
    if report["retention_errors"]:
        report["status"] = "FAIL_COMPLETE_STOPPED_TYPED_COMMON_READBACK"
        if primary is None:
            primary = ValueError("complete diagnostic retention failed")
    report["console_budget_bytes"] = I["console_limit"]
    report["complete_console_payloads"] = True
    report_raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    lines = []
    for role, body in unique_bodies.values():
        lines.extend(frames(role, body))
    for filename, body in original_control_files:
        if filename == "original-archive-report.json":
            lines.extend(frames("complete-original-archive-report", body))
    lines.extend(frames("complete-typed-common-readback", report_raw))
    if sum(len(line.encode("utf-8")) + 1 for line in lines) > I["console_limit"]:
        report["status"] = "FAIL_COMPLETE_STOPPED_TYPED_COMMON_READBACK"
        report["complete_console_payloads"] = False
        report["console_error"] = "whole selected files retained in artifact; complete frame budget exceeded"
        primary = primary or ValueError(report["console_error"])
        report_raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
        lines = frames("complete-typed-common-readback", report_raw)
        need(sum(len(line.encode("utf-8")) + 1 for line in lines) <= I["console_limit"], "complete diagnostic fits fixed budget")
    save(output / "readback.json", report_raw)
    for line in lines:
        print(line, flush=True)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
