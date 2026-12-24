#!/usr/bin/env python3
"""Emit complete retained diagnostic files through the original single-budget emitter."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import types

DOWNLOAD = json.loads(r'''{"path":"continuation/actual_collector_terminal_recovery_v1/mean-comparison-nested-zip-diagnostic-v1/workflow-v1/download_once.py","blob_sha":"b61cc821f218f5491f0e557cf208acccfff8255c","bytes":30252,"sha256":"59bba53707d3eac1ee83aae3cc2adb859d311a7a13af83a1ae18dbc5bdba8654"}''')
ORIGINAL_EMITTER = json.loads(r'''{"path":"continuation/retained_r46_hardsigmoid_source_v1/helpers/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}''')


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_download(root):
    path = root / DOWNLOAD["path"]
    assert path.resolve(strict=True) == path
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == DOWNLOAD["bytes"]
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(DOWNLOAD["bytes"] + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    assert eof == b"" and identity(raw) == {key: DOWNLOAD[key] for key in ("blob_sha", "bytes", "sha256")}
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    assert all(getattr(before, key) == getattr(row, key)
               for row in (opened, finished, after) for key in fields)
    module = types.ModuleType("fixed_nested_download_emitter_input")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--scope", required=True)
    args = parser.parse_args()
    assert "HEPTA_NESTED_ARTIFACT_TOKEN" not in os.environ
    root = Path(args.repository).absolute()
    D = load_download(root)
    root, I, pin, fixed, unused = D.current_input(args)
    assert D.same_value(I["sources"]["original_emitter"], ORIGINAL_EMITTER)
    assert root / I["sources"]["emitter"]["path"] == Path(__file__).resolve(strict=True)
    raw, fact = D.read_fixed(root, ORIGINAL_EMITTER)
    E = types.ModuleType("fixed_complete_diagnostic_emitter")
    E.__file__ = str(root / ORIGINAL_EMITTER["path"])
    sys.modules[E.__name__] = E
    exec(compile(raw, E.__file__, "exec", dont_inherit=True, optimize=0), E.__dict__)
    scope = Path(args.scope).absolute()
    expected = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / (
        "mean-nested-diagnostic-" + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"])
    assert scope == expected and scope.resolve(strict=True) == scope and root not in scope.parents
    output = scope / "post-stop-evidence"
    output.mkdir(exist_ok=False)
    E.controls(output)
    fixed_names = [
        "capture/network-receipt.json", "capture/API-request-intent.json",
        "capture/storage-request-intent.json", "download-source/source-report.json",
        "diagnostic-source/source-report.json", "diagnostic/diagnostic-report.json",
        "download-source.stdout", "download-source.stderr", "download-source.exit",
        "diagnostic-source.stdout", "diagnostic-source.stderr", "diagnostic-source.exit",
        "capture.stdout", "capture.stderr", "capture.exit",
        "diagnostic.stdout", "diagnostic.stderr", "diagnostic.exit",
        "post-stop-evidence/emitter-source-controls/report.json",
        "capture/archive-download.zip", "diagnostic/retained-archive-download.zip",
    ]
    names = set(fixed_names)
    for base, dirs, files in os.walk(scope, followlinks=False):
        dirs.sort()
        files.sort()
        for name in dirs:
            path = Path(base) / name
            assert path.resolve(strict=True) == path and stat.S_ISDIR(path.lstat().st_mode)
        for name in files:
            path = Path(base) / name
            relative = path.relative_to(scope).as_posix()
            if relative.startswith("post-stop-evidence/emitter-source-controls/") and name != "report.json":
                continue
            if path.suffix in (".json", ".stdout", ".stderr", ".exit"):
                assert path.resolve(strict=True) == path and stat.S_ISREG(path.lstat().st_mode)
                names.add(relative)
    ordered = fixed_names + sorted(names - set(fixed_names))
    assert len(ordered) == len(set(ordered)) and len(ordered) <= 1024
    roles = [("mean-nested:" + name, name) for name in ordered]
    captured = io.BytesIO()
    index = E.emit_complete_or_index(scope, roles, captured)
    rendered = captured.getvalue()
    assert len(rendered) == index["actual_console_bytes"] <= 2097152
    E.save(output / "complete-console.txt", rendered)
    E.save(output / "emission-index.json", (json.dumps(dict(
        schema="heptatorch.mean-nested-diagnostic.complete-emission.v1",
        status="COMPLETE_FILES_RETAINED_WITH_ONE_BOUNDED_CONSOLE",
        input=pin, fixed_inputs=fixed, original_emitter=fact,
        original_complete_index=index, partial_JSON_emitted=False,
        actual_native=False, qualification=False), sort_keys=True, indent=2,
        allow_nan=False)+"\n").encode("utf-8"))
    sys.stdout.buffer.write(rendered)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
