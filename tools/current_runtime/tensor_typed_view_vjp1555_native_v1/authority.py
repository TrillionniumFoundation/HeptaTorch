#!/usr/bin/env python3
"""Original whole-stream authority verifier with an explicit environment-key adaptation."""
from admission_io import need, parse, identity, canonical
import hashlib

def complete_authority(authority):
    need(set(authority) == {"schema", "job_id", "request", "launch_raw", "terminal_raw", "output_pages_raw"},
         "complete original six-field SOURCE authority")
    request = authority["request"]
    launch = parse(authority["launch_raw"])
    terminal = parse(authority["terminal_raw"])
    job = authority["job_id"]
    need(launch["job"]["id"] == terminal["job_id"] == job and launch["reused"] is False,
         "the original first launch and actual terminal belong to one SOURCE job")
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        need(launch["job"][key] == request[key], ("original exact request/launch", key))
    need(sorted(launch["job"]["env_keys"]) == sorted(request["env"]),
         "the complete original explicit environment keys")
    need(terminal["state"] == "succeeded" and terminal["exit_code"] == 0 and
         terminal["output_complete"] is True and terminal["output_durable"] is True and
         terminal["timed_out"] is False and terminal["cancelled"] is False,
         "complete actual SOURCE success, without a timeout or cancellation")
    pages = authority["output_pages_raw"]
    need(isinstance(pages, list) and pages, "all original terminal output pages")
    result = {}
    for kind in ("stdout", "stderr"):
        offset = 0
        pieces = []
        total = terminal["log_bytes"][kind]["stored"]
        need(total == terminal["log_bytes"][kind]["seen"] and
             terminal["log_synced"][kind] is True and terminal["log_truncated"][kind] is False and
             terminal["log_errors"][kind] is None, "whole untruncated durable original stream")
        for raw_page in pages:
            page = parse(raw_page)
            need(page["job_id"] == job, "original output page job")
            stream = page[kind]
            raw = stream["text"].encode()
            need(stream["offset"] == offset and stream["next_offset"] == offset + len(raw) and
                 stream["size"] == total and raw == bytes.fromhex(stream["bytes_hex"]),
                 "contiguous complete original text and hex bytes")
            offset += len(raw)
            need(stream["eof"] is (offset == total), "exact original stream EOF boundary")
            pieces.append(raw)
        need(offset == total, "all original stream bytes received")
        result[kind] = b"".join(pieces)
    need(result["stderr"] == b"", "SOURCE original stderr is exactly empty")
    return result["stdout"]

def admit(raw, expected_request, expected_job=None):
    authority = parse(raw)
    need(authority["schema"] == "heptatorch.original-H-authority.v1"
         and authority["request"] == expected_request, "complete exact original typed request")
    launch = parse(authority["launch_raw"]); terminal = parse(authority["terminal_raw"])
    need(launch["job"]["launch_state"] == "launched" and launch["audit_recorded"] is True
         and launch["local_record_pending"] is False, "actual unique durable first launch")
    need(terminal["automatic_retry"] is False and terminal["terminal_publication_confirmed"] is True,
         "actual terminal without an automatic retry")
    if expected_job is not None:
        need(authority["job_id"] == expected_job, "one independently fixed original job")
    stdout = complete_authority(authority)
    return stdout, dict(original_authority=identity(raw), job_id=authority["job_id"],
        request_canonical_sha256=hashlib.sha256(canonical(expected_request)).hexdigest(),
        request_digest=launch["job"]["request_digest"], stdout_bytes=len(stdout), stderr_bytes=0,
        complete_original_double_EOF=True, actual_request_unchanged=True)
