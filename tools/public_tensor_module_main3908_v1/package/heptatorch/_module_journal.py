"""Append request events once and reconstruct the complete final Tensor history."""
import hashlib
import json
import os
from pathlib import Path
import stat

SCHEMA = "heptatorch.public.tensor-request-log.v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
MAX_RECORD_BYTES = 1 << 20
TERMINAL = frozenset(("SUCCESS", "NATIVE_REFUSAL", "TRANSPORT_OR_PROTOCOL_FAILURE"))


class JournalError(RuntimeError):
    pass


def require(value, reason):
    if not value:
        raise JournalError("Tensor request journal: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode("utf-8")


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate record key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda item: (_ for _ in ()).throw(JournalError("nonfinite record")))


def physical(value):
    return {key: getattr(value, key) for key in FIELDS}


def regular(path):
    require(path.is_absolute() and path.resolve(strict=True) == path,
            "canonical journal file")
    result = path.lstat()
    require(stat.S_ISREG(result.st_mode) and result.st_nlink == 1,
            "ordinary independent journal file")
    return physical(result)


def event_shape(event, ordinal, opcodes, terminal):
    require(type(event) is dict and type(event.get("ordinal")) is int
            and event["ordinal"] == ordinal and type(event.get("opcodes")) is list
            and event["opcodes"] == opcodes,
            "exact request ordinal and ordered opcodes")
    require(all(type(op) is int and 0 <= op <= 65535 for op in event["opcodes"]),
            "complete unsigned opcode list")
    if terminal:
        require(event.get("status") in TERMINAL, "terminal request status")
    else:
        require(event == dict(ordinal=ordinal, opcodes=opcodes, status="STARTED"),
                "complete original started record")


def read_event_log(path, expected=None, *, require_terminal=True):
    """Read every record, chain link and byte. An unmatched start remains explicit."""
    path = Path(path).absolute()
    before = regular(path)
    digest = hashlib.sha256()
    total = sequence = starts = finishes = 0
    events, pending = [], None
    with path.open("rb") as stream:
        require(physical(os.fstat(stream.fileno())) == before,
                "reader opened the observed complete journal")
        while True:
            raw = stream.readline(MAX_RECORD_BYTES + 1)
            if not raw:
                break
            require(len(raw) <= MAX_RECORD_BYTES and raw.endswith(b"\n"),
                    "complete bounded record and newline")
            value = decode(raw)
            require(type(value) is dict and set(value) ==
                    {"schema", "sequence", "previous_sha256", "phase", "event"},
                    "all and only record envelope fields")
            require(value["schema"] == SCHEMA and type(value["sequence"]) is int
                    and value["sequence"] == sequence
                    and value["previous_sha256"] == digest.hexdigest(),
                    "complete ordered prefix identity")
            event = value["event"]
            if value["phase"] == "start":
                require(pending is None, "no overlapping unfinished request")
                require(type(event) is dict and type(event.get("opcodes")) is list,
                        "original start opcodes")
                event_shape(event, starts, event["opcodes"], False)
                events.append(event)
                pending = event
                starts += 1
            else:
                require(value["phase"] == "finish" and pending is not None,
                        "one terminal record follows its original start")
                event_shape(event, pending["ordinal"], pending["opcodes"], True)
                events[-1] = event
                pending = None
                finishes += 1
            digest.update(raw)
            total += len(raw)
            sequence += 1
        require(physical(os.fstat(stream.fileno())) == before,
                "complete journal remains unchanged through EOF")
    require(regular(path) == before and total == before["st_size"],
            "complete physical journal remains unchanged")
    got = dict(bytes=total, sha256=digest.hexdigest())
    require(expected is None or got == expected, "complete externally expected journal identity")
    require(not require_terminal or pending is None, "every started request has a terminal record")
    return dict(schema=SCHEMA, identity=got, physical=before,
        records=sequence, started=starts, finished=finishes,
        open_ordinal=None if pending is None else pending["ordinal"],
        all_complete_records_read=True, expected_identity_checked=expected is not None,
        complete_request_events=events)


