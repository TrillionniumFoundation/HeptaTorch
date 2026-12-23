#!/usr/bin/env python3
"""Cancel only four exact duplicate old-source runs caused by a broad path trigger."""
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

PREFIX = "continuation/one_time_superseded4019_cancel_7696dfad_v1/"
WORKFLOW = ".github/workflows/hia-one-time-superseded4019-cancel-7696dfad.yml"
REPOSITORY = "TrillionniumFoundation/HeptaTorch"
BRANCH = "hia/continuation-20261215"
API = "https://api.github.com"
TARGETS = json.loads("[{\"run_id\":51270340835,\"head_sha\":\"7696dfad2a56d5ebb6d8dc2c0cc619b44627949a\",\"workflow_path\":\".github/workflows/hia-f64-mean-avx2-order-public-native-qualification.yml\",\"run_attempt\":1},{\"run_id\":51270340772,\"head_sha\":\"7696dfad2a56d5ebb6d8dc2c0cc619b44627949a\",\"workflow_path\":\".github/workflows/hia-f64-mean-avx2-order-union-source.yml\",\"run_attempt\":1},{\"run_id\":51270340899,\"head_sha\":\"7696dfad2a56d5ebb6d8dc2c0cc619b44627949a\",\"workflow_path\":\".github/workflows/hia-f64-mean-avx2-order-union-pipeline-source.yml\",\"run_attempt\":1},{\"run_id\":51270340742,\"head_sha\":\"7696dfad2a56d5ebb6d8dc2c0cc619b44627949a\",\"workflow_path\":\".github/workflows/hia-f64-mean-avx2-order-public-native-source.yml\",\"run_attempt\":1}]")
PROTECTED_RUNS = (51270340881, 51267627560, 51268546473, 51269128105)
MAX_RESPONSE = 262144
MAX_LOCAL = 8388608
REQUEST_TIMEOUT = 15
TOTAL_DEADLINE = 300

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


def run_path(target):
    need(target in TARGETS and type(target["run_id"]) is int
         and target["run_id"] not in PROTECTED_RUNS, "exact_four_target_allowlist")
    return "/repos/" + REPOSITORY + "/actions/runs/" + str(target["run_id"])

def decision(run, target):
    path = run_path(target)
    need(type(run) is dict, "complete_run_metadata_object")
    for key, wanted in (("id", target["run_id"]), ("run_attempt", 1),
                        ("head_sha", target["head_sha"]), ("head_branch", BRANCH),
                        ("path", target["workflow_path"]), ("event", "push"),
                        ("url", API + path)):
        need(type(run.get(key)) is type(wanted) and run.get(key) == wanted,
             "run_identity_" + key)
    need(run.get("repository", {}).get("full_name") == REPOSITORY, "run_repository")
    need(run.get("head_repository", {}).get("full_name") == REPOSITORY, "run_head_repository")
    if run.get("status") == "completed":
        return "SKIPPED_TERMINAL"
    need(run.get("status") in ("queued", "in_progress") and run.get("conclusion") is None,
         "only_exact_queued_or_active_duplicate")
    return "CANCEL_READY"

def summary(run):
    return {key: run.get(key) for key in
            ("id", "run_attempt", "head_sha", "head_branch", "path", "event",
             "status", "conclusion", "updated_at")}

def caller(root):
    need(root.resolve(strict=True) == root and root.is_dir()
         and root == Path(os.environ.get("GITHUB_WORKSPACE", "")).resolve(strict=True),
         "canonical_repository")
    need(Path(__file__).resolve(strict=True) == root / PREFIX / "cancel_exact_four.py",
         "one_fixed_program_path")
    expected = dict(GITHUB_REPOSITORY=REPOSITORY, GITHUB_REF="refs/heads/" + BRANCH,
                    GITHUB_EVENT_NAME="push", GITHUB_RUN_ATTEMPT="1",
                    GITHUB_API_URL=API, GITHUB_SERVER_URL="https://github.com",
                    GITHUB_WORKFLOW_REF=REPOSITORY + "/" + WORKFLOW + "@refs/heads/" + BRANCH)
    for key, wanted in expected.items():
        need(os.environ.get(key) == wanted, "caller_" + key)
    head = os.environ.get("GITHUB_SHA", "")
    need(re.fullmatch(r"[0-9a-f]{40}", head) is not None, "caller_commit")
    own = os.environ.get("GITHUB_RUN_ID", "")
    need(own.isdigit() and int(own) > 0 and int(own) not in
         [row["run_id"] for row in TARGETS] + list(PROTECTED_RUNS), "different_caller_run")
    return dict(run_id=int(own), head_sha=head, workflow_path=WORKFLOW, run_attempt=1)

