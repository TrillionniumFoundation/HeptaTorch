"""Complete actual Owner capture and pure consumption of original observations.

Capture calls the unchanged Session.owner and Session.finish first. Pure replay
never forks, reads /proc, starts an ELF, or changes a process resource limit.
"""
import json
import lzma
import os
from pathlib import Path
import struct
import binding as b


def clean(value):
    if isinstance(value, (tuple, list)):
        return [clean(x) for x in value]
    return value


def census(root):
    root = Path(root).resolve(strict=True)
    rows = {}
    for path in sorted(root.rglob("*")):
        b.need(not path.is_symlink(), "no symlink in complete execution census")
        if path.is_file():
            rows[str(path.relative_to(root))] = dict(**b.identity(b.read(path)),
                                                    mode=path.stat().st_mode & 0o7777)
    return rows


class Capture:
    def __init__(self):
        self.sessions = {}

    def bind(self, path, expected=None):
        return b.read(path, expected)

    def wrap_wire(self, wire):
        outer = self
        parent = wire.Session
        class Session(parent):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                b.need(self.directory is not None and self.pid not in outer.sessions, "one actual captured session")
                outer.sessions[self.pid] = self
                self.captured_owners = []
                self.resource_calls = []
                self.resource_facts = None
                self.capture_root = self.directory / "complete-owner-capture"
                self.capture_root.mkdir()
                self.capture_complete = False

            def owner(self, read_bytes=True):
                value = super().owner(read_bytes)
                b.need(read_bytes is True and type(value["bytes"]) is bytes
                       and value["length"] == len(value["bytes"]) and value["live"] == 1,
                       "the original observation returns its entire live Owner")
                raw = value["bytes"]
                digest = b.sha(raw)
                path = self.capture_root / (digest + ".xz")
                if not path.exists():
                    with path.open("xb") as stream:
                        stream.write(lzma.compress(raw, preset=1))
                compressed = b.read(path)
                b.need(lzma.decompress(compressed) == raw, "captured Owner entire round trip")
                self.captured_owners.append(dict(sequence=len(self.captured_owners), frame=self.frames,
                    pointer=value["pointer"], length=value["length"], live=value["live"],
                    owner_sha256=digest,
                    archive=dict(path=path.name, **b.identity(compressed), mode=path.stat().st_mode & 0o7777)))
                return value

            def finish(self, *args, **kwargs):
                error = None
                try:
                    result = super().finish(*args, **kwargs)
                    self.capture_complete = True
                    return result
                except BaseException as failure:
                    error = dict(type=type(failure).__name__, message=str(failure))
                    raise
                finally:
                    b.dump(self.capture_root / "report.json", dict(
                        schema="heptatorch.logical147.complete-owner-capture.v1",
                        status="PASS" if self.capture_complete else "FAIL",
                        pid=self.pid, frames=self.frames, owners=self.captured_owners,
                        resource_calls=self.resource_calls, resource_facts=self.resource_facts,
                        original_session_owner_and_finish_executed=True,
                        original_return_values_unchanged=True, complete=self.capture_complete, error=error))
        wire.Session = Session
        return wire

    def resource(self, original):
        outer = self
        class Resource:
            RLIMIT_AS = original.RLIMIT_AS
            RLIM_INFINITY = original.RLIM_INFINITY

            @staticmethod
            def prlimit(pid, category, limits=None):
                session = outer.sessions[pid]
                result = original.prlimit(pid, category) if limits is None else original.prlimit(pid, category, limits)
                session.resource_calls.append(dict(category=category, limits=clean(limits), result=clean(result)))
                return result
        return Resource

    def allocation_start(self, session, prior, virtual, limit):
        b.need(session.resource_facts is None, "one original allocation-control setup")
        page = os.sysconf("SC_PAGE_SIZE")
        b.need(virtual > 0 and virtual % page == 0, "actual /proc page count")
        session.resource_facts = dict(prior=clean(prior), virtual_bytes=virtual,
                                     page_size=page, pages=virtual // page, limit=limit)


def framed(stream, magic):
    head = stream.read(16)
    b.need(len(head) == 16, "complete original framed header")
    found, size = struct.unpack("<8sQ", head)
    b.need(found == magic and 0 < size <= 1 << 20, "original framed magic and size")
    raw = stream.read(size)
    b.need(len(raw) == size, "complete original framed body")
    return raw


class Replay:
    def __init__(self, native_root):
        self.root = Path(native_root).resolve(strict=True)
        self.sessions = {}
        self.completed = []
        self.counts = dict(sessions=0, frames=0, owner_reads=0, owner_logical_bytes=0,
                           resource_calls=0, actual_resource_set_calls_replayed=0)

    def bind(self, path, expected=None):
        return b.read(path, expected)

    def wrap_wire(self, wire):
        outer = self
        parent = wire.Session
        class Session(parent):
            def __init__(self, executable, *, directory):
                directory = Path(directory)
                label = directory.parent.name
                expected = ["case-%03d" % i for i in range(147)] + ["packet-controls", "allocation-118", "allocation-119"]
                b.need(label in expected and label not in outer.sessions, "one of all150 original session labels")
                rawroot = outer.root / label / "raw"
                self.source_root = rawroot
                self.directory = directory
                directory.mkdir(parents=True, exist_ok=False)
                self.transport_raw = b.read(rawroot / "transport.json")
                self.transport = json.loads(self.transport_raw)
                self.capture = json.loads(b.read(rawroot / "complete-owner-capture/report.json"))
                b.need(self.capture["schema"] == "heptatorch.logical147.complete-owner-capture.v1"
                       and self.capture["status"] == "PASS" and self.capture["complete"] is True
                       and self.capture["error"] is None
                       and self.capture["original_session_owner_and_finish_executed"] is True
                       and self.capture["original_return_values_unchanged"] is True,
                       "complete actual capture, never a reconstructed native success")
                self.pid = self.transport["pid"]
                self.frames = 0
                self.owner_cursor = 0
                self.resource_cursor = 0
                self.allocation_setups = 0
                self.exit_code = None
                self.requests = (rawroot / "requests.frames.bin").open("rb")
                self.responses = (rawroot / "responses.frames.bin").open("rb")
                self.label = label
                self.executable = Path(executable)
                self.binary_sha256 = b.sha(b.read(executable))
                b.need(self.transport["executable_sha256"] == b.IMAGE == self.binary_sha256
                       and self.transport["responses_before_stdin_eof"] is True
                       and self.transport["exit_code"] == 0
                       and self.capture["pid"] == self.pid
                       and self.capture["frames"] == self.transport["frames"] == len(self.transport["rows"]),
                       "entire original transport and actual image")
                for i, row in enumerate(self.transport["rows"], 1):
                    b.need(row["frame"] == i and row["pid"] == self.pid and row["stdin_open"] is True,
                           "complete ordered original transport ledger")
                owners = self.capture["owners"]
                b.need([r["sequence"] for r in owners] == list(range(len(owners))),
                       "every captured observation occurs exactly once")
                names = {r["archive"]["path"] for r in owners}
                b.need(all(name == row["owner_sha256"] + ".xz" for name, row in
                           ((r["archive"]["path"], r) for r in owners)), "canonical Owner content names")
                actual = {p.name for p in (rawroot / "complete-owner-capture").iterdir()}
                b.need(actual == names | {"report.json"}, "complete Owner archive membership")
                outer.sessions[label] = self

            def exchange(self, body):
                request = framed(self.requests, b"HTOWNR01")
                b.need(request == body, "complete original request, values and order unchanged")
                response = framed(self.responses, b"HTOWNS01")
                self.frames += 1
                b.need(self.frames <= len(self.transport["rows"])
                       and len(response) == self.transport["rows"][self.frames - 1]["response_bytes"],
                       "complete corresponding original response")
                return response

            def owner(self, read_bytes=True):
                b.need(read_bytes is True and self.owner_cursor < len(self.capture["owners"]),
                       "one actual complete Owner observation")
                row = self.capture["owners"][self.owner_cursor]
                b.need(row["sequence"] == self.owner_cursor and row["frame"] == self.frames and row["live"] == 1,
                       "same-time Owner observation; no stale public handle substitution")
                path = self.source_root / "complete-owner-capture" / row["archive"]["path"]
                compressed = b.read(path, row["archive"]["sha256"])
                b.need(len(compressed) == row["archive"]["bytes"]
                       and path.stat().st_mode & 0o7777 == row["archive"]["mode"],
                       "whole original Owner archive bytes and mode")
                decoder = lzma.LZMADecompressor()
                raw = decoder.decompress(compressed)
                b.need(decoder.eof and decoder.unused_data == b""
                       and len(raw) == row["length"] and b.sha(raw) == row["owner_sha256"],
                       "complete Owner decompression, EOF, size and SHA")
                self.owner_cursor += 1
                outer.counts["owner_reads"] += 1
                outer.counts["owner_logical_bytes"] += len(raw)
                return dict(pointer=row["pointer"], length=row["length"], bytes=raw, live=row["live"])

            def poll(self):
                return self.exit_code

            def finish(self, expected=0, release_probe=True):
                b.need(expected == 0 and release_probe is True and self.exit_code is None,
                       "one original successful non-probe finish")
                b.need(self.requests.read(1) == b"" and self.responses.read(1) == b"",
                       "every complete request and response consumed, both file EOFs")
                self.requests.close()
                self.responses.close()
                b.need(self.frames == self.transport["frames"]
                       and self.owner_cursor == len(self.capture["owners"])
                       and self.resource_cursor == len(self.capture["resource_calls"]),
                       "all original frames, complete Owners and resource records consumed")
                b.need(self.allocation_setups == (1 if self.capture["resource_facts"] is not None else 0),
                       "all original allocation setup observations consumed")
                self.exit_code = 0
                # The original Native.finish reads its original ledger from replay scratch.
                # This file is never counted as a newly executed native process.
                with (self.directory / "transport.json").open("xb") as stream:
                    stream.write(self.transport_raw)
                outer.completed.append(self.label)
                outer.counts["sessions"] += 1
                outer.counts["frames"] += self.frames
        wire.Session = Session
        return wire

    def resource(self, original):
        outer = self
        class Resource:
            RLIMIT_AS = original.RLIMIT_AS
            RLIM_INFINITY = original.RLIM_INFINITY

            @staticmethod
            def prlimit(pid, category, limits=None):
                matches = [s for s in outer.sessions.values() if s.pid == pid and s.exit_code is None]
                b.need(len(matches) == 1, "one original resource-control session")
                session = matches[0]
                rows = session.capture["resource_calls"]
                b.need(session.resource_cursor < len(rows), "captured actual resource syscall exists")
                row = rows[session.resource_cursor]
                b.need(row["category"] == category and row["limits"] == clean(limits),
                       "exact original limit query/change/restoration order and values")
                session.resource_cursor += 1
                outer.counts["resource_calls"] += 1
                if limits is not None:
                    outer.counts["actual_resource_set_calls_replayed"] += 1
                return tuple(row["result"])
        return Resource

    def pages(self, session):
        facts = session.capture["resource_facts"]
        b.need(facts is not None and facts["page_size"] == os.sysconf("SC_PAGE_SIZE")
               and facts["pages"] * facts["page_size"] == facts["virtual_bytes"],
               "complete recorded actual page geometry")
        return facts["pages"]

    def allocation_start(self, session, prior, virtual, limit):
        b.need(session.allocation_setups == 0, "one original allocation setup")
        session.allocation_setups += 1
        b.need(session.capture["resource_facts"] == dict(
            prior=clean(prior), virtual_bytes=virtual, page_size=os.sysconf("SC_PAGE_SIZE"),
            pages=virtual // os.sysconf("SC_PAGE_SIZE"), limit=limit),
            "original exact resource formula independently replayed")

