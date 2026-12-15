"""Bounded-memory storage for complete original structural observations.

Numeric, metadata and Owner predicates are unchanged. The original lists are
represented by append-only JSON sequences, compared element by element, and
serialized to the same original observations.json bytes with json.dump.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat

from gate_support import ORIGINAL, Inputs, identity, need


class DiskList(list):
    def __init__(self, path):
        super().__init__()
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=False)
        self.count = 0

    def append(self, value):
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(raw)
        self.count += 1

    def __len__(self):
        return self.count

    def __iter__(self):
        seen = 0
        with self.path.open(encoding="utf-8") as stream:
            for line in stream:
                need(line.endswith("\n"), "complete transient structural record")
                seen += 1
                need(seen <= self.count, "no extra physical structural row")
                yield json.loads(line)
        need(seen == self.count, "every original structural row consumed")

    def __eq__(self, other):
        if not isinstance(other, list) or len(self) != len(other):
            return False
        left, right, sentinel = iter(self), iter(other), object()
        equal = True
        while True:
            a, b = next(left, sentinel), next(right, sentinel)
            if a is sentinel and b is sentinel:
                return equal
            if a is sentinel or b is sentinel:
                equal = False
            elif a != b:
                equal = False

    def __ne__(self, other):
        return not self == other


class Tokens:
    def __init__(self, stream):
        self.stream, self.buffer, self.at, self.eof = stream, "", 0, False
        self.decoder = json.JSONDecoder()

    def more(self):
        need(not self.eof, "complete original JSON value")
        self.buffer = self.buffer[self.at:]
        self.at = 0
        text = self.stream.read(65536)
        self.buffer += text
        self.eof = not text

    def peek(self):
        while True:
            while self.at < len(self.buffer) and self.buffer[self.at].isspace():
                self.at += 1
            if self.at < len(self.buffer):
                return self.buffer[self.at]
            if self.eof:
                return ""
            self.more()

    def take(self, character):
        need(self.peek() == character, "exact original JSON delimiter: " + character)
        self.at += 1

    def value(self):
        self.peek()
        while True:
            try:
                value, end = self.decoder.raw_decode(self.buffer, self.at)
                if end == len(self.buffer) and not self.eof:
                    self.more()
                    continue
                self.at = end
                return value
            except json.JSONDecodeError:
                self.more()


class StreamInputs(Inputs):
    def __init__(self, case_directory, spool_directory):
        super().__init__()
        self.observation_path = (Path(case_directory) / "observations.json").absolute()
        self.spool_directory = Path(spool_directory)
        self.spools = []

    def hash_file(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete input: " + str(path))
        digest, size = hashlib.sha256(), 0
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1 << 20), b""):
                digest.update(block)
                size += len(block)
        after = path.lstat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(fields(before) == fields(after) and size == after.st_size, "stable complete streamed input")
        pin = dict(bytes=size, sha256=digest.hexdigest())
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        if expected is not None:
            need(all(pin[k] == v for k, v in expected.items() if k in pin), "fixed complete streamed input")
        entry, key = dict(pin, metadata=fields(after)), str(path)
        need(key not in self.records or self.records[key] == entry, "streamed input changed: " + key)
        self.records[key] = entry
        return pin

    def json(self, path, expected=None):
        if Path(path).absolute() != self.observation_path:
            return super().json(path, expected)
        pin = self.hash_file(path, expected)
        result = {}
        with Path(path).open(encoding="utf-8") as stream:
            tokens = Tokens(stream)
            tokens.take("{")
            while tokens.peek() != "}":
                key = tokens.value()
                need(isinstance(key, str) and key not in result, "complete original observation key")
                tokens.take(":")
                if key == "structural":
                    value = DiskList(self.spool_directory / "expected-structural.jsonl")
                    self.spools.append(value)
                    tokens.take("[")
                    while tokens.peek() != "]":
                        value.append(tokens.value())
                        if tokens.peek() == "]":
                            break
                        tokens.take(",")
                        need(tokens.peek() not in ("]", ""), "original JSON forbids trailing or incomplete array commas")
                    tokens.take("]")
                else:
                    value = tokens.value()
                result[key] = value
                if tokens.peek() == "}":
                    break
                tokens.take(",")
                need(tokens.peek() not in ("}", ""), "original JSON forbids trailing or incomplete object commas")
            tokens.take("}")
            need(tokens.peek() == "", "no unparsed original JSON tail")
        need(self.hash_file(path) == pin, "whole original observation unchanged during streamed parse")
        return result

    def recheck(self):
        for path, pin in list(self.records.items()):
            self.hash_file(path, pin)


def install_capture(capture, context, inputs):
    original_new_case = capture.new_case

    def new_case(*arguments, **keywords):
        record, check, replay = original_new_case(*arguments, **keywords)
        structural = DiskList(inputs.spool_directory / "actual-structural.jsonl")
        inputs.spools.append(structural)
        record.structural = structural
        return record, check, replay

    def save(record):
        value = dict(frames=record.frames, owners=record.owners, structural=record.structural,
                     rollback_bytes=record.rollback_bytes, readonly_bytes=record.readonly_bytes)
        with (record.path / "observations.json").open("w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")

    capture.new_case = new_case
    context.native.Run.save = save


def install_census(replay_module, inputs):
    """The original census reads all bytes through a bounded hash loop."""
    path = ORIGINAL / "record_io.py"
    raw = inputs.read(path)
    tree = ast.parse(raw, filename=str(path))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "census"]
    need(len(functions) == 1, "one complete original file census")
    changes = []
    for node in ast.walk(functions[0]):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
                and node.func.attr == "bind"):
            changes.append(node.lineno)
            node.func.attr = "hash_file"
    need(len(changes) == 1, "one unused-byte-result census I/O rebind")
    namespace = dict(Path=Path, stat=stat, need=need)
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec", dont_inherit=True, optimize=0), namespace)
    replay_module.census = namespace["census"]
    return dict(original_source=identity(raw), function="census", io_call_replacements=changes,
                before="inputs.bind(path)", after="inputs.hash_file(path)",
                all_census_predicates_unchanged=True, all_file_bytes_hashed=True)


def close_spools(inputs):
    rows = []
    for spool in inputs.spools:
        digest, size, physical_rows, last = hashlib.sha256(), 0, 0, b""
        with spool.path.open("rb") as stream:
            for block in iter(lambda: stream.read(1 << 20), b""):
                digest.update(block)
                size += len(block)
                physical_rows += block.count(b"\n")
                last = block[-1:]
        need(physical_rows == len(spool) and (size == 0 or last == b"\n"),
             "all physical structural rows complete before transient cleanup")
        rows.append(dict(name=spool.path.name, rows=len(spool), bytes=size, sha256=digest.hexdigest(),
                         transient_only=True, complete_original_observations_retained=True))
        spool.path.unlink()
    return rows
