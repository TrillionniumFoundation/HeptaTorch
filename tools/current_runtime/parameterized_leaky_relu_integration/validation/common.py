"""Read-only evidence binding and complete HTORCH03 capture decoding.

These helpers never execute a native image or a reference interpreter.  A
transport receipt records the original process assertions; it is not a new run.
"""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path, PurePosixPath
import stat
import struct


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def relative(value):
    path = PurePosixPath(value)
    need(isinstance(value, str) and value and not path.is_absolute()
         and str(path) == value and ".." not in path.parts and "\\" not in value,
         "canonical relative evidence path")
    return path


def regular(path):
    path = Path(path).absolute()
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and not path.is_symlink(), "physical regular file: " + str(path))
    return path, info


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class Reader:
    """Same bind interface as the original Inputs, with explicit read roots."""
    def __init__(self, roots):
        self.roots = tuple(Path(p).resolve(strict=True) for p in roots)
        self.records = {}

    def checked(self, path):
        path, info = regular(path)
        actual = path.resolve(strict=True)
        need(any(actual == root or root in actual.parents for root in self.roots),
             "path is inside an explicit evidence/input root: " + str(path))
        return path, info

    def remember(self, path, before, digest, amount, expected=None, size=None, mode=None):
        after = path.stat()
        need(identity(before) == identity(after) and amount == before.st_size,
             "unchanged complete physical input: " + str(path))
        row = dict(bytes=amount, mode=stat.S_IMODE(before.st_mode), sha256=digest)
        need(expected is None or digest == expected, "SHA256: " + str(path))
        need(size is None or amount == size, "byte count: " + str(path))
        need(mode is None or row["mode"] == mode, "mode: " + str(path))
        old = self.records.get(str(path))
        need(old is None or old == row, "consistent repeated evidence identity: " + str(path))
        self.records[str(path)] = row
        return row

    def bind(self, path, expected=None):
        path, before = self.checked(path)
        raw = path.read_bytes()
        self.remember(path, before, sha(raw), len(raw), expected)
        return raw

    def digest(self, path, expected=None, size=None, mode=None):
        path, before = self.checked(path)
        hasher, amount = hashlib.sha256(), 0
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1 << 20), b""):
                hasher.update(block)
                amount += len(block)
        return self.remember(path, before, hasher.hexdigest(), amount, expected, size, mode)

    def json(self, path, expected=None):
        return json.loads(self.bind(path, expected))

    def recheck(self):
        before = dict(self.records)
        for spelling, row in before.items():
            self.digest(spelling, row["sha256"], row["bytes"], row["mode"])
        need(self.records == before, "complete bound input set unchanged at end")


def load(path, name, reader, pin=None):
    path = Path(path).absolute()
    raw = reader.bind(path, pin)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def tree_manifest(root, reader):
    root = Path(root).resolve(strict=True)
    rows = []
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "raw tree rejects symlinks: " + str(path))
        if path.is_dir():
            continue
        row = reader.digest(path)
        rows.append(dict(path=path.relative_to(root).as_posix(), **row))
    return dict(schema="heptatorch.complete-execution-tree-manifest.v1",
                root=str(root), symlinks_accepted=False, entries=rows,
                file_count=len(rows), bytes=sum(r["bytes"] for r in rows))


def request(raw):
    need(len(raw) >= 32 and raw[:8] == b"HTORCH03", "complete tensor request header")
    count, size, reserved = struct.unpack_from("<3Q", raw, 8)
    need(size == len(raw) and reserved == 0 and 32 + 64 * count <= len(raw),
         "complete tensor request length and command table")
    return [struct.unpack_from("<8Q", raw, 32 + 64 * i) for i in range(count)]


