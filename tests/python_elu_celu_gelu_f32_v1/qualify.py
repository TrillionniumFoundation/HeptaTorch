#!/usr/bin/env python3
"""Run the original 2,944 activation observations on an explicit HIA build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

PINS = {
    "source/frozen-plan.json": {"bytes": 1778345, "sha256": "74ac30544977ef2bc87e1f3e7b2af6b288b00375b72692e7908157da5367c86c"},
    "source/observer.py": {"bytes": 8020, "sha256": "65792cb2ab0582e58081837524ba3961720f0d5a190e525ee4f472704d31a17f"},
    "source/run.py": {"bytes": 7524, "sha256": "7a603f73bd91cf3f2a55588199a48d153836bab6b6647816b803672825a09772"},
    "source/compare.py": {"bytes": 3444, "sha256": "9fbd1742fe03ee0bad0caeca06063cfd3ac17c3087dc34a8975f4d0cd1a129f8"},
    "reference/actual-v1/case-results.json": {"bytes": 44973299, "sha256": "0ceb08aa258ecae9767a81bdd14b3f025c691409cb061b67e1e9d0d0783284d7"},
}
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = value if isinstance(value, bytes) else encoded(value)
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())


def snapshot(path):
    path = Path(path)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1, str(path)
    physical = {key: str(getattr(before, key)) for key in PHYSICAL}
    raw = path.read_bytes()
    assert physical == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL}, str(path)
    return raw, {**pin(raw), "physical": physical}


def validate_frozen(root):
    inputs = {}
    for relative, expected in PINS.items():
        path = root / relative
        raw, identity = snapshot(path)
        assert pin(raw) == expected, relative
        inputs[str(path)] = identity
    return inputs


def child(output, label, argv, timeout):
    request = {"argv": argv, "cwd": str(output), "timeout_seconds": timeout, "stdin_bytes": 0}
    save(output / "processes" / (label + "-request.json"), request)
    started = time.monotonic()
    process = subprocess.Popen(argv, cwd=output, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
    save(output / "processes" / (label + "-stdout.bin"), stdout)
    save(output / "processes" / (label + "-stderr.bin"), stderr)
    terminal = {"exit_code": process.returncode, "timed_out": timed_out,
                "stdout_eof": True, "stderr_eof": True, "process_stopped": True,
                "stdout": pin(stdout), "stderr": pin(stderr),
                "seconds": time.monotonic() - started}
    save(output / "processes" / (label + "-terminal.json"), terminal)
    return terminal


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--frozen", type=Path, required=True,
                        help="The unchanged frozen directory from the scientific capsule")
    parser.add_argument("--bindings", type=Path, required=True,
                        help="Explicit heptatorch directory containing all twelve client modules")
    parser.add_argument("--native-build", type=Path, required=True,
                        help="Directory containing heptatorch, build.json, manifest.json, runtime.hepta")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    frozen = args.frozen.resolve(strict=True)
    bindings = args.bindings.resolve(strict=True)
    native = args.native_build.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    seen = validate_frozen(frozen)
    own_raw, own_pin = snapshot(Path(__file__).resolve())
    save(output / "qualify.py", own_raw)
    seen[str(Path(__file__).resolve())] = own_pin
    modules = {}
    for source in sorted(bindings.glob("*.py")):
        raw, identity = snapshot(source)
        modules[source.name] = pin(raw)
        seen[str(source)] = identity
        save(output / "client" / "heptatorch" / source.name, raw)
    assert len(modules) == 12 and "__init__.py" in modules
    products = {}
    for label, name in (("image", "heptatorch"), ("build", "build.json"),
                        ("manifest", "manifest.json"), ("runtime", "runtime.hepta")):
        path = native / name
        raw, identity = snapshot(path)
        products[label] = {"path": str(path), **pin(raw)}
        seen[str(path)] = identity
    build = json.loads((native / "build.json").read_bytes())
    assert build["native_sha256"] == products["image"]["sha256"]
    assert build["source_sha256"] == products["runtime"]["sha256"]
    assert build["manifest_sha256"] == products["manifest"]["sha256"]
    save(output / "build.json", (native / "build.json").read_bytes())
    save(output / "manifest.json", (native / "manifest.json").read_bytes())
    profile = {"schema": "heptatorch.elu-celu-gelu-f32.native-profile.v1",
               "variant": "explicit-current-client-and-native-build",
               "bindings": str(output / "client" / "heptatorch"), "modules": modules,
               "plan": PINS["source/frozen-plan.json"], "observer": PINS["source/observer.py"],
               "products": products}
    save(output / "profile.json", profile)
    save(output / "inputs-before.json", seen)
    command = [sys.executable, "-I", "-S", "-B"]
    common = ["--profile", str(output / "profile.json"), "--plan", str(frozen / "source/frozen-plan.json"),
              "--observer", str(frozen / "source/observer.py")]
    native_terminal = child(output, "native", command + [str(frozen / "source/run.py")] + common +
                            ["--output", str(output / "native")], 900)
    assert native_terminal["exit_code"] == 0 and not native_terminal["timed_out"]
    assert native_terminal["stderr"]["bytes"] == 0, native_terminal
    captured = json.loads((output / "native/report.json").read_bytes())
    assert captured["cases"] == captured["sessions"] == 2944 and not captured["body_failure_cases"]
    compare_terminal = child(output, "compare", command + [str(frozen / "source/compare.py"),
                            "--reference", str(frozen / "reference/actual-v1"),
                            "--native", str(output / "native"), "--plan", str(frozen / "source/frozen-plan.json"),
                            "--output", str(output / "comparison")], 120)
    assert compare_terminal["exit_code"] in (0, 1) and not compare_terminal["timed_out"]
    assert compare_terminal["stderr"]["bytes"] == 0, compare_terminal
    comparison = json.loads((output / "comparison/report.json").read_bytes())
    replay_terminal = child(output, "replay", command + [str(frozen / "source/run.py")] + common +
                            ["--output", str(output / "replay"), "--replay", str(output / "native")], 300)
    assert replay_terminal["exit_code"] == 0 and not replay_terminal["timed_out"]
    assert replay_terminal["stderr"]["bytes"] == 0, replay_terminal
    replay = json.loads((output / "replay/report.json").read_bytes())
    assert replay["cases"] == 2944 and replay["frames"] == captured["frames"]
    assert not replay["native_executed"] and not replay["Torch_executed"]
    for path, before in seen.items():
        assert snapshot(path)[1] == before, path
    save(output / "inputs-after.json", seen)
    report = {"schema": "heptatorch.gelu2944.current-client-qualification.v1",
              "status": "PASS" if comparison["passed"] == 2944 else "FAIL",
              "modules": modules, "products": products, "native": captured,
              "comparison": comparison, "saved_replay": replay,
              "terminals": {"native": native_terminal, "compare": compare_terminal, "replay": replay_terminal},
              "all_inputs_unchanged": True, "original_plan_and_reference_unchanged": True,
              "new_native_execution": True, "new_torch_execution": False,
              "whole_pytorch_rewrite_complete": False, "default_changed": False}
    save(output / "report.json", report)
    print(json.dumps({"status": report["status"], "cases": 2944, "passed": comparison["passed"],
                      "failed_ids": comparison["failed_ids"], "frames": captured["frames"],
                      "native_sha256": products["image"]["sha256"], "output": str(output)}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
