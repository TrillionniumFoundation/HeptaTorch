#!/usr/bin/env python3
"""Exercise the captured shell with a runtime outside its minimal PATH."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    fixture = output / "fixture"
    capture = fixture / "tools/strict_private_reference_v1/capture.py"
    supervisor = fixture / "tests/current_runtime_process.py"
    for source, destination in (
        (ROOT / "tools/strict_private_reference_v1/capture.py", capture),
        (ROOT / "tests/current_runtime_process.py", supervisor),
    ):
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    runner_bin = output / "runner-tools"
    runner_bin.mkdir()
    runtime = runner_bin / "selected-runtime"
    runtime.write_text("#!/bin/sh\ntest \"$1\" = --capture-probe\nprintf 'selected-runtime\\n'\n")
    runtime.chmod(0o700)
    (runner_bin / "node").symlink_to(runtime)
    sibling = runner_bin / "heptatorch-unselected-path-control"
    sibling.write_text("#!/bin/sh\nexit 81\n")
    sibling.chmod(0o700)
    empty = output / "empty-tools"
    empty.mkdir()
    reports = []
    for name, has_runtime, exit_code in (
        ("selected", True, 0), ("nonzero", True, 19), ("no-runtime-needed", False, 0)
    ):
        run = output / name
        run.mkdir()
        script = run / "stage.sh"
        body = [
            'test -z "${UNREQUESTED_ENV_CONTROL+x}"',
            "if command -v heptatorch-unselected-path-control; then exit 82; fi",
        ]
        if has_runtime:
            body.append("node --capture-probe")
        body.append("exit " + str(exit_code))
        script.write_text("\n".join(body) + "\n")
        env = dict(PATH=str(runner_bin if has_runtime else empty),
                   RUNNER_TEMP=str(run), GITHUB_WORKSPACE=str(fixture),
                   GITHUB_ACTION="control", UNREQUESTED_ENV_CONTROL="must-not-forward")
        command = [sys.executable, "-I", "-S", "-B", str(capture), str(script)]
        process = subprocess.run(command, cwd=fixture, env=env, capture_output=True, timeout=30)
        (run / "outer.stdout").write_bytes(process.stdout)
        (run / "outer.stderr").write_bytes(process.stderr)
        assert process.returncode == exit_code, (name, process.returncode, process.stderr)
        assert process.stdout == (b"selected-runtime\n" if has_runtime else b"")
        assert process.stderr == b"", (name, process.stderr)
        stage = run / "combined-ci/stage-processes/control"
        receipt = json.loads((stage / "runner.json").read_bytes())
        assert receipt["exit_code"] == exit_code
        assert receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
        assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
        assert not receipt["running_descendants_after_cleanup"]
        tools = json.loads((stage / "runtime-tools.json").read_bytes())
        assert tools["inherited_path_forwarded"] is False
        bindings = tools["bindings"]
        assert len(bindings) == int(has_runtime)
        if has_runtime:
            binding = bindings[0]
            assert binding["name"] == "node"
            assert binding["target"] == str(runtime.resolve(strict=True))
            assert binding["sha256"] == hashlib.sha256(runtime.read_bytes()).hexdigest()
            alias = Path(binding["alias"])
            assert alias.name == "node" and alias.is_symlink()
            assert alias.resolve(strict=True) == runtime.resolve(strict=True)
        reports.append(dict(case=name, exit_code=process.returncode,
                            stdout_EOF=True, stderr_EOF=True,
                            raw_process_receipt=str(stage / "runner.json")))
    report = dict(schema="heptatorch.captured-runtime-path-controls.v1",
                  status="PASS_RUNTIME_DISCOVERY_ISOLATION_AND_EXIT_PROPAGATION",
                  runtime_is_executable_fixture=True, actual_nodejs_qualification=False,
                  original_supervisor_unchanged=True, cases=reports)
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=report["status"], cases=len(reports)), sort_keys=True))


if __name__ == "__main__":
    main()

