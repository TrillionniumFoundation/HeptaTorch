"""Transport complete selected public terminal fields without granting qualification."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_LIMIT = 64 << 20
PROJECTION_LIMIT = 2 << 20
LOG_LIMIT = 12 << 20
CHUNK = 4096
PREFIX = "PUBLIC4005_DIAGNOSTIC "
ROLES = (
    ("original135", "original135/report.json"),
    ("typed126", "typed126/report.json"),
    ("MSE-shared", "MSE-shared/report.json"),
    ("reductions19", "reductions19/report.json"),
    ("scalar61", "scalar61/report.json"),
    ("retained-root-Saved", "retained-root-Saved-diagnostic/report.json"),
    ("view5", "view5-nonzero-diagnostic/report.json"),
)
KEEP = (
    "schema", "status", "primary_present", "complete_primary", "failure", "error",
    "source", "native", "candidate_source", "counts",
    "actual_comparisons", "complete_source_owned_counts",
    "actual_diagnostic_native_complete", "actual_diagnostic_Torch_complete",
    "complete_comparison_retention",
)
PROCESS_KEEP = (
    "population", "label", "status", "complete_process_primary", "failure",
    "complete_retention_errors", "complete_worker_terminal_before_validation",
    "complete_original_runner",
)
SECRET_KEYS = {
    "password", "authorization", "access_token", "refresh_token",
    "private_key", "credentials", "secrets", "env", "environ", "environment",
}
TOKEN = re.compile(
    r"(?i)(github_pat_|gh[pousr]_[A-Za-z0-9]|-----BEGIN [A-Z ]*PRIVATE KEY|"
    r"authorization\s*[:=]|bearer\s+[A-Za-z0-9])"
)

def encoded(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")

def line(value):
    print(PREFIX + encoded(value).decode("ascii").rstrip("\n"), flush=True)

def facts(value):
    return tuple(getattr(value, key) for key in FIELDS)

def secret(value):
    if isinstance(value, dict):
        return any(str(key).lower() in SECRET_KEYS or secret(item)
                   for key, item in value.items())
    if isinstance(value, list):
        return any(secret(item) for item in value)
    return isinstance(value, str) and TOKEN.search(value) is not None

def read_report(scope, relative):
    parts = Path(relative).parts
    if Path(relative).is_absolute() or not parts or any(
            part in ("", ".", "..") for part in parts):
        raise ValueError("fixed relative report path")
    path = scope
    for index, part in enumerate(parts):
        path = path / part
        state = path.lstat()
        if stat.S_ISLNK(state.st_mode):
            raise ValueError("report path is a symlink")
        if index + 1 < len(parts) and not stat.S_ISDIR(state.st_mode):
            raise ValueError("report parent is not a directory")
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise ValueError("report must be an ordinary single-link file")
    if not 0 < before.st_size <= REPORT_LIMIT:
        raise ValueError("whole report size budget")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        if facts(os.fstat(stream.fileno())) != facts(before):
            raise ValueError("report changed before open")
        raw = stream.read(REPORT_LIMIT + 1)
        if facts(os.fstat(stream.fileno())) != facts(before):
            raise ValueError("report changed while reading")
    if facts(path.lstat()) != facts(before) or len(raw) != before.st_size:
        raise ValueError("whole report path or bytes changed")
    value = json.loads(raw.decode("utf-8", errors="strict"),
                       parse_constant=lambda text: (_ for _ in ()).throw(
                           ValueError("non-finite JSON constant")))
    if not isinstance(value, dict):
        raise ValueError("report must be a JSON object")
    pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    return value, pin

def projection(report):
    result = {key: report[key] for key in KEEP if key in report}
    processes = report.get("processes", [])
    if isinstance(processes, list):
        failed = []
        for row in processes:
            if not isinstance(row, dict):
                continue
            child = row.get("complete_worker_terminal_before_validation")
            receipt = row.get("complete_return")
            runner = row.get("complete_original_runner")
            problem = bool(row.get("failure") or row.get("complete_process_primary") or row.get("complete_retention_errors")
                           or str(row.get("status", "")).startswith("FAIL")
                           or row.get("status") == "ENTERED_OUTCOME_PENDING"
                           or isinstance(child, dict) and child.get("primary_present") is True
                           or isinstance(receipt, dict) and receipt.get("exit_code", 0) != 0
                           or isinstance(runner, dict) and (
                               runner.get("started") is not True
                               or runner.get("exit_code") != 0
                               or runner.get("stdout_EOF") is not True
                               or runner.get("stderr_EOF") is not True
                               or runner.get("forced_cleanup", True)
                               or runner.get("timed_out")
                               or runner.get("execution_error")
                               or runner.get("cleanup_errors", True)
                               or runner.get("running_descendants_after_cleanup", True)
                               or runner.get("terminated_process_groups", True)
                               or runner.get("stderr_bytes") != 0))
            if problem:
                failed.append({key: row[key] for key in PROCESS_KEEP if key in row})
        if failed:
            result["complete_selected_process_records"] = failed
    result["transport_scope"] = "complete selected fields; full original report retained in artifact"
    result["qualification_granted_by_transporter"] = False
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", required=True, type=Path)
    parser.add_argument("--sub-relative")
    args = parser.parse_args()
    expected = Path(os.environ["RUNNER_TEMP"]) / "hia-training4005-scalar-public" / (
        os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"])
    scope = args.scope
    if scope != expected or scope.resolve() != scope or scope.is_symlink():
        raise ValueError("exact existing public output scope")
    if not scope.is_dir():
        line(dict(event="SCOPE_NOT_CREATED", qualification_granted=False))
        return
    roles = list(ROLES)
    if args.sub_relative is not None:
        relative = args.sub_relative
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/report\.json", relative):
            raise ValueError("one fixed sub report child")
        roles.append(("sub12", relative))
    logged = 0
    emitted = []
    for role, relative in roles:
        try:
            report, original_pin = read_report(scope, relative)
            selected = projection(report)
            raw = encoded(selected)
            pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            if secret(selected):
                line(dict(event="OMITTED_WHOLE_PROJECTION", role=role, path=relative,
                          reason="environment_or_credential_field",
                          complete_original_report=original_pin))
                continue
            if len(raw) > PROJECTION_LIMIT:
                line(dict(event="OMITTED_WHOLE_PROJECTION", role=role, path=relative,
                          reason="whole_projection_budget", complete_projection=pin,
                          complete_original_report=original_pin))
                continue
            text = raw.decode("ascii")
            records = [dict(event="BEGIN_COMPLETE_SELECTED_FIELDS", role=role, path=relative,
                            complete_original_report=original_pin, complete_projection=pin)]
            records.extend(dict(event="SELECTED_FIELDS_CHUNK", role=role, index=index,
                                text=text[offset:offset + CHUNK])
                           for index, offset in enumerate(range(0, len(text), CHUNK)))
            records.append(dict(event="END_COMPLETE_SELECTED_FIELDS", role=role,
                                complete_projection=pin,
                                chunks=(len(text) + CHUNK - 1) // CHUNK))
            size = sum(len(PREFIX.encode("ascii")) + len(encoded(row)) for row in records)
            if logged + size > LOG_LIMIT:
                line(dict(event="OMITTED_WHOLE_PROJECTION", role=role, path=relative,
                          reason="whole_console_budget", complete_projection=pin,
                          complete_original_report=original_pin))
                continue
            for row in records:
                line(row)
            logged += size
            emitted.append(dict(role=role, complete_original_report=original_pin,
                                complete_projection=pin))
        except FileNotFoundError:
            line(dict(event="REPORT_NOT_CREATED", role=role, path=relative,
                      qualification_granted=False))
        except Exception as error:
            line(dict(event="REPORT_TRANSPORT_REFUSED", role=role, path=relative,
                      error_type=type(error).__name__, qualification_granted=False))
    line(dict(event="TRANSPORT_COMPLETE", emitted=emitted, logged_bytes=logged,
              original_reports_modified=False, original_exit_codes_reclassified=False,
              qualification_granted=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        line(dict(event="TRANSPORT_UNAVAILABLE", error_type=type(error).__name__,
                  original_exit_codes_reclassified=False, qualification_granted=False))
