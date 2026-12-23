#!/usr/bin/env python3
"""One ordinary cancellation request for one immutable Public11 run; no other target."""
import argparse
import copy
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import ssl
import stat
import sys
import time

PREFIX = "continuation/one_time_public11_cancel_51217321878_v1/"
WORKFLOW = ".github/workflows/hia-one-time-public11-cancel-51217321878.yml"
REPOSITORY = "TrillionniumFoundation/HeptaTorch"
BRANCH = "hia/continuation-20261215"
API = "https://api.github.com"
RUN_PATH = "/repos/" + REPOSITORY + "/actions/runs/51217321878"
JOB_PATH = "/repos/" + REPOSITORY + "/actions/jobs/158203305827"
CANCEL_PATH = RUN_PATH + "/cancel"
TARGET = dict(repository=REPOSITORY, run_id=51217321878, job_id=158203305827,
              run_attempt=1, head_sha="118e12e7d0dd18e3852933136805d203d0db8ff0",
              head_branch=BRANCH, workflow_path=".github/workflows/hia-public-tensor-interfaces-native.yml",
              event="push", job_name="native", step_number=48,
              step_name="Execute all eleven candidate interfaces through two original native Owners and fixed Torch")
SOURCE_CHECKER = dict(
    path="continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/source_public_collectors.py",
    blob_sha="d0fdde348f916b47a0b6bdcf97522d91d17e67da", bytes=58218,
    sha256="9bb7d6e7a276b544f8623add504962bfe42919be648c9064412a03e53f538285")
HEAVY_PATH = ".github/workflows/hia-f64-mean-avx2-order-public-native-qualification.yml"
MAX_RESPONSE = 262144
MAX_LOCAL = 8388608
REQUEST_TIMEOUT = 15
TOTAL_DEADLINE = 180

class Refused(Exception):
    pass

def need(value, code):
    if not value:
        raise Refused(code)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate_json_key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(Refused("nonfinite_json")))

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def bounded_file(path):
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical_bounded_file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= MAX_LOCAL, "bounded_regular_input_size")
        raw = stream.read(MAX_LOCAL + 1)
        need(len(raw) <= MAX_LOCAL and len(raw) == before.st_size and stream.read(1) == b"",
             "complete_bounded_file_EOF")
        after = os.fstat(stream.fileno())
    final = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(tuple(getattr(before, key) for key in fields) == tuple(getattr(after, key) for key in fields)
         == tuple(getattr(final, key) for key in fields), "stable_bounded_file_identity")
    return raw

def fixed(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "bytes", "sha256", "blob_sha"}, "complete_physical_pin")
    relative = PurePosixPath(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts
         and relative.as_posix() == pin["path"], "canonical_relative_pin")
    path = root.joinpath(*relative.parts)
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), "canonical_regular_input")
    need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= MAX_LOCAL, "bounded_input")
    raw = bounded_file(path)
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}, "whole_input_identity")
    need(bounded_file(path) == raw, "stable_whole_input")
    return raw