def response(raw):
    need(len(raw) >= 32, "complete tensor response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "tensor response protocol")
    if status:
        need(count == 0 and len(raw) == 32, "complete atomic error response")
        return status, []
    rows, at = [], 32
    for _ in range(count):
        need(at + 32 <= len(raw), "complete tensor result record")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        need(error == 0 and at + size <= len(raw), "complete successful tensor result payload")
        rows.append(dict(opcode=opcode, value=value, payload=raw[at:at + size]))
        at += size
    need(at == len(raw), "tensor response has no unparsed bytes")
    return 0, rows


class Transport:
    """Sequentially bind every request and response, including envelope EOF."""
    def __init__(self, directory, reader, expected_native=None):
        self.directory, self.reader = Path(directory), reader
        self.meta = reader.json(self.directory / "transport.json")
        need(type(self.meta["pid"]) is int and self.meta["pid"] > 0
             and self.meta["exit_code"] == 0
             and self.meta["responses_before_stdin_eof"] is True,
             "original successful native process receipt")
        need(expected_native is None or self.meta["executable_sha256"] == expected_native,
             "captured transport exact native image")
        need(self.meta["frames"] == len(self.meta["rows"]), "complete transport row census")
        self.at, self.streams, self.before, self.hashes, self.sizes = 0, [], [], [], [0, 0]
        for name in ("requests.frames.bin", "responses.frames.bin"):
            path, info = reader.checked(self.directory / name)
            self.streams.append(path.open("rb"))
            self.before.append((path, info))
            self.hashes.append(hashlib.sha256())

    def envelope(self, which, magic):
        stream = self.streams[which]
        header = stream.read(16)
        need(len(header) == 16 and header[:8] == magic, "complete captured owner envelope")
        size = struct.unpack_from("<Q", header, 8)[0]
        need(32 <= size <= (1 << 20), "bounded complete tensor frame")
        raw = stream.read(size)
        need(len(raw) == size, "complete captured tensor frame")
        self.hashes[which].update(header)
        self.hashes[which].update(raw)
        self.sizes[which] += 16 + size
        return raw

    def next(self, expected=None):
        need(self.at < self.meta["frames"], "declared native frame remains")
        req = self.envelope(0, b"HTOWNR01")
        res = self.envelope(1, b"HTOWNS01")
        commands, parsed = request(req), response(res)
        self.at += 1
        need(self.meta["rows"][self.at - 1] == dict(frame=self.at, pid=self.meta["pid"],
             response_bytes=len(res), stdin_open=True), "complete original per-frame process receipt")
        if expected is not None:
            need(req == expected, "exact frozen request at frame " + str(self.at))
        if parsed[0] == 0:
            need(len(commands) == len(parsed[1])
                 and [c[0] for c in commands] == [r["opcode"] for r in parsed[1]],
                 "every response record matches its command opcode")
        return req, res, commands, parsed

    def exchange(self, expected):
        return self.next(bytes(expected))[1]

    def finish(self):
        need(self.at == self.meta["frames"], "every captured native frame consumed")
        for i, stream in enumerate(self.streams):
            need(stream.read(1) == b"", "complete captured stream EOF, no trailing bytes")
            stream.close()
            path, before = self.before[i]
            self.reader.remember(path, before, self.hashes[i].hexdigest(), self.sizes[i])
        return dict(pid=self.meta["pid"], frames=self.at,
            native_sha256=self.meta["executable_sha256"], requests_bytes=self.sizes[0],
            responses_bytes=self.sizes[1], requests_sha256=self.hashes[0].hexdigest(),
            responses_sha256=self.hashes[1].hexdigest(),
            complete_frame_stream_EOF=True, original_exit_code=self.meta["exit_code"],
            original_responses_before_stdin_eof=self.meta["responses_before_stdin_eof"],
            native_executed_by_readback=False)

    def scan(self):
        errors = {}
        while self.at < self.meta["frames"]:
            _, _, _, parsed = self.next()
            if parsed[0]:
                key = str(parsed[0])
                errors[key] = errors.get(key, 0) + 1
        return dict(self.finish(), error_frame_counts=errors)


class ReplaySession:
    """Only serializes original commands into recorded requests; no process API."""
    def __init__(self, transport, wire):
        self.transport, self.wire = transport, wire

    def exchange(self, raw):
        return self.transport.exchange(raw)

    def run(self, commands):
        status, rows = response(self.exchange(self.wire.packet(commands)))
        need(status == 0 and len(rows) == len(commands), "recorded successful request")
        need([r["opcode"] for r in rows] == [c[0] for c in commands], "recorded opcode order")
        return rows


def gather(raw, shape, strides, offset=0, width=4):
    """Literal layout copy only: no host Tensor arithmetic."""
    need(len(shape) == len(strides) and len(raw) % width == 0,
         "whole storage with matching layout ranks")
    pieces = []
    for index in itertools.product(*(range(n) for n in shape)):
        at = offset + sum(i * s for i, s in zip(index, strides))
        need(0 <= at and (at + 1) * width <= len(raw), "logical element in captured storage")
        pieces.append(raw[at * width:(at + 1) * width])
    return b"".join(pieces)


def index_frames(directory, reader, relative_path="expected/index.json"):
    directory = Path(directory)
    rows = reader.json(directory / relative(relative_path))
    need(isinstance(rows, list), "complete recorded frame index")
    indexed = {}
    for row in rows:
        need(set(row) == {"path", "bytes", "sha256"}, "exact recorded frame identity")
        path = relative(row["path"])
        reader.digest(directory / path, row["sha256"], row["bytes"])
        need(row["path"] not in indexed or indexed[row["path"]] == row,
             "no conflicting duplicate frame identity")
        indexed[row["path"]] = row
    return rows, indexed


def frame_bytes(directory, item, indexed, reader):
    need(isinstance(item, dict) and set(item) == {"path", "bytes", "sha256"}
         and indexed.get(item["path"]) == item, "case frame belongs to the complete index")
    raw = reader.bind(Path(directory) / relative(item["path"]), item["sha256"])
    need(len(raw) == item["bytes"], "case frame byte count")
    return raw


def references(value):
    if isinstance(value, dict):
        if set(value) == {"path", "bytes", "sha256"}:
            yield value
        for child in value.values():
            yield from references(child)
    elif isinstance(value, list):
        for child in value:
            yield from references(child)


def counts(value):
    need(value["valid_descriptors"] == 0
         and all(value["live_objects"][i] == 0 for i in (0, 2, 3, 6)),
         "recorded terminal live descriptors and relevant live objects are zero")


def oracle_claim(report):
    need(len(report["oracle_checks"]) == 11
         and all(value is True for value in report["oracle_checks"].values()),
         "original eleven on-site oracle assertions recorded as true")
    need(report["native_executed"] is report["pytorch_executed"] is True,
         "original native and Torch execution claims")
