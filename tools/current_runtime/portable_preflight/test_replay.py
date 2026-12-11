#!/usr/bin/env python3
"""Exercise actual capsule failure boundaries without invoking the compiler."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("portable_preflight_controls", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)

def controls(capsule, pin, output):
    output = output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    source_manifest = replay.verify(capsule, pin)
    candidate = output / "mutated-capsule"
    shutil.copytree(capsule, candidate)
    rows = []
    def reject(name, action, undo, expected):
        try:
            action()
            try:
                replay.verify(candidate, pin)
            except (ValueError, FileNotFoundError) as error:
                replay.need(expected in str(error), "wrong rejection for " + name + ": " + str(error))
                rows.append(dict(name=name, rejected=True, exception=type(error).__name__, reason=str(error)))
            else:
                raise AssertionError("damaged capsule accepted: " + name)
        finally:
            undo()
    project_origin = replay.PROFILE["repository"] + "/" + replay.PROFILE["candidate"] + "/project.py"
    target = replay.capsule_path(candidate, project_origin)
    original = target.read_bytes()
    mode = target.stat().st_mode & 0o777
    def restore():
        if target.is_symlink() or target.exists():
            target.unlink()
        replay.write_new(target, original, mode)
    reject("changed frozen project bytes", lambda: target.write_bytes(original + b"\n"),
           restore, "SHA256 mismatch")
    reject("missing frozen project", target.unlink, restore, "No such file")
    target_copy = output / "same-project-bytes"
    replay.write_new(target_copy, original, mode)
    def symlink():
        target.unlink()
        target.symlink_to(target_copy)
    reject("source symlink despite equal bytes", symlink, restore, "no symlinks")
    def hardlink():
        target.unlink()
        target.hardlink_to(target_copy)
    reject("source hardlink despite equal bytes", hardlink, restore, "single-link")
    reject("source file mode changed", lambda: target.chmod(mode ^ 0o100),
           lambda: target.chmod(mode), "bytes and mode")
    extra = candidate / "unexpected-input.py"
    reject("undeclared extra source", lambda: replay.write_new(extra, b"pass\n"),
           extra.unlink, "extra or omitted files")
    manifest_path = candidate / "manifest.json"
    manifest_raw = manifest_path.read_bytes()
    reject("manifest changed", lambda: manifest_path.write_bytes(manifest_raw + b"\n"),
           lambda: manifest_path.write_bytes(manifest_raw), "SHA256 mismatch")
    original_report = candidate / "input-report.json"
    report_raw = original_report.read_bytes()
    reject("original report changed", lambda: original_report.write_bytes(report_raw + b"\n"),
           lambda: original_report.write_bytes(report_raw), "SHA256 mismatch")
    for bad_origin in ("/home/qq/../escape", "/home//qq/file", "home/qq/file",
                       "/etc/passwd", "/home/qq/./file", "/home/qq/back\\slash"):
        try:
            replay.canonical_origin(bad_origin)
        except ValueError as error:
            rows.append(dict(name="noncanonical locator " + bad_origin, rejected=True,
                             exception=type(error).__name__, reason=str(error)))
        else:
            raise AssertionError("noncanonical locator accepted")
    try:
        replay.verify(candidate, "0" * 64)
    except ValueError as error:
        replay.need("SHA256 mismatch" in str(error), "wrong manifest-pin refusal")
        rows.append(dict(name="caller manifest pin mismatch", rejected=True,
                         exception=type(error).__name__, reason=str(error)))
    else:
        raise AssertionError("wrong caller pin accepted")
    replay.verify(candidate, pin)
    replay.verify(capsule, pin)
    report = dict(status="PASS_CAPSULE_COMPLETE_INPUT_REJECTION_CONTROLS",
                  profile=replay.PROFILE["name"], manifest_sha256=pin,
                  controls=len(rows), rows=rows,
                  complete_input_files=source_manifest["input_files"],
                  complete_input_bytes=source_manifest["input_bytes"],
                  original_capsule_unchanged=True, restored_copy_verified=True,
                  compiler_executed=False, native_runtime_executed=False,
                  numerical_qualification_transferred=False)
    replay.write_new(output / "report.json", replay.encoded(report))
    print(json.dumps({key: report[key] for key in ("status", "controls",
          "complete_input_files", "complete_input_bytes", "compiler_executed")}, sort_keys=True))
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capsule", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    controls(args.capsule.resolve(strict=True), args.manifest_sha256, args.output)

if __name__ == "__main__":
    main()
