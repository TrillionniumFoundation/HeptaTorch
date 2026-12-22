#!/usr/bin/env python3
"""Controlled SOURCE regression for the complete bounded HTTP transport.

HTTP opening and most clocks are explicit fixtures. File IO, whole original
Python code, one short OS timer and two original supervised Python processes
are real. No network, tensor arithmetic, HIA compiler or Torch executes.
"""
import argparse
import contextlib
import email.message
import hashlib
import io
import json
import os
from pathlib import Path
import signal
import stat
import sys
import time
import traceback
import types
import urllib.error
import urllib.request

EXPECTED_CHECKS = 35
SCHEMA = "heptatorch.fixed-upstream.transport-source-controls.v1"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and before.st_size <= (1 << 20), "canonical bounded whole source/record")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read((1 << 20) + 1)
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(len(raw) == before.st_size and all(
        tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
        for s in (opened, closed, after)), "complete physical identity unchanged")
    fact = dict(identity=identity(raw), physical={k:getattr(after, k) for k in fields})
    if expected is not None:
        need(fact["identity"] == {k:expected[k] for k in ("bytes", "sha256", "blob_sha")},
             "exact fixed source identity")
    return raw, fact


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    seen, fact = whole(path, identity(raw))
    need(seen == raw, "whole fresh physical file readback")
    return fact


