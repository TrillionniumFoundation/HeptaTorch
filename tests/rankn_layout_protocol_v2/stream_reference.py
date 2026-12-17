"""Bound reference memory while retaining every literal original row predicate."""
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


class Rows:
    def __init__(self, path, recipes, validate_rows, validate_snapshot, digest, check):
        self.path = Path(path)
        self.offsets, self.hashes = [], []
        self.validated_counts = dict(success=0, error=0, backward_success=0, backward_error=0)
        batch, start, offset = [], 0, 0
        with gzip.open(self.path, "rb") as stream:
            for raw in stream:
                check(bool(raw.strip()) and raw.endswith(b"\n"), "complete original reference row and newline")
                self.offsets.append(offset)
                self.hashes.append(hashlib.sha256(raw).hexdigest())
                offset += len(raw)
                batch.append(json.loads(raw))
                if len(batch) == 8:
                    counts = validate_rows(batch, recipes[start:start + len(batch)], validate_snapshot, digest, check)
                    for key in self.validated_counts:
                        self.validated_counts[key] += counts[key]
                    start += len(batch)
                    batch.clear()
            check(stream.read() == b"", "complete original gzip footer and stream consumed")
        if batch:
            counts = validate_rows(batch, recipes[start:start + len(batch)], validate_snapshot, digest, check)
            for key in self.validated_counts:
                self.validated_counts[key] += counts[key]
            start += len(batch)
        check(start == len(recipes) == len(self.offsets), "every fixed original recipe validated once in order")
        self.expanded_bytes = offset
        self._stream = None

    def __len__(self):
        return len(self.offsets)

    def __iter__(self):
        count = 0
        with gzip.open(self.path, "rb") as stream:
            for count, raw in enumerate(stream, 1):
                need(count <= len(self.hashes) and hashlib.sha256(raw).hexdigest() == self.hashes[count - 1],
                     "complete unchanged original row during iteration")
                yield json.loads(raw)
            need(count == len(self.hashes) and stream.read() == b"", "complete unchanged lazy reference iteration")

    def __getitem__(self, index):
        if not isinstance(index, int):
            raise TypeError("one original fixed row index")
        if index < 0:
            index += len(self.offsets)
        if not 0 <= index < len(self.offsets):
            raise IndexError(index)
        if self._stream is None:
            self._stream = gzip.open(self.path, "rb")
        self._stream.seek(self.offsets[index])
        raw = self._stream.readline()
        need(hashlib.sha256(raw).hexdigest() == self.hashes[index], "entire original indexed reference row unchanged")
        return json.loads(raw)

    def __del__(self):
        stream = getattr(self, "_stream", None)
        if stream is not None:
            stream.close()


def derive(original):
    source = original._source
    before = (b'    rows=[]\n'
              b'    with gzip.open(directory/"cases.jsonl.gz","rt",encoding="utf-8") as stream:\n'
              b'        for line in stream:\n'
              b'            need(bool(line.strip()),"no empty observation records")\n'
              b'            rows.append(json.loads(line))\n')
    after = (b'    rows=LAYOUT_STREAM_ROWS(directory/"cases.jsonl.gz",recipes,\n'
             b'        STRIDED_AD_VALIDATE_ROWS,validate_snapshot,digest,need)\n')
    old_count = b'    counts=STRIDED_AD_VALIDATE_ROWS(rows,recipes,validate_snapshot,digest,need)\n'
    new_count = b'    counts=rows.validated_counts\n'
    edits = ((before, after), (old_count, new_count))
    derived = source
    for old, new in edits:
        need(derived.count(old) == 1 and new not in derived, "one exact reference representation edit")
        derived = derived.replace(old, new, 1)
    inverse = derived
    for old, new in reversed(edits):
        need(inverse.count(new) == 1, "one exact inverse reference representation edit")
        inverse = inverse.replace(new, old, 1)
    need(inverse == source, "complete original reference reader byte inverse")
    scope = dict(original._namespace, __name__="layout60021_bounded_reference_reader", LAYOUT_STREAM_ROWS=Rows)
    exec(compile(derived, str(HERE / "bounded-original-reference-reader.py"), "exec", dont_inherit=True), scope)
    proof = dict(complete_original_inverse=True, original_expanded_reader_sha256=hashlib.sha256(source).hexdigest(),
                 adapted_reader_sha256=hashlib.sha256(derived).hexdigest(), maximum_validation_batch_rows=8,
                 original_row_predicates_unchanged=True, original_custody_predicates_unchanged=True,
                 original_unique_population_predicate_unchanged=True, original_files_modified=False)
    return scope["read"], proof
