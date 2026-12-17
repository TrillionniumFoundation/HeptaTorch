#!/usr/bin/env python3
"""Preserve every official byte of a fixed completed job log as bounded Git blobs.

No branch, tag, commit, tree, source, archived code or native program is changed.
The complete original log remains an artifact and is independently rejoined by
the reviewing client. An API conclusion is never promoted to runtime acceptance.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
REPO = "TrillionniumFoundation/HeptaTorch"
MAX_LOG_BYTES = 1 << 30
CHUNK_BYTES = 1 << 20


def need(value, message):
    if not value:
        raise AssertionError("complete official log custody: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


def api(path, token, data=None):
    need(path.startswith("/repos/" + REPO + "/") and "\n" not in path, "one fixed repository API")
    payload = None if data is None else json.dumps(data, separators=(",", ":"), allow_nan=False).encode("utf-8")
    request = urllib.request.Request(API + path, data=payload, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "HeptaTorch-complete-official-log-custody"},
        method="GET" if data is None else "POST")
    for attempt in range(4):
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=90) as response:
                need(response.status in (200, 201), "successful official API response")
                raw = response.read(16 * (1 << 20) + 1)
                need(len(raw) <= 16 * (1 << 20), "bounded complete official API JSON")
                return raw, json.loads(raw)
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise
    raise AssertionError("bounded API retry exhausted")


def completed_identity(run, job, target):
    need(run["id"] == target["run"] and run["head_sha"] == target["head"]
         and run["path"] == target["workflow"]
         and run["status"] == "completed" and run["conclusion"] == target["conclusion"],
         "exact completed original run and workflow")
    need(job["id"] == target["job"] and job["run_id"] == target["run"]
         and job["head_sha"] == target["head"]
         and job["status"] == "completed" and job["conclusion"] == target["conclusion"],
         "exact completed original job")
    return dict(run=run["id"], job=job["id"], head=run["head_sha"], workflow=run["path"],
                run_attempt=run["run_attempt"], conclusion=run["conclusion"])


def download_log(job, token, path):
    url = API + "/repos/" + REPO + "/actions/jobs/" + str(job) + "/logs"
    request = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-complete-official-log-custody"})
    opener = urllib.request.build_opener(NoRedirect)
    try:
        response = opener.open(request, timeout=90)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "official log response or signed redirect")
        location = error.headers.get("Location")
        parsed = urllib.parse.urlsplit(location or "")
        host = (parsed.hostname or "").lower()
        need(parsed.scheme == "https" and parsed.username is None and parsed.password is None
             and parsed.port in (None, 443) and not parsed.fragment
             and (host.endswith(".blob.core.windows.net")
                  or host.endswith(".actions.githubusercontent.com")
                  or host.endswith(".githubusercontent.com")
                  or host.endswith(".s3.amazonaws.com")
                  or host.endswith(".s3.us-east-1.amazonaws.com")),
             "official signed log redirect remains on GitHub storage")
        # The GitHub bearer credential is never forwarded to signed object storage.
        response = urllib.request.build_opener(NoRedirect).open(
            urllib.request.Request(location, headers={"User-Agent": "HeptaTorch-complete-official-log-custody"}),
            timeout=90)
    digest, size = hashlib.sha256(), 0
    with response, path.open("xb") as output:
        need(response.status == 200, "complete official job log HTTP200")
        announced = response.headers.get("Content-Length")
        while block := response.read(1 << 20):
            size += len(block)
            need(size <= MAX_LOG_BYTES, "fixed one-GiB complete log bound")
            digest.update(block)
            output.write(block)
    need(size > 0 and (announced is None or int(announced) == size), "nonempty physical EOF and declared length")
    return dict(bytes=size, sha256=digest.hexdigest(), physical_EOF=True,
                content_length=None if announced is None else int(announced))


def chunks(raw):
    raw.decode("utf-8", errors="strict")
    offset, index = 0, 0
    while offset < len(raw):
        end = min(offset + CHUNK_BYTES, len(raw))
        while end > offset:
            try:
                piece = raw[offset:end]
                text = piece.decode("utf-8", errors="strict")
                break
            except UnicodeDecodeError as error:
                need(error.end == len(piece) and len(piece) - error.start <= 3,
                     "only a split final UTF8 code point may cross a chunk")
                end = offset + error.start
        need(end > offset and text.encode("utf-8") == piece, "exact complete UTF8 chunk")
        yield index, offset, piece, text
        offset, index = end, index + 1


def preserve_blob(piece, text, token):
    expected = hashlib.sha1(b"blob " + str(len(piece)).encode("ascii") + b"\0" + piece).hexdigest()
    _, created = api("/repos/" + REPO + "/git/blobs", token, dict(content=text, encoding="utf-8"))
    need(created["sha"] == expected, "actual created blob matches entire Git object")
    _, readback = api("/repos/" + REPO + "/git/blobs/" + expected, token)
    need(readback["sha"] == expected and readback["encoding"] == "base64"
         and readback["size"] == len(piece), "entire actual blob readback metadata")
    observed = base64.b64decode("".join(readback["content"].split()), validate=True)
    need(observed == piece, "every complete remotely read-back blob byte")
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and os.environ.get("GITHUB_REPOSITORY") == REPO, "exact unoptimized repository context")
    token = os.environ.pop("GH_TOKEN")
    contract_raw = args.contract.read_bytes()
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.complete-official-job-log-custody.v1"
         and contract["repository"] == REPO and contract["maximum_log_bytes"] == MAX_LOG_BYTES
         and contract["chunk_bytes"] == CHUNK_BYTES and len(contract["targets"]) == 1,
         "complete fixed export contract")
    own = Path(__file__).read_bytes()
    need(identity(own) == contract["reader"], "entire fixed actual log reader")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "reader.py").write_bytes(own)
    (output / "source-contract.json").write_bytes(contract_raw)
    results = []
    for target in contract["targets"]:
        folder = output / str(target["job"])
        folder.mkdir()
        run_path = "/repos/" + REPO + "/actions/runs/" + str(target["run"])
        job_path = "/repos/" + REPO + "/actions/jobs/" + str(target["job"])
        run_raw, run = api(run_path, token)
        job_raw, job = api(job_path, token)
        original = completed_identity(run, job, target)
        (folder / "original-run-before.json").write_bytes(run_raw)
        (folder / "original-job-before.json").write_bytes(job_raw)
        log_path = folder / "complete-original-job.log"
        receipt = download_log(target["job"], token, log_path)
        raw = log_path.read_bytes()
        need(identity(raw) == {key: receipt[key] for key in ("bytes", "sha256")},
             "complete downloaded log bytes re-read before chunking")
        rows, digest, consumed = [], hashlib.sha256(), 0
        for index, offset, piece, text in chunks(raw):
            need(index == len(rows) and offset == consumed, "strict contiguous chunk order")
            blob = preserve_blob(piece, text, token)
            row = dict(index=index, byte_offset=offset, git_blob=blob, **identity(piece))
            rows.append(row)
            digest.update(piece)
            consumed += len(piece)
            print(json.dumps(dict(status="COMPLETE_ORIGINAL_JOB_LOG_CHUNK", job=target["job"],
                                  **row), sort_keys=True), flush=True)
        need(consumed == receipt["bytes"] and digest.hexdigest() == receipt["sha256"],
             "all remotely preserved chunks cover the entire original log through EOF")
        run_after_raw, run_after = api(run_path, token)
        job_after_raw, job_after = api(job_path, token)
        need(completed_identity(run_after, job_after, target) == original,
             "original job and run conclusions unchanged after complete export")
        (folder / "original-run-after.json").write_bytes(run_after_raw)
        (folder / "original-job-after.json").write_bytes(job_after_raw)
        result = dict(original=original, complete_log=receipt, chunks=rows,
                      all_complete_blob_readbacks=True, all_original_log_bytes_preserved=True,
                      refs_changed=False, old_qualification_transferred=False)
        (folder / "complete-chunk-manifest.json").write_bytes(encoded(result))
        results.append(result)
    report = dict(schema=contract["schema"], status="PASS_COMPLETE_OFFICIAL_JOB_LOG_BYTES_PRESERVED",
                  source_contract=identity(contract_raw), reader=identity(own), results=results,
                  git_objects_created=True, refs_changed=False, native_or_Torch_executed=False,
                  original_failed_run_reclassified=False, public_acceptance="HOLD")
    (output / "complete-result.json").write_bytes(encoded(report))
    print(json.dumps(report, sort_keys=True, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