def save(output, name, raw):
    need(len(raw) <= (524288 if name == "receipt.json" else MAX_LOCAL), "bounded_receipt_file")
    path = output / name
    temporary = output / (name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    need(bounded_file(path) == raw, "complete_receipt_readback")
    return dict(path=name, **identity(raw))

def decision(run, job, require_active_step=True):
    need(type(run) is dict and type(job) is dict, "metadata_objects")
    for key, wanted in (("id", TARGET["run_id"]), ("run_attempt", 1),
                        ("head_sha", TARGET["head_sha"]), ("head_branch", BRANCH),
                        ("path", TARGET["workflow_path"]), ("event", "push"),
                        ("url", API + RUN_PATH)):
        need(type(run.get(key)) is type(wanted) and run.get(key) == wanted, "run_identity_" + key)
    need(run.get("repository", {}).get("full_name") == REPOSITORY, "run_repository")
    need(run.get("head_repository", {}).get("full_name") == REPOSITORY, "run_head_repository")
    for key, wanted in (("id", TARGET["job_id"]), ("run_id", TARGET["run_id"]),
                        ("head_sha", TARGET["head_sha"]), ("name", "native"),
                        ("run_url", API + RUN_PATH), ("url", API + JOB_PATH)):
        need(type(job.get(key)) is type(wanted) and job.get(key) == wanted, "job_identity_" + key)
    if "run_attempt" in job:
        need(type(job["run_attempt"]) is int and job["run_attempt"] == 1, "job_attempt")
    if run.get("status") == "completed" or job.get("status") == "completed":
        return "SKIPPED_TERMINAL"
    need(run.get("status") == "in_progress" and run.get("conclusion") is None, "run_not_the_active_original")
    need(job.get("status") == "in_progress" and job.get("conclusion") is None, "job_not_the_active_original")
    if not require_active_step:
        return "CANCEL_READY"
    steps = job.get("steps")
    need(type(steps) is list, "complete_job_steps")
    selected = [row for row in steps if row.get("number") == 48]
    need(len(selected) == 1 and selected[0].get("name") == TARGET["step_name"]
         and selected[0].get("status") == "in_progress"
         and selected[0].get("conclusion") is None, "original_collector_step_no_longer_active")
    return "CANCEL_READY"

def summary(run, job):
    return dict(run={key: run.get(key) for key in
                     ("id", "run_attempt", "head_sha", "head_branch", "path", "event", "status", "conclusion", "updated_at")},
                job={key: job.get(key) for key in
                     ("id", "run_id", "head_sha", "name", "status", "conclusion", "started_at", "completed_at")},
                steps=job.get("steps", []))

def caller(root):
    need(root.resolve(strict=True) == root and root.is_dir()
         and root == Path(os.environ.get("GITHUB_WORKSPACE", "")).resolve(strict=True), "canonical_repository")
    need(Path(__file__).resolve(strict=True) == root / PREFIX / "cancel_exact_old_run.py", "one_fixed_program_path")
    expected = dict(GITHUB_REPOSITORY=REPOSITORY, GITHUB_REF="refs/heads/" + BRANCH,
                    GITHUB_EVENT_NAME="push", GITHUB_RUN_ATTEMPT="1",
                    GITHUB_API_URL=API, GITHUB_SERVER_URL="https://github.com",
                    GITHUB_WORKFLOW_REF=REPOSITORY + "/" + WORKFLOW + "@refs/heads/" + BRANCH)
    for key, wanted in expected.items():
        need(os.environ.get(key) == wanted, "caller_" + key)
    need(re.fullmatch(r"[0-9a-f]{40}", os.environ.get("GITHUB_SHA", "")) is not None, "caller_commit")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    need(run_id.isdigit() and int(run_id) > 0 and int(run_id) != TARGET["run_id"], "different_actual_caller_run")
    return dict(run_id=int(run_id), run_attempt=1, head_sha=os.environ["GITHUB_SHA"],
                workflow_path=WORKFLOW, event="push", branch=BRANCH)

def replacement(root, sha256):
    path = root / PREFIX / "activation.json"
    raw = bounded_file(path)
    need(hashlib.sha256(raw).hexdigest() == sha256, "workflow_bound_activation_sha256")
    pin = dict(path=PREFIX + "activation.json", **identity(raw))
    need(fixed(root, pin) == raw, "complete_activation_input")
    value = decode(raw)
    need(value.get("schema") == "heptatorch.one-time-public11-cancellation.activation.v1"
         and value.get("target") == TARGET, "one_immutable_target")
    need(value.get("state") == "ARMED_AFTER_ACTUAL_REPLACEMENT_SOURCE", "draft_is_not_authorized_to_cancel")
    need(fixed(root, value["program"]) == bounded_file(Path(__file__).absolute()), "complete_actual_program")
    need(value["source_checker"] == SOURCE_CHECKER, "one_current_source_checker")
    fixed(root, SOURCE_CHECKER)
    heavy = value["replacement_public_heavy"]
    need(heavy["path"] == HEAVY_PATH, "one_replacement_workflow_path")
    heavy_raw = fixed(root, heavy)
    need(SOURCE_CHECKER["sha256"].encode("ascii") in heavy_raw, "replacement_binds_actual_source_checker")
    evidence = value["replacement_source_report"]
    origin = value["original_source_report"]
    need(evidence["path"] == PREFIX + "replacement-source-report.json", "one_exact_evidence_copy_path")
    need({key: evidence[key] for key in ("bytes", "sha256", "blob_sha")}
         == {key: origin[key] for key in ("bytes", "sha256", "blob_sha")}, "whole_original_evidence_copy")
    need(type(origin["path"]) is str and len(origin["path"]) > 0, "original_evidence_path")
    source = decode(fixed(root, evidence))
    need(source.get("schema") == "heptatorch.f64-mean-avx2-order-union.public-collectors-source.v1"
         and source.get("status") == "PASS_ACTUAL_TWO_PUBLIC_COLLECTORS_CPYTHON_SOURCE_ONLY",
         "actual_replacement_source_pass")
    need(source.get("source_checker") == SOURCE_CHECKER, "actual_source_report_program")
    for key in ("actual_CPython", "source_only", "all_complete_source_inputs_unchanged",
                "all_serialization_controls_passed"):
        need(source.get(key) is True, "actual_source_true_" + key)
    for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                "numerical_tensor_math_performed", "numerical_modes_invoked",
                "full_PyTorch_qualification", "source_only_qualification_transferred", "primary_present"):
        need(source.get(key) is False, "actual_source_false_" + key)
    need(source.get("complete_retention_errors") == [], "source_retention_complete")
    collectors = source.get("collectors")
    need(type(collectors) is list and len(collectors) == 2
         and all(row.get("status") == "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY" for row in collectors),
         "both_actual_public_collectors_source")
    return dict(activation=pin, program=value["program"], source_checker=SOURCE_CHECKER,
                replacement_public_heavy=heavy, replacement_source_report=evidence,
                original_source_report=origin, original_run_qualification_transferred=False,
                replacement_native_qualification_claimed=False)

