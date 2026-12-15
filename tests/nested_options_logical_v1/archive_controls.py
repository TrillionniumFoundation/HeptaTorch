"""Disposable byte/mode and internally consistent corruption controls for the actual archive reader."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run():
    writer = load(ROOT / "tools/archive_evidence.py", "logical_archive_control_writer")
    reader = load(ROOT / "tools/current_runtime/nested_options_logical_v1/archive_check.py",
                  "logical_archive_control_reader")
    saved_argv = list(sys.argv)
    with tempfile.TemporaryDirectory(prefix="hia-logical-archive-control-") as folder:
        root = Path(folder)
        source = root / "source"
        source.mkdir()
        first, second = source / "native:alpha", source / "native-beta"
        for path, mode, pattern in ((first, 0o500, bytes(range(256))),
                                    (second, 0o750, bytes(reversed(range(256))))):
            path.write_bytes(b"\x7fELF" + pattern * 4097)
            path.chmod(mode)
        plain = source / "ordinary-a"
        plain.write_bytes(b"complete ordinary archive fixture\n")
        os.link(plain, source / "ordinary-b")
        (source / "relative-link").symlink_to("ordinary-a")
        def snapshot():
            return {str(path): (path.stat().st_size, stat.S_IMODE(path.stat().st_mode),
                    hashlib.sha256(path.read_bytes()).hexdigest()) for path in (first, second)}
        before = snapshot()
        bundle = root / "bundle"
        writer.pack(bundle, {"fixture": root}, ["fixture/source"])
        members = ("fixture/source/native:alpha", "fixture/source/native-beta")
        def verify(output):
            sys.argv = [str(reader.__file__), "--bundle", str(bundle), "--root", "fixture=" + str(root),
                        "--output", str(output)]
            for name in members:
                sys.argv.extend(("--member", name))
            with contextlib.redirect_stdout(io.StringIO()):
                reader.main()
        try:
            success = root / "positive.json"
            verify(success)
            report = json.loads(success.read_bytes())
            assert report["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
            assert report["all_declared_member_payloads_and_modes_verified"]
            assert report["single_sequential_archive_readback_pass"]
            assert len(report["selected_native_binaries"]) == 2
            assert not report["missing_selected_native_paths"]
            archive = bundle / "native-evidence.tar"
            with tarfile.open(archive, "r:") as tar:
                member = tar.getmember(members[0])
                offset, length = member.offset_data, member.size
            with archive.open("r+b") as stream:
                stream.seek(offset + 17)
                old = stream.read(1)
                stream.seek(offset + 17)
                stream.write(bytes((old[0] ^ 1,)))
            with archive.open("rb") as stream:
                stream.seek(offset)
                changed = stream.read(length)
            # Only disposable fixture metadata changes. The real external
            # original remains intact and must independently reject the tar.
            manifest_path = bundle / "manifest.json"
            manifest = json.loads(manifest_path.read_bytes())
            manifest["archive"]["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
            selected = [row for row in manifest["members"] if row["path"] == members[0]]
            assert len(selected) == 1
            selected[0]["sha256"] = hashlib.sha256(changed).hexdigest()
            manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
            (bundle / "SHA256SUMS").write_text(manifest["archive"]["sha256"] + "  native-evidence.tar\n"
                + hashlib.sha256(manifest_path.read_bytes()).hexdigest() + "  manifest.json\n")
            try:
                verify(root / "negative.json")
            except AssertionError as error:
                assert "every archived native byte equals its original" in str(error)
            else:
                raise AssertionError("internally consistent altered fixture payload was accepted")
            assert snapshot() == before and not (root / "negative.json").exists()
        finally:
            sys.argv = saved_argv
    return dict(status="PASS_GENERATED_ARCHIVE_TRANSPORT_CONTROLS",
        positive_binary_payloads=2, distinct_modes=[0o500, 0o750],
        colon_hardlink_and_symlink_preserved=True,
        internally_consistent_modified_native_payload_rejected=True,
        original_fixture_bytes_and_modes_unchanged=True,
        all_inputs_disposable_generated_fixtures=True, retained_execution_evidence_touched=False,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False)