def activation(root, sha256):
    raw = bounded_file(root / PREFIX / "activation.json")
    need(hashlib.sha256(raw).hexdigest() == sha256, "workflow_bound_activation")
    value = decode(raw)
    need(value["schema"] == "heptatorch.exact-four-superseded4019-cancellation.activation.v1"
         and value["targets"] == TARGETS and value["protected_runs"] == list(PROTECTED_RUNS)
         and value["state"] == "ARMED_EXACT_DUPLICATE_OLD_SOURCE_RUNS",
         "exact_immutable_activation")
    need(fixed(root, value["program"]) == bounded_file(Path(__file__).absolute()),
         "whole_executing_program")
    expected = {row["workflow_path"] for row in TARGETS}
    need(set(row["path"] for row in value["corrected_trigger_workflows"]) == expected,
         "exact_four_trigger_corrections")
    for pin in value["corrected_trigger_workflows"]:
        body = fixed(root, pin)
        header = body.split(b"permissions:", 1)[0]
        need(b"- '!continuation/f64_mean_avx2_order_union_v1/export-closure-v1/**'" in header
             and b"workflow_dispatch:" in header
             and ("      - " + pin["path"] + "\n").encode() not in header,
             "corrected_old_source_trigger_scope")
    need(value["replacement_SOURCE_workflow"]["path"] ==
         ".github/workflows/hia-f64-mean-avx2-export-closure-source.yml",
         "preserved_new_SOURCE_workflow")
    fixed(root, value["replacement_SOURCE_workflow"])
    fixed(root, value["original_failure_finding"])
    fixed(root, value["root_export_integration_review"])
    return dict(activation=identity(raw), program=value["program"],
                exact_target_count=4, protected_runs=list(PROTECTED_RUNS),
                corrected_trigger_workflows=value["corrected_trigger_workflows"],
                numerical_or_SOURCE_result_reclassified=False)

def request(token, method, target, output, report):
    path = run_path(target) + ("/cancel" if method == "POST" else "")
    need(method in ("GET", "POST"), "only_fixed_GET_or_ordinary_cancel")
    need(len(report["requests"]) < 16, "bounded_sixteen_requests")
    key = str(target["run_id"])
    if method == "POST":
        need(key not in report["post_attempted"], "at_most_one_POST_per_exact_target")
        report["post_attempted"].append(key)
    ordinal = len(report["requests"])
    row = dict(ordinal=ordinal, method=method, host="api.github.com", path=path,
               run_id=target["run_id"], status="RESERVED_BEFORE_REQUEST")
    report["requests"].append(row)
    save(output, "receipt.json", encoded(report))
    connection = http.client.HTTPSConnection("api.github.com", timeout=REQUEST_TIMEOUT,
                                             context=ssl.create_default_context())
    try:
        connection.request(method, path, body=None,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2026-03-10",
                     "User-Agent": "HeptaTorch-four-exact-duplicate-run-cancellation"})
        response = connection.getresponse()
        row["http_status"] = response.status
        raw = response.read(MAX_RESPONSE + 1)
        need(len(raw) <= MAX_RESPONSE and token.encode("utf-8") not in raw,
             "bounded_nonsecret_complete_response")
        row["body"] = save(output, "api-response-%02d.json" % ordinal, raw)
        row["status"] = "COMPLETE"
        save(output, "receipt.json", encoded(report))
        if method == "GET":
            need(response.status == 200, "metadata_HTTP_200")
            return decode(raw)
        need(response.status in (202, 409), "ordinary_cancel_HTTP_202_or_409")
        return response.status
    except BaseException as error:
        row["status"] = "FAILED_NO_RETRY"
        row["error"] = dict(type=type(error).__module__ + "." + type(error).__name__,
                            guard=str(error) if isinstance(error, Refused) else None)
        save(output, "receipt.json", encoded(report))
        raise
    finally:
        connection.close()

def interrupt(signum, frame):
    raise Refused("bounded_execution_deadline_or_signal")

