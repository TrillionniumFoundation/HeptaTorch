#!/usr/bin/env python3
"""UNEXECUTED bounded storage fixtures; no HIA, native, numerical, or production archive."""
import base64
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile
import tempfile
import unittest

HERE = Path(__file__).absolute().parent
SPEC = importlib.util.spec_from_file_location("archive_custody_fixture_target", HERE / "archive_custody.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fixture():
    bodies = {
        "selected/a.bin": b"selected complete original body\n",
        "archive/z.bin": b"every unselected byte must still be verified\n",
        "aliases/z-copy.bin": b"every unselected byte must still be verified\n",
        "selected/empty.bin": b""}
    files = {}
    for ordinal, (name, raw) in enumerate(bodies.items()):
        files[name] = dict(**pin(raw), physical=dict(
            st_dev=9007199254741011, st_ino=2305843009213693955 + ordinal,
            st_mode=stat.S_IFREG | 0o600, st_nlink=1, st_uid=1000, st_gid=1000,
            st_size=len(raw), st_mtime_ns=1798237497039042281 + ordinal,
            st_ctime_ns=1798237497039042281 + ordinal))
    contents = {pin(raw)["sha256"]: pin(raw) for raw in bodies.values()}
    manifest = dict(files_count=len(files), total_file_bytes=sum(map(len, bodies.values())),
                    unique_contents=len(contents), files=files, contents=contents,
                    directories=["aliases", "archive", "selected"])
    selection = {name: dict(group="synthetic-only", output_name=name, **pin(raw))
                 for name, raw in bodies.items() if name.startswith("selected/")}
    payloads = {pin(raw)["sha256"]: raw for raw in bodies.values()}
    return manifest, selection, payloads

def tar_bytes(manifest, payloads, mutation=None):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.PAX_FORMAT) as tf:
        records = [("MANIFEST.json", C.encode(manifest))]
        records += [("contents/" + key, value) for key, value in payloads.items()]
        if mutation is not None:
            records = mutation(records)
        for name, raw in records:
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o600, 0
            tf.addfile(info, io.BytesIO(raw))
    return buffer.getvalue()

def plan_for(manifest, compressed):
    return dict(archive=pin(compressed), manifest=pin(C.encode(manifest)),
                files=manifest["files_count"], raw_bytes=manifest["total_file_bytes"],
                unique_contents=manifest["unique_contents"],
                unique_bytes=sum(row["bytes"] for row in manifest["contents"].values()))

def materialize_parts(base, compressed, index):
    retained = base / "retained"
    retained.mkdir()
    prefix = "capsule/"
    rows = []
    for ordinal, offset in enumerate(range(0, len(compressed), 97)):
        raw = compressed[offset:offset + 97]
        encoded = base64.b64encode(raw)
        name = "parts/%04d.b64" % ordinal
        path = retained / prefix / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encoded)
        rows.append(dict(file=name, encoded=pin(encoded), raw=pin(raw)))
    index["parts"] = rows
    return retained, dict(retained_prefix=prefix)

