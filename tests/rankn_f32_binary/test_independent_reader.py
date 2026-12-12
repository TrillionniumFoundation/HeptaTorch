#!/usr/bin/env python3
"""Focused rounding, evidence-corruption, and full-snapshot regression controls."""
import argparse
import copy
import gzip
import importlib.util
import json
import marshal
from pathlib import Path
import struct
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


def module(name):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("test_f32_" + path.stem, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


r = module("read_reference.py")
c = module("compare_reference.py")
q = r.q
REFERENCE = None


class Rounding(unittest.TestCase):
    def test_binary32_exact_ties_and_boundaries(self):
        examples = (
            (0x3F800000, 0x33800000, 1, 0x3F800000),  # even tie
            (0x3F800001, 0x33800000, 1, 0x3F800002),  # odd tie
            (0x3F800000, 0x34400000, 1, 0x3F800002),
            (0x3F800000, 0x3F800000, 2, 0),
            (0, 0x80000000, 1, 0),
            (0x80000000, 0x80000000, 1, 0x80000000),
            (0x80000000, 0, 2, 0x80000000),
            (0x80000000, 0x80000000, 2, 0),
            (0x80000000, 0xBF800000, 3, 0),
            (0, 0xBF800000, 3, 0x80000000),
            (1, 0x3F000000, 3, 0),
            (3, 0x3F000000, 3, 2),
            (0x80000001, 0x3F000000, 3, 0x80000000),
            (0x00800000, 0x3F000000, 3, 0x00400000),
            (0x007FFFFF, 1, 1, 0x00800000),
            (0x7F7FFFFF, 0x40000000, 3, 0x7F800000),
            (0xFF7FFFFF, 0x40000000, 3, 0xFF800000),
            (0x7F7FFFFF, 0x73000000, 1, 0x7F800000),
            (0x00800000, 1, 2, 0x007FFFFF),
            (0x3F800001, 0x3F800001, 3, 0x3F800002),
        )
        for left, right, action, expected in examples:
            with self.subTest(left=hex(left), right=hex(right), action=action):
                self.assertEqual(q.binary_word(left, right, action), expected)

    def test_binary64_exact_ties_and_boundaries(self):
        examples = (
            (0x3FF0000000000000, 0x3CA0000000000000, 1, 0x3FF0000000000000),
            (0x3FF0000000000001, 0x3CA0000000000000, 1, 0x3FF0000000000002),
            (0x3FF0000000000000, 0x3FF0000000000000, 2, 0),
            (0x8000000000000000, 0, 2, 0x8000000000000000),
            (1, 0x3FE0000000000000, 3, 0),
            (3, 0x3FE0000000000000, 3, 2),
            (0x0010000000000000, 0x3FE0000000000000, 3, 0x0008000000000000),
            (0x000FFFFFFFFFFFFF, 1, 1, 0x0010000000000000),
            (0x7FEFFFFFFFFFFFFF, 0x4000000000000000, 3, 0x7FF0000000000000),
            (0xFFEFFFFFFFFFFFFF, 0x4000000000000000, 3, 0xFFF0000000000000),
        )
        for left, right, action, expected in examples:
            with self.subTest(left=hex(left), right=hex(right), action=action):
                self.assertEqual(q.binary_word(left, right, action, 8), expected)

    def test_nonfinite_input_scope_refused(self):
        for word in (0x7F800000, 0xFF800000, 0x7FC00001, 0x7F800001):
            for action in (1, 2, 3):
                with self.subTest(word=hex(word), action=action), self.assertRaises(ValueError):
                    q.binary_word(word, 0x3F800000, action)

    def test_complete_frozen_population_against_integer_oracle(self):
        for sample in r.samples():
            for action in (1, 2, 3):
                with self.subTest(case=sample["id"], action=action):
                    self.assertEqual(q.expected(sample, action), sample["expected"][str(action)])


class FormatAndSnapshots(unittest.TestCase):
    def test_timestamp_valid_stale_bytecode_is_not_executed(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "fixture.py"
            source.write_text("value = 'source'\n")
            cache = Path(importlib.util.cache_from_source(str(source)))
            cache.parent.mkdir()
            metadata = source.stat()
            header = importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, int(metadata.st_mtime), metadata.st_size)
            cache.write_bytes(header + marshal.dumps(compile("value = 'stale'\n", str(source), "exec")))
            for loader in (r.module, c.module):
                with self.subTest(loader=loader.__module__):
                    self.assertEqual(loader(source, "isolated_stale_cache_fixture").value, "source")

    def test_ambiguous_or_nonfinite_json_refused(self):
        for raw in (b'{"a":1,"a":2}', b'{"x":NaN}', b'{"x":Infinity}', b'{"x":-Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                q.document(raw)

    def test_single_complete_gzip(self):
        raw = gzip.compress(b'{"a":1}\n', mtime=0)
        self.assertEqual(q.gzip_lines(raw), [{"a": 1}])
        for bad in (raw[:-1], raw + b"x", raw + raw, gzip.compress(b'{"a":1}'), gzip.compress(b'\n')):
            with self.subTest(length=len(bad)), self.assertRaises((ValueError, EOFError)):
                q.gzip_lines(bad)

    def snapshot(self):
        sample = next(row for row in r.samples() if row["id"] == "r01-contiguous")
        prediction = q.expected(sample, 1)
        snapshot = dict(prediction, strides=[1], offset=0, storage_bytes=20,
                        physical_hex=prediction["logical_hex"], version=0, is_view=False)
        return snapshot, prediction

    def test_physical_corruptions_not_hidden_by_logical_claim(self):
        snapshot, prediction = self.snapshot()
        self.assertEqual(q.validate_snapshot(snapshot, prediction), 5)
        mutations = {
            "physical": lambda row: row.update(physical_hex="00000000" + row["physical_hex"][8:]),
            "logical": lambda row: row.update(logical_hex="00000000" + row["logical_hex"][8:]),
            "storage-tail": lambda row: row.update(physical_hex=row["physical_hex"] + "00000000", storage_bytes=24),
            "offset": lambda row: row.update(offset=1),
            "overlap": lambda row: row.update(strides=[0]),
            "version": lambda row: row.update(version=1),
            "boolean-width": lambda row: row.update(width=True),
            "boolean-count": lambda row: row.update(numel=True),
            "missing-field": lambda row: row.pop("physical_hex"),
        }
        for name, change in mutations.items():
            with self.subTest(name=name):
                row = copy.deepcopy(snapshot)
                change(row)
                with self.assertRaises((ValueError, KeyError)):
                    q.validate_snapshot(row, prediction)

    def test_comparison_includes_all_eleven_snapshot_fields(self):
        snapshot, unused = self.snapshot()
        c.compare_snapshots(snapshot, copy.deepcopy(snapshot))
        for key in snapshot:
            changed = copy.deepcopy(snapshot)
            changed[key] = None
            with self.subTest(field=key), self.assertRaises(ValueError):
                c.compare_snapshots(snapshot, changed)

    def test_empty_output_stride_difference_cannot_hide(self):
        a = dict(dtype="torch.float32", shape=[0, 3], strides=[3, 1], offset=0, numel=0,
                 width=4, storage_bytes=0, physical_hex="", logical_hex="", version=0, is_view=False)
        b = dict(a, strides=[1, 0])
        prediction = {key: a[key] for key in ("dtype", "width", "shape", "numel", "logical_hex")}
        q.validate_snapshot(a, prediction)
        q.validate_snapshot(b, prediction)
        with self.assertRaises(ValueError):
            c.compare_snapshots(a, b)


class ActualRecordControls(unittest.TestCase):
    def records(self):
        if REFERENCE is None:
            self.skipTest("provide --reference for actual retained-record corruption controls")
        rows = q.gzip_lines(q.read(REFERENCE / "observations.jsonl.gz"))
        return rows, r.samples()

    def test_actual_reference_record_mutations(self):
        rows, samples = self.records()
        row, sample = rows[4], samples[4]
        r.check_case(row, sample)
        changes = {
            "omitted-operation": lambda value: value["calls"].pop(),
            "wrong-operation": lambda value: value["calls"][0].update(action=2),
            "wrong-prediction": lambda value: value["calls"][0].update(expected_sha256="0" * 64),
            "input-byte": lambda value: value["initial"]["left"]["snapshot"].update(physical_hex=""),
            "input-version": lambda value: value["initial"]["left"]["identity"].update(version=1),
            "output-alias": lambda value: value["calls"][0]["identity"].update(storage_impl=value["initial"]["left"]["identity"]["storage_impl"]),
            "output-leaf": lambda value: value["calls"][0]["identity"].update(is_leaf=False),
            "output-grad": lambda value: value["calls"][0]["identity"].update(requires_grad=True),
            "output-version": lambda value: value["calls"][0]["snapshot"].update(version=1),
            "release-change": lambda value: value["after_inputs_released"]["out_add"]["snapshot"].update(offset=1),
            "missing-release": lambda value: value["after_inputs_released"].pop("out_add"),
            "retained-input": lambda value: value["weak_alive_after_inputs"].update(left=True),
            "retained-output": lambda value: value["final_weak_alive"].update(out_add=True),
            "lost-callback": lambda value: value["collected_callbacks"].pop(),
            "duplicate-callback": lambda value: value["collected_callbacks"].append("out_add"),
            "partial-lifetime": lambda value: value.update(complete_lifetime=False),
            "input-mutated": lambda value: value.update(inputs_unchanged=False),
            "wrong-population": lambda value: value.update(input_sha256="0" * 64),
        }
        for name, change in changes.items():
            with self.subTest(name=name):
                modified = copy.deepcopy(row)
                change(modified)
                with self.assertRaises((ValueError, KeyError)):
                    r.check_case(modified, sample)

    def test_actual_process_and_mapping_mutations(self):
        self.records()
        report = q.document(q.read(REFERENCE / "report.json"))
        process = q.document(q.read(REFERENCE / "process.json"))
        stdout, stderr = (q.read(REFERENCE / name) for name in ("process.stdout", "process.stderr"))
        r.check_process(report, process, stdout, stderr)
        for key, value in (("exit_code", 1), ("stdout_EOF", False), ("stderr_EOF", False),
                           ("child_process_id", 0), ("stdout_sha256", "0" * 64), ("stderr_bytes", 1)):
            changed = copy.deepcopy(process)
            changed[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                r.check_process(report, changed, stdout, stderr)
        maps = q.read(REFERENCE / "maps-before.txt")
        package = copy.deepcopy(report["package_files_before"])
        r.check_maps(maps, package)
        package["torch/lib/libtorch_cpu.so"]["inode"] += 1
        with self.assertRaises(ValueError):
            r.check_maps(maps, package)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    args, rest = parser.parse_known_args()
    REFERENCE = args.reference
    unittest.main(argv=[__file__, *rest])
