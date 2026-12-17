#!/usr/bin/env python3
"""Exercise redirect credentials, exact source admission and real confined restore boundaries."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types
import urllib.request


def load(path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--original-gate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    root = args.repository.resolve(strict=True)
    out = args.output.absolute()
    assert not out.exists()
    out.mkdir(parents=True)
    main_module = load(root / "tools/ci/f64_original2831_v1/run.py", "F64_hosted_control_subject")
    download = load(root / "tools/ci/f64_original2831_v1/download_original.py", "F64_download_control_subject")
    rows = []

    def positive(name, action):
        action()
        rows.append(dict(name=name, expectation="accept", result="PASS"))

    def reject(name, action):
        try:
            action()
        except (ValueError, AssertionError, FileExistsError):
            rows.append(dict(name=name, expectation="reject", result="PASS"))
        else:
            raise AssertionError("control accepted invalid input: " + name)

    # This is a fake marker, not a token. No network request is made.
    request = urllib.request.Request("https://api.github.com/source", headers={"Authorization": "Bearer CONTROL-ONLY"})
    redirected = download.Redirect().redirect_request(request, None, 302, "Found", {}, "https://example.invalid/archive")
    assert redirected.get_header("Authorization") is None
    rows.append(dict(name="cross-origin redirect strips fake authorization", expectation="strip", result="PASS"))
    same = download.Redirect().redirect_request(request, None, 302, "Found", {}, "https://api.github.com/target")
    assert same.get_header("Authorization") == "Bearer CONTROL-ONLY"
    rows.append(dict(name="same-origin API redirect preserves fake authorization", expectation="retain", result="PASS"))
    for url in ("http://example.invalid/archive", "https://name:password@example.invalid/archive"):
        reject("invalid redirect " + url.split(":", 1)[0],
               lambda url=url: download.Redirect().redirect_request(request, None, 302, "Found", {}, url))

    raw = args.original_gate.read_bytes()
    assert len(raw) == 267924 and hashlib.sha256(raw).hexdigest() == "1fe0c7d2db9518d75f88f3ee40e273168a59dafa4444ac6304ee4525fe78f65c"
    original = json.loads(raw)
    positive("whole actual original33 source report", lambda: main_module.validate_gate(original))
    for field, replacement in (("mandatory_f64_sessions", 1124), ("mandatory_f64_cases", 1175),
                               ("original_group_count", 34), ("original_case_count", 16364),
                               ("source_sha256", "0" * 64), ("native_sha256", "0" * 64),
                               ("failures", ["missing-domain"])):
        mutant = copy.deepcopy(original)
        mutant[field] = replacement
        reject("reject altered original gate " + field, lambda mutant=mutant: main_module.validate_gate(mutant))
    mutant = copy.deepcopy(original)
    mutant["stages"][-1]["status"] = "NOT_RUN"
    reject("reject one unexecuted original source stage", lambda: main_module.validate_gate(mutant))

    clean = dict(started=True, exit_code=0, stdout_EOF=True, stderr_EOF=True, stderr_bytes=0)
    assert main_module.complete(clean)
    for field, replacement in (("started", 1), ("exit_code", False), ("stdout_EOF", 1),
                               ("stderr_EOF", False), ("timed_out", True), ("forced_cleanup", True),
                               ("running_descendants_after_cleanup", [123])):
        bad = dict(clean, **{field: replacement})
        assert not main_module.complete(bad)
        rows.append(dict(name="incomplete supervisor " + field, expectation="reject", result="PASS"))

    def fixture(name, change=None):
        directory = out / name
        directory.mkdir()
        source = directory / "source"
        source.mkdir()
        external = directory / "producer"
        toolchain = directory / "python-fixture"
        toolchain.write_bytes(b"explicit data fixture, not an executable\n")
        toolchain.chmod(0o644)
        mapping = {}
        for i in range(69):
            target = toolchain if i == 68 else external / ("file-%02d" % i)
            payload = toolchain.read_bytes() if i == 68 else ("ordinary fixture %d\n" % i).encode()
            saved = source / "external-input-copies" / str(i) / "input"
            saved.parent.mkdir(parents=True)
            saved.write_bytes(payload)
            saved.chmod(0o644)
            mapping[str(target)] = dict(copy=saved.relative_to(source).as_posix(),
                original_physical_identity=dict(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(), mode=0o644))
        if change:
            change(mapping, directory, external)
        (source / "complete-external-input-copies.json").write_text(json.dumps(mapping))
        main_module.ORIGINAL, main_module.EXTERNAL, main_module.TOOLCHAIN = source, external, toolchain
        result = directory / "result"
        result.mkdir()
        main_module.restore_external(main_module.Inputs(), result)
        assert len(list(external.iterdir())) == 68
        assert toolchain.read_bytes() == b"explicit data fixture, not an executable\n"
        return directory

    positive("actual independent restoration of all69 small declared fixtures", lambda: fixture("restore-valid"))

    def target_escape(mapping, directory, external):
        first = str(external / "file-00")
        mapping[str(external / ".." / "escaped-output")] = mapping.pop(first)

    reject("reject lexical-parent output before any outside write", lambda: fixture("restore-target-escape", target_escape))
    assert not (out / "restore-target-escape/escaped-output").exists()

    def source_escape(mapping, directory, external):
        row = mapping[str(external / "file-00")]
        row["copy"] = "../python-fixture"

    reject("reject out-of-archive source copy", lambda: fixture("restore-source-escape", source_escape))

    def wrong_existing(mapping, directory, external):
        row = mapping[str(directory / "python-fixture")]
        row["original_physical_identity"]["sha256"] = "0" * 64

    reject("reject changed existing toolchain fixture", lambda: fixture("restore-toolchain-mismatch", wrong_existing))
    report = dict(status="PASS_COMPLETE_F64_HOSTED_BOUNDARY_CONTROLS", controls=len(rows), rows=rows,
        actual_source_report_used=True, actual_original_source_report_sha256=hashlib.sha256(raw).hexdigest(),
        explicit_small_restore_fixtures=True, actual_network_requests=0, native_HIA_processes=0,
        Torch_executed=False, F64_numerical_cases=0, full_pytorch_rewrite_complete=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