class EventJournal:
    """One writer with constant resident history; complete history is read at termination."""
    def __init__(self, path):
        self.path = Path(path).absolute()
        require(self.path.parent.resolve(strict=True) == self.path.parent
                and not self.path.exists() and not self.path.is_symlink(),
                "fresh canonical request log")
        self._stream = self.path.open("x+b")
        self._digest = hashlib.sha256()
        self._bytes = self._sequence = self._starts = self._finishes = 0
        self._pending = None
        self._closed = self._failed = False
        self._pid = os.getpid()
        self._physical = regular(self.path)
        try:
            self._stream.flush()
            os.fsync(self._stream.fileno())
            directory = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            self._physical = regular(self.path)
        except BaseException:
            self._failed = True
            self._stream.close()
            self._closed = True
            raise

    def _live(self):
        require(os.getpid() == self._pid, "writer cannot cross a fork")
        require(not self._closed and not self._failed, "writer is closed or failed")

    def _check_file(self):
        self._live()
        try:
            require(regular(self.path) == self._physical
                    and physical(os.fstat(self._stream.fileno())) == self._physical
                    and self._physical["st_size"] == self._bytes,
                    "complete prior file identity and extent")
        except BaseException:
            self._failed = True
            raise

    def _append(self, phase, event):
        self._check_file()
        raw = encode(dict(schema=SCHEMA, sequence=self._sequence,
            previous_sha256=self._digest.hexdigest(), phase=phase, event=event))
        require(len(raw) <= MAX_RECORD_BYTES, "bounded complete event envelope")
        try:
            self._stream.seek(self._bytes)
            require(self._stream.write(raw) == len(raw), "whole new record written")
            self._stream.flush()
            os.fsync(self._stream.fileno())
            self._stream.seek(self._bytes)
            require(self._stream.read(len(raw)) == raw and self._stream.read(1) == b"",
                    "new record independently read through EOF")
            after = regular(self.path)
            require(physical(os.fstat(self._stream.fileno())) == after
                    and after["st_size"] == self._bytes + len(raw)
                    and all(after[key] == self._physical[key]
                            for key in ("st_dev", "st_ino", "st_mode", "st_nlink")),
                    "same file and exact newly completed extent")
        except BaseException:
            self._failed = True
            raise
        self._digest.update(raw)
        self._bytes += len(raw)
        self._sequence += 1
        self._physical = after

    def start(self, opcodes):
        self._live()
        require(self._pending is None, "one request at a time")
        require(type(opcodes) is list
                and all(type(op) is int and 0 <= op <= 65535 for op in opcodes),
                "complete unsigned opcode list")
        event = dict(ordinal=self._starts, opcodes=list(opcodes), status="STARTED")
        self._append("start", event)
        self._pending = dict(ordinal=event["ordinal"], opcodes=list(event["opcodes"]))
        self._starts += 1
        return event

    def finish(self, event):
        self._live()
        require(self._pending is not None, "a started request is required")
        event_shape(event, self._pending["ordinal"], self._pending["opcodes"], True)
        self._append("finish", event)
        self._pending = None
        self._finishes += 1

    def snapshot(self):
        return dict(schema=SCHEMA, path=str(self.path),
            identity=dict(bytes=self._bytes, sha256=self._digest.hexdigest()),
            records=self._sequence, started=self._starts, finished=self._finishes,
            open_ordinal=None if self._pending is None else self._pending["ordinal"],
            failed=self._failed, closed=self._closed)

    def read_complete(self, *, require_terminal=True):
        self._check_file()
        result = read_event_log(self.path, self.snapshot()["identity"],
                                require_terminal=require_terminal)
        require(result["records"] == self._sequence and result["started"] == self._starts
                and result["finished"] == self._finishes
                and result["open_ordinal"] == self.snapshot()["open_ordinal"],
                "complete independent reader and live writer agree")
        return result

    def close(self):
        if self._closed:
            return
        require(os.getpid() == self._pid, "writer cannot close across a fork")
        try:
            self._stream.close()
        finally:
            self._closed = True
