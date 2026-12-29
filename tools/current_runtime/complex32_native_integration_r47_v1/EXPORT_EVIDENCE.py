#!/usr/bin/env python3
"""Freeze the completed source-v5 increment, including prior failures.

The portable source110 and reproducible native build are packaged separately.
This archive preserves full numerical/Owner/replay records and their original
input bytes. It excludes object files and generated native executables.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile
import time

JOBS = [
    "1a2bf7ac26c-49c7-f4d7", "1a2bf7b4e70-49c7-f4fc", "1a2bf7d4148-49c7-f57a",
    "1a2bf7d457e-49c7-f57c", "1a2bf7dbbb0-49c7-f59d", "1a2bf84216e-49c7-f6ff",
    "1a2bf85884f-49c7-f75a", "1a2bf863ef3-49c7-f782", "1a2bf86a461-49c7-f79e",
    "1a2bf86b075-49c7-f7a3", "1a2bf8781c6-49c7-f7d6", "1a2bf878c83-49c7-f7d9",
    "1a2bf90c6b1-49c7-fa2a", "1a2bf911ea7-49c7-fa41", "1a2bf91660f-49c7-fa56",
    "1a2bf91d796-49c7-fa6e", "1a2bf923cfe-49c7-fa87", "1a2bf92386f-49c7-fa85",
    "1a2bf935753-49c7-fabf",
]
DIRECTORIES = [
    "package", "warning-package-v2", "routes-package-v1", "routes-package-v2",
    "model-v1", "model-v2", "native-canonical-v1", "native-matching-v1",
    "native-canonical-v2", "native-matching-v2", "native-warning-controls-canonical-v1",
    "native-warning-controls-matching-v1", "native-warning-controls-canonical-v2",
    "native-warning-controls-matching-v2", "distinct-controls-v1", "distinct-native-v1", "distinct-native-v2",
]


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    base, out = a.base.absolute(), a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    members = {}
    def add(name, path):
        assert name not in members and not Path(name).is_absolute() and ".." not in Path(name).parts
        assert path.is_file() and not path.is_symlink() and stat.S_ISREG(path.stat().st_mode)
        members[name] = path
    for directory in DIRECTORIES:
        root = base / directory
        assert root.is_dir(), str(root)
        for path in sorted(root.rglob("*")):
            if path.is_file():
                add("artifacts/" + str(path.relative_to(base)), path)
    for directory in ("source-v1", "source-v2", "source-v3", "source-v4", "source-v5"):
        root = base / directory
        assert root.is_dir()
        for path in sorted(root.iterdir()):
            if path.is_file():
                add("artifacts/" + str(path.relative_to(base)), path)
    for directory in ("cold-v1", "cold-v2"):
        root = base / directory
        add("artifacts/" + directory + "/build.json", root / "build.json")
        for path in sorted(root.rglob("*.log")):
            add("artifacts/" + str(path.relative_to(base)), path)
    for path in sorted(base.glob("*REQUEST.json")):
        # Later rank-N work is a separate increment.
        if "HIGHRANK" not in path.name:
            add("requests/" + path.name, path)
    authority_missing_stdin = {}
    for job in JOBS:
        root = Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs") / job
        request = json.loads((root / "request.json").read_bytes())
        for name in ("request.json", "stdout.log", "stderr.log", "exit.json", "exit.witness.json", "launch.json", "started.json", "child.json"):
            add("authority/" + job + "/" + name, root / name)
        if (root / "stdin.bin").is_file():
            add("authority/" + job + "/stdin.bin", root / "stdin.bin")
        else:
            assert request.get("stdin_path") is None, "a requested stdin file must exist"
            authority_missing_stdin[job] = {"stdin_file_present": False, "request_stdin_path": None,
                                            "reason": "request used argv files, no stdin file was requested"}
    q = json.loads((base / "NATIVE_ROUTES_CANONICAL_V2_REQUEST.json").read_bytes())
    controls = {name: q[name] for name in ("original_controller", "fixed_reference_controller", "strict_comparer", "common", "plan", "reference")}
    controls.update({"owner_" + k: v for k, v in q["owner_dependencies"].items()})
    controls["reference_observations"] = json.loads(Path(q["reference"]["path"]).read_bytes())["observations"]
    for name, row in controls.items():
        path = Path(row["path"])
        assert pin(path.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
        add("original-controls/" + name + "/" + path.name, path)
    original_model = json.loads((base / "MODEL_ROUTES_V2_REQUEST.json").read_bytes())["original_controls"]
    model_root = Path(original_model["path"]).parent
    for path in sorted(model_root.iterdir()):
        if path.is_file():
            add("original-controls/model-v6/" + path.name, path)
    guard_root = Path("/home/qq/HeptaTorch-work/r47-complex32-original-owner-model-numeric-v1/physical-structure-controls-v1")
    for name in ("NATIVE_SSA_CAPACITY_GUARD.py", "SSA_CHECK.original.py", "SSA_DECLARATION_UNIQUENESS.py", "SSA_PROFILE.json", "CFG_EQUIVALENCE.py", "SPEC.original.json"):
        add("original-controls/structure/" + name, guard_root / name)
    index = {"schema": "r47.complex32-native-integration.source-v5-evidence.v1",
             "source_index": q["source_index"], "native": q["native"], "cold_report": q["cold_report"],
             "source110_packaged_separately": True, "generated_binaries_included": False,
             "full_SOURCE_admission": None, "full_original3043_qualification": False,
             "highrank_work_included": False, "authority_missing_stdin": authority_missing_stdin,
             "files": {}}
    archive = out / "EVIDENCE.tar.xz"
    with archive.open("xb") as raw_file:
        with tarfile.open(fileobj=raw_file, mode="w:xz", preset=3) as tar:
            for name, path in sorted(members.items()):
                before = path.stat()
                raw = path.read_bytes()
                after = path.stat()
                assert (before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns)
                index["files"][name] = {"original_path": str(path), **pin(raw)}
                info = tarfile.TarInfo(name)
                info.size = len(raw)
                info.mode = 0o644
                info.mtime = 0
                tar.addfile(info, io.BytesIO(raw))
    index_raw = enc(index)
    ip = out / "EVIDENCE_INDEX.json"
    with ip.open("xb") as f:
        f.write(index_raw)
    totals = {"files": len(members), "decoded_bytes": sum(x["bytes"] for x in index["files"].values())}
    report = {"status": "PASS_FROZEN_SOURCE_V5_EVIDENCE_ARCHIVE",
              "archive": {"path": str(archive), **pin(archive.read_bytes())},
              "index": {"path": str(ip), **pin(index_raw)}, "totals": totals,
              "source_index": q["source_index"], "native": q["native"],
              "elapsed_seconds": time.monotonic() - started}
    with (out / "REPORT.json").open("xb") as f:
        f.write(enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
