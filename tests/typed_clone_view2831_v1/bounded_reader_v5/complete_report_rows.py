"""Read every complete report value and spool rows without retaining all rows.

The fixed producer emits ASCII JSON with 96 complete row objects. Every row in
the aggregate is decoded and compared with its complete case result. Subsequent
comparisons reread complete case files and require the entire aggregate and case
files to remain unchanged. No field or array element is selected or omitted.
"""
import gc
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import time


def need(value, rule):
    if not value:
        raise ValueError(rule)


def metadata(path):
    path = Path(path)
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1,
         "complete report input is an ordinary file with one physical link")
    return tuple(getattr(value, name) for name in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"))


def identity(path):
    before = metadata(path)
    with Path(path).open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    need(metadata(path) == before, "entire file stable through whole hash")
    return dict(bytes=before[4], sha256=digest, metadata=before)


def read_complete(path, expected=None):
    path = Path(path)
    before = metadata(path)
    raw = path.read_bytes()
    need(metadata(path) == before and len(raw) == before[4], "every complete case byte stable")
    observed = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), metadata=before)
    need(expected is None or observed == expected, "the entire exact admitted case file")
    return raw, observed


def reject_constant(value):
    raise ValueError("non-finite value prohibited by the original JSON writer: " + value)


DECODER = json.JSONDecoder(parse_constant=reject_constant)


class WholeReader:
    """Consume the entire ASCII report with the standard complete-value decoder."""

    def __init__(self, path):
        self.path = Path(path)
        self.before = metadata(self.path)
        self.source = self.path.open("rb")
        self.buffer = ""
        self.at = 0
        self.eof = False
        self.bytes = 0
        self.sha = hashlib.sha256()

    def fill(self):
        raw = self.source.read(1 << 20)
        if not raw:
            self.eof = True
            return False
        self.bytes += len(raw)
        self.sha.update(raw)
        self.buffer += raw.decode("ascii")
        return True

    def compact(self):
        if self.at:
            self.buffer = self.buffer[self.at:]
            self.at = 0

    def whitespace(self):
        while True:
            while self.at < len(self.buffer) and self.buffer[self.at] in " \n\r\t":
                self.at += 1
            if self.at < len(self.buffer) or self.eof:
                return
            self.compact()
            self.fill()

    def peek(self):
        self.whitespace()
        return self.buffer[self.at:self.at + 1]

    def token(self, expected):
        need(self.peek() == expected, "complete JSON delimiter: " + expected)
        self.at += 1

    def value(self):
        self.whitespace()
        self.compact()
        while True:
            try:
                value, end = DECODER.raw_decode(self.buffer)
            except json.JSONDecodeError:
                if self.eof:
                    raise
                self.fill()
                continue
            # A numeric token can extend across a read boundary. Do not accept
            # a complete prefix until its following JSON delimiter is present.
            if end == len(self.buffer) and not self.eof:
                self.fill()
                continue
            if (end < len(self.buffer) and self.buffer[0] in "-0123456789"
                    and self.buffer[end] not in " \n\r\t,:]}" and not self.eof
                    and all(c in "+-.eE0123456789" for c in self.buffer[end:])):
                self.fill()
                continue
            need(end == len(self.buffer) or self.buffer[end] in " \n\r\t,:]}",
                 "complete value ends at a real JSON delimiter")
            self.at = end
            return value

    def finish(self):
        need(self.peek() == "" and self.eof, "all report bytes consumed through EOF")
        need(self.bytes == self.before[4] and metadata(self.path) == self.before,
             "whole aggregate report unchanged through complete parse")
        return dict(bytes=self.bytes, sha256=self.sha.hexdigest(), metadata=self.before)

    def close(self):
        self.source.close()


class CompleteRows:
    def __init__(self, aggregate, aggregate_identity, entries):
        self.aggregate = Path(aggregate)
        self.aggregate_identity = aggregate_identity
        self.entries = tuple(entries)

    def __len__(self):
        return len(self.entries)

    def unchanged(self):
        need(identity(self.aggregate) == self.aggregate_identity,
             "every byte of the admitted complete aggregate remains unchanged")

    def __getitem__(self, index):
        path, expected = self.entries[index]
        raw, _ = read_complete(path, expected)
        return DECODER.decode(raw.decode("ascii"))

    def __eq__(self, other):
        if not isinstance(other, CompleteRows) or len(self) != len(other):
            return False
        self.unchanged()
        other.unchanged()
        for index in range(len(self)):
            need(self[index] == other[index],
                 "every complete original and replayed row field: " + str(index))
        self.unchanged()
        other.unchanged()
        return True


