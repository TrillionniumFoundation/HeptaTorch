#!/usr/bin/env python3
"""Exercise archive selection, corruption refusal and output isolation."""
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
import subprocess
import sys

SPEC = importlib.util.spec_from_file_location("materialize", Path(__file__).with_name("materialize.py"))
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class SelectionTests(unittest.TestCase):
    def fixture(self, root, change=None):
        content = {"/source": b"hia source\n", "/compiler": b"native\n",
                   "/repeat": b"hia source\n", "/history": b"history" * 1000}
        rows = [{"source": name, "path": "originals" + name, **M.pin(raw),
                 "mode": 0o700 if name == "/compiler" else 0o600}
                for name, raw in content.items()]
        manifest = json.dumps({"schema": "heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1",
                               "private_sdk_included": False, "files": rows}).encode()
        path = root / "input.tar.xz"
        atoms = {M.pin(raw)["sha256"]: raw for raw in content.values()}
        with tarfile.open(path, "w:xz") as archive:
            def add(name, raw):
                entry = tarfile.TarInfo(name)
                entry.size = len(raw)
                archive.addfile(entry, io.BytesIO(raw))
            add("manifest.json", manifest)
            add("source-observations.json", b"{}")
            for digest, raw in atoms.items():
                add("atoms/" + digest, b"X" + raw[1:] if change == "corrupt" and raw == b"hia source\n" else raw)
            if change == "duplicate":
                digest, raw = next(iter(atoms.items()))
                add("atoms/" + digest, raw)
            if change == "traversal":
                add("../outside", b"outside")
            if change == "symlink":
                entry = tarfile.TarInfo("redirect")
                entry.type, entry.linkname = tarfile.SYMTYPE, "../outside"
                archive.addfile(entry)
        return path, M.pin(manifest), len(rows), sum(len(raw) for raw in content.values())

    def restore(self, root, change=None, selection=None):
        archive, manifest, files, size = self.fixture(root, change)
        output = root / "output"
        output.mkdir()
        selection = selection or {"/source": "source/runtime.hepta", "/repeat": "reference/runtime.hepta",
                                  "/compiler": "toolchain/compiler"}
        result = M.extract(archive, output, selection, manifest, files, size)
        return result, output

    def test_selected_files_have_distinct_copies_and_original_modes(self):
        with tempfile.TemporaryDirectory() as name:
            result, output = self.restore(Path(name))
            self.assertEqual(len(result), 3)
            self.assertEqual({p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()},
                             {"source/runtime.hepta", "reference/runtime.hepta", "toolchain/compiler"})
            self.assertEqual((output / "source/runtime.hepta").read_bytes(), b"hia source\n")
            self.assertNotEqual((output / "source/runtime.hepta").stat().st_ino,
                                (output / "reference/runtime.hepta").stat().st_ino)
            self.assertEqual((output / "toolchain/compiler").stat().st_mode & 0o777, 0o700)

    def refusal(self, change, message):
        with tempfile.TemporaryDirectory() as name:
            with self.assertRaisesRegex(ValueError, message):
                self.restore(Path(name), change)
            self.assertFalse((Path(name) / "outside").exists())

    def test_corrupted_selected_atom(self):
        self.refusal("corrupt", "wrong selected atom")

    def test_duplicate_member(self):
        self.refusal("duplicate", "duplicate or non-file")

    def test_traversal_member(self):
        self.refusal("traversal", "unsafe relative path")

    def test_symlink_member(self):
        self.refusal("symlink", "duplicate or non-file")

    def test_missing_selection_before_writes(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            with self.assertRaisesRegex(ValueError, "missing requested"):
                self.restore(root, selection={"/missing": "source"})
            self.assertEqual(list((root / "output").iterdir()), [])

    def test_output_collision(self):
        with tempfile.TemporaryDirectory() as name:
            with self.assertRaisesRegex(ValueError, "duplicate development output"):
                self.restore(Path(name), selection={"/source": "same", "/compiler": "same"})

    def test_complete_archive_digest_rejects_trailing_bytes(self):
        with tempfile.TemporaryDirectory() as name:
            archive, _, _, _ = self.fixture(Path(name))
            expected = M.pin(archive.read_bytes())
            with archive.open("ab") as stream:
                stream.write(b"unbound trailing bytes")
            with self.assertRaisesRegex(ValueError, "wrong input bytes"):
                M.read(archive, expected)

    def test_symlink_archive(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            archive, _, _, _ = self.fixture(root)
            alias = root / "alias.tar.xz"
            alias.symlink_to(archive)
            with self.assertRaisesRegex(ValueError, "single ordinary file"):
                M.read(alias)

    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            M.decode(b'{"source":"first","source":"second"}')

    def test_command_line_rejects_symlink_archive(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            archive, _, _, _ = self.fixture(root)
            alias = root / "alias.tar.xz"
            alias.symlink_to(archive)
            result = subprocess.run([sys.executable, "-I", "-S", "-B", M.__file__,
                                     "--archive", str(alias), "--output", str(root / "cli")],
                                    capture_output=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"single ordinary file", result.stderr)


if __name__ == "__main__":
    unittest.main()
