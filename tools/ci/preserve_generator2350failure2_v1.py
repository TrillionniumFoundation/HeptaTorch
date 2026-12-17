#!/usr/bin/env python3
"""Preserve the complete second failed Generator1312350 CI ZIP as exact120MiB parts."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
ORIGINAL_COMMIT = "9f5a1cf27d05f90f580416ab9e48494408e790e7"
PART_BYTES = 120 << 20
DATASETS = {"generator2350failure2":{"run_id":49769946422,"job_id":153325908370,"artifact_id":16985923400,"artifact_name":"hia-generator131-default2350-complete-49769946422-1","bytes":3613863543,"sha256":"63da8a1f2e1b9967b808f466b6d5f7fa955d1d24bccd62073a1227ae5135c9bc","parts":29}}


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(path):
    digest, count = hashlib.sha256(), 0
    with Path(path).open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            count += len(block)
    return dict(bytes=count, sha256=digest.hexdigest())


def api_json(suffix, token):
    request = urllib.request.Request("https://api.github.com/repos/" + REPOSITORY + suffix,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-original-ci-preservation"})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read(4 << 20)
        need(not response.read(1), "bounded complete GitHub metadata document")
    return json.loads(raw), raw


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        return None


def download_artifact(artifact, target, expected, token):
    endpoint = "https://api.github.com/repos/" + REPOSITORY + "/actions/artifacts/" + str(artifact) + "/zip"
    request = urllib.request.Request(endpoint, headers={"Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-original-ci-preservation"})
    try:
        response = urllib.request.build_opener(NoRedirect()).open(request, timeout=60)
        transport = "direct-official-response"
    except urllib.error.HTTPError as redirect:
        need(redirect.code in (301, 302, 303, 307, 308), "official artifact redirect")
        location = redirect.headers.get("Location")
        parsed = urllib.parse.urlsplit(location or "")
        need(parsed.scheme == "https" and parsed.hostname, "HTTPS artifact object location")
        # The GitHub credential is never forwarded to the redirected object host.
        response = urllib.request.urlopen(urllib.request.Request(location), timeout=60)
        transport = "official-redirect-without-credential-forwarding"
    digest, count = hashlib.sha256(), 0
    with response, target.open("xb") as stream:
        while block := response.read(1 << 20):
            count += len(block)
            need(count <= expected["bytes"], "exact original archive byte bound")
            digest.update(block)
            stream.write(block)
    need(dict(bytes=count, sha256=digest.hexdigest()) == {k: expected[k] for k in ("bytes", "sha256")},
         "whole original archive matches both official size and SHA256")
    return dict(transport=transport, bytes=count, sha256=digest.hexdigest())


def read_members(archive_path, ledger_path):
    count, expanded = 0, 0
    with zipfile.ZipFile(archive_path) as archive, gzip.open(ledger_path, "xb") as ledger:
        infos = archive.infolist()
        need(len({item.filename for item in infos}) == len(infos), "unique complete ZIP member names")
        for item in sorted(infos, key=lambda row: row.header_offset):
            name = PurePosixPath(item.filename)
            need(not name.is_absolute() and ".." not in name.parts and not item.flag_bits & 1,
                 "contained unencrypted original archive member")
            digest, size, crc = hashlib.sha256(), 0, 0
            with archive.open(item) as stream:
                while block := stream.read(1 << 20):
                    digest.update(block)
                    size += len(block)
                    crc = zlib.crc32(block, crc)
            need(size == item.file_size and crc & 0xffffffff == item.CRC, "every member complete size, CRC and EOF")
            row = dict(name=item.filename, bytes=size, sha256=digest.hexdigest(), crc32="%08x" % item.CRC,
                compressed_bytes=item.compress_size, compression=item.compress_type, header_offset=item.header_offset,
                directory=item.is_dir(), external_attr=item.external_attr, create_system=item.create_system,
                flag_bits=item.flag_bits)
            ledger.write((json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n").encode())
            count += 1
            expanded += size
        need(count == len(infos), "every central-directory member read")
    return dict(complete_members=count, complete_expanded_bytes=expanded,
                every_member_crc_sha256_size_and_EOF_verified=True, ledger=identity(ledger_path))


def preserve_complete_failure_records(master, output):
    priority = output / "priority"
    priority.mkdir()
    rows = []
    with zipfile.ZipFile(master) as archive:
        selected = [item for item in archive.infolist()
                    if "/evidence/original131/" in item.filename and not item.is_dir()]
        need(selected and len(selected) <= 10000 and sum(item.file_size for item in selected) <= 256 << 20,
             "bounded complete original131 failure directory")
        for item in selected:
            name = PurePosixPath(item.filename)
            need(not name.is_absolute() and ".." not in name.parts, "contained original failure member")
            raw = archive.read(item)
            need(len(raw) == item.file_size and zlib.crc32(raw) & 0xffffffff == item.CRC,
                 "whole selected original member CRC, size and EOF")
            path = priority / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            rows.append(dict(name=item.filename, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                             crc32="%08x" % item.CRC))
            if item.filename.endswith(".json"):
                try:
                    document = json.loads(raw)
                except (ValueError, UnicodeError):
                    continue
                if isinstance(document, dict):
                    failure = {key: document[key] for key in
                               ("status", "error", "traceback", "exception", "reason", "failures")
                               if key in document}
                    if failure:
                        print("ORIGINAL_FAILURE_RECORD=" + json.dumps(
                            dict(member=item.filename, fields=failure), sort_keys=True), flush=True)
    manifest = dict(schema="heptatorch.original-ci-priority-failure-records.v1",
                    status="PASS_COMPLETE_SELECTED_FAILURE_DIRECTORY_FROM_HASH_VERIFIED_ORIGINAL",
                    original_artifact=DATASETS["generator2350failure2"], members=rows,
                    members_count=len(rows), member_bytes=sum(row["bytes"] for row in rows),
                    all_selected_original_members_read=True, whole_source_zip_sha256_verified=True,
                    original_failure_unchanged=True, new_native_or_Torch_executed=False)
    (priority / "manifest.json").write_bytes(encoded(manifest))
    return dict(manifest=identity(priority / "manifest.json"), members=len(rows),
                bytes=sum(row["bytes"] for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=sorted(DATASETS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workflow", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized preservation process")
    target = DATASETS[args.dataset]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    records, parts = output / "records", output / "parts"
    records.mkdir()
    parts.mkdir()
    source_files = [Path(__file__).resolve(), args.workflow.resolve(strict=True)]
    source_pins = {str(path): identity(path) for path in source_files}
    for path in source_files:
        shutil.copyfile(path, records / path.name)
    report = dict(schema="heptatorch.generator2350.second-ci-failure-preservation.v1", status="FAIL_INCOMPLETE",
        dataset=args.dataset, expected_original=target, source_commit=ORIGINAL_COMMIT,
        preservation_commit=os.environ.get("GITHUB_SHA"), preservation_run_id=os.environ.get("GITHUB_RUN_ID"),
        source_inputs=source_pins, native_executed=False, Torch_executed=False,
        previous_PASS_transferred=False, original_comparisons_reexecuted=False,
        original_archive_modified=False, local_Library_readback_complete=False)
    code = 1
    try:
        token = os.environ["GH_TOKEN"]
        need(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY, "explicit authorized repository")
        run, raw = api_json("/actions/runs/" + str(target["run_id"]), token)
        (records / "original-run.json").write_bytes(raw)
        need(run["id"] == target["run_id"] and run["head_sha"] == ORIGINAL_COMMIT
            and run["status"] == "completed" and run["conclusion"] == "failure",
            "exact completed failed original source run")
        artifact, raw = api_json("/actions/artifacts/" + str(target["artifact_id"]), token)
        (records / "original-artifact.json").write_bytes(raw)
        need(artifact["id"] == target["artifact_id"] and artifact["name"] == target["artifact_name"]
            and artifact["size_in_bytes"] == target["bytes"] and artifact["digest"] == "sha256:" + target["sha256"]
            and artifact["expired"] is False and artifact["workflow_run"]["id"] == target["run_id"]
            and artifact["workflow_run"]["head_sha"] == ORIGINAL_COMMIT, "complete fixed official artifact identity")
        jobs, raw = api_json("/actions/runs/" + str(target["run_id"]) + "/jobs?filter=latest&per_page=100", token)
        (records / "original-jobs.json").write_bytes(raw)
        need(jobs["total_count"] == len(jobs["jobs"]) == 1 and jobs["jobs"][0]["id"] == target["job_id"]
            and jobs["jobs"][0]["status"] == "completed" and jobs["jobs"][0]["conclusion"] == "failure",
            "complete original job and source-run binding")
        master = output / ("original-" + str(target["run_id"]) + ".zip")
        report["original_download"] = download_artifact(target["artifact_id"], master, target, token)
        report["complete_priority_failure_records"] = preserve_complete_failure_records(master, output)
        report["complete_original_members"] = read_members(master, records / "all-original-members.jsonl.gz")
        rows, digest, size = [], hashlib.sha256(), 0
        with master.open("rb") as stream:
            for index in range(target["parts"]):
                name = "original-%d.part-%03d.bin" % (target["run_id"], index)
                path = parts / name
                part_hash, count = hashlib.sha256(), 0
                with path.open("xb") as part:
                    while count < PART_BYTES:
                        block = stream.read(min(1 << 20, PART_BYTES - count))
                        if not block:
                            break
                        part.write(block)
                        part_hash.update(block)
                        digest.update(block)
                        count += len(block)
                        size += len(block)
                need(count > 0 and (index == target["parts"] - 1 or count == PART_BYTES), "entire ordered raw part")
                rows.append(dict(filename=name, bytes=count, sha256=part_hash.hexdigest()))
            need(not stream.read(1), "all and only original ZIP bytes partitioned")
        need(size == target["bytes"] and digest.hexdigest() == target["sha256"]
            and sum(row["bytes"] for row in rows) == size, "whole ordered join matches original official SHA256")
        need(all(identity(Path(path)) == pin for path, pin in source_pins.items()), "unchanged complete preservation producers")
        manifest = dict(schema="heptatorch.original-ci-archive.split-preservation.v1",
            status="PASS_ALL_ORIGINAL_ZIP_BYTES_PRESERVED", source_run_id=target["run_id"],
            source_job_id=target["job_id"], source_artifact_id=target["artifact_id"], source_commit=ORIGINAL_COMMIT,
            original_bytes=size, original_sha256=digest.hexdigest(), part_bytes=PART_BYTES, parts=rows,
            joined_full_sha256_verified=True, native_or_torch_executed=False,
            full_original_member_readback=report["complete_original_members"],
            preservation_run_id=int(os.environ["GITHUB_RUN_ID"]), preservation_commit=os.environ["GITHUB_SHA"])
        manifest_path = parts / ("original-%d.manifest.json" % target["run_id"])
        manifest_path.write_bytes(encoded(manifest))
        (records / manifest_path.name).write_bytes(manifest_path.read_bytes())
        print("ORIGINAL_CI_SPLIT_MANIFEST=" + json.dumps(manifest, sort_keys=True, separators=(",", ":")), flush=True)
        report.update(status="PASS_COMPLETE_ORIGINAL_CI_BYTES_AND_MEMBERS_SPLIT", parts=len(rows),
            manifest=identity(manifest_path), complete_original_archive_sha256_verified=True,
            every_original_member_read=True, original_master_retained_in_runner=True)
        code = 0
    except BaseException as error:
        report.update(status="FAIL_OFFICIAL_PRESERVATION", error=repr(error), traceback=traceback.format_exc())
    finally:
        (records / "report.json").write_bytes(encoded(report))
    print(json.dumps({key: report.get(key) for key in ("status", "dataset", "parts", "error")}, sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
