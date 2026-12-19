"""Actual CPython persistence checks for the isolated Tensor request journal."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
import types

def require(value, why):
    if not value:
        raise AssertionError(why)

def load_source(path):
    raw = path.read_bytes()
    module = types.ModuleType("heptatorch_tensor_request_journal_under_test")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    require(path.read_bytes() == raw, "whole journal source unchanged during import")
    return module, dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode("utf-8")

def finish(row, frame, status="SUCCESS"):
    result = dict(row)
    result.update(status=status, native_frame=frame,
        response=dict(bytes=16, sha256=hashlib.sha256(str(frame).encode()).hexdigest()),
        native_status=0 if status == "SUCCESS" else 4, response_records=0)
    return result

class Meter:
    def __init__(self, stream, short=False):
        self.stream, self.short = stream, short
        self.writes, self.reads = [], []
    def __getattr__(self, name):
        return getattr(self.stream, name)
    def write(self, raw):
        at = self.stream.tell()
        result = self.stream.write(raw[:-1] if self.short else raw)
        self.writes.append(dict(offset=at, requested=len(raw), written=result))
        return result
    def read(self, count=-1):
        at = self.stream.tell()
        raw = self.stream.read(count)
        self.reads.append(dict(offset=at, requested=count, received=len(raw)))
        return raw

def child(module_path, log_path):
    module, unused = load_source(Path(module_path))
    journal = module.EventJournal(Path(log_path))
    row = journal.start([1])
    journal.finish(finish(row, 1))
    journal.start([2])
    print(json.dumps(journal.snapshot(), sort_keys=True), flush=True)
    os._exit(17)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize and __debug__, "actual isolated unoptimized CPython3.12")
    source = args.source.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    module, source_pin = load_source(source)
    report = dict(schema="heptatorch.public.tensor-journal.cpython-checks.v1",
        status="FAIL_OR_INCOMPLETE", source=source_pin, cases=[], failures=[],
        Python_executed=True, native_executed=False, Torch_executed=False,
        Tensor_runtime_integrated=False, numerical_qualification=False)
    def check(label, fn):
        result = fn()
        report["cases"].append(dict(label=label, status="PASS", result=result))
    def rejected(label, operation, allowed=(module.JournalError,)):
        try:
            operation()
        except allowed as error:
            return dict(label=label, exception=type(error).__name__, message=str(error))
        raise AssertionError("negative control did not refuse: " + label)
    try:
        def roundtrip():
            log = module.EventJournal(output / "roundtrip.jsonl")
            events = []
            for i, opcodes in enumerate(([], [1], [202], [65535], [39, 41])):
                row = log.start(opcodes)
                terminal = finish(row, i + 1, "NATIVE_REFUSAL" if i == 3 else "SUCCESS")
                log.finish(terminal)
                events.append(json.loads(json.dumps(terminal)))
                terminal["opcodes"].append(7)
            parsed = log.read_complete()
            require(parsed["complete_request_events"] == events, "all final fields and order unchanged")
            require(parsed["records"] == 10 and parsed["started"] == parsed["finished"] == 5
                    and parsed["open_ordinal"] is None, "whole request population")
            pinned = log.snapshot()
            log.close(); log.close()
            reread = module.read_event_log(log.path, pinned["identity"])
            require(reread["complete_request_events"] == events, "closed complete independent readback")
            return dict(events=5, records=10, complete_bytes=pinned["identity"],
                        final_events=events, caller_mutation_did_not_change_disk=True)
        check("all complete request fields and final original array", roundtrip)

        def failure_event():
            log = module.EventJournal(output / "failure-event.jsonl")
            row = log.start([39])
            row.update(status="TRANSPORT_OR_PROTOCOL_FAILURE",
                       error=dict(type="EOFError", message="actual fixture EOF"))
            log.finish(row)
            result = log.read_complete()
            require(result["complete_request_events"] == [row], "original failure retained verbatim")
            log.close()
            return dict(complete_failure_event=row)
        check("terminal protocol failure remains in complete history", failure_event)

        def transitions():
            log = module.EventJournal(output / "transitions.jsonl")
            refusals = [
                rejected("finish without start", lambda: log.finish(dict(
                    ordinal=0, opcodes=[], status="SUCCESS"))),
                rejected("boolean opcode", lambda: log.start([True])),
                rejected("negative opcode", lambda: log.start([-1])),
                rejected("oversized opcode", lambda: log.start([65536])),
                rejected("tuple instead of complete opcode list", lambda: log.start((1,))),
            ]
            row = log.start([1])
            before = log.path.read_bytes()
            refusals.append(rejected("overlapping start", lambda: log.start([2])))
            wrong = finish(row, 1); wrong["ordinal"] = 1
            refusals.append(rejected("wrong request ordinal", lambda: log.finish(wrong)))
            wrong = finish(row, 1); wrong["opcodes"] = [2]
            refusals.append(rejected("wrong original opcode order", lambda: log.finish(wrong)))
            refusals.append(rejected("start is not terminal", lambda: log.finish(row)))
            require(log.path.read_bytes() == before, "invalid transitions wrote no bytes")
            log.finish(finish(row, 1))
            refusals.append(rejected("duplicate terminal", lambda: log.finish(finish(row, 1))))
            require(log.read_complete()["started"] == 1, "one complete original request retained")
            log.close()
            refusals.append(rejected("write after close", lambda: log.start([])))
            return dict(refusals=refusals)
        check("invalid input and state transitions refuse without I/O", transitions)

        def growing():
            reports = []
            for count in (32, 128, 512):
                log = module.EventJournal(output / ("scale-" + str(count) + ".jsonl"))
                meter = Meter(log._stream); log._stream = meter
                for ordinal in range(count):
                    row = log.start([39])
                    log.finish(finish(row, ordinal + 1))
                expected = log.snapshot()
                at = 0
                for write in meter.writes:
                    require(write["offset"] == at and write["requested"] == write["written"],
                            "each actual write starts at previous EOF and writes once")
                    at += write["written"]
                require(len(meter.writes) == 2 * count and at == expected["identity"]["bytes"],
                        "actual written bytes equal final complete log extent")
                require(sum(row["received"] for row in meter.reads) == at,
                        "append verification reads each new byte once")
                require(log._pending is None and not any(
                    isinstance(v, list) for k, v in vars(log).items() if k != "_stream"),
                    "writer stores no request-history list")
                result = log.read_complete()
                require(len(result["complete_request_events"]) == count
                        and result["finished"] == count, "all scaling records reconstructed")
                reports.append(dict(requests=count, actual_write_calls=len(meter.writes),
                    actual_written_bytes=at, append_readback_bytes=sum(row["received"] for row in meter.reads),
                    complete_identity=expected["identity"]))
                log.close()
            require(reports[2]["actual_written_bytes"] < 4.2 * reports[1]["actual_written_bytes"]
                    and reports[1]["actual_written_bytes"] < 4.2 * reports[0]["actual_written_bytes"],
                    "four times as many events remains within complete linear serialized-byte growth")
            return dict(workloads=reports, wall_clock_speedup_measured=False,
                        every_write_at_prior_EOF=True, every_new_byte_read_once=True)
        check("measured append I/O scales with complete serialized bytes", growing)

        def interruption():
            path = output / "crash.jsonl"
            completed = subprocess.run([sys.executable, "-I", "-S", "-B",
                str(Path(__file__).resolve()), "--crash-child", str(source), str(path)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False)
            (output / "crash-child.stdout").write_bytes(completed.stdout)
            (output / "crash-child.stderr").write_bytes(completed.stderr)
            require(completed.returncode == 17 and completed.stderr == b"",
                    "actual child terminates abruptly after durable unfinished request")
            expected = json.loads(completed.stdout)
            retained = module.read_event_log(path, expected["identity"], require_terminal=False)
            require(retained["started"] == 2 and retained["finished"] == 1
                    and retained["open_ordinal"] == 1
                    and retained["complete_request_events"][1] ==
                        dict(ordinal=1, opcodes=[2], status="STARTED"),
                    "complete prior result and unmatched start survive abrupt process exit")
            refusal = rejected("unfinished request cannot be qualified as terminal",
                lambda: module.read_event_log(path, expected["identity"]))
            return dict(actual_child_returncode=17, complete_retained_identity=retained["identity"],
                        unfinished_ordinal=1, terminal_refusal=refusal)
        check("actual process exit preserves unmatched start without false completion", interruption)

        def short_write():
            log = module.EventJournal(output / "short-write.jsonl")
            log._stream = Meter(log._stream, short=True)
            refusal = rejected("short append", lambda: log.start([1]))
            require(log.snapshot()["failed"] is True and log.snapshot()["records"] == 0,
                    "partial append never commits counters or digest")
            blocked = rejected("failed writer stays failed", lambda: log.start([1]))
            log.close()
            malformed = rejected("partial stored record remains invalid",
                lambda: module.read_event_log(log.path, require_terminal=False))
            return dict(refusal=refusal, blocked=blocked, partial_record=malformed)
        check("actual partial write poisons writer and cannot manufacture a valid result", short_write)

        def sync_failure():
            log = module.EventJournal(output / "sync-failure.jsonl")
            original = module.os.fsync
            def fail_sync(fd):
                raise OSError(5, "injected storage sync failure")
            try:
                module.os.fsync = fail_sync
                refusal = rejected("fsync error", lambda: log.start([1]), (OSError,))
            finally:
                module.os.fsync = original
            require(log.snapshot()["failed"] is True and log.snapshot()["records"] == 0,
                    "failed durability does not advance committed state")
            blocked = rejected("write after failed sync", lambda: log.start([1]))
            previous = log.snapshot()["identity"]
            log.close()
            mismatch = rejected("uncommitted bytes cannot satisfy prior identity",
                lambda: module.read_event_log(log.path, previous, require_terminal=False))
            return dict(refusal=refusal, blocked=blocked, committed_identity_refusal=mismatch)
        check("fsync failure remains failure with original bytes retained", sync_failure)

        def changed_files():
            results = []
            for mode in ("replace", "hardlink", "same-size-change"):
                path = output / ("changed-" + mode + ".jsonl")
                log = module.EventJournal(path)
                if mode == "replace":
                    path.rename(output / "replaced-original.jsonl")
                    path.write_bytes(b"")
                elif mode == "hardlink":
                    os.link(path, output / "extra-link.jsonl")
                else:
                    row = log.start([1])
                    log.finish(finish(row, 1))
                    raw = path.read_bytes()
                    with path.open("r+b") as stream:
                        stream.write(b"[" + raw[1:])
                        stream.flush(); os.fsync(stream.fileno())
                refusal = rejected(mode, lambda: log.start([1]))
                require(log.snapshot()["failed"] is True, "physical file change poisons writer")
                log.close()
                results.append(refusal)
            return dict(refusals=results)
        check("replacement hardlink and same-size mutation refuse", changed_files)

        def malformed():
            cases = []
            start = dict(ordinal=0, opcodes=[1], status="STARTED")
            done = finish(start, 1)
            def envelope(sequence, phase, event, previous):
                return dict(schema=module.SCHEMA, sequence=sequence,
                    previous_sha256=previous, phase=phase, event=event)
            def vector(records):
                digest = hashlib.sha256(); rows = []
                for i, (phase, event, change) in enumerate(records):
                    item = envelope(i, phase, event, digest.hexdigest())
                    item.update(change)
                    raw = encode(item); rows.append(raw); digest.update(raw)
                return b"".join(rows)
            vectors = {
                "finish-without-start": vector([("finish", done, {})]),
                "overlap": vector([("start", start, {}), ("start", dict(start, ordinal=1), {})]),
                "wrong-ordinal": vector([("start", start, {}), ("finish", dict(done, ordinal=1), {})]),
                "wrong-opcode": vector([("start", start, {}), ("finish", dict(done, opcodes=[2]), {})]),
                "wrong-phase": vector([("start", start, {}), ("unknown", done, {})]),
                "wrong-sequence": vector([("start", start, {"sequence":True})]),
                "wrong-prefix": vector([("start", start, {"previous_sha256":"0"*64})]),
                "unknown-envelope-field": vector([("start", start, {"surplus":1})]),
                "wrong-schema": vector([("start", start, {"schema":"wrong"})]),
                "nonterminal-finish": vector([("start", start, {}), ("finish", start, {})]),
            }
            base = vector([("start", start, {}), ("finish", done, {})])
            vectors["truncated-line"] = base[:-1]
            vectors["duplicate-key"] = base.replace(b'"sequence":0', b'"sequence":0,"sequence":0', 1)
            vectors["oversized-line"] = b" " * (module.MAX_RECORD_BYTES + 1) + b"\n"
            for name, raw in vectors.items():
                path = output / ("malformed-" + name + ".jsonl")
                path.write_bytes(raw)
                cases.append(rejected(name,
                    lambda p=path: module.read_event_log(p, require_terminal=False)))
            good = output / "expected-identity.jsonl"; good.write_bytes(base)
            cases.append(rejected("wrong whole expected identity",
                lambda: module.read_event_log(good, dict(bytes=len(base),sha256="0"*64))))
            return dict(refusals=cases)
        check("complete independent reader refuses malformed chain and event records", malformed)

        def fork_control():
            log = module.EventJournal(output / "fork-control.jsonl")
            readfd, writefd = os.pipe()
            child_pid = os.fork()
            if child_pid == 0:
                os.close(readfd)
                try:
                    log.start([1])
                    message = b"UNEXPECTED_SUCCESS"
                except module.JournalError as error:
                    message = str(error).encode()
                os.write(writefd, message)
                os.close(writefd)
                os._exit(0)
            os.close(writefd)
            data = os.read(readfd, 65536); os.close(readfd)
            pid, status = os.waitpid(child_pid, 0)
            require(pid == child_pid and os.waitstatus_to_exitcode(status) == 0
                    and b"cannot cross a fork" in data and log.path.read_bytes() == b"",
                    "child cannot use inherited journal writer")
            row = log.start([]); log.finish(finish(row, 1))
            require(log.read_complete()["finished"] == 1, "parent writer remains valid")
            log.close()
            return dict(actual_fork_refusal=data.decode(), parent_finished=1)
        check("actual fork refuses inherited writer and preserves parent use", fork_control)

        require(source.read_bytes() == Path(args.source).read_bytes()
                and hashlib.sha256(source.read_bytes()).hexdigest() == source_pin["sha256"],
                "complete source remains unchanged after all actual checks")
        report["status"] = "PASS_ACTUAL_CPYTHON_JOURNAL_PERSISTENCE_ONLY"
    except BaseException:
        report["failures"].append(traceback.format_exc())
        raise
    finally:
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        (output / "report.json").write_bytes(raw)
        require((output / "report.json").read_bytes() == raw, "complete actual report readback")
        print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)

if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--crash-child":
        child(sys.argv[2], sys.argv[3])
    else:
        main()
