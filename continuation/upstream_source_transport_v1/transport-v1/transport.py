#!/usr/bin/env python3
"""Run fixed upstream source capture with bounded, recorded HTTP retries."""
import argparse
import base64
import email.utils
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import sys
import time
import traceback
import urllib.error
import urllib.request

INPUT_PATH = "continuation/upstream_source_transport_v1/transport-v1/transport-inputs.json"
POLICY = dict(max_attempts=5, opening_deadline_seconds=180,
              capture_deadline_seconds=900, original_request_timeout_seconds=60,
              backoff_seconds=[1, 2, 4, 8],
              retry_http_statuses=[429] + list(range(500, 600)))
ENTRY_ORDER = dict(reference=("reference",), properties=("reference", "properties"),
                   object=("reference", "properties", "object"))
COUNTS = dict(reference=15, properties=23, object=6)
USER_AGENTS = dict(reference="HeptaTorch-fixed-dtype-source-custody/1",
                   properties="HeptaTorch-fixed-dtype-property-sources/1",
                   object="HeptaTorch-fixed-dtype-object-sources/1")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def error_value(error):
    return dict(module=type(error).__module__, type=type(error).__name__,
                message=str(error), repr=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def whole(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical original regular file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single ordinary original file")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
             for s in (opened, closed, after)) and len(raw) == before.st_size,
         "whole file and physical identity unchanged")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={k: getattr(before, k) for k in fields})


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    after, fact = whole(path)
    need(after == raw, "entire fresh record read back")
    return fact


def emit_complete(role, raw):
    fact = identity(raw)
    count = (len(raw) + 12287) // 12288
    print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.begin.v1",
                         role=role, complete_identity=fact, part_count=count), sort_keys=True), flush=True)
    for ordinal, offset in enumerate(range(0, len(raw), 12288)):
        part = raw[offset:offset + 12288]
        print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.part.v1",
                             role=role, ordinal=ordinal, offset_bytes=offset,
                             complete_base64=base64.b64encode(part).decode("ascii"),
                             **identity(part)), sort_keys=True), flush=True)
    print(json.dumps(dict(schema="heptatorch.fixed-upstream.complete-record.end.v1",
                         role=role, complete_identity=fact, part_count=count), sort_keys=True), flush=True)


def read_pin(root, pin):
    relative = PurePosixPath(pin["path"])
    need(not relative.is_absolute() and str(relative) == pin["path"]
         and all(p not in ("", ".", "..") for p in relative.parts), "fixed relative input")
    raw, fact = whole(root / relative)
    need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256", "blob_sha")}, "whole fixed input")
    return raw, fact


def load_inputs(root, transport_root, expected_sha256):
    root = Path(root).resolve(strict=True)
    transport_root = Path(transport_root).resolve(strict=True)
    need(len(expected_sha256) == 64 and all(c in "0123456789abcdef" for c in expected_sha256),
         "explicit complete input identity")
    raw, fact = whole(transport_root / INPUT_PATH)
    need(hashlib.sha256(raw).hexdigest() == expected_sha256, "complete transport input SHA256")
    inputs = json.loads(raw)
    need(inputs["schema"] == "heptatorch.fixed-upstream.bounded-http-transport-input.v1"
         and inputs["policy"] == POLICY and set(inputs["entries"]) == set(ENTRY_ORDER)
         and set(inputs["agreements"]) == set(ENTRY_ORDER), "fixed transport protocol and original sources")
    pins = [inputs["transport_program"], inputs["original_supervisor"]]
    pins += [inputs["entries"][k] for k in ("reference", "properties", "object")]
    pins += [inputs["agreements"][k] for k in ("reference", "properties", "object")]
    need(len({p["path"] for p in pins}) == 8, "all eight exact source inputs")
    complete, facts = {}, {INPUT_PATH: fact}
    for pin in pins:
        source_root = transport_root if pin == inputs["transport_program"] else root
        data, observed = read_pin(source_root, pin)
        complete[pin["path"]] = data
        facts[pin["path"]] = observed
        if pin["path"].endswith(".py"):
            compile(data, str(source_root / pin["path"]), "exec", dont_inherit=True, optimize=0)
    need(Path(__file__).resolve() == transport_root / inputs["transport_program"]["path"],
         "actual complete transport entry in the separately bound current checkout")
    return root, transport_root, inputs, complete, facts


