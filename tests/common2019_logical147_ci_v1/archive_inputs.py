#!/usr/bin/env python3
"""Preflight the logical147 archive's complete original source selections.

The original logical packet has seven files, including its real execution
receipt. No root-sum-integral-logical147-reviewed-intent JSON ever existed in
the failed revision. The final archive's missing-input predicate is unchanged.
This preflight does not execute native cases or qualify the runtime.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

WORKFLOW = ".github/workflows/hia2019-logical147.yml"
REFERENCE = "validation/logical-reductions-reference"
EXPECTED_INCLUDES = [
    "runner-temp/hia2019-base-ci",
    "runner-temp/combined-ci/stage-processes",
    "workspace/.github/workflows/hia2019-logical147.yml",
    "workspace/tests/common2019_logical147_ci_v1",
    "workspace/tests/common2019_logical147_v1",
    "workspace/tests/common2019_original76_v1",
    "workspace/tests/logical_reductions",
    "workspace/tests/common2019_original35_v1",
    "workspace/tests/common2019_base270_ci_v1/archive_readback.py",
    "workspace/tests/current_runtime_legacy",
    "workspace/tests/qualify_current_runtime.py",
    "workspace/tests/current_runtime_process.py",
    "workspace/tests/differentiable_view_native_review",
    "workspace/tests/differentiable_view_shape_review",
    "workspace/tools/strict_private_reference_v1",
    "workspace/tools/archive_evidence.py",
    "workspace/tests/common2019_runtime_regressions_v1",
    "workspace/tests/typed_view_vjp_combined_v1",
    "workspace/validation/logical-reductions-reference/README.md",
    "workspace/validation/logical-reductions-reference/local-validation-notes.json",
    "workspace/validation/logical-reductions-reference/manifest.json",
    "workspace/validation/logical-reductions-reference/previous-138-execution.json",
    "workspace/validation/logical-reductions-reference/previous-138-report.json.xz",
    "workspace/validation/logical-reductions-reference/report.json.xz",
    "workspace/validation/logical-reductions-reference/execution.json",
    "workspace/reports/common2019_logical147_v1/source-validation.json"
]
REFERENCE_FILES = {
    "README.md": {
        "bytes": 2372,
        "git_blob_sha1": "1141404e73b1964b9f71546f1dd907a1452fec18"
    },
    "execution.json": {
        "bytes": 3993,
        "git_blob_sha1": "fc5661c072542e469eb4ffea919fd7d1cc080c17"
    },
    "local-validation-notes.json": {
        "bytes": 4594,
        "git_blob_sha1": "f8731c71904f8e4ed76e87537b0a7b2a8bdd49a4"
    },
    "manifest.json": {
        "bytes": 8614,
        "git_blob_sha1": "3845341371e33d1f9c7450119bc58314546ee31e"
    },
    "previous-138-execution.json": {
        "bytes": 3754,
        "git_blob_sha1": "be13976213a3ea5e43b5d273465d635bd7d2fc2a"
    },
    "previous-138-report.json.xz": {
        "bytes": 9532,
        "git_blob_sha1": "f2da379711aa3dfde303f8517637b1f0252e9e0f"
    },
    "report.json.xz": {
        "bytes": 9704,
        "git_blob_sha1": "2611a73631ef292433d363b4901a64e990290910"
    }
}
SOURCE_PINS = {
    "execution.json": "7d499aab8c8c6eeabfe526a8cb73c2c7d1060f7a11604b7aba58eee3c31a2838",
    "manifest.json": "8c9ec07dd94637fc7f1bd3dfc2f24728e4da6d19ab21a0287a05342c3d2f5256",
    "previous-138-execution.json": "e8ae0f6649e95bd7257df81e6210d5a0044f1a937a1451feca143ef3c2c40cce",
    "previous-138-report.json.xz": "34cb607a87015f028ef698daee2d8bc76d033e7e79d61da7ae357c4ebf97f47d",
    "report.json.xz": "ef98c25d7fc8455e59737a70fa90de4e7ce62294648642a81c3f9d7dce314bcb",
}
FINAL_PREDICATE = 'assert r["status"]=="PASS_COMPLETE_ARCHIVE_MEMBER_READBACK" and r["archive"]==m["archive"] and not m["missing_inputs"]'


def require(value, message):
    if not value:
        raise AssertionError(message)


def signature(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def read_file(path):
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode), "required regular file: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        require(signature(os.fstat(stream.fileno())) == signature(before),
                "file changed before reading: " + str(path))
        data = stream.read()
        require(signature(os.fstat(stream.fileno())) == signature(before),
                "file changed during reading: " + str(path))
    require(signature(path.lstat()) == signature(before) and len(data) == before.st_size,
            "file changed after reading: " + str(path))
    return data, {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob_sha1": hashlib.sha1(
            b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
        "mode": format(stat.S_IMODE(before.st_mode), "04o"),
    }


def verify(repository):
    require(not sys.flags.optimize, "assertions must remain enabled")
    repository = repository.resolve(strict=True)
    require(repository.is_dir(), "repository directory")
    workflow, workflow_identity = read_file(repository / WORKFLOW)
    text = workflow.decode("utf-8")
    includes = re.findall(r"^\s*--include ([^\s\\]+)\s*\\?\s*$", text, re.MULTILINE)
    require(includes == EXPECTED_INCLUDES, "complete ordered archive include set")
    require(text.count(FINAL_PREDICATE) == 1, "unchanged final missing-input predicate")
    selections = [PurePosixPath(value) for value in includes]
    for index, relative in enumerate(selections):
        require(not relative.is_absolute() and str(relative) == includes[index]
                and not any(part in (".", "..") for part in relative.parts),
                "normalized selection")
        require(not any(relative == old or relative in old.parents or old in relative.parents
                        for old in selections[:index]), "duplicate or overlapping selection")
    expected_reference = set(REFERENCE_FILES)
    directory = repository / REFERENCE
    require(not directory.is_symlink() and directory.is_dir(), "original reference directory")
    require(set(os.listdir(directory)) == expected_reference, "complete original seven-file packet")
    files = {}
    workspace_inputs = []
    generated = []
    for relative in selections:
        if relative.parts[0] == "runner-temp":
            generated.append(str(relative))
            continue
        require(relative.parts[0] == "workspace", "known archive root")
        local = PurePosixPath(*relative.parts[1:])
        cursor = repository
        for component in local.parts:
            cursor /= component
            require(not cursor.is_symlink(), "source path traverses a symlink: " + str(local))
        require(cursor.exists(), "missing required workspace input: " + str(local))
        before_count = len(files)
        if cursor.is_dir():
            for base, dirs, names in os.walk(cursor, followlinks=False):
                for child in dirs:
                    require(not (Path(base) / child).is_symlink(), "source directory symlink")
                for name in names:
                    item = Path(base) / name
                    data, identity = read_file(item)
                    key = item.relative_to(repository).as_posix()
                    require(key not in files, "source file selected twice: " + key)
                    files[key] = identity
            require(len(files) > before_count, "empty required source directory: " + str(local))
        else:
            data, identity = read_file(cursor)
            key = local.as_posix()
            require(key not in files, "source file selected twice: " + key)
            files[key] = identity
        workspace_inputs.append({"path": str(relative), "files": len(files) - before_count})
    for name, expected in REFERENCE_FILES.items():
        identity = files[REFERENCE + "/" + name]
        require(all(identity[key] == value for key, value in expected.items()),
                "fixed original reference identity: " + name)
        if name in SOURCE_PINS:
            require(identity["sha256"] == SOURCE_PINS[name], "original migration pin: " + name)
    migration_raw, migration_identity = read_file(
        repository / "tests/common2019_logical147_v1/migration.json")
    migration = json.loads(migration_raw)
    require(all(migration["source_pins"][REFERENCE + "/" + name] == digest
                for name, digest in SOURCE_PINS.items()), "unchanged original migration reference pins")
    require(generated == ["runner-temp/hia2019-base-ci",
                          "runner-temp/combined-ci/stage-processes"], "exact runtime-generated inputs")
    return {
        "schema": "heptatorch.common2019.logical147.archive-inputs.v1",
        "status": "PASS_REQUIRED_WORKSPACE_ARCHIVE_INPUTS",
        "native_executed": False,
        "runtime_qualified": False,
        "workflow": {"path": WORKFLOW, **workflow_identity},
        "migration": migration_identity,
        "requested_inputs": includes,
        "workspace_inputs": workspace_inputs,
        "workspace_files": dict(sorted(files.items())),
        "reference_packet_files": len(expected_reference),
        "all_original_reference_bytes_unchanged": True,
        "duplicate_or_overlapping_selections": [],
        "missing_workspace_inputs": [],
        "runtime_generated_inputs_checked_by_unchanged_final_archive_gate": generated,
        "final_missing_input_predicate_unchanged": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "preflight output already exists")
    report = verify(args.repository)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "workspace_inputs": len(report["workspace_inputs"]),
        "workspace_files": len(report["workspace_files"]),
        "reference_files": report["reference_packet_files"],
        "runtime_generated_inputs": 2,
        "native_executed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
