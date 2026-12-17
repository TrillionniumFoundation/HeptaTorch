#!/usr/bin/env python3
"""Receive complete immutable original failed-job logs without executing their source."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
API = "https://api.github.com"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, len(raw) + 1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError("whole original report zlib EOF")
    restored += decoder.flush()
    if restored != raw:
        raise ValueError("whole original report roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        chunk_text_sha256=identity(encoded[offset:offset + 16384].encode("ascii"))["sha256"],
        complete_zlib_EOF_and_byte_roundtrip=True,
        encoded=encoded[offset:offset + 16384])
        for index, offset in enumerate(range(0, len(encoded), 16384))]


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate original JSON key")
        result[key] = value
    return result


def parse_json(raw):
    return json.loads(raw, object_pairs_hook=no_duplicates,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def dump(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def source_file(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary source file")
    raw = path.read_bytes()
    after = path.lstat()
    physical = {key: str(getattr(before, key)) for key in STAT_FIELDS}
    need(physical == {key: str(getattr(after, key)) for key in STAT_FIELDS},
         "complete source lstat unchanged around read")
    need(len(raw) == before.st_size, "complete source EOF")
    return raw, physical


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete exclusive evidence write")
    need(path.read_bytes() == raw, "complete evidence readback")
    return identity(raw)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


def allowed_redirect(url):
    parsed = urllib.parse.urlsplit(url)
    host = parsed.hostname or ""
    return (parsed.scheme == "https" and parsed.username is None and parsed.password is None
            and parsed.port in (None, 443) and not parsed.fragment
            and (host == "api.github.com" or host == "github.com"
                 or host.endswith(".actions.githubusercontent.com")
                 or host.endswith(".blob.core.windows.net")
                 or host.endswith(".githubusercontent.com")))


def read_complete_response(response, maximum):
    encoding = response.headers.get("Content-Encoding", "identity").lower()
    need(encoding in ("identity", "gzip", "deflate"), "one complete original HTTP content encoding")
    declared = response.headers.get("Content-Length")
    if declared is not None:
        need(declared.isdigit() and int(declared) <= maximum, "bounded declared whole HTTP extent")
    chunks, size = [], 0
    while True:
        chunk = response.read(min(1024 * 1024, maximum + 1 - size))
        if not chunk:
            break
        chunks.append(chunk)
        size += len(chunk)
        need(size <= maximum, "whole original HTTP body exceeds explicit bound")
    wire = b"".join(chunks)
    need(declared is None or len(wire) == int(declared), "complete declared HTTP EOF")
    if encoding == "identity":
        result = wire
    else:
        decoder = zlib.decompressobj(31 if encoding == "gzip" else 15)
        result = decoder.decompress(wire, maximum + 1)
        need(len(result) <= maximum and decoder.eof
             and not decoder.unused_data and not decoder.unconsumed_tail,
             "complete bounded original HTTP decoding, checksum and EOF")
        tail = decoder.flush()
        need(len(result) + len(tail) <= maximum, "complete bounded decoder flush")
        result += tail
    return result, dict(complete_EOF=True, declared_bytes=None if declared is None else int(declared),
                        content_encoding=encoding, complete_HTTP_wire=identity(wire),
                        complete_decoded_body=identity(result),
                        complete_decoding_and_checksum_verified=True)


def fetch(url, token, maximum, redirects=False):
    need(url.startswith(API + "/repos/TrillionniumFoundation/HeptaTorch/"),
         "one exact original repository API origin")
    opener = urllib.request.build_opener(NoRedirect())
    current, hosts = url, []
    for _ in range(6):
        parsed = urllib.parse.urlsplit(current)
        need(allowed_redirect(current), "approved HTTPS original-log transport")
        headers = {"Accept": "application/vnd.github+json", "Accept-Encoding": "identity",
                   "User-Agent": "HeptaTorch-complete-original-job-logs",
                   "X-GitHub-Api-Version": "2022-11-28"}
        if parsed.hostname == "api.github.com":
            headers["Authorization"] = "Bearer " + token
        try:
            response = opener.open(urllib.request.Request(current, headers=headers), timeout=60)
        except urllib.error.HTTPError as error:
            code = error.code
            location = error.headers.get("Location")
            error.close()
            need(redirects and code in (301, 302, 303, 307, 308) and location,
                 "original GitHub API request refused with HTTP " + str(code))
            current = urllib.parse.urljoin(current, location)
            need(allowed_redirect(current), "approved signed log redirect")
            hosts.append(urllib.parse.urlsplit(current).hostname)
            continue
        with response:
            need(response.status == 200, "complete successful HTTP response")
            raw, proof = read_complete_response(response, maximum)
        proof.update(original_api=url, redirect_hosts=hosts,
                     authorization_sent_only_to_api_github_com=True,
                     signed_redirect_URL_or_token_saved=False)
        return raw, proof
    raise ValueError("bounded original-log redirect count")


def job_core(job):
    fields = ("id", "run_id", "run_attempt", "head_sha", "name", "status", "conclusion")
    result = {key: job.get(key) for key in fields}
    result["steps"] = [{key: step.get(key) for key in ("number", "name", "status", "conclusion")}
                       for step in job.get("steps", [])]
    return result


def bind_original(run, job, target, repository):
    need(all(type(run.get(key)) is int for key in ("id", "run_attempt")),
         "exact integer original run identity fields")
    need(run.get("id") == target["run"] and run.get("run_attempt") == target["attempt"]
         and run.get("head_sha") == target["head"] and run.get("path") == target["workflow"]
         and run.get("status") == target["expected_run_status"]
         and run.get("conclusion") == target["expected_run_conclusion"]
         and run.get("repository", {}).get("full_name") == repository,
         "exact immutable original failed run, attempt, head, workflow and repository")
    need(dump(job_core(job)) == dump(target["expected_job"]),
         "entire exact original job identity, field types and complete original step outcomes")
    need([step["number"] for step in job["steps"] if step["conclusion"] == "failure"]
         == target["actual_failed_step_numbers"], "unchanged complete original failure steps")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal isolated -I -S -B with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    contract_raw, _ = source_file(HERE / "source-contract.json")
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.complete-original-failed-job-logs.contract.v1"
         and contract["repository"] == "TrillionniumFoundation/HeptaTorch",
         "fixed exact complete-log contract")
    need([target["name"] for target in contract["targets"]] == ["native16", "native8"],
         "two explicit original failures")
    need((contract["maximum_log_bytes"], contract["maximum_combined_log_bytes"],
          contract["maximum_metadata_bytes"], contract["maximum_encoded_stdout_characters"],
          contract["original_chunk_characters"]) == (64 << 20, 128 << 20, 8 << 20, 2 << 20, 16384),
         "explicit complete transport bounds")
    token = os.environ.get("GITHUB_TOKEN")
    need(isinstance(token, str) and bool(token), "read-only GitHub Actions token is available")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sources, physical, source_raw = {}, {}, {}
    for relative in contract["source_files"]:
        parts = Path(relative).parts
        need(parts and not Path(relative).is_absolute() and all(part not in ("", ".", "..") for part in parts),
             "one ordinary relative declared source path")
        raw, facts = source_file(ROOT / relative)
        source_raw[relative], physical[relative] = raw, facts
        sources[relative] = save(output / "complete-current-sources" / relative, raw)
    helper = contract["fixed_byte_emitter"]
    need(sources[helper["path"]] == helper["identity"], "whole original fixed byte emitter")
    received, pending, total_log_bytes, total_encoded_characters = [], [], 0, 0
    for target in contract["targets"]:
        prefix = API + "/repos/" + contract["repository"]
        run_raw, run_http = fetch(prefix + "/actions/runs/" + str(target["run"]) + "/attempts/" + str(target["attempt"]),
                                  token, contract["maximum_metadata_bytes"])
        job_raw, job_http = fetch(prefix + "/actions/jobs/" + str(target["job"]),
                                  token, contract["maximum_metadata_bytes"])
        run, job = parse_json(run_raw), parse_json(job_raw)
        bind_original(run, job, target, contract["repository"])
        name = target["name"]
        metadata_files = {}
        for filename, value in (("run.before.json", run_raw), ("job.before.json", job_raw)):
            metadata_files[name + "/" + filename] = save(output / name / filename, value)
        raw, http = fetch(prefix + "/actions/jobs/" + str(target["job"]) + "/logs",
                          token, contract["maximum_log_bytes"], redirects=True)
        need(bool(raw), "nonempty entire original failed-job log")
        member = name + "/original-job.log"
        complete = save(output / member, raw)
        run_after, _ = fetch(prefix + "/actions/runs/" + str(target["run"]) + "/attempts/" + str(target["attempt"]),
                             token, contract["maximum_metadata_bytes"])
        metadata_files[name + "/run.after.json"] = save(output / name / "run.after.json", run_after)
        job_after, _ = fetch(prefix + "/actions/jobs/" + str(target["job"]),
                             token, contract["maximum_metadata_bytes"])
        metadata_files[name + "/job.after.json"] = save(output / name / "job.after.json", job_after)
        bind_original(parse_json(run_after), parse_json(job_after), target, contract["repository"])
        chunks = binary_chunks(member, raw, "complete-original-failed-job-log")
        encoded_characters = sum(len(row["encoded"]) for row in chunks)
        total_log_bytes += len(raw)
        total_encoded_characters += encoded_characters
        need(total_log_bytes <= contract["maximum_combined_log_bytes"], "whole combined original-log extent")
        row = dict(target=target, complete_original_run=run, complete_original_job=job,
                   complete_metadata_files=metadata_files, original_log_member=member,
                   original_log=complete, compressed_log=chunks[0]["compressed_identity"],
                   original_chunks=len(chunks), encoded_characters=encoded_characters,
                   complete_log_HTTP_readback=http, complete_run_HTTP_readback=run_http,
                   complete_job_HTTP_readback=job_http,
                   exact_failed_source_bound_before_and_after_whole_log=True)
        received.append(row)
        pending.extend(chunks)
    for relative, before in source_raw.items():
        after, facts = source_file(ROOT / relative)
        need(after == before and facts == physical[relative], "all complete source files unchanged after reception")
    manifest = dict(schema="heptatorch.complete-original-failed-job-logs.manifest.v1",
                    source_contract=identity(contract_raw), complete_current_sources=sources,
                    complete_current_source_physical_readback=physical,
                    complete_original_targets=received,
                    complete_original_log_bytes=total_log_bytes,
                    complete_original_log_encoded_characters=total_encoded_characters,
                    native_or_Torch_executed=False, original_workflows_reexecuted=False,
                    original_failures_reclassified=False, application_qualified=False,
                    full_PyTorch_rewrite_complete=False)
    manifest_raw = dump(manifest)
    manifest_identity = save(output / "complete-original-logs.json", manifest_raw)
    manifest_chunks = binary_chunks("complete-original-logs.json", manifest_raw,
                                    "complete-original-failed-job-log-manifest")
    manifest_encoded_characters = sum(len(row["encoded"]) for row in manifest_chunks)
    all_encoded_characters = total_encoded_characters + manifest_encoded_characters
    print(json.dumps(dict(status="COMPLETE_ORIGINAL_FAILED_JOB_LOG_CENSUS",
                          manifest_identity=manifest_identity, original_logs=len(received),
                          complete_original_log_bytes=total_log_bytes,
                          complete_original_log_encoded_characters=total_encoded_characters,
                          complete_manifest_encoded_characters=manifest_encoded_characters,
                          complete_encoded_characters=all_encoded_characters,
                          all_original_logs_saved_complete=True,
                          original_failures_reclassified=False), sort_keys=True), flush=True)
    need(all_encoded_characters <= contract["maximum_encoded_stdout_characters"],
         "all original bytes saved; complete log and manifest stdout transport needs partitioning")
    for row in manifest_chunks:
        print(json.dumps(row, sort_keys=True), flush=True)
    for row in pending:
        print(json.dumps(row, sort_keys=True), flush=True)
    print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_FAILED_JOB_LOG_BYTES",
                          complete_manifest=manifest_identity, original_logs=len(received),
                          complete_original_log_bytes=total_log_bytes,
                          complete_chunks=len(pending),
                          complete_manifest_chunks=len(manifest_chunks),
                          complete_encoded_characters=all_encoded_characters, native_or_Torch_executed=False,
                          original_workflows_reexecuted=False, original_failures_reclassified=False,
                          application_qualified=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps(dict(status="FAIL_COMPLETE_ORIGINAL_JOB_LOG_RECEIVER",
                              exception_type=type(error).__name__,
                              reason=str(error) if type(error) is ValueError else "bounded transport or source operation failed",
                              original_failures_reclassified=False, native_or_Torch_executed=False),
                         sort_keys=True), flush=True)
        raise SystemExit(1)