def request_sequence(inputs, complete, entry):
    rows = []
    for kind in ENTRY_ORDER[entry]:
        profile = json.loads(complete[inputs["agreements"][kind]["path"]])
        need(profile["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
             and profile["wheel_git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and len(profile["files"]) == COUNTS[kind]
             and len({r["path"] for r in profile["files"]}) == COUNTS[kind],
             "all original source pairs at the same two immutable commits")
        for source in profile["files"]:
            relative = PurePosixPath(source["path"])
            need(not relative.is_absolute() and str(relative) == source["path"]
                 and all(p not in ("", ".", "..") for p in relative.parts),
                 "original public upstream path")
            need(type(source["bytes"]) is int and source["bytes"] > 0
                 and len(source["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in source["sha256"]),
                 "whole original content identity")
            for key in ("source_commit", "wheel_git_commit"):
                rows.append(dict(url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                                 profile[key] + "/" + source["path"],
                                 user_agent=USER_AGENTS[kind], original_module=inputs["entries"][kind],
                                 expected_content={k: source[k] for k in ("bytes", "sha256")}))
    need(len(rows) == dict(reference=30, properties=76, object=88)[entry],
         "original complete request sequence")
    return rows


class TransportDeadline(TimeoutError):
    pass


def alarm_deadline(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TransportDeadline("fixed upstream transport deadline expired")
    signal.setitimer(signal.ITIMER_REAL, remaining)


def retry_after(headers, wall_time):
    values = [] if headers is None else list(headers.get_all("Retry-After", []))
    parsed, invalid = [], []
    unbounded = False
    for value in values:
        text = value.strip()
        if text.isascii() and text.isdecimal():
            delta = text.lstrip("0") or "0"
            if len(delta) > 12:
                unbounded = True
            else:
                parsed.append(float(int(delta)))
            continue
        try:
            stamp = email.utils.parsedate_to_datetime(text)
            if stamp.tzinfo is None:
                raise ValueError("HTTP-date requires an explicit time zone")
            seconds = max(0.0, stamp.timestamp() - wall_time)
            if not math.isfinite(seconds):
                raise ValueError("finite Retry-After date")
            parsed.append(seconds)
        except (TypeError, ValueError, OverflowError) as error:
            invalid.append(dict(value=value, error=repr(error)))
    return dict(complete_values=values, parsed_seconds=parsed,
                invalid_values=invalid, exceeds_finite_opening_deadline=unbounded,
                required_delay_seconds=max(parsed, default=0.0))


class RetryingOpen:
    """Only retry opening the exact next original idempotent GET."""
    def __init__(self, open_once, sequence, output, capture_deadline):
        self.open_once, self.sequence = open_once, sequence
        self.output = Path(output).absolute()
        need(self.output.resolve() == self.output and not self.output.exists(),
             "fresh canonical transport attempts directory")
        self.output.mkdir(parents=True)
        self.capture_deadline = capture_deadline
        self.completed = 0
        self.records = []
        self.active_phase = "capture"
        self.active_deadline = capture_deadline

    def arm(self, deadline, phase):
        self.active_phase, self.active_deadline = phase, deadline
        alarm_deadline(deadline)

    def interrupted(self, number, frame):
        raise TransportDeadline("fixed upstream " + self.active_phase + " deadline expired")

    def save_attempt(self, row, body=None):
        ordinal = len(self.records)
        if body is not None:
            row["complete_returned_HTTP_error_body"] = write_new(
                self.output / ("%04d-http-error-body.bin" % ordinal), body)
            emit_complete("http-error-body-%04d" % ordinal, body)
        raw = encode(row)
        fact = write_new(self.output / ("%04d-attempt.json" % ordinal), raw)
        self.records.append(dict(ordinal=ordinal, fact=fact, value=row))
        emit_complete("http-attempt-%04d" % ordinal, raw)

    def open(self, request, *args, **kwargs):
        need(isinstance(request, urllib.request.Request) and not args
             and set(kwargs) == {"timeout"} and kwargs["timeout"] == 60,
             "unchanged original urllib Request and timeout contract")
        need(self.completed < len(self.sequence), "no additional unplanned source requests")
        fixed = self.sequence[self.completed]
        headers = dict(request.headers)
        need(request.get_method() == "GET" and request.data is None
             and request.full_url == fixed["url"]
             and {k.lower(): v for k, v in headers.items()} == {"user-agent": fixed["user_agent"]}
             and request.unredirected_hdrs == {}, "exact original idempotent URL and configured headers")
        opening_deadline = min(self.capture_deadline, time.monotonic() + 180)
        self.arm(opening_deadline, "opening")
        try:
            for attempt in range(1, 6):
                remaining = opening_deadline - time.monotonic()
                if remaining <= 0:
                    raise TransportDeadline("fixed opening deadline expired before a request")
                current = urllib.request.Request(request.full_url, data=None, headers=headers,
                    origin_req_host=request.origin_req_host, unverifiable=request.unverifiable, method="GET")
                need(current.full_url == request.full_url and current.headers == headers,
                     "each attempt has the identical original URL and configured headers")
                row = dict(schema="heptatorch.fixed-upstream.http-attempt.v1",
                    request_ordinal=self.completed, attempt=attempt,
                    url=request.full_url, configured_headers=headers,
                    method="GET", original_timeout_seconds=60,
                    effective_timeout_seconds=min(60.0, remaining),
                    request_opening_deadline_seconds=180, capture_deadline_seconds=900)
                started = time.monotonic()
                try:
                    response = self.open_once(current, timeout=min(60.0, remaining))
                except urllib.error.HTTPError as error:
                    row["complete_original_error"] = error_value(error)
                    row["returned_HTTP_error"] = dict(code=error.code, reason=str(error.reason),
                        url=error.geturl(),
                        complete_header_items=list(error.headers.raw_items()) if error.headers is not None else [])
                    chunks = []
                    complete = False
                    try:
                        while True:
                            piece = error.read(65536)
                            if not piece:
                                complete = True
                                break
                            chunks.append(piece)
                    except BaseException as body_error:
                        row["HTTP_error_body_retention_error"] = error_value(body_error)
                    finally:
                        closed_ok = True
                        try:
                            error.close()
                        except BaseException as close_error:
                            closed_ok = False
                            row["HTTP_error_close_error"] = error_value(close_error)
                    row["HTTP_error_response_closed"] = closed_ok
                    row["HTTP_error_body_complete"] = complete
                    row["elapsed_opening_seconds"] = time.monotonic() - started
                    retry = retry_after(error.headers, time.time())
                    row["Retry_After"] = retry
                    delay = max(float(POLICY["backoff_seconds"][min(attempt - 1, 3)]),
                                retry["required_delay_seconds"])
                    remaining = opening_deadline - time.monotonic()
                    eligible = (error.code in POLICY["retry_http_statuses"]
                                and error.geturl() == request.full_url and complete and closed_ok
                                and attempt < 5 and not retry["exceeds_finite_opening_deadline"]
                                and delay < remaining)
                    row["retry_permitted"] = eligible
                    row["delay_before_retry_seconds"] = delay if eligible else None
                    row["remaining_opening_seconds"] = max(0.0, remaining)
                    self.save_attempt(row, b"".join(chunks))
                    if not eligible:
                        raise
                    time.sleep(delay)
                except BaseException as error:
                    row["complete_original_error"] = error_value(error)
                    row["retry_permitted"] = False
                    row["elapsed_opening_seconds"] = time.monotonic() - started
                    self.save_attempt(row)
                    raise
                else:
                    row["opening_returned"] = True
                    try:
                        if time.monotonic() >= opening_deadline:
                            raise TransportDeadline("original opening completed beyond its fixed deadline")
                        row["returned_status"] = response.status
                        row["returned_URL"] = response.geturl()
                        row["elapsed_opening_seconds"] = time.monotonic() - started
                        row["retry_permitted"] = False
                        row["content_identity_validated_here"] = False
                    except BaseException as primary:
                        row["retry_permitted"] = False
                        row["content_identity_validated_here"] = False
                        row["returned_response_close_attempted"] = True
                        try:
                            response.close()
                        except BaseException as cleanup:
                            row["returned_response_close_completed"] = False
                            row["returned_response_close_error"] = error_value(cleanup)
                            primary.add_note("original response cleanup also failed: " + repr(cleanup))
                        else:
                            row["returned_response_close_completed"] = True
                        row["complete_original_error"] = error_value(primary)
                        row["elapsed_opening_seconds"] = time.monotonic() - started
                        try:
                            self.save_attempt(row)
                        except BaseException as retention:
                            primary.add_note("original opening attempt retention also failed: " + repr(retention))
                        raise
                    try:
                        self.save_attempt(row)
                    except BaseException as primary:
                        try:
                            response.close()
                        except BaseException as cleanup:
                            primary.add_note("original response cleanup also failed: " + repr(cleanup))
                        raise
                    self.completed += 1
                    return response
            raise AssertionError("fixed five-attempt opening exhausted without an original verdict")
        finally:
            remaining = self.capture_deadline - time.monotonic()
            if remaining > 0:
                self.arm(self.capture_deadline, "capture")
            else:
                signal.setitimer(signal.ITIMER_REAL, 0)


def recheck_inputs(root, transport_root, inputs, facts):
    current = {}
    for relative, before in facts.items():
        source_root = transport_root if relative in (INPUT_PATH, inputs["transport_program"]["path"]) else root
        raw, after = whole(source_root / relative)
        need(after == before, "entire original input and physical identity unchanged")
        current[relative] = after
    return current


def load_module(root, pin, raw, name):
    path = root / pin["path"]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def worker(args):
    root, transport_root, inputs, complete, facts = load_inputs(
        args.repository, args.transport_repository, args.input_sha256)
    output = args.output.absolute()
    evidence = args.transport_output.absolute() / "worker"
    need(output.resolve() == output and not output.exists(),
         "original capture target remains fresh and canonical")
    need(evidence.resolve() == evidence and not evidence.exists(), "fresh canonical worker evidence")
    evidence.mkdir(parents=True)
    sequence = request_sequence(inputs, complete, args.entry)
    original_open = urllib.request.urlopen
    original_argv = sys.argv[:]
    original_handler = signal.getsignal(signal.SIGALRM)
    need(signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0),
         "dedicated child has no other wall-clock timer")
    transport = RetryingOpen(original_open, sequence, evidence / "attempts", time.monotonic() + 900)
    report = dict(schema="heptatorch.fixed-upstream.transport-worker.v1", status="FAIL",
        entry=args.entry, original_program=inputs["entries"][args.entry],
        original_inputs_before=facts, complete_requested_sequence=sequence,
        complete_original_error=None, secondary_errors=[], complete_attempts=[],
        original_programs_modified=False, original_content_predicates_modified=False,
        numerical_qualification=False, native_executed=False, Torch_executed=False)
    primary = None
    try:
        signal.signal(signal.SIGALRM, transport.interrupted)
        transport.arm(transport.capture_deadline, "capture")
        urllib.request.urlopen = transport.open
        pin = inputs["entries"][args.entry]
        sys.argv = [str(root / pin["path"]), "--output", str(output)]
        namespace = dict(__name__="__main__", __file__=str(root / pin["path"]),
                         __package__=None, __cached__=None)
        exec(compile(complete[pin["path"]], str(root / pin["path"]), "exec",
                     dont_inherit=True, optimize=0), namespace)
        need(transport.completed == len(sequence), "every original request returned through its fixed sequence")
        reports = ["report.json"] if args.entry == "reference" else ["original/report.json", "report.json"]
        if args.entry == "object":
            reports.append("object-source-report.json")
        report["complete_original_capture_reports"] = {}
        for relative in reports:
            raw, fact = whole(output / relative)
            report["complete_original_capture_reports"][relative] = dict(fact=fact, value=json.loads(raw))
        report["status"] = "PASS_BOUNDED_TRANSPORT_AND_COMPLETE_ORIGINAL_CAPTURE"
    except BaseException as error:
        primary = error
        report["complete_original_error"] = error_value(error)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        urllib.request.urlopen = original_open
        sys.argv = original_argv
        signal.signal(signal.SIGALRM, original_handler)
        report["complete_attempts"] = transport.records
        report["completed_original_openings"] = transport.completed
        report["expected_original_openings"] = len(sequence)
        try:
            report["original_inputs_after"] = recheck_inputs(root, transport_root, inputs, facts)
        except BaseException as error:
            report["secondary_errors"].append(error_value(error))
            report["status"] = "FAIL"
            if primary is None:
                primary = error
        raw = encode(report)
        write_new(evidence / "report.json", raw)
        emit_complete("complete-original-transport-worker", raw)
    if primary is not None:
        raise primary
    return 0


def capture(args):
    root, transport_root, inputs, complete, facts = load_inputs(
        args.repository, args.transport_repository, args.input_sha256)
    output, evidence = args.output.absolute(), args.transport_output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh original capture directory")
    need(evidence.resolve() == evidence and not evidence.exists(), "fresh transport process directory")
    need(output != evidence and output not in evidence.parents and evidence not in output.parents,
         "transport records remain outside the original capture directory")
    evidence.mkdir(parents=True)
    process = evidence / "process"
    process.mkdir()
    argv = [sys.executable, "-I", "-S", "-B", str(transport_root / inputs["transport_program"]["path"]),
            "--worker", "--repository", str(root), "--transport-repository", str(transport_root),
            "--input-sha256", args.input_sha256,
            "--entry", args.entry, "--output", str(output), "--transport-output", str(evidence)]
    intent = dict(argv=argv, cwd=str(root), timeout_seconds=900,
                  environment=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"))
    write_new(process / "intent.json", encode(intent))
    supervisor = load_module(root, inputs["original_supervisor"],
                             complete[inputs["original_supervisor"]["path"]],
                             "fixed_upstream_original_supervisor")
    report = dict(schema="heptatorch.fixed-upstream.transport-capture.v1", status="FAIL",
        original_supervisor=inputs["original_supervisor"],
        actual_original_supervisor_timeout_seconds=900, entry=args.entry,
        complete_input_identity=identity(whole(transport_root / INPUT_PATH)[0]),
        original_source_root=str(root), current_transport_source_root=str(transport_root),
        original_inputs_before=facts, original_programs_modified=False,
        original_content_predicates_modified=False, whole_original_failure_preserved=True,
        complete_primary=None, retention_errors=[], numerical_qualification=False,
        native_executed=False, Torch_executed=False)
    primary = None
    returned = None
    try:
        returned = supervisor.execute(argv, process, 900, cwd=root, mirror_stderr=True)
    except BaseException as error:
        primary = error
        report["complete_primary"] = error_value(error)
    finally:
        retained = {}
        for relative in ("process/intent.json", "process/runner.json",
                         "process/runner.stdout", "process/runner.stderr", "worker/report.json"):
            try:
                raw, fact = whole(evidence / relative)
                retained[relative] = raw
                report.setdefault("complete_files", {})[relative] = fact
                if relative.endswith(".json"):
                    report.setdefault("complete_original_JSON", {})[relative] = json.loads(raw)
            except BaseException as error:
                report["retention_errors"].append(dict(path=relative, error=error_value(error)))
        try:
            report["original_inputs_after"] = recheck_inputs(root, transport_root, inputs, facts)
        except BaseException as error:
            report["retention_errors"].append(dict(role="input-recheck", error=error_value(error)))
        if primary is None:
            try:
                need(not report["retention_errors"], "all original process files retained")
                receipt = json.loads(retained["process/runner.json"])
                child = json.loads(retained["worker/report.json"])
                need(receipt == returned and json.loads(retained["process/intent.json"]) == intent,
                     "whole original returned runner and actual saved intent")
                need(receipt["argv"] == argv and receipt["timeout_seconds"] == 900
                     and receipt["started"] and receipt["exit_code"] == 0
                     and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt["forced_cleanup"] and not receipt.get("timed_out", False)
                     and not receipt.get("execution_error")
                     and receipt["cleanup_errors"] == []
                     and receipt["running_descendants_after_cleanup"] == [],
                     "complete original supervisor verdict and strict process-tree cleanup")
                for name in ("stdout", "stderr"):
                    raw = retained["process/runner." + name]
                    need(len(raw) == receipt[name + "_bytes"]
                         and hashlib.sha256(raw).hexdigest() == receipt[name + "_sha256"],
                         "whole original process stream identity")
                need(retained["process/runner.stderr"] == b"", "successful original capture has no stderr")
                need(child["schema"] == "heptatorch.fixed-upstream.transport-worker.v1"
                     and child["status"] == "PASS_BOUNDED_TRANSPORT_AND_COMPLETE_ORIGINAL_CAPTURE"
                     and child["complete_original_error"] is None and child["secondary_errors"] == []
                     and child["completed_original_openings"] == child["expected_original_openings"]
                     == dict(reference=30, properties=76, object=88)[args.entry],
                     "all original source captures and all exact request openings completed")
                need(child["original_inputs_before"] == facts
                     and child["original_inputs_after"] == facts
                     and child["original_programs_modified"] is False
                     and child["original_content_predicates_modified"] is False,
                     "entire original source and strict-content identities unchanged")
                report["status"] = "PASS_SUPERVISED_BOUNDED_TRANSPORT_AND_ORIGINAL_SOURCE_CAPTURE"
            except BaseException as error:
                primary = error
                report["complete_primary"] = error_value(error)
        raw = encode(report)
        write_new(evidence / "report.json", raw)
        emit_complete("complete-supervised-original-source-capture", raw)
    if primary is not None:
        raise primary
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--transport-repository", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--entry", required=True, choices=tuple(ENTRY_ORDER))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--transport-output", required=True, type=Path)
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "original isolated CPython3.12 execution")
    return worker(args) if args.worker else capture(args)


if __name__ == "__main__":
    raise SystemExit(main())
