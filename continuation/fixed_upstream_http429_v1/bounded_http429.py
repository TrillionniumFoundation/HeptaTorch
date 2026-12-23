#!/usr/bin/env python3
"""Bounded HTTP429 retries around unchanged fixed upstream source custodians."""
import argparse
from email.utils import parsedate_to_datetime, formatdate
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import urllib.error
import urllib.request

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def whole(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary fixed source file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size and all(getattr(before, f) == getattr(after, f) for f in fields),
         "whole source unchanged during read")
    return raw

def save_owned(path, value):
    """Replace only this invocation's already-created ordinary report."""
    need(path.is_file() and not path.is_symlink(), "owned ordinary transport report")
    pending = path.with_name(path.name + ".next")
    raw = encode(value)
    with pending.open("xb") as stream:
        stream.write(raw)
    need(whole(pending) == raw, "complete transport report write")
    os.replace(pending, path)
    need(whole(path) == raw, "complete transport report readback")

def retry_delay(value, attempt, wall_time):
    if value is None:
        return float(15 * (2 ** (attempt - 1)))
    need(isinstance(value, str) and 0 < len(value) <= 256, "bounded Retry-After header")
    value = value.strip()
    if value and all("0" <= char <= "9" for char in value):
        delay = float(int(value))
    else:
        when = parsedate_to_datetime(value)
        need(when is not None and when.tzinfo is not None, "absolute Retry-After HTTP date")
        delay = max(0.0, when.timestamp() - wall_time)
    need(math.isfinite(delay) and delay >= 0, "finite nonnegative Retry-After delay")
    return max(1.0, delay)

class RetryTransport:
    def __init__(self, opener, allowed, report, checkpoint, budget=900.0,
                 monotonic=time.monotonic, wall=time.time, sleeper=time.sleep):
        need(0 < budget <= 900, "fixed bounded retry budget")
        self.opener, self.allowed, self.report, self.checkpoint = opener, frozenset(allowed), report, checkpoint
        self.clock, self.wall, self.sleep = monotonic, wall, sleeper
        self.start, self.budget = self.clock(), float(budget)
        self.calls = 0

    def retain(self, primary=None):
        try:
            self.checkpoint()
        except BaseException as retention_error:
            if primary is not None:
                primary.add_note("Retaining HTTP transport progress also failed: " + repr(retention_error))
                raise primary from retention_error
            raise

    def __call__(self, request, *args, **kwargs):
        need(isinstance(request, urllib.request.Request) and not args and set(kwargs) == {"timeout"}
             and request.get_method() == "GET" and request.data is None,
             "unchanged fixed source GET call")
        url = request.full_url
        need(url in self.allowed and not any(k.lower() in ("authorization", "cookie", "proxy-authorization")
             for k, _ in request.header_items()), "only fixed public upstream URLs without credentials")
        requested_timeout = kwargs["timeout"]
        need(type(requested_timeout) in (int, float) and 0 < requested_timeout <= 60,
             "original bounded socket timeout")
        for attempt in range(1, 4):
            remaining = self.budget - (self.clock() - self.start)
            if remaining <= 0:
                raise TimeoutError("Fixed upstream retry budget exhausted before another request")
            self.calls += 1
            row = dict(ordinal=self.calls, url=url, attempt_for_this_GET=attempt,
                       elapsed_seconds=self.clock() - self.start, status="ENTERED")
            self.report["requests"].append(row)
            self.retain()
            try:
                response = self.opener(request, timeout=min(float(requested_timeout), remaining))
            except urllib.error.HTTPError as error:
                header = error.headers.get("Retry-After") if error.headers is not None else None
                row.update(status="HTTP_ERROR", http_status=error.code,
                           reason=str(error.reason), retry_after=header)
                if error.code != 429 or attempt == 3:
                    row["retry"] = False
                    row["stop_reason"] = "non429" if error.code != 429 else "three_attempts_exhausted"
                    self.retain(error)
                    raise
                try:
                    delay = retry_delay(header, attempt, self.wall())
                except (TypeError, ValueError, OverflowError) as invalid:
                    row.update(retry=False, stop_reason="invalid_retry_after",
                               retry_after_error=type(invalid).__name__ + ": " + str(invalid))
                    self.retain(error)
                    error.add_note("Retry-After could not be honored; the original HTTP error is propagated.")
                    raise error from invalid
                remaining = self.budget - (self.clock() - self.start)
                if delay >= remaining:
                    row.update(retry=False, stop_reason="retry_after_exceeds_remaining_budget",
                               requested_delay_seconds=delay, remaining_seconds=max(0.0, remaining))
                    self.retain(error)
                    error.add_note("Retry-After exceeds the remaining fixed budget; no earlier request was sent.")
                    raise
                row.update(retry=True, requested_delay_seconds=delay,
                           remaining_seconds=remaining, next_url_unchanged=True)
                try:
                    error.close()
                except BaseException as close_error:
                    error.add_note("Closing the rejected response also failed: " + repr(close_error))
                    raise error from close_error
                self.retain(error)
                # Deadline is checked again after sleep. The server's delay is never shortened.
                self.sleep(delay)
            except BaseException as error:
                row.update(status="NON_HTTP_FAILURE", error=type(error).__name__ + ": " + str(error))
                self.retain(error)
                raise
            else:
                row.update(status="ORIGINAL_RESPONSE_RETURNED", http_status=response.status,
                           final_url=response.geturl(), response_replaced=False)
                try:
                    self.retain()
                except BaseException as retention_error:
                    try:
                        response.close()
                    except BaseException as close_error:
                        retention_error.add_note("Closing the original response also failed: " + repr(close_error))
                    raise retention_error
                # The original custodian performs all status, URL, length, EOF and digest checks.
                return response
        raise AssertionError("unreachable retry loop")