def load_complete(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def error_record(error):
    return dict(type=type(error).__name__, module=type(error).__module__,
                message=str(error), repr=repr(error),
                complete_traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def caught(action):
    try:
        returned = action()
    except BaseException as error:
        return None, error, error_record(error)
    return returned, None, None


class ControlledClock:
    def __init__(self):
        self.now, self.wall = 1000.0, 1700000000.0
        self.sleeps = []
    def monotonic(self):
        return self.now
    def time(self):
        return self.wall
    def sleep(self, seconds):
        need(seconds >= 0, "controlled sleep nonnegative")
        self.sleeps.append(seconds)
        self.now += seconds
        self.wall += seconds


class ControlledSignal:
    ITIMER_REAL = signal.ITIMER_REAL
    def __init__(self):
        self.calls = []
    def setitimer(self, which, seconds):
        need(which == self.ITIMER_REAL and seconds >= 0, "exact controlled alarm")
        self.calls.append([which, seconds])
        return (0.0, 0.0)

class Response:
    def __init__(self, url, body=b"controlled response", status=200, tail=None):
        self.url, self.status = url, status
        self.body = io.BytesIO(body)
        self.tail = list(tail) if tail is not None else None
        self.reads, self.close_count = [], 0
    def geturl(self):
        return self.url
    def read(self, amount=-1):
        self.reads.append(amount)
        if self.tail is not None:
            return self.tail.pop(0) if self.tail else b""
        return self.body.read(amount)
    def close(self):
        self.close_count += 1
        self.body.close()
    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.close()


class FaultBody:
    def __init__(self, chunks, read_error=None, close_error=None):
        self.chunks = list(chunks)
        self.read_error, self.close_error = read_error, close_error
        self.reads, self.close_count = [], 0
    def read(self, amount=-1):
        self.reads.append(amount)
        if self.chunks:
            return self.chunks.pop(0)
        if self.read_error is not None:
            raise self.read_error
        return b""
    def close(self):
        self.close_count += 1
        if self.close_error is not None:
            raise self.close_error


def headers(rows=()):
    result = email.message.Message()
    for key, value in rows:
        result[key] = value
    return result


def http_error(url, code=429, body=b"complete controlled HTTP error\x00\xff",
               header_rows=(), read_error=None, close_error=None):
    source = FaultBody([body] if body else [], read_error, close_error)
    return urllib.error.HTTPError(url, code, "controlled HTTP refusal",
                                  headers(header_rows), source), source


class ControlledOpener:
    def __init__(self, actions, clock, observations):
        self.actions, self.clock = list(actions), clock
        self.calls = []
        observations["complete_open_calls"] = self.calls
    def __call__(self, request, *, timeout):
        self.calls.append(dict(url=request.full_url, method=request.get_method(),
            headers=dict(request.headers), unredirected_headers=dict(request.unredirected_hdrs),
            data_is_none=request.data is None, timeout=timeout))
        need(self.actions, "unexpected extra HTTP opening")
        action = self.actions.pop(0)
        if isinstance(action, tuple):
            elapsed, action = action
            self.clock.now += elapsed
            self.clock.wall += elapsed
        if isinstance(action, BaseException):
            raise action
        return action

def check_attempt_files(transport, observations):
    facts = []
    for ordinal, row in enumerate(transport.records):
        need(row["ordinal"] == ordinal, "complete consecutive attempts")
        raw, fact = whole(row["fact"]["path"], row["fact"]["identity"])
        need(raw == encode(row["value"]), "whole saved original attempt equals returned record")
        facts.append(dict(ordinal=ordinal, record=fact))
        body = row["value"].get("complete_returned_HTTP_error_body")
        if body is not None:
            data, body_fact = whole(body["path"], body["identity"])
            facts[-1]["complete_error_body_identity"] = identity(data)
            facts[-1]["complete_error_body_base64"] = __import__("base64").b64encode(data).decode("ascii")
    observations["complete_attempt_file_readbacks"] = facts


def exercise(T, sequence, output, observations, actions, capture=900, request=None,
             kwargs=None, args=()):
    clock, signals = ControlledClock(), ControlledSignal()
    opener = ControlledOpener(actions, clock, observations)
    original_time, original_signal = T.time, T.signal
    T.time, T.signal = clock, signals
    try:
        transport = T.RetryingOpen(opener, sequence, output, clock.now + capture)
        if request is None:
            request = urllib.request.Request(sequence[0]["url"],
                        headers={"User-Agent": sequence[0]["user_agent"]})
        if kwargs is None:
            kwargs = {"timeout": 60}
        returned, error, record = caught(lambda: transport.open(request, *args, **kwargs))
    finally:
        T.time, T.signal = original_time, original_signal
    observations.update(complete_original_error=record, complete_attempts=transport.records,
        completed_original_openings=transport.completed, controlled_sleeps=clock.sleeps,
        controlled_alarm_calls=signals.calls, controlled_clock_final=clock.now)
    check_attempt_files(transport, observations)
    return returned, error, transport, clock, opener


def expected_error(error, kind, message=None):
    need(isinstance(error, kind), "expected original " + kind.__name__ + " refusal")
    if message is not None:
        need(message in str(error), "exact original refusal reason")

def run_controls(root, output, inputs, complete, input_facts, report):
    T = load_complete(complete[inputs["transport_program"]["path"]],
                      root / inputs["transport_program"]["path"], "transport_source_control_full")
    originals = {
        key: load_complete(complete[pin["path"]], root / pin["path"],
                           "transport_original_" + key)
        for key, pin in inputs["entries"].items()
    }
    S = load_complete(complete[inputs["original_supervisor"]["path"]],
                      root / inputs["original_supervisor"]["path"], "transport_original_supervisor")
    transport_inputs = json.loads(complete[inputs["transport_input"]["path"]])
    sequences = {key: T.request_sequence(transport_inputs, complete, key)
                 for key in ("reference", "properties", "object")}
    sequence = sequences["reference"]
    url, agent = sequence[0]["url"], sequence[0]["user_agent"]
    original_open = urllib.request.urlopen
    original_T_time, original_T_signal = T.time, T.signal
    initial_alarm_handler = signal.getsignal(signal.SIGALRM)
    initial_alarm = signal.getitimer(signal.ITIMER_REAL)
    need(initial_alarm == (0.0, 0.0), "dedicated SOURCE control process has no prior timer")

    def forbidden_network(*args, **kwargs):
        raise AssertionError("actual network is forbidden in these SOURCE controls")

    urllib.request.urlopen = forbidden_network

    def check(name, action):
        row = dict(name=name, status="ENTERED", observed={})
        report["checks"].append(row)
        case_dir = output / ("%02d-" % len(report["checks"]) + name)
        case_dir.mkdir()
        stdout, stderr = io.StringIO(), io.StringIO()
        primary = None
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                action(row["observed"], case_dir)
            row["status"] = "PASS"
        except BaseException as error:
            primary = error
            row["status"] = "FAIL"
            row["complete_original_error"] = error_record(error)
        finally:
            row["complete_console_files"] = {}
            for label, stream in (("stdout", stdout), ("stderr", stderr)):
                raw = stream.getvalue().encode("utf-8")
                path = case_dir / ("complete-control." + label)
                try:
                    fact = write_new(path, raw)
                    row["complete_console_files"][label] = dict(path=str(path), **fact)
                except BaseException as retention:
                    row["status"] = "FAIL"
                    row.setdefault("retention_errors", []).append(error_record(retention))
                    if primary is not None:
                        primary.add_note("control console retention also failed: " + repr(retention))

    def copies(directory):
        old, current = directory / "original", directory / "current"
        old.mkdir()
        current.mkdir()
        for key, raw in complete.items():
            if key == inputs["transport_input"]["path"] or key == inputs["transport_program"]["path"]:
                destination = current / key
            else:
                destination = old / key
            write_new(destination, raw)
        module = load_complete(complete[inputs["transport_program"]["path"]],
                               current / inputs["transport_program"]["path"],
                               "transport_dual_root_" + directory.name.replace("-", "_"))
        return old, current, module

    def simple_http(observed, directory, code, header_rows=(), expected_sleep=1.0):
        failure, body = http_error(url, code, header_rows=header_rows)
        response = Response(url)
        returned, error, transport, clock, opener = exercise(
            T, sequence, directory / "attempts", observed, [failure, response])
        observed["HTTP_error_source_reads"] = body.reads
        observed["HTTP_error_source_close_count"] = body.close_count
        need(returned is response and error is None and transport.completed == 1,
             "original successful response returned after one eligible HTTP opening retry")
        need(len(opener.calls) == 2 and clock.sleeps == [expected_sleep],
             "exact two openings and explicit expected delay")
        need(opener.calls[0]["url"] == opener.calls[1]["url"] == url
             and opener.calls[0]["headers"] == opener.calls[1]["headers"]
             and opener.calls[0]["method"] == opener.calls[1]["method"] == "GET",
             "same original GET URL and complete configured headers")
        first, second = [r["value"] for r in transport.records]
        need(first["returned_HTTP_error"]["code"] == code
             and first["HTTP_error_body_complete"] is True
             and first["HTTP_error_response_closed"] is True
             and first["retry_permitted"] is True
             and second["retry_permitted"] is False
             and second["content_identity_validated_here"] is False,
             "complete HTTP refusal and successful opening, without content admission")
        saved_body, _ = whole(first["complete_returned_HTTP_error_body"]["path"])
        need(saved_body == b"complete controlled HTTP error\x00\xff"
             and first["returned_HTTP_error"]["complete_header_items"] == list(header_rows),
             "all original error body bytes and duplicate header values preserved")
        need(body.close_count == 1 and body.reads == [65536, 65536],
             "entire HTTP error body read through EOF and closed once")
        need(response.reads == [] and response.close_count == 0,
             "transport leaves successful response body and lifetime to original caller")
        response.close()

    def refuse_http(observed, directory, code, error_url=None, header_rows=(), capture=900):
        failure, body = http_error(error_url or url, code, header_rows=header_rows)
        returned, error, transport, clock, opener = exercise(
            T, sequence, directory / "attempts", observed, [failure], capture=capture)
        observed["HTTP_error_source_close_count"] = body.close_count
        need(returned is None and error is failure and transport.completed == 0,
             "exact original HTTPError re-raised without successful source admission")
        need(len(opener.calls) == 1 and clock.sleeps == []
             and len(transport.records) == 1
             and transport.records[0]["value"]["retry_permitted"] is False,
             "ineligible HTTP response never retried")
        need(body.close_count == 1, "HTTP error closed exactly once")
        return transport

    def original_content_failure(observed, directory, response, expected_reason):
        observed["controlled_returned_response_body_base64"] = __import__("base64").b64encode(response.body.getvalue()).decode("ascii")
        observed["controlled_returned_tail_base64"] = None if response.tail is None else [
            __import__("base64").b64encode(x).decode("ascii") for x in response.tail]
        clock, signals = ControlledClock(), ControlledSignal()
        opener = ControlledOpener([response], clock, observed)
        saved_time, saved_signal, saved_open = T.time, T.signal, urllib.request.urlopen
        T.time, T.signal = clock, signals
        transport = T.RetryingOpen(opener, sequence, directory / "attempts", clock.now + 900)
        urllib.request.urlopen = transport.open
        try:
            returned, error, full_error = caught(
                lambda: originals["reference"].capture(directory / "original-capture"))
        finally:
            urllib.request.urlopen = saved_open
            T.time, T.signal = saved_time, saved_signal
        observed.update(complete_original_error=full_error, complete_attempts=transport.records,
                        response_reads=response.reads, response_close_count=response.close_count,
                        completed_original_openings=transport.completed, controlled_sleeps=clock.sleeps)
        check_attempt_files(transport, observed)
        expected_error(error, ValueError, expected_reason)
        need(returned is None and len(opener.calls) == 1 and clock.sleeps == []
             and transport.completed == 1 and len(transport.records) == 1,
             "original content/EOF/response refusal follows one opening, never content retry")
        need(response.close_count == 1
             and not (directory / "original-capture" / "report.json").exists(),
             "original caller closes response and does not publish a success report")
        need(transport.records[0]["value"]["content_identity_validated_here"] is False,
             "transport explicitly did not validate original source bytes")

    def supervised(observed, directory, timeout):
        child = directory / "child"
        child.mkdir()
        code = ("import sys,time;print('controlled-child-ready',flush=True);"
                "print('controlled-stderr',file=sys.stderr,flush=True);"
                + ("time.sleep(10)" if timeout else "print('controlled-child-done',flush=True)"))
        command = [sys.executable, "-I", "-S", "-B", "-c", code]
        returned, error, full_error = caught(
            lambda: S.execute(command, child, 2 if timeout else 10,
                              cwd=root, mirror_stderr=False))
        observed["complete_original_error"] = full_error
        if (child / "runner.json").exists():
            raw, fact = whole(child / "runner.json")
            saved = json.loads(raw)
            observed["complete_original_runner"] = saved
            observed["complete_original_runner_file"] = fact
        else:
            saved = None
        streams = {}
        for key in ("stdout", "stderr"):
            path = child / ("runner." + key)
            if path.exists():
                data, fact = whole(path)
                streams[key] = dict(path=str(path), complete_utf8=data.decode("utf-8"), **fact)
        observed["complete_original_streams"] = streams
        need(error is None and returned == saved and saved["started"] is True,
             "complete original process receipt equals saved full return")
        need(saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
             and saved["cleanup_errors"] == []
             and saved["running_descendants_after_cleanup"] == []
             and "execution_error" not in saved,
             "original process EOF and exact descendant cleanup")
        for key in ("stdout", "stderr"):
            need(saved[key + "_bytes"] == streams[key]["identity"]["bytes"]
                 and saved[key + "_sha256"] == streams[key]["identity"]["sha256"],
                 "complete original process stream identities")
        need("controlled-child-ready\n" in streams["stdout"]["complete_utf8"]
             and streams["stderr"]["complete_utf8"] == "controlled-stderr\n",
             "child actually entered Python and both original streams retained")
        if timeout:
            need(saved["timed_out"] is True and saved["forced_cleanup"] is True
                 and saved["exit_code"] != 0
                 and saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
                 "short real original supervisor timeout and clean exact process termination")
        else:
            need(not saved.get("timed_out", False) and saved["forced_cleanup"] is False
                 and saved["exit_code"] == 0
                 and streams["stdout"]["complete_utf8"] ==
                    "controlled-child-ready\ncontrolled-child-done\n",
                 "complete successful original supervised CPython child")


    try:
        def fixed_modules(observed, directory):
            observed["complete_fixed_inputs"] = input_facts
            observed["actual_module_paths"] = {
                "transport": T.__file__, "supervisor": S.__file__,
                **{key: value.__file__ for key, value in originals.items()}}
            observed["actual_policy"] = T.POLICY
            need(T.POLICY == dict(max_attempts=5, opening_deadline_seconds=180,
                 capture_deadline_seconds=900, original_request_timeout_seconds=60,
                 backoff_seconds=[1, 2, 4, 8],
                 retry_http_statuses=[429] + list(range(500, 600))),
                 "unchanged bounded production policy")
            need(T.POLICY == transport_inputs["policy"]
                 and transport_inputs["original_source_files_are_unchanged"] is True
                 and transport_inputs["original_content_URL_EOF_and_two_commit_equality_predicates_are_unchanged"] is True,
                 "transport declaration retains original source and content guards")
            need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.dont_write_bytecode, "actual isolated unoptimized stdlib CPython")
            for key, module in originals.items():
                need(callable(module.capture) and callable(module.profile),
                     "whole original capture module loaded without replacement functions")
            need(callable(S.execute) and callable(T.RetryingOpen.open),
                 "whole original process and transport implementations loaded")
        check("complete-fixed-modules-and-policy", fixed_modules)

        def sequences_case(observed, directory):
            observed["complete_sequences"] = sequences
            need([len(sequences[k]) for k in ("reference", "properties", "object")] == [30, 76, 88],
                 "all original request sequence populations")
            need(sequences["properties"][:30] == sequences["reference"]
                 and sequences["object"][:76] == sequences["properties"],
                 "exact existing cumulative source capture order")
            for key, expected in (("reference", 15), ("properties", 23), ("object", 6)):
                profile, raw = originals[key].profile()
                need(len(profile["files"]) == expected
                     and raw == complete[inputs["agreements"][key]["path"]],
                     "original full profile validation and exact pinned agreement")
            for rows in sequences.values():
                for left, right in zip(rows[::2], rows[1::2]):
                    need(left["expected_content"] == right["expected_content"]
                         and left["user_agent"] == right["user_agent"]
                         and "/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/" in left["url"]
                         and "/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/" in right["url"],
                         "two exact original immutable source URLs and full identity obligation")
        check("original-request-sequences", sequences_case)

        def dual_roots(observed, directory):
            old, current, module = copies(directory)
            returned = module.load_inputs(old, current, inputs["transport_input"]["sha256"])
            bound_old, bound_current, parsed, actual, facts = returned
            observed.update(original_root=str(bound_old), transport_root=str(bound_current),
                            complete_original_load_facts=facts, returned_policy=parsed["policy"])
            need(bound_old == old and bound_current == current and parsed == transport_inputs,
                 "actual separate original and current checkout roots")
            expected = {p: data for p, data in complete.items()
                        if p != inputs["transport_input"]["path"]}
            need(actual == expected and len(facts) == 9,
                 "all eight original/program inputs and manifest read in full")
            for relative, fact in facts.items():
                base = current if relative in (inputs["transport_input"]["path"],
                                                inputs["transport_program"]["path"]) else old
                need(fact["path"] == str(base / relative),
                     "exact selected physical root for every actual input")
        check("separate-original-and-transport-roots", dual_roots)

        def refused_roots(observed, directory):
            observed["subcases"] = []
            for label in ("wrong-original", "wrong-current", "modified-original"):
                row = dict(name=label)
                observed["subcases"].append(row)
                subdir = directory / label
                subdir.mkdir()
                old, current, module = copies(subdir)
                if label == "modified-original":
                    path = old / inputs["entries"]["reference"]["path"]
                    before, _ = whole(path)
                    path.write_bytes(before + b"\n# deliberate controlled source mismatch\n")
                    row["controlled_changed_file"] = dict(path=str(path), identity=identity(path.read_bytes()))
                old_arg = current if label == "wrong-original" else old
                current_arg = old if label == "wrong-current" else current
                returned, error, record = caught(
                    lambda: module.load_inputs(old_arg, current_arg, inputs["transport_input"]["sha256"]))
                row["complete_original_error"] = record
                need(returned is None and isinstance(error, (ValueError, FileNotFoundError)),
                     "wrong checkout or changed full source refuses before capture")
        check("wrong-root-and-modified-source-refusal", refused_roots)

        def returned_once(observed, directory):
            response = Response(url)
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [response])
            need(returned is response and error is None and transport.completed == 1
                 and len(opener.calls) == 1 and clock.sleeps == [],
                 "same original response returned once with no retry")
            row = transport.records[0]["value"]
            need(row["opening_returned"] is True and row["returned_status"] == 200
                 and row["returned_URL"] == url and row["content_identity_validated_here"] is False
                 and response.reads == [] and response.close_count == 0,
                 "no successful body read/close or content approval by transport")
            response.close()
        check("original-response-returned-once", returned_once)
        check("retry429-complete-body-and-headers",
              lambda o, d: simple_http(o, d, 429, [("X-Control", "first"), ("X-Control", "second")]))
        check("retry500", lambda o, d: simple_http(o, d, 500))
        check("retry599", lambda o, d: simple_http(o, d, 599))

        def exhaustion(observed, directory):
            failures = [http_error(url) for _ in range(5)]
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [row[0] for row in failures])
            observed["all_error_source_close_counts"] = [row[1].close_count for row in failures]
            need(returned is None and error is failures[-1][0] and transport.completed == 0
                 and len(opener.calls) == 5 and clock.sleeps == [1.0, 2.0, 4.0, 8.0],
                 "exact five attempts, four bounded backoffs, final original error")
            need([r["value"]["attempt"] for r in transport.records] == [1, 2, 3, 4, 5]
                 and [r["value"]["retry_permitted"] for r in transport.records] ==
                     [True, True, True, True, False]
                 and all(row[1].close_count == 1 for row in failures),
                 "all five complete HTTP records and closures retained")
        check("exact-five-attempt-exhaustion", exhaustion)

        def nonretry_codes(observed, directory, codes):
            observed["subcases"] = []
            for code in codes:
                row = dict(code=code)
                observed["subcases"].append(row)
                subdir = directory / str(code)
                subdir.mkdir()
                refuse_http(row, subdir, code)
        check("nonretry400403404", lambda o, d: nonretry_codes(o, d, (400, 403, 404)))
        check("nonretry-status-boundaries", lambda o, d: nonretry_codes(o, d, (428, 430, 499, 600)))
        check("HTTP-error-URL-mismatch",
              lambda o, d: refuse_http(o, d, 429, error_url=url + "?changed"))

        def nonHTTP(observed, directory):
            observed["subcases"] = []
            errors = [urllib.error.URLError("controlled URL opening error"),
                      OSError("controlled OS opening error"),
                      ValueError("controlled opener value error")]
            for index, original in enumerate(errors):
                row = dict(error_type=type(original).__name__)
                observed["subcases"].append(row)
                returned, error, transport, clock, opener = exercise(
                    T, sequence, directory / str(index) / "attempts", row, [original])
                need(returned is None and error is original and len(opener.calls) == 1
                     and transport.completed == 0 and clock.sleeps == []
                     and len(transport.records) == 1
                     and transport.records[0]["value"]["retry_permitted"] is False,
                     "all nonHTTP exceptions retain exact original identity without retries")
        check("nonHTTP-errors-not-retried", nonHTTP)

        def request_contract(observed, directory):
            def request(**kwargs):
                return urllib.request.Request(url, headers={"User-Agent": agent}, **kwargs)
            redirected = request()
            redirected.add_unredirected_header("X-Changed", "no")
            examples = [
                ("plain-url", url, (), {"timeout": 60}),
                ("wrong-timeout", request(), (), {"timeout": 59}),
                ("extra-keyword", request(), (), {"timeout": 60, "data": None}),
                ("positional-timeout", request(), (60,), {"timeout": 60}),
                ("POST", request(method="POST"), (), {"timeout": 60}),
                ("body", request(data=b"body"), (), {"timeout": 60}),
                ("wrong-url", urllib.request.Request(url + "?wrong", headers={"User-Agent": agent}), (), {"timeout": 60}),
                ("wrong-agent", urllib.request.Request(url, headers={"User-Agent": "wrong"}), (), {"timeout": 60}),
                ("extra-header", urllib.request.Request(url, headers={"User-Agent": agent, "X-Extra": "no"}), (), {"timeout": 60}),
                ("unredirected-header", redirected, (), {"timeout": 60}),
            ]
            observed["subcases"] = []
            for label, value, args, kwargs in examples:
                row = dict(name=label)
                observed["subcases"].append(row)
                returned, error, transport, clock, opener = exercise(
                    T, sequence, directory / label / "attempts", row, [],
                    request=value, args=args, kwargs=kwargs)
                expected_error(error, ValueError)
                need(returned is None and not opener.calls and not transport.records
                     and not clock.sleeps and transport.completed == 0,
                     "malformed request refused before any HTTP opening or attempt")
        check("original-request-contract-refusals", request_contract)


        def retry_parser(observed, directory):
            examples = [
                ([], [], 0, False, 0),
                ([("Retry-After", "7")], [7.0], 0, False, 7.0),
                ([("Retry-After", "0000000000000000000000000000003")], [3.0], 0, False, 3.0),
                ([("Retry-After", "0" * 80)], [0.0], 0, False, 0.0),
                ([("Retry-After", "2"), ("Retry-After", "7")], [2.0, 7.0], 0, False, 7.0),
                ([("Retry-After", "Tue, 14 Nov 2023 22:13:25 GMT")], [5.0], 0, False, 5.0),
                ([("Retry-After", "Tue, 14 Nov 2023 22:13:19 GMT")], [0.0], 0, False, 0.0),
                ([("Retry-After", "Tue, 14 Nov 2023 22:13:25")], [], 1, False, 0.0),
                ([("Retry-After", "not-a-date")], [], 1, False, 0.0),
                ([("Retry-After", "-1")], [], 1, False, 0.0),
                ([("Retry-After", "1234567890123")], [], 0, True, 0.0),
                ([("Retry-After", "bad"), ("Retry-After", "4")], [4.0], 1, False, 4.0),
            ]
            observed["complete_parser_rows"] = []
            for rows, parsed, invalid_count, unbounded, delay in examples:
                actual = T.retry_after(headers(rows), 1700000000.0)
                observed["complete_parser_rows"].append(dict(headers=rows, actual=actual))
                need(actual["complete_values"] == [v for k, v in rows]
                     and actual["parsed_seconds"] == parsed
                     and len(actual["invalid_values"]) == invalid_count
                     and actual["exceeds_finite_opening_deadline"] is unbounded
                     and actual["required_delay_seconds"] == delay,
                     "explicit independent Retry-After table")
            need(T.retry_after(None, 1700000000.0) == dict(
                complete_values=[], parsed_seconds=[], invalid_values=[],
                exceeds_finite_opening_deadline=False, required_delay_seconds=0.0),
                "absent Retry-After header has zero required delay")
        check("RetryAfter-explicit-parser-table", retry_parser)
        check("RetryAfter-integer-delay",
              lambda o, d: simple_http(o, d, 429, [("Retry-After", "7")], 7.0))
        check("RetryAfter-leading-zero-delay",
              lambda o, d: simple_http(o, d, 429,
                  [("Retry-After", "000000000000000000000000003")], 3.0))
        check("RetryAfter-duplicate-header-maximum",
              lambda o, d: simple_http(o, d, 429,
                  [("Retry-After", "2"), ("Retry-After", "7")], 7.0))
        check("RetryAfter-HTTP-date-delay",
              lambda o, d: simple_http(o, d, 429,
                  [("Retry-After", "Tue, 14 Nov 2023 22:13:25 GMT")], 5.0))

        def fallback(observed, directory):
            observed["subcases"] = []
            for label, value in (("expired", "Tue, 14 Nov 2023 22:13:19 GMT"),
                                 ("invalid", "not-an-HTTP-date")):
                row = dict(name=label)
                observed["subcases"].append(row)
                subdir = directory / label
                subdir.mkdir()
                simple_http(row, subdir, 429, [("Retry-After", value)], 1.0)
        check("RetryAfter-expired-and-invalid-fallback", fallback)
        check("RetryAfter-unbounded-delay-refusal",
              lambda o, d: refuse_http(o, d, 429,
                  header_rows=[("Retry-After", "1234567890123")]))
        check("RetryAfter-exact-opening-deadline-refusal",
              lambda o, d: refuse_http(o, d, 429, header_rows=[("Retry-After", "180")]))
        check("capture-deadline-clamps-opening",
              lambda o, d: refuse_http(o, d, 429,
                  header_rows=[("Retry-After", "3")], capture=3))

        def remaining_timeout(observed, directory):
            failure, source = http_error(url)
            response = Response(url)
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [(150.0, failure), response])
            need(returned is response and error is None
                 and [row["timeout"] for row in opener.calls] == [60.0, 29.0]
                 and clock.sleeps == [1.0]
                 and transport.records[0]["value"]["remaining_opening_seconds"] == 30.0,
                 "opening uses remaining 180-second budget after a slow failed opening")
            need(source.close_count == 1 and response.close_count == 0,
                 "only failed response is closed by retrying layer")
            response.close()
        check("effective-timeout-reduces-with-budget", remaining_timeout)

        def expired_capture(observed, directory):
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [], capture=0)
            expected_error(error, T.TransportDeadline)
            need(returned is None and not opener.calls and not transport.records
                 and not clock.sleeps and transport.completed == 0,
                 "already expired capture never starts an HTTP opening")
        check("expired-capture-starts-no-request", expired_capture)


        def returned_failure(observed, directory):
            original_url_error = OSError("controlled returned response URL observation failure")
            original_status_error = OSError("controlled returned response status observation failure")
            class URLFailure(Response):
                def geturl(self):
                    raise original_url_error
            class StatusFailure(Response):
                @property
                def status(self):
                    raise original_status_error
                @status.setter
                def status(self, value):
                    self._status = value
            class CloseFailure(Response):
                def close(self):
                    self.close_count += 1
                    self.body.close()
                    raise OSError("controlled returned response close failure")
            observed["subcases"] = []
            scenarios = [
                ("late-response", 181.0, Response(url), T.TransportDeadline, True),
                ("status-observation-failure", 0.0, StatusFailure(url), OSError, True),
                ("URL-observation-failure", 0.0, URLFailure(url), OSError, True),
                ("late-response-close-error", 181.0, CloseFailure(url), T.TransportDeadline, False),
            ]
            for label, elapsed, response, error_type, closed in scenarios:
                row = dict(name=label)
                observed["subcases"].append(row)
                returned, error, transport, clock, opener = exercise(
                    T, sequence, directory / label / "attempts", row, [(elapsed, response)])
                expected_error(error, error_type)
                if label == "URL-observation-failure":
                    need(error is original_url_error, "same original URL observation exception retained")
                if label == "status-observation-failure":
                    need(error is original_status_error, "same original status observation exception retained")
                row["response_close_count"] = response.close_count
                need(returned is None and transport.completed == 0
                     and len(opener.calls) == 1 and not clock.sleeps and response.close_count == 1
                     and len(transport.records) == 1,
                     "returned-but-rejected response has exactly one complete retained attempt")
                actual = transport.records[0]["value"]
                need(actual["opening_returned"] is True and actual["retry_permitted"] is False
                     and actual["content_identity_validated_here"] is False
                     and actual["returned_response_close_attempted"] is True
                     and actual["returned_response_close_completed"] is closed
                     and actual["complete_original_error"]["type"] == error_type.__name__,
                     "complete returned response failure/cleanup result before original exception")
                if label == "URL-observation-failure":
                    need(actual["returned_status"] == 200, "already observed status retained before URL failure")
                if label == "status-observation-failure":
                    need("returned_status" not in actual, "failed status read is not invented")
                need(("returned_response_close_error" in actual) is (not closed),
                     "cleanup exception separately retained without replacing primary error")
                if not closed:
                    need(any("cleanup also failed" in note for note in getattr(error, "__notes__", [])),
                         "secondary close failure is attached to the original primary exception")
        check("late-response-retained-and-closed", returned_failure)


        def actual_timer(observed, directory):
            need(T.time is time and T.signal is signal
                 and signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0),
                 "real OS alarm starts without controlled clock or prior timer")
            calls, numbers = [], []
            def slow_open(request, *, timeout):
                calls.append(dict(url=request.full_url, timeout=timeout))
                time.sleep(1)
                return Response(url)
            transport = T.RetryingOpen(slow_open, sequence, directory / "attempts",
                                       time.monotonic() + 0.15)
            before_handler = signal.getsignal(signal.SIGALRM)
            def alarm(number, frame):
                numbers.append(number)
                return transport.interrupted(number, frame)
            signal.signal(signal.SIGALRM, alarm)
            try:
                returned, error, record = caught(lambda: transport.open(
                    urllib.request.Request(url, headers={"User-Agent": agent}), timeout=60))
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, before_handler)
            observed.update(complete_original_error=record, complete_attempts=transport.records,
                            complete_open_calls=calls, actual_signal_numbers=numbers,
                            actual_short_capture_deadline_seconds=0.15,
                            production_opening_deadline_seconds=T.POLICY["opening_deadline_seconds"],
                            production_capture_deadline_seconds=T.POLICY["capture_deadline_seconds"])
            check_attempt_files(transport, observed)
            expected_error(error, T.TransportDeadline, "opening deadline expired")
            need(returned is None and numbers == [signal.SIGALRM] and len(calls) == 1
                 and transport.completed == 0 and len(transport.records) == 1
                 and transport.records[0]["value"]["retry_permitted"] is False,
                 "real SIGALRM interrupts an opening, retains original error, and does not retry")
            need(signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)
                 and signal.getsignal(signal.SIGALRM) == before_handler,
                 "actual short OS timer fully cleared and handler restored")
        check("actual-short-OS-opening-deadline", actual_timer)

        def partial_body(observed, directory):
            failure, body = http_error(url, body=b"complete returned prefix\x00\xff",
                                      read_error=OSError("controlled later HTTP body read failure"))
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [failure])
            observed["HTTP_error_source_close_count"] = body.close_count
            need(returned is None and error is failure and len(opener.calls) == 1
                 and not clock.sleeps and body.close_count == 1, "body failure never retries")
            row = transport.records[0]["value"]
            raw, _ = whole(row["complete_returned_HTTP_error_body"]["path"])
            need(raw == b"complete returned prefix\x00\xff"
                 and row["HTTP_error_body_complete"] is False
                 and row["HTTP_error_body_retention_error"]["type"] == "OSError"
                 and row["HTTP_error_response_closed"] is True
                 and row["retry_permitted"] is False,
                 "all already returned error body bytes and read exception retained")
        check("partial-error-body-retained", partial_body)

        def close_failure(observed, directory):
            failure, body = http_error(url, close_error=OSError("controlled HTTP error close failure"))
            returned, error, transport, clock, opener = exercise(
                T, sequence, directory / "attempts", observed, [failure])
            row = transport.records[0]["value"]
            observed["HTTP_error_source_close_count"] = body.close_count
            need(returned is None and error is failure and len(opener.calls) == 1
                 and not clock.sleeps and body.close_count == 1
                 and row["HTTP_error_body_complete"] is True
                 and row["HTTP_error_response_closed"] is False
                 and row["HTTP_error_close_error"]["type"] == "OSError"
                 and row["retry_permitted"] is False,
                 "HTTP error primary and complete body retained even when close fails")
        check("HTTP-error-close-failure-retained", close_failure)


        def content_identity(observed, directory):
            count = sequence[0]["expected_content"]["bytes"]
            body = b"\0" * count
            need(hashlib.sha256(body).hexdigest() != sequence[0]["expected_content"]["sha256"],
                 "controlled same-length content is different from the fixed source")
            original_content_failure(observed, directory, Response(url, body=body),
                                     "complete fixed upstream source identity")
        check("original-content-identity-rejection-no-retry", content_identity)
        check("original-EOF-rejection-no-retry",
              lambda o, d: original_content_failure(o, d,
                  Response(url, tail=[b"controlled prefix", b"unexpected trailing byte"]),
                  "complete bounded original source response"))

        def response_identity(observed, directory):
            observed["subcases"] = []
            for label, response in (("status", Response(url, status=503)),
                                     ("URL", Response(url + "?redirected"))):
                row = dict(name=label)
                observed["subcases"].append(row)
                subdir = directory / label
                subdir.mkdir()
                original_content_failure(row, subdir, response, "exact fixed public upstream URL")
        check("original-status-and-URL-rejection-no-retry", response_identity)

        def all_inputs_preserved(observed, directory):
            after = {}
            for relative, before in input_facts.items():
                raw, fact = whole(root / relative, before["identity"])
                after[relative] = fact
                need(fact == before, "complete fixed input content and physical identity unchanged")
            observed["complete_input_readbacks"] = after
            _, _, parsed, actual, facts = T.load_inputs(
                root, root, inputs["transport_input"]["sha256"])
            original_readback = T.recheck_inputs(root, root, parsed, facts)
            observed["complete_original_transport_readback"] = original_readback
            need(parsed == transport_inputs and original_readback == facts
                 and T.time is original_T_time and T.signal is original_T_signal
                 and urllib.request.urlopen is forbidden_network
                 and signal.getsignal(signal.SIGALRM) == initial_alarm_handler
                 and signal.getitimer(signal.ITIMER_REAL) == initial_alarm,
                 "all original modules, whole inputs, opener barrier and actual timer preserved")
        check("complete-original-inputs-and-timers-preserved", all_inputs_preserved)
        check("actual-original-supervisor-success", lambda o, d: supervised(o, d, False))
        check("actual-original-supervisor-short-timeout", lambda o, d: supervised(o, d, True))
    finally:
        urllib.request.urlopen = original_open
        T.time, T.signal = original_T_time, original_T_signal
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, initial_alarm_handler)
    report["process_globals_restored"] = (
        urllib.request.urlopen is original_open
        and T.time is original_T_time and T.signal is original_T_signal
        and signal.getsignal(signal.SIGALRM) == initial_alarm_handler
        and signal.getitimer(signal.ITIMER_REAL) == initial_alarm)
    need(report["process_globals_restored"], "all process-global source-control fixtures restored")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical complete control output")
    output.mkdir(parents=True)
    report = dict(schema=SCHEMA, status="FAIL", checks=[], complete_inputs={},
                  actual_CPython=True, controlled_HTTP_opener=True, actual_network=False,
                  actual_short_OS_timer_requested=True, actual_original_supervisor_requested=True,
                  native_executed=False, HIA_compiler_executed=False, Torch_executed=False,
                  numerical_tensor_math_performed=False, actual_tensor_objects_used=False,
                  controlled_clocks_are_not_actual_network_timings=True,
                  original_source_programs_modified=False,
                  original_transport_policy_modified=False,
                  complete_primary_error=None)
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and __debug__ and sys.flags.isolated and sys.flags.no_site
             and sys.dont_write_bytecode, "fixed actual isolated CPython3.12 SOURCE process")
        input_path = args.input.absolute()
        raw, input_fact = whole(input_path)
        inputs = json.loads(raw)
        need(inputs["schema"] == "heptatorch.fixed-upstream.transport-source-control-input.v1"
             and inputs["expected_checks"] == EXPECTED_CHECKS
             and len(inputs["expected_case_names"]) == EXPECTED_CHECKS
             and len(set(inputs["expected_case_names"])) == EXPECTED_CHECKS,
             "complete fixed SOURCE35 declaration")
        need(input_path == root / inputs["input_path"]
             and Path(__file__).resolve() == root / inputs["program"]["path"],
             "fixed complete controller and input paths")
        program_raw, program_fact = whole(Path(__file__), inputs["program"])
        report["complete_inputs"][inputs["input_path"]] = input_fact
        report["complete_inputs"][inputs["program"]["path"]] = program_fact
        pins = [inputs["transport_program"], inputs["transport_input"], inputs["original_supervisor"]]
        pins += [inputs["entries"][k] for k in ("reference", "properties", "object")]
        pins += [inputs["agreements"][k] for k in ("reference", "properties", "object")]
        need(len(pins) == 9 and len({p["path"] for p in pins}) == 9,
             "all nine exact original transport/module inputs")
        complete = {}
        for pin in pins:
            relative = Path(pin["path"])
            need(not relative.is_absolute() and str(relative) == pin["path"]
                 and all(part not in ("", ".", "..") for part in relative.parts),
                 "fixed ordinary relative input path")
            data, fact = whole(root / relative, pin)
            complete[pin["path"]] = data
            report["complete_inputs"][pin["path"]] = fact
            if pin["path"].endswith(".py"):
                compile(data, str(root / relative), "exec", dont_inherit=True, optimize=0)
        transport_inputs = json.loads(complete[inputs["transport_input"]["path"]])
        need(transport_inputs["transport_program"] == inputs["transport_program"]
             and transport_inputs["original_supervisor"] == inputs["original_supervisor"]
             and transport_inputs["entries"] == inputs["entries"]
             and transport_inputs["agreements"] == inputs["agreements"],
             "same complete published transport and all original source obligations")
        run_controls(root, output, inputs, complete, report["complete_inputs"], report)
        need([row["name"] for row in report["checks"]] == inputs["expected_case_names"]
             and len(report["checks"]) == EXPECTED_CHECKS
             and all(row["status"] == "PASS" for row in report["checks"]),
             "all 35 complete original controls passed in fixed order")
        final_inputs = {}
        for relative, before in report["complete_inputs"].items():
            data, after = whole(root / relative, before["identity"])
            final_inputs[relative] = after
            need(after == before, "all eleven complete source/control inputs unchanged through execution")
        report["complete_inputs_after"] = final_inputs
        report["status"] = "PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS"
    except BaseException as error:
        report["complete_primary_error"] = error_record(error)
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
    report["complete_checks"] = len(report["checks"])
    report["passed_checks"] = sum(row["status"] == "PASS" for row in report["checks"])
    raw_report = encode(report)
    report_fact = write_new(output / "source-report.json", raw_report)
    print(json.dumps(dict(schema=SCHEMA, status=report["status"],
                          complete_checks=report["complete_checks"],
                          passed_checks=report["passed_checks"],
                          source_report=report_fact["identity"]), sort_keys=True))
    if report["status"] != "PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
