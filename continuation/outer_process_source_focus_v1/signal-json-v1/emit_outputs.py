#!/usr/bin/env python3
"""Retain complete original SOURCE13 results with the original bounded emitter."""
import hashlib
import json
import os
from pathlib import Path
import sys
import types

SOURCE_PIN = {"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source_controls.py","blob_sha":"f1dfb7b34ee10cadd92141c58eafd946ad8b3dd3","bytes":81041,"sha256":"6755da8a85bf75b02cdd50c5373dda7a5358c3f9c8fdd9b3442b6be5257e19dd"}
EMITTER_PIN = {"path":"continuation/retained_r46_hardsigmoid_source_v1/helpers/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(root, pin, name):
    path = root / pin["path"]
    if not path.is_file() or path.is_symlink() or path.resolve(strict=True) != path:
        raise ValueError("whole fixed original module path")
    raw = path.read_bytes()
    if identity(raw) != {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("whole fixed original module identity")
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    if len(sys.argv) != 2:
        raise ValueError("one actual current repository")
    root = Path(sys.argv[1]).resolve(strict=True)
    scope = Path(os.environ["HIA_CANONICAL_NATIVE_SOURCE_DIR"]).resolve(strict=True)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if not scope.is_relative_to(runner) or scope == runner or not scope.is_dir():
        raise ValueError("actual focused evidence outside checkout")
    source = load(root, SOURCE_PIN, "focused_original_source13_reader")
    emitter = load(root, EMITTER_PIN, "focused_original_bounded_emitter")
    emitter.controls(scope)
    controls_raw, _ = emitter.read_complete(scope / "emitter-source-controls/report.json")
    controls = json.loads(controls_raw)
    if controls["status"] != "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS":
        raise ValueError("complete original emitter SOURCE controls")
    report_path = scope / "outer-supervision-source/report.json"
    diagnostic = dict(schema="heptatorch.focused-outer13.original-failures.v1",
        original_report=None, original_source_status=None, original_control_count=None,
        original_primary=None, original_retention_errors=None, complete_failed_controls=[],
        source_report_present=False, actual_HIA=False, actual_Torch=False,
        production_qualification=False, full_PyTorch_qualification=False)
    if report_path.exists():
        raw, fact = source.whole(report_path)
        report = source.decode(raw)
        diagnostic.update(original_report=fact, original_source_status=report["status"],
            original_control_count=report["control_count"],
            original_primary=report.get("complete_primary"),
            original_retention_errors=report["complete_retention_errors"],
            complete_failed_controls=[
                dict(ordinal=ordinal, complete_original_control=row)
                for ordinal, row in enumerate(report["controls"]) if row["status"] != "PASS"],
            source_report_present=True)
    source.save(scope / "complete-original-failures.json", diagnostic)
    roles = [
        ("focused-original-failures", "complete-original-failures.json"),
        ("original-source-summary", "outer-supervision-source/gate-summary.json"),
        ("original-source-report", "outer-supervision-source/report.json"),
        ("original-stopped-readback", "outer-supervision-complete-readback.json"),
        ("original-parent-report", "outer-supervision-parent/runner.json"),
        ("original-parent-stdout", "outer-supervision-parent/runner.stdout"),
        ("original-parent-stderr", "outer-supervision-parent/runner.stderr"),
        ("original-stdout-copy", "outer-supervision.stdout"),
        ("original-stderr-copy", "outer-supervision.stderr"),
        ("wrapper-stdout", "wrapper.stdout"),
        ("wrapper-stderr", "wrapper.stderr"),
        ("wrapper-exit", "wrapper-exit.json"),
        ("emitter-source-controls", "emitter-source-controls/report.json")]
    roles.extend([
        ("signal-json-caller-preflight", "caller-preflight.json"),
        ("signal-json-boundary-report", "json-signal-boundary/report.json"),
        ("signal-json-boundary-stopped-readback", "json-signal-boundary-readback.json"),
        ("signal-json-original-enum-record", "json-signal-boundary/enum-record.json"),
        ("signal-json-successor-int-record", "json-signal-boundary/integer-record.json"),
        ("signal-json-original-enum-group", "json-signal-boundary/enum-group/control-result.json"),
        ("signal-json-successor-int-group", "json-signal-boundary/integer-group/control-result.json"),
        ("signal-json-unrelated-tuple-refusal", "json-signal-boundary/tuple-record.json")])
    for ordinal, name in enumerate(source.CONTROL_NAMES):
        roles.append(("control-" + str(ordinal).zfill(2),
                      "outer-supervision-source/" + name + "/control-result.json"))
        roles.append(("uncaught-" + str(ordinal).zfill(2),
                      "outer-supervision-source/" + name + "/uncaught-control-failure.json"))
    if len(roles) != 47 or len({name for name, _ in roles}) != 47:
        raise ValueError("complete fixed SOURCE13 role population")
    index = emitter.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    emitter.save(scope / "emission-index.json",
                 (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    main()