def request(token, method, path, output, report):
    need((method, path) in {("GET", RUN_PATH), ("GET", JOB_PATH), ("POST", CANCEL_PATH)}, "exact_api_allowlist")
    need(len(report["requests"]) < 7, "bounded_request_count")
    if method == "POST":
        need(not report["post_attempted"], "at_most_one_ordinary_post")
        report["post_attempted"] = True
    ordinal = len(report["requests"])
    row = dict(ordinal=ordinal, method=method, host="api.github.com", path=path,
               started_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               status="ENTERED")
    report["requests"].append(row)
    save(output, "receipt.json", encoded(report))
    connection = http.client.HTTPSConnection("api.github.com", timeout=REQUEST_TIMEOUT,
                                             context=ssl.create_default_context())
    try:
        connection.request(method, path, body=None,
                           headers={"Authorization": "Bearer " + token,
                                    "Accept": "application/vnd.github+json",
                                    "X-GitHub-Api-Version": "2026-03-10",
                                    "User-Agent": "HeptaTorch-exact-Public11-51217321878-cancellation"})
        response = connection.getresponse()
        row["http_status"] = response.status
        if method == "POST":
            report["cancel_accepted"] = response.status == 202
        raw = response.read(MAX_RESPONSE + 1)
        need(len(raw) <= MAX_RESPONSE, "bounded_complete_api_body")
        need(token.encode("utf-8") not in raw, "credential_not_in_response_evidence")
        row["body"] = save(output, "api-response-%02d.json" % ordinal, raw)
        request_id = response.getheader("X-GitHub-Request-Id", "")
        need(re.fullmatch(r"[A-Za-z0-9:-]{0,128}", request_id) is not None
             and token not in request_id, "bounded_nonsecret_request_id")
        row["github_request_id"] = request_id
        row["status"] = "COMPLETE"
        save(output, "receipt.json", encoded(report))
        if method == "GET":
            need(response.status == 200, "metadata_http_not_200")
            return decode(raw)
        return response.status
    except BaseException as error:
        row["status"] = "ERROR"
        row["error_type"] = type(error).__module__ + "." + type(error).__name__
        row["guard"] = str(error) if isinstance(error, Refused) else None
        save(output, "receipt.json", encoded(report))
        raise
    finally:
        connection.close()

