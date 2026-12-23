#!/usr/bin/env python3
"""Restore the original owner-source package required by unchanged metadata10."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess

COMMIT = "01655c73c79ca03d8c8bbe0b9f9c63efe761cc9d"
RELATIVE = "validation/current-runtime270-source"
FILES = {
 "manifest.json": (2214, "45e251c6cd275797c5bf121a7e190c5e89232e2f6592ae95bed37369a313ecef", "57f58b640bc016bcfcd6b017834656263f00643c"),
 "complete.tar.xz": (51596, "47afac432997a33aa5b874c2c088fa1b238262903f7d2c230abc2be34a2ad40a", "893bf73c2d95627ebfd3575dcb16ce337743501a"),
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "consumer", "accepted-inputs", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    assert all(v.is_absolute() for v in (args.repository, args.consumer, args.accepted_inputs, args.output))
    here = Path(__file__).absolute().parent
    helper = load(here / "restore_reference.py", "_metadata10_exact_restore_helpers")
    args.output.mkdir(parents=True, exist_ok=False)
    records = json.loads(helper.read(args.accepted_inputs)[0])
    for path, row in records.items():
        raw, s = helper.read(Path(path))
        assert len(raw) == row["bytes"] and helper.sha(raw) == row["sha256"] and helper.p9(s) == row["physical9"]
    original_fixture = args.consumer / "tests/current_runtime_fixtures.py"
    original_raw, original_stat = helper.read(original_fixture)
    assert len(original_raw) == 11914 and helper.sha(original_raw) == "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
    source_root = args.output / "source"
    folder = source_root / RELATIVE
    folder.mkdir(parents=True)
    contents = {}
    transport = {}
    for name, (size, digest, blob) in FILES.items():
        command = ["git", "show", COMMIT + ":" + RELATIVE + "/" + name]
        result = subprocess.run(command, cwd=args.repository, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=180)
        raw = result.stdout
        with (args.output / (name + ".git.stderr")).open("xb") as stream:
            stream.write(result.stderr)
        transport[name] = dict(argv=command, exit_code=result.returncode,
                               stderr_bytes=len(result.stderr), stderr_sha256=helper.sha(result.stderr))
        assert result.returncode == 0 and len(raw) == size and helper.sha(raw) == digest
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob
        with (folder / name).open("xb") as stream:
            stream.write(raw)
        contents[name] = raw
    fixtures = load(original_fixture, "_metadata10_original_complete_fixture_restorer")
    restored = fixtures.restore_current270(source_root, args.output / "checked-original-package")
    manifest = json.loads(contents["manifest.json"])
    installed = {}
    target_folder = args.consumer
    for part in Path(RELATIVE).parts:
        target_folder = target_folder / part
        if not target_folder.exists():
            target_folder.mkdir()
        assert target_folder.resolve(strict=True) == target_folder and target_folder.is_dir()
    for name, raw in contents.items():
        target = target_folder / name
        existed = target.exists()
        if not existed:
            temporary = target_folder / (".restoring-" + name)
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                assert helper.read(temporary)[0] == raw
                os.link(temporary, target, follow_symlinks=False)
            finally:
                temporary.unlink()
        actual, s = helper.read(target)
        assert actual == raw
        installed[name] = dict(bytes=len(raw), sha256=helper.sha(raw), physical9=helper.p9(s),
                               existing_exact=existed)
    assert helper.read(original_fixture)[0] == original_raw
    assert helper.p9(original_fixture.stat()) == helper.p9(original_stat)
    for path, row in records.items():
        raw, s = helper.read(Path(path))
        assert len(raw) == row["bytes"] and helper.sha(raw) == row["sha256"] and helper.p9(s) == row["physical9"]
    report = dict(schema="heptatorch.root64.metadata10.owner-source-restoration.v1",
                  status="PASS_ORIGINAL_OWNER_PACKAGE_RESTORED",
                  git_commit=COMMIT, git_transports=transport, installed=installed,
                  original_fixture_restorer_sha256=helper.sha(original_raw),
                  original_manifest_files=len(manifest["files"]),
                  restored_regular_files=len([x for x in restored.rglob("*") if x.is_file()]),
                  original_complete_embedded_manifest_and_directory_modes_verified=True,
                  original_accepted_inputs=len(records), all_original_inputs_unchanged=True,
                  package_programs_executed=False, native_executed=False, Torch_executed=False,
                  original_numeric_owner_and_compare_predicates_unchanged=True)
    helper.dump(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], files=report["restored_regular_files"])), flush=True)


if __name__ == "__main__":
    main()