def load_report(path, expected_cases=96):
    path = Path(path)
    reader = WholeReader(path)
    result, rows = {}, None
    try:
        reader.token("{")
        while reader.peek() != "}":
            key = reader.value()
            need(isinstance(key, str) and key not in result, "every unique complete report key")
            reader.token(":")
            if key == "rows":
                rows = []
                reader.token("[")
                while reader.peek() != "]":
                    row = reader.value()
                    need(isinstance(row, dict) and len(rows) < expected_cases,
                         "every full row in the exact declared population")
                    case = path.parent / ("case-%04d" % len(rows)) / "result.json"
                    raw, case_identity = read_complete(case)
                    need(DECODER.decode(raw.decode("ascii")) == row,
                         "every aggregate row field equals its entire original case result")
                    rows.append((case, case_identity))
                    del row, raw
                    if reader.peek() == "]":
                        break
                    reader.token(",")
                    need(reader.peek() != "]", "no trailing row separator")
                reader.token("]")
                need(len(rows) == expected_cases, "the complete declared row population")
                result[key] = None
            else:
                result[key] = reader.value()
            if reader.peek() == "}":
                break
            reader.token(",")
            need(reader.peek() != "}", "no trailing report separator")
        reader.token("}")
        aggregate_identity = reader.finish()
    finally:
        reader.close()
    need(rows is not None, "the entire original report rows are required")
    result["rows"] = CompleteRows(path, aggregate_identity, rows)
    return result


class RowSpool(list):
    """Keep the complete checked rows on disk and stream them to the full report."""

    def __init__(self, output, original):
        super().__init__()
        need(isinstance(original, CompleteRows), "complete admitted original report rows")
        self.output = Path(output)
        self.original = original

    def append(self, row):
        index = len(self)
        need(index < len(self.original) and row == self.original[index],
             "every complete reconstructed case equals the original before release")
        path = self.output / ("case-%04d" % index) / "result.json"
        need(not path.exists(), "original producer still writes each complete case exactly once")
        original_path, expected = self.original.entries[index]
        super().append((path, dict(bytes=expected["bytes"], sha256=expected["sha256"])))

    def __iter__(self):
        self.original.unchanged()
        for path, expected in list.__iter__(self):
            raw, observed = read_complete(path)
            need({key: observed[key] for key in ("bytes", "sha256")} == expected,
                 "the entire replayed result file is byte-identical to the original result")
            yield DECODER.decode(raw.decode("ascii"))
        self.original.unchanged()


class ConsumedReferenceRows:
    """Release a parsed reference only after its whole original case has ended."""

    def __init__(self, rows):
        need(isinstance(rows, list) and len(rows) == 96,
             "all 96 previously admitted complete actual reference rows")
        self.rows = rows
        self.started = False
        self.completed = 0

    def __len__(self):
        return len(self.rows)

    def __iter__(self):
        need(not self.started, "one complete ordered original reference traversal")
        self.started = True
        for index in range(len(self.rows)):
            value = self.rows[index]
            need(isinstance(value, dict), "the complete unmodified original reference row")
            yield value
            # The unchanged caller has compared and written the complete case,
            # finished every Owner/frame check, and appended its full session.
            self.rows[index] = None
            self.completed += 1
            del value
        need(self.completed == 96 and all(row is None for row in self.rows),
             "all admitted reference rows consumed exactly once after complete cases")


def resource_observation():
    result = dict(pid=os.getpid(), monotonic_ns=time.monotonic_ns(),
                  maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  available_files={})
    for name in ("/proc/self/status", "/proc/meminfo", "/sys/fs/cgroup/memory.current",
                 "/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory.events",
                 "/sys/fs/cgroup/memory.peak", "/proc/self/cgroup"):
        try:
            result["available_files"][name] = dict(contents=Path(name).read_text())
        except OSError as error:
            result["available_files"][name] = dict(error_type=type(error).__name__, errno=error.errno)
    return result


def observed_replay_class(original, output):
    """Retain original Replay methods and release only its checked byte cache."""
    trace_path = Path(output) / "complete-case-resource-observations.jsonl"
    observations = 0

    def record(phase, run, **extra):
        nonlocal observations
        row = dict(schema="heptatorch.complete-original-replay-resource-observation.v1",
            phase=phase, case=run.output.name, frames=run.calls, owner_reads=run.owners,
            whole_original_owner_manifests_read=len(run.reader.used_owners),
            whole_original_owner_blocks_read=len(run.reader.used_blocks),
            resources=resource_observation(), **extra)
        with trace_path.open("x" if observations == 0 else "a") as stream:
            json.dump(row, stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
            stream.write("\n")
        observations += 1

    class CompleteReplay(original):
        def __init__(self, directory, build):
            original.__init__(self, directory, build)
            record("case-start", self)

        def finish(self, expected):
            result = original.finish(self, expected)
            owners = set(self.reader.used_owners)
            blocks = set(self.reader.used_blocks)
            cache = self.reader.cache
            need(isinstance(cache, dict) and len(cache) <= 8,
                 "the original per-case bounded complete Owner-byte cache")
            released = sum(len(raw) for raw in cache.values())
            record("all-original-finish-predicates-passed", self,
                   complete_cached_owner_bytes=released, complete_cached_owners=len(cache))
            cache.clear()
            collected = gc.collect()
            need(self.reader.used_owners == owners and self.reader.used_blocks == blocks,
                 "all complete original Owner/block consumption sets retained after cache release")
            record("only-checked-byte-cache-released", self,
                   released_cached_owner_bytes=released, collected_unreachable_objects=collected)
            return result

    for name in ("owner", "memory", "frame", "call"):
        need(getattr(CompleteReplay, name) is getattr(original, name),
             "the complete original Replay method is inherited without modification: " + name)
    return CompleteReplay