def execute(args):
    root, output = args.repository.absolute(), args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh_output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.exact-four-superseded4019-cancellation.receipt.v1",
        status="ENTERED", targets=TARGETS, protected_runs=list(PROTECTED_RUNS),
        requests=[], outcomes=[], post_attempted=[], force_cancel_used=False,
        other_runs_mutated=False, numerical_or_SOURCE_result_reclassified=False)
    handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGALRM, signal.SIGINT, signal.SIGTERM)}
    for sig in handlers:
        signal.signal(sig, interrupt)
    signal.setitimer(signal.ITIMER_REAL, TOTAL_DEADLINE)
    result = 1
    try:
        report["caller"] = caller(root)
        report["activation"] = activation(root, args.activation_sha256)
        token = os.environ.pop("GITHUB_TOKEN_FOR_EXACT_CANCEL", "")
        need(type(token) is str and len(token) >= 20 and "\n" not in token and "\r" not in token,
             "one_ephemeral_token")
        for target in TARGETS:
            outcome = dict(target=target, snapshots=[], status="ENTERED")
            report["outcomes"].append(outcome)
            initial = request(token, "GET", target, output, report)
            action = decision(initial, target)
            outcome["snapshots"].append(dict(role="initial", decision=action, run=summary(initial)))
            if action == "SKIPPED_TERMINAL":
                outcome["status"] = action
                continue
            before = request(token, "GET", target, output, report)
            action = decision(before, target)
            outcome["snapshots"].append(dict(role="immediately_before_post", decision=action,
                                              run=summary(before)))
            if action == "SKIPPED_TERMINAL":
                outcome["status"] = action
                continue
            status = request(token, "POST", target, output, report)
            outcome["cancel_HTTP_status"] = status
            outcome["ordinary_cancel_accepted"] = status == 202
            after = request(token, "GET", target, output, report)
            action = decision(after, target)
            outcome["snapshots"].append(dict(role="single_post_readback", decision=action,
                                              run=summary(after)))
            if status == 409:
                need(action == "SKIPPED_TERMINAL", "conflict_still_active_no_retry")
                outcome["status"] = "SKIPPED_TERMINAL_RACE_HTTP409"
            else:
                outcome["status"] = ("ORDINARY_CANCEL_ACCEPTED_TERMINAL_OBSERVED"
                    if action == "SKIPPED_TERMINAL" else "ORDINARY_CANCEL_ACCEPTED_TERMINAL_PENDING")
            save(output, "receipt.json", encoded(report))
        need(len(report["outcomes"]) == 4, "complete_four_decisions")
        report["status"] = "COMPLETE_EXACT_FOUR_DECISIONS_NO_QUALIFICATION"
        result = 0
    except BaseException as error:
        report["status"] = "REFUSED_OR_FAILED_NO_AUTOMATIC_RETRY"
        report["error"] = dict(type=type(error).__module__ + "." + type(error).__name__,
                              guard=str(error) if isinstance(error, Refused) else None)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        fact = save(output, "receipt.json", encoded(report))
        print(json.dumps(dict(status=report["status"], complete_receipt=fact,
                              ordinary_POST_attempts=len(report["post_attempted"])), sort_keys=True))
    return result

def selftest(output):
    output = output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh_SOURCE_output")
    output.mkdir(parents=True)
    rows = []
    for target in TARGETS:
        run = dict(id=target["run_id"], run_attempt=1, head_sha=target["head_sha"],
                   head_branch=BRANCH, path=target["workflow_path"], event="push",
                   url=API+run_path(target), repository=dict(full_name=REPOSITORY),
                   head_repository=dict(full_name=REPOSITORY), status="queued", conclusion=None)
        for status, expected in (("queued", "CANCEL_READY"), ("in_progress", "CANCEL_READY"),
                                 ("completed", "SKIPPED_TERMINAL")):
            case = copy.deepcopy(run); case["status"] = status
            if status == "completed":
                case["conclusion"] = "success"
            need(decision(case, target) == expected, "actual_fixed_decision_"+status)
            rows.append(dict(run_id=target["run_id"], case=status, passed=True))
        changes = (("id", 51270340881), ("run_attempt", 2), ("head_sha", "0"*40),
                   ("head_branch", "main"), ("path", ".github/workflows/codeql.yml"),
                   ("event", "workflow_dispatch"), ("url", API+run_path(target)+"0"),
                   ("repository", dict(full_name="other/repository")),
                   ("head_repository", dict(full_name="other/repository")))
        for key, value in changes:
            case = copy.deepcopy(run); case[key] = value
            try:
                decision(case, target)
            except Refused:
                rows.append(dict(run_id=target["run_id"], case="refuse_"+key, passed=True))
            else:
                raise Refused("SOURCE_wrong_target_accepted_"+key)
    need(len(rows) == 48 and len({row["run_id"] for row in rows}) == 4,
         "complete_four_by_twelve_controls")
    report = dict(schema="heptatorch.exact-four-superseded4019-cancellation.source.v1",
        status="PASS_ACTUAL48_EXACT_TARGET_SOURCE_CONTROLS", controls=rows, count=48,
        actual_CPython=True, actual_HTTP=False, actual_cancellation=False)
    fact = save(output, "source-controls.json", encoded(report))
    print(json.dumps(dict(status=report["status"], report=fact), sort_keys=True))
    return 0

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--activation-sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,
         "isolated_unoptimized_CPython312")
    if args.self_test:
        return selftest(args.output)
    need(args.repository is not None and re.fullmatch(r"[0-9a-f]{64}", args.activation_sha256 or ""),
         "explicit_fixed_activation")
    return execute(args)

if __name__ == "__main__":
    sys.exit(main())