def selftest():
    checks = []
    url = "https://raw.githubusercontent.com/pytorch/pytorch/" + "a" * 40 + "/fixed.cpp"
    request = urllib.request.Request(url, headers={"User-Agent": "fixed-source-test"})
    class Clock:
        def __init__(self):
            self.value, self.sleeps = 0.0, []
        def now(self):
            return self.value
        def wall(self):
            return 1700000000.0 + self.value
        def sleep(self, seconds):
            self.sleeps.append(seconds)
            self.value += seconds
    class Response:
        status = 200
        def geturl(self):
            return url
    def run(sequence, budget=900.0):
        clock, seen, report = Clock(), [], dict(requests=[])
        queue = list(sequence)
        def opener(actual, timeout):
            need(actual is request and 0 < timeout <= 60, "same actual request and socket bound")
            seen.append((actual, timeout))
            value = queue.pop(0)
            if isinstance(value, BaseException):
                raise value
            return value
        adapter = RetryTransport(opener, {url}, report, lambda:None, budget,
                                 clock.now, clock.wall, clock.sleep)
        result, error = None, None
        try:
            result = adapter(request, timeout=60)
        except BaseException as caught:
            error = caught
        return result, error, clock, seen, report
    def http(code, retry=None):
        headers = {} if retry is None else {"Retry-After": retry}
        return urllib.error.HTTPError(url, code, "original error", headers, io.BytesIO(b"original body"))
    response = Response()
    r, e, c, seen, report = run([response])
    need(r is response and e is None and len(seen) == 1 and not c.sleeps,
         "successful response is the same original object")
    checks.append("original successful response returned unchanged")
    first = http(429, "2")
    r, e, c, seen, report = run([first, response])
    need(r is response and e is None and c.sleeps == [2.0] and len(seen) == 2,
         "Retry-After seconds honored before identical request")
    checks.append("HTTP429 seconds followed by original response")
    errors = [http(429, "2") for _ in range(3)]
    r, e, c, seen, report = run(errors)
    need(e is errors[-1] and r is None and len(seen) == 3 and c.sleeps == [2.0, 2.0],
         "exact third original error retained, no fourth request")
    checks.append("exact original error after three attempts")
    for status in (403, 404, 500):
        original = http(status, "2")
        r, e, c, seen, report = run([original])
        need(e is original and len(seen) == 1 and not c.sleeps, "non429 is never retried")
        checks.append("original HTTP%d never retried" % status)
    original = http(429, "30")
    r, e, c, seen, report = run([original], budget=10)
    need(e is original and len(seen) == 1 and not c.sleeps,
         "Retry-After exceeding budget is not shortened")
    checks.append("server delay exceeding budget preserves refusal")
    original = http(429, formatdate(1700000003, usegmt=True))
    r, e, c, seen, report = run([original, response])
    need(r is response and e is None and c.sleeps == [3.0], "Retry-After date honored")
    checks.append("absolute HTTP-date honored")
    original = http(429, "invalid")
    r, e, c, seen, report = run([original])
    need(e is original and not c.sleeps and len(seen) == 1, "invalid header cannot cause early retry")
    checks.append("invalid Retry-After preserves original failure")
    original = http(429)
    r, e, c, seen, report = run([original, response])
    need(r is response and c.sleeps == [15.0], "bounded fallback backoff")
    checks.append("absent header uses fixed fallback delay")
    def unexpected(*args, **kwargs):
        raise AssertionError("unexpected transport call")
    guard = RetryTransport(unexpected, {url}, dict(requests=[]), lambda:None)
    for invalid in (urllib.request.Request(url + "?different=1"),
                    urllib.request.Request(url, data=b"not a GET")):
        try:
            guard(invalid, timeout=60)
        except ValueError:
            checks.append("nonfixed source request rejected before transport")
        else:
            raise AssertionError("nonfixed request admitted")
    original = http(429, "2")
    r, e, c, seen, report = run([original], budget=2)
    need(e is original and not c.sleeps and len(seen) == 1,
         "exact deadline cannot leave a zero-timeout retry")
    checks.append("Retry-After exactly at deadline is not shortened")
    clock = Clock()
    expired = RetryTransport(unexpected, {url}, dict(requests=[]), lambda:None, 10,
                             clock.now, clock.wall, clock.sleep)
    clock.value = 11
    try:
        expired(request, timeout=60)
    except TimeoutError:
        checks.append("elapsed deadline rejects before a new transport call")
    else:
        raise AssertionError("expired transport invoked")
    original = OSError("unchanged transport failure")
    r, e, c, seen, report = run([original])
    need(e is original and not c.sleeps and len(seen) == 1, "nonHTTP exception identity preserved")
    checks.append("nonHTTP failure is neither replaced nor retried")
    original = http(429, "2")
    clock, calls = Clock(), []
    def raises_http(actual, timeout):
        calls.append(actual)
        raise original
    saves = []
    def fails_second_checkpoint():
        saves.append(True)
        if len(saves) == 2:
            raise OSError("progress retention failure")
    guarded = RetryTransport(raises_http, {url}, dict(requests=[]), fails_second_checkpoint, 60,
                             clock.now, clock.wall, clock.sleep)
    try:
        guarded(request, timeout=60)
    except urllib.error.HTTPError as caught:
        need(caught is original and len(calls) == 1 and not clock.sleeps
             and any("progress" in note for note in caught.__notes__),
             "progress failure preserves the original HTTP exception")
        checks.append("secondary retention failure preserves primary HTTP error")
    else:
        raise AssertionError("retention failure was ignored")
    return dict(schema="heptatorch.upstream429.finite-transport-controls.v1",
                status="PASS", actual_CPython=True, actual_HTTP=False, actual_native=False,
                checks=checks, count=len(checks))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--profile", choices=("properties", "objects"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated unoptimized CPython3.12")
    config_raw = whole(args.input)
    need(hashlib.sha256(config_raw).hexdigest() == args.input_sha256, "whole fixed transport input")
    config = json.loads(config_raw)
    need(identity(whole(Path(__file__))) == config["program_identity"], "whole transport program")
    root = args.root.absolute()
    need(root == root.resolve(strict=True), "canonical fixed original checkout")
    report_path = args.report.absolute()
    need(report_path == report_path.resolve() and not report_path.exists(), "fresh ordinary transport report")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("xb") as stream:
        stream.write(b"{}\n")
    report = dict(schema="heptatorch.upstream429.actual-source-transport.v1", status="RUNNING",
                  profile=args.profile, input_identity=identity(config_raw), requests=[],
                  original_custodians_modified=False, original_verifiers_modified=False,
                  actual_native=False, actual_Torch=False, runtime_qualification_granted=False)
    original_open = urllib.request.urlopen
    failure = None
    try:
        report["controls"] = selftest()
        captured = {}
        for pin in config["original_files"]:
            path = root / pin["path"]
            need(path.resolve(strict=True) == path and path.is_relative_to(root), "fixed original source path")
            raw = whole(path)
            need(identity(raw) == {key:pin[key] for key in ("blob_sha", "bytes", "sha256")},
                 "whole fixed original source " + pin["path"])
            captured[pin["path"]] = raw
        allowed = set()
        for relative in config["profiles"][args.profile]["agreements"]:
            value = json.loads(captured[relative])
            need(value["source_commit"] == config["source_commit"]
                 and value["wheel_git_commit"] == config["wheel_git_commit"], "two fixed original Git commits")
            for row in value["files"]:
                for key in ("source_commit", "wheel_git_commit"):
                    allowed.add("https://raw.githubusercontent.com/pytorch/pytorch/" +
                                value[key] + "/" + row["path"])
        source = config["profiles"][args.profile]["program"]
        path = root / source
        specification = importlib.util.spec_from_file_location("fixed_upstream_custodian_with_bounded_transport", path)
        module = importlib.util.module_from_spec(specification)
        exec(compile(captured[source], str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        checkpoint = lambda: save_owned(report_path, report)
        report["allowed_complete_source_URLs"] = sorted(allowed)
        report["retry_budget_seconds"] = 900
        report["maximum_attempts_per_original_GET"] = 3
        transport = RetryTransport(original_open, allowed, report, checkpoint)
        checkpoint()
        need(urllib.request.urlopen is original_open, "original opener preserved before scoped adapter")
        urllib.request.urlopen = transport
        try:
            module.capture(args.output)
        finally:
            urllib.request.urlopen = original_open
        result = module.verify(args.output)
        report["complete_original_verifier_result"] = result
        for relative, raw in captured.items():
            need(whole(root / relative) == raw, "original complete source still unchanged")
        report["status"] = "PASS_ORIGINAL_COMPLETE_SOURCE_VERIFIER"
    except BaseException as error:
        failure = error
        report["status"] = "FAIL_ORIGINAL_SOURCE_CAPTURE"
        report["complete_error"] = traceback.format_exc()
    finally:
        urllib.request.urlopen = original_open
        try:
            save_owned(report_path, report)
        except BaseException as retention_error:
            if failure is None:
                failure = retention_error
            else:
                failure.add_note("Retaining transport report also failed: " + repr(retention_error))
        print(json.dumps(dict(status=report["status"], request_attempts=len(report["requests"]),
                              report=str(report_path), actual_native=False), sort_keys=True), flush=True)
    if failure is not None:
        raise failure

if __name__ == "__main__":
    main()
