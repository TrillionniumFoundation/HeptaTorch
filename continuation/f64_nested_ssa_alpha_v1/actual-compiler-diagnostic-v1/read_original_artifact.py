#!/usr/bin/env python3
"""Recover exact reports and streams from one existing failed Actions artifact."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

MARKER = "HEPTATORCH_ORIGINAL_COMPILER_ARTIFACT_V1 "
PART_BYTES = 32768
MAX_METADATA = 4 << 20
MAX_MEMBER = 16 << 20
MAX_SELECTED_TOTAL = 64 << 20
MAX_ENTRIES = 200000
MAX_ARCHIVE = 6 << 30


def need(ok, label):
    if not ok:
        raise AssertionError("original compiler artifact: " + label)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def emit(role, raw, member=None):
    whole = identity(raw)
    count = max(1, (len(raw) + PART_BYTES - 1) // PART_BYTES)
    def line(value):
        print(MARKER + json.dumps(value, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=True, allow_nan=False), flush=True)
    line(dict(event="BEGIN", role=role, original_member=member, identity=whole,
              part_count=count, part_bytes_bound=PART_BYTES))
    for ordinal in range(count):
        offset = ordinal * PART_BYTES
        piece = raw[offset:offset + PART_BYTES]
        line(dict(event="PART", role=role, ordinal=ordinal, offset_bytes=offset,
                  identity=identity(piece), base64=base64.b64encode(piece).decode("ascii")))
    line(dict(event="END", role=role, original_member=member, identity=whole,
              part_count=count, complete_bytes=len(raw)))


def save(output, relative, raw):
    parts = PurePosixPath(relative).parts
    need(parts and not relative.startswith("/") and "\\" not in relative
         and all(part not in ("", ".", "..") for part in parts)
         and "/".join(parts) == relative, "fixed output relative path")
    destination = output.joinpath(*parts)
    destination.parent.mkdir(parents=True, exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent,
         "no output parent symlink")
    with destination.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(destination.read_bytes() == raw, "complete saved file readback")
    return dict(path=relative, identity=identity(raw))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


def api_read(opener, path, token):
    need(path.startswith("/repos/TrillionniumFoundation/HeptaTorch/actions/"),
         "one fixed repository Actions API")
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        with opener.open(request, timeout=60) as response:
            need(response.status == 200, "Actions metadata HTTP200")
            raw = response.read(MAX_METADATA + 1)
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Actions metadata transport: " + type(error).__name__) from None
    need(len(raw) <= MAX_METADATA, "complete bounded Actions metadata")
    return raw, decode(raw)


def artifact_location(opener, path, token):
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        response = opener.open(request, timeout=60)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "artifact download redirect")
        location = error.headers.get("Location")
        error.close()
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact redirect transport: " + type(error).__name__) from None
    else:
        response.close()
        raise AssertionError("original artifact API did not redirect")
    need(type(location) is str, "artifact redirect has one URL")
    parsed = urllib.parse.urlsplit(location)
    host = parsed.hostname or ""
    need(parsed.scheme == "https" and parsed.port in (None, 443)
         and parsed.username is None and parsed.password is None
         and (host.endswith(".blob.core.windows.net")
              or host.endswith(".actions.githubusercontent.com")
              or host.endswith(".githubusercontent.com")
              or host.endswith(".amazonaws.com")),
         "HTTPS GitHub artifact storage host")
    return location


def download_archive(location, destination, expected):
    need(type(expected["bytes"]) is int and 0 < expected["bytes"] <= MAX_ARCHIVE,
         "exact original ZIP size in bounded disk budget")
    need(shutil.disk_usage(destination.parent).free > expected["bytes"] + (256 << 20),
         "enough disk for one original ZIP and bounded selected files")
    # This request intentionally carries no GitHub Authorization header.
    request = urllib.request.Request(location,
        headers={"Accept-Encoding": "identity",
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    opener = urllib.request.build_opener(NoRedirect())
    sha256 = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0")
    count = 0
    deadline = time.monotonic() + 1200
    try:
        with opener.open(request, timeout=60) as response, destination.open("xb") as stream:
            need(response.status == 200
                 and response.headers.get("Content-Encoding", "identity") == "identity",
                 "whole unencoded ZIP response")
            declared = response.headers.get("Content-Length")
            need(declared is None or int(declared) == expected["bytes"],
                 "original ZIP declared content length")
            while True:
                need(time.monotonic() < deadline, "bounded original ZIP download deadline")
                block = response.read(1 << 20)
                if not block:
                    break
                count += len(block)
                need(count <= expected["bytes"], "no ZIP bytes beyond original exact size")
                stream.write(block)
                sha256.update(block)
                git.update(block)
            stream.flush()
            os.fsync(stream.fileno())
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact ZIP transport: " + type(error).__name__) from None
    result = dict(bytes=count, sha256=sha256.hexdigest(), blob_sha=git.hexdigest())
    need(count == expected["bytes"] and result["sha256"] == expected["sha256"],
         "complete original ZIP size and full SHA256")
    need(destination.stat().st_size == count, "whole original ZIP disk size")
    return result


def selected_member(archive, name, output, role, report):
    need(type(name) is str and "\0" not in name and "\\" not in name,
         "plain original ZIP member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts
         and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical original ZIP member path")
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    need(len(matches) == 1, "one exact original member " + role)
    entry = matches[0]
    mode = entry.external_attr >> 16
    need(not entry.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
         and not entry.flag_bits & 1
         and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
         and type(entry.file_size) is int and 0 <= entry.file_size <= MAX_MEMBER
         and 0 <= entry.compress_size <= MAX_MEMBER,
         "bounded unencrypted regular original member " + role)
    need(report["selected_bytes"] + entry.file_size <= MAX_SELECTED_TOTAL,
         "complete selected-member byte budget")
    with archive.open(entry, "r") as stream:
        raw = stream.read(MAX_MEMBER + 1)
        need(stream.read(1) == b"", "complete member EOF")
    need(len(raw) == entry.file_size, "complete original member size")
    # ZipFile verifies the selected member CRC while consuming its complete bytes.
    fact = save(output, "members/" + role, raw)
    row = dict(role=role, original_member=name, complete_file=fact,
               ZIP_CRC32=entry.CRC, compressed_bytes=entry.compress_size,
               selected_member_CRC_verified=True)
    report["members"].append(row)
    report["selected_bytes"] += len(raw)
    emit(role, raw, name)
    return raw, fact["identity"]


def bind_identity(actual, expected, label):
    need(type(expected) is dict, label + " expected identity object")
    need(all(type(expected.get(key)) is type(actual[key])
             and expected[key] == actual[key]
             for key in ("bytes", "sha256", "blob_sha")), label)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and not sys.flags.optimize, "CPython3.12 without optimization")
    raw = args.input.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.original-nested-compiler-artifact-input.v1"
         and I["repository"] == "TrillionniumFoundation/HeptaTorch"
         and I["run_id"] == 51089711355 and I["job_id"] == 157756201782
         and I["artifact"]["id"] == 17565945364
         and I["original_head"] == "c4e96f8d22cc426bc1f7936309caedce08328a35",
         "one exact original failed run, job, artifact and head")
    output = args.output.absolute()
    archive_path = args.archive.absolute()
    need(output.resolve() == output and not output.exists()
         and archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and output != archive_path,
         "fresh separate diagnostic output and original ZIP")
    output.mkdir()
    report = dict(schema="heptatorch.original-nested-compiler-artifact-readback.v1",
                  status="ENTERED", fixed_input=identity(raw), original_head=I["original_head"],
                  original_run_id=I["run_id"], original_job_id=I["job_id"],
                  original_artifact_id=I["artifact"]["id"], members=[], metadata=[],
                  selected_bytes=0, error=None, archive_identity=None,
                  reran_compiler=False, reran_native_experiment=False,
                  changed_original_output=False, native_qualification_granted=False)
    try:
        token = os.environ.get("GH_TOKEN")
        need(type(token) is str and token != "", "Actions read credential present")
        opener = urllib.request.build_opener(NoRedirect())
        base = "/repos/TrillionniumFoundation/HeptaTorch/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/" + str(I["run_id"])),
                               ("job", "jobs/" + str(I["job_id"])),
                               ("artifact", "artifacts/" + str(I["artifact"]["id"]))):
            body, value = api_read(opener, base + endpoint, token)
            fact = save(output, "metadata/" + role + ".json", body)
            report["metadata"].append(dict(role=role, complete_file=fact))
            metadata[role] = value
            emit("metadata-" + role + ".json", body)
        run, job, artifact = metadata["run"], metadata["job"], metadata["artifact"]
        need(run["id"] == I["run_id"] and run["run_attempt"] == 1
             and run["head_sha"] == I["original_head"] and run["path"] == I["workflow_path"]
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "original terminal run identity and failure")
        need(job["id"] == I["job_id"] and job["run_id"] == I["run_id"]
             and job["head_sha"] == I["original_head"]
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "original terminal job identity and failure")
        need(artifact["id"] == I["artifact"]["id"] and artifact["name"] == I["artifact"]["name"]
             and artifact["size_in_bytes"] == I["artifact"]["bytes"]
             and artifact["digest"] == "sha256:" + I["artifact"]["sha256"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == I["run_id"]
             and artifact["workflow_run"]["head_sha"] == I["original_head"],
             "actual original artifact metadata and complete ZIP digest")
        location = artifact_location(opener, base + "artifacts/" + str(I["artifact"]["id"]) + "/zip", token)
        os.environ.pop("GH_TOKEN", None)
        token = None
        report["archive_identity"] = download_archive(location, archive_path, I["artifact"])
        location = None
        emit("complete-ZIP-identity.json", json_bytes(report["archive_identity"]))
        with zipfile.ZipFile(archive_path, mode="r", allowZip64=True) as archive:
            need(0 < len(archive.infolist()) <= MAX_ENTRIES, "bounded original ZIP directory")
            report["archive_entry_count"] = len(archive.infolist())
            prefix = I["member_prefix"]
            gate_raw, gate_id = selected_member(archive, prefix + "nested-build-gate/report.json",
                                               output, "gate-report.json", report)
            bind_identity(gate_id, I["terminal_gate_report"], "exact terminal-published original gate report")
            gate = decode(gate_raw)
            need(gate["schema"] == "heptatorch.nested-sub.complete-supervised-phase.v1"
                 and gate["phase"] == "build" and gate["status"] == "FAIL_NESTED_SUB_SUPERVISED_BUILD"
                 and gate["fixture_sha256"] == I["original_fixture"]["sha256"]
                 and gate["actual_native"] is False and gate["actual_Torch"] is False,
                 "original build failure scope preserved")
            bind_identity(gate["complete_fixture_identity"]["identity"], I["original_fixture"],
                          "original complete fixture pinned by original gate")
            child_raw, child_id = selected_member(archive, prefix + "nested-build/result.json",
                                                 output, "build-result.json", report)
            bind_identity(child_id, gate["complete_child_report"]["fact"]["identity"],
                          "whole child report equals original gate saved identity")
            need(decode(child_raw) == gate["complete_child_report"]["value"],
                 "whole original child report unchanged")
            label = I["failed_unit_name"]
            candidates = []
            present = set(entry.filename for entry in archive.infolist())
            report["original_cold_reports"] = []
            for side in ("a", "b"):
                member = prefix + "nested-build/cold/" + side + "/build.json"
                if member not in present:
                    report["original_cold_reports"].append(dict(side=side, created=False))
                    continue
                cold_raw, cold_id = selected_member(archive, member, output,
                                                    "cold-" + side + "-build.json", report)
                value = decode(cold_raw)
                need(value["schema"] == "heptatorch.complete-runtime-build.v1"
                     and value["runtime_qualified"] is False, "original cold compiler report scope")
                report["original_cold_reports"].append(
                    dict(side=side, created=True, status=value["status"], identity=cold_id))
                for row in value["processes"]:
                    if (row.get("name") == label and row.get("started") is True
                            and row.get("stdout_EOF") is True and row.get("stderr_EOF") is True
                            and (row.get("exit_code") != 0 or row.get("stderr_bytes") != 0)):
                        candidates.append((side, value, row))
            need(len(candidates) == 1, "one exact failed unit process among original cold a and b")
            side, cold, failed = candidates[0]
            need(cold["status"] == "FAIL", "original selected cold compiler report remains failed")
            report["original_failed_cold_side"] = side
            failed_prefix = prefix + "nested-build/cold/" + side + "/"
            source_raw, source_id = selected_member(archive, failed_prefix + label + ".hepta",
                                                   output, "original-failed-unit.hepta", report)
            bind_identity(source_id, I["original_failed_source"], "whole original compiler source")
            need(failed["input_bytes"] == len(source_raw)
                 and failed["input_sha256"] == source_id["sha256"], "original process input equals whole source")
            for stream, suffix in (("stdout", ".o"), ("stderr", ".stderr")):
                body, fact = selected_member(archive, failed_prefix + label + suffix,
                                              output, "compiler-" + stream + ".bin", report)
                need(len(body) == failed[stream + "_bytes"]
                     and fact["sha256"] == failed[stream + "_sha256"],
                     "entire original compiler " + stream)
            terminal = gate["complete_supervised_terminal"]
            for role, suffix in (("runner.json", "runner.json"),
                                 ("runner.stdout", "runner.stdout"), ("runner.stderr", "runner.stderr")):
                body, fact = selected_member(archive, prefix + "nested-build-gate/process/" + suffix,
                                            output, role, report)
                if role == "runner.json":
                    bind_identity(fact, terminal["complete_original_receipt_fact"]["identity"],
                                  "whole original outer runner receipt identity")
                    need(decode(body) == terminal["complete_original_receipt"],
                         "whole original runner receipt equal")
                else:
                    stream = role.split(".")[1]
                    bind_identity(fact, terminal["complete_streams"][stream]["identity"],
                                  "whole original outer runner " + stream)
            report["complete_failed_compiler_process"] = failed
            report["original_successfully_compiled_units"] = cold["units"]
            report["status"] = "COMPLETE_ORIGINAL_COMPILER_FAILURE_RECOVERED_ONLY"
    except BaseException:
        report["status"] = "FAIL_ORIGINAL_ARTIFACT_DIAGNOSTIC"
        report["error"] = traceback.format_exc()
        raise
    finally:
        os.environ.pop("GH_TOKEN", None)
        report_raw = json_bytes(report)
        save(output, "complete-diagnostic-report.json", report_raw)
        emit("complete-diagnostic-report.json", report_raw)


if __name__ == "__main__":
    main()