def snapshot(token, output, report, role):
    run = request(token, "GET", RUN_PATH, output, report)
    job = request(token, "GET", JOB_PATH, output, report)
    action = decision(run, job, require_active_step=role != "single_post_readback")
    row = dict(role=role, decision=action, run_terminal=run.get("status") == "completed",
               job_terminal=job.get("status") == "completed", **summary(run, job))
    report["snapshots"].append(row)
    save(output, "receipt.json", encoded(report))
    return action, run, job

def interrupt(signum, frame):
    raise Refused("bounded_execution_deadline_or_signal")

def execute(args):
    root = args.repository.absolute()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh_output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.one-time-public11-cancellation.receipt.v1",
                  status="ENTERED", target=TARGET, requests=[], snapshots=[],
                  post_attempted=False, cancel_accepted=False, force_cancel_used=False,
                  other_runs_mutated=False, numerical_tests_changed=False,
                  old_run_pass_claimed=False, replacement_native_pass_claimed=False)
    handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGALRM, signal.SIGINT, signal.SIGTERM)}
    for sig in handlers:
        signal.signal(sig, interrupt)
    signal.setitimer(signal.ITIMER_REAL, TOTAL_DEADLINE)
    result = 1
    try:
        report["caller"] = caller(root)
        report["replacement"] = replacement(root, args.activation_sha256)
        token = os.environ.pop("GITHUB_TOKEN_FOR_EXACT_CANCEL", "")
        need(type(token) is str and len(token) >= 20 and "\n" not in token and "\r" not in token, "one_ephemeral_github_token")
        action, run, job = snapshot(token, output, report, "initial")
        if action == "SKIPPED_TERMINAL":
            report["status"] = "SKIPPED_TERMINAL"
            result = 0
        else:
            action, run, job = snapshot(token, output, report, "immediately_before_post")
            if action == "SKIPPED_TERMINAL":
                report["status"] = "SKIPPED_TERMINAL"
                result = 0
            else:
                report["status"] = "EXACT_IDENTITY_RECHECKED_PENDING_ONE_ORDINARY_POST"
                status = request(token, "POST", CANCEL_PATH, output, report)
                need(status in (202, 409), "ordinary_cancel_http_not_202_or_409")
                report["cancel_accepted"] = status == 202
                action, run, job = snapshot(token, output, report, "single_post_readback")
                if status == 409:
                    need(action == "SKIPPED_TERMINAL", "ordinary_cancel_conflict_still_active_no_retry")
                    report["status"] = "SKIPPED_TERMINAL_RACE_HTTP_409"
                elif action == "SKIPPED_TERMINAL":
                    report["status"] = ("ORDINARY_CANCEL_ACCEPTED_RUN_TERMINAL_OBSERVED"
                                        if run.get("status") == "completed" else
                                        "ORDINARY_CANCEL_ACCEPTED_JOB_TERMINAL_RUN_PENDING")
                else:
                    report["status"] = "ORDINARY_CANCEL_ACCEPTED_TERMINAL_PENDING"
                result = 0
    except BaseException as error:
        report["status"] = "REFUSED_OR_FAILED_NO_AUTOMATIC_RETRY"
        report["error"] = dict(type=type(error).__module__ + "." + type(error).__name__,
                               guard=str(error) if isinstance(error, Refused) else None)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        report["finished_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        fact = save(output, "receipt.json", encoded(report))
        print(json.dumps(dict(status=report["status"], post_attempted=report["post_attempted"],
                              cancel_accepted=report["cancel_accepted"], complete_receipt=fact), sort_keys=True))
    return result

def selftest(output):
    output = output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh_selftest_output")
    output.mkdir(parents=True)
    run = dict(id=TARGET["run_id"], run_attempt=1, head_sha=TARGET["head_sha"],
               head_branch=BRANCH, path=TARGET["workflow_path"], event="push",
               url=API + RUN_PATH, repository=dict(full_name=REPOSITORY),
               head_repository=dict(full_name=REPOSITORY), status="in_progress", conclusion=None)
    job = dict(id=TARGET["job_id"], run_id=TARGET["run_id"], head_sha=TARGET["head_sha"],
               name="native", run_url=API + RUN_PATH, url=API + JOB_PATH,
               status="in_progress", conclusion=None,
               steps=[dict(number=48, name=TARGET["step_name"], status="in_progress", conclusion=None)])
    rows = []
    def case(name, r, j, wanted):
        try:
            actual = decision(r, j)
        except Refused:
            actual = "REFUSED"
        need(actual == wanted, "source_control_" + name)
        rows.append(dict(name=name, status="PASS", actual=actual))
    case("exact_active_scope", copy.deepcopy(run), copy.deepcopy(job), "CANCEL_READY")
    r = copy.deepcopy(run); r.update(status="completed", conclusion="cancelled")
    j = copy.deepcopy(job); j.update(status="completed", conclusion="cancelled")
    case("terminal_run_and_job_skip", r, j, "SKIPPED_TERMINAL")
    case("terminal_job_skip", copy.deepcopy(run), j, "SKIPPED_TERMINAL")
    for key, value in (("id", 51217321879), ("run_attempt", 2), ("head_sha", "0" * 40),
                       ("head_branch", "main"), ("path", ".github/workflows/codeql.yml"),
                       ("event", "workflow_dispatch"), ("url", API + RUN_PATH + "0"),
                       ("repository", dict(full_name="other/repository")),
                       ("head_repository", dict(full_name="other/repository"))):
        r = copy.deepcopy(run); r[key] = value
        case("refuse_run_" + key, r, copy.deepcopy(job), "REFUSED")
    for key, value in (("id", 158203305828), ("run_id", 51217321879), ("head_sha", "0" * 40),
                       ("name", "CodeQL"), ("run_url", API + RUN_PATH + "0"),
                       ("url", API + JOB_PATH + "0"), ("run_attempt", 2)):
        j = copy.deepcopy(job); j[key] = value
        case("refuse_job_" + key, copy.deepcopy(run), j, "REFUSED")
    j = copy.deepcopy(job); j["steps"][0]["status"] = "completed"
    case("preserve_archive_phase", copy.deepcopy(run), j, "REFUSED")
    r = copy.deepcopy(run); r["id"] += 1; r["status"] = "completed"
    case("terminal_identity_mismatch_still_refuses", r, copy.deepcopy(job), "REFUSED")
    sample = b"complete bounded source-only file IO\n"
    save(output, "bounded-file-positive.bin", sample)
    need(bounded_file(output / "bounded-file-positive.bin") == sample, "actual_bounded_file_positive")
    rows.append(dict(name="actual_bounded_file_complete_readback", status="PASS", actual="EXACT_BYTES"))
    oversized = output / "bounded-file-oversize.bin"
    with oversized.open("xb") as stream:
        stream.truncate(MAX_LOCAL + 1)
    try:
        bounded_file(oversized)
    except Refused as error:
        need(str(error) == "bounded_regular_input_size", "oversize_refused_at_stat_before_read")
    else:
        raise Refused("oversize_file_was_accepted")
    finally:
        oversized.unlink()
    rows.append(dict(name="actual_oversize_file_refused_before_read", status="PASS", actual="REFUSED"))
    report = dict(schema="heptatorch.one-time-public11-cancellation.source-controls.v1",
                  status="PASS_ACTUAL_CPYTHON_FIXED_TARGET_DECISION_CONTROLS",
                  actual_CPython=True, actual_file_IO=True, actual_HTTP=False, actual_cancellation=False,
                  count=len(rows), controls=rows)
    fact = save(output, "source-controls.json", encoded(report))
    print(json.dumps(dict(status=report["status"], count=report["count"], report=fact), sort_keys=True))
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--activation-sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return selftest(args.output)
    need(args.repository is not None and re.fullmatch(r"[0-9a-f]{64}", args.activation_sha256 or "") is not None,
         "explicit_repository_and_fixed_activation")
    return execute(args)

if __name__ == "__main__":
    sys.exit(main())