class ArchiveCustodyTests(unittest.TestCase):
    def prepare(self, directory, mutation=None, compressed_mutation=None):
        base = Path(directory)
        manifest, selection, payloads = fixture()
        tar_raw = tar_bytes(manifest, payloads, mutation)
        compressed = lzma.compress(tar_raw, format=lzma.FORMAT_XZ,
                                   check=lzma.CHECK_CRC64, preset=0)
        if compressed_mutation is not None:
            compressed = compressed_mutation(compressed)
        index = plan_for(manifest, compressed)
        retained, recovery = materialize_parts(base, compressed, index)
        output = base / "counted" / "recovery" / "recovered" / "original-restore"
        output.mkdir(parents=True)
        C._assemble_archive(output, retained, recovery, index, C.Budget())
        return output, index, selection, manifest

    def saved(self, directory):
        output, index, selection, manifest = self.prepare(directory)
        result = C._save_or_compare(output, dict(synthetic_fixture_only=True),
                                    index, selection, C.Budget(), True)
        return output, index, selection, manifest, result

    def test_complete_run_and_fresh_independent_read(self):
        with tempfile.TemporaryDirectory() as directory:
            output, index, selection, manifest, saved = self.saved(directory)
            self.assertEqual(saved["status"], C.SAVED_STATUS)
            self.assertFalse(saved["independent_read_completed"])
            self.assertTrue(saved["independent_read_required"])
            result = C._save_or_compare(output, dict(synthetic_fixture_only=True),
                                        index, selection, C.Budget(), False)
            self.assertEqual(result["status"], C.READ_STATUS)
            self.assertTrue(result["independent_read_completed"])
            self.assertEqual(result["report"]["value"], saved["report"]["value"])
            ledger = C.decode((output / C.LEDGER).read_bytes())
            self.assertEqual(ledger["logical_file_count"], 4)
            self.assertEqual(ledger["unique_payload_count"], 3)
            self.assertEqual(ledger["selected_original_count"], 2)
            self.assertEqual(ledger["archive_only_count"], 2)
            self.assertFalse(ledger["original_5771_independent_physical_contract_satisfied"])
            self.assertFalse(ledger["selected_output_entities_created_or_verified"])
            self.assertFalse((output / "restored/archive/z.bin").exists())
            self.assertFalse((output / "restored/aliases/z-copy.bin").exists())
            raw = (output / C.MANIFEST).read_bytes()
            self.assertEqual(raw, C.encode(manifest))
            self.assertEqual(C.decode(raw)["files"]["selected/a.bin"]["physical"]["st_ino"],
                             2305843009213693955)

    def test_unselected_payload_corruption_is_not_a_summary_check(self):
        def corrupt(records):
            return [(name, raw.replace(b"unselected", b"UNSELECTED"))
                    if b"unselected" in raw and name.startswith("contents/") else (name, raw)
                    for name, raw in records]
        with tempfile.TemporaryDirectory() as directory:
            output, index, selection, manifest = self.prepare(directory, mutation=corrupt)
            with self.assertRaises((AssertionError, ValueError, tarfile.TarError, lzma.LZMAError)):
                C._save_or_compare(output, {}, index, selection, C.Budget(), True)
            self.assertFalse((output / C.REPORT).exists())

    def test_selected_mutation_after_saved_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            output, index, selection, manifest, saved = self.saved(directory)
            target = output / "restored/selected/a.bin"
            target.write_bytes(b"X" * target.stat().st_size)
            with self.assertRaises(AssertionError):
                C._save_or_compare(output, dict(synthetic_fixture_only=True),
                                   index, selection, C.Budget(), False)

    def test_physical_mode_and_nlink_and_extra_file_are_not_ignored(self):
        for mutation in ("mode", "hardlink", "extra"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                output, index, selection, manifest, saved = self.saved(directory)
                target = output / "restored/selected/a.bin"
                if mutation == "mode":
                    target.chmod(0o400)
                elif mutation == "hardlink":
                    os.link(target, Path(directory) / "unexpected-link")
                else:
                    (output / "extra").write_bytes(b"complete unwanted extra")
                with self.assertRaises(AssertionError):
                    C._save_or_compare(output, dict(synthetic_fixture_only=True),
                                       index, selection, C.Budget(), False)

    def test_duplicate_missing_extra_and_unsafe_members_fail(self):
        mutations = (
            lambda rows: rows + [rows[-1]],
            lambda rows: rows[:-1],
            lambda rows: rows + [("contents/" + "0" * 64, b"extra")],
            lambda rows: rows + [("../outside", b"unsafe")])
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                output, index, selection, manifest = self.prepare(directory, mutation=mutation)
                with self.assertRaises((AssertionError, ValueError, tarfile.TarError)):
                    C._save_or_compare(output, {}, index, selection, C.Budget(), True)
                self.assertFalse((output / C.REPORT).exists())

    def test_xz_truncation_checksum_and_trailing_garbage_fail(self):
        mutations = (
            lambda raw: raw[:-12],
            lambda raw: raw[:-20] + bytes([raw[-20] ^ 1]) + raw[-19:],
            lambda raw: raw + b"unbound-tail")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                output, index, selection, manifest = self.prepare(
                    directory, compressed_mutation=mutation)
                with self.assertRaises((AssertionError, ValueError, lzma.LZMAError, tarfile.TarError)):
                    C._save_or_compare(output, {}, index, selection, C.Budget(), True)

    def test_saved_ledger_report_and_archive_must_all_be_current(self):
        for name in (C.LEDGER, C.SELECTION, C.REPORT, C.ARCHIVE, C.MANIFEST):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                output, index, selection, manifest, saved = self.saved(directory)
                target = output / name
                raw = target.read_bytes()
                target.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
                with self.assertRaises((AssertionError, ValueError, lzma.LZMAError, tarfile.TarError)):
                    C._save_or_compare(output, dict(synthetic_fixture_only=True),
                                       index, selection, C.Budget(), False)

    def test_duplicate_json_and_nonfinite_rejected(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises((AssertionError, ValueError)):
                C.decode(raw)


    def test_first_tool_alias_uses_all_equal_identities_not_basename(self):
        # Tiny metadata-only selector fixture. The targeted gate occurs before
        # selected_contract's production86 count; no production bypass is added.
        source = pin(b"one source")
        client = pin(b"one client")
        tool = pin(b"one complete tool payload")
        recovery = dict(
            source70={"s.txt": source},
            hardsigmoid_client14={"heptatorch/c.py": client},
            toolchain={"compiler": dict(file="stack-module-compiler", **tool)})
        selected_tool = C.ORIGINAL_PREFIXES["toolchain"] + "/stack-module-compiler"
        files = {
            C.ORIGINAL_PREFIXES["source70"] + "/s.txt": source,
            C.ORIGINAL_PREFIXES["client14"] + "/heptatorch/c.py": client,
            selected_tool: tool,
            "000-earlier-alias/different-name.bin": tool}
        # Original4ef selects the earlier identity alias and the fixed-path gate
        # must reject. The predecessor's basename filter would miss this gate
        # and instead reach the unrelated fixed86-count error.
        with self.assertRaisesRegex(AssertionError, "original first complete tool alias"):
            C.selected_contract(recovery, files)

if __name__ == "__main__":
    unittest.main()
