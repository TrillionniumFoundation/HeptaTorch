"""Apply the page cache to an exact 110-file parent and run the original builder."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

from transform import NAME, transform


def identity(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--compiler", type=Path, required=True)
    p.add_argument("--linker", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    inputs = {str(path.relative_to(a.parent)): identity(path)
              for path in sorted(a.parent.rglob("*")) if path.is_file()}
    assert len(inputs) == 110, len(inputs)
    r = "source82/tools/current_runtime/source/runtime.hepta"
    assert inputs[r]["sha256"] == "51885f8302c93eb8ff1905dfc690533abca8671640a53b3ae19fc1847099708e"
    candidate = a.output / "candidate"
    shutil.copytree(a.parent, candidate)
    runtime = (candidate / r).read_text()
    matches = re.findall(r"^fn " + NAME + r"\(.*?^end\n", runtime, re.M | re.S)
    assert len(matches) == 1
    before = matches[0]
    closure = json.loads((Path(__file__).parent / "CLOSURE.json").read_text())
    assert before == closure["function"]
    after = transform(before)
    (a.output / "before.hepta").write_text(before)
    (a.output / "after.hepta").write_text(after)
    unit_relative = "source82/tools/current_runtime/source/units/scan3920v1_27.hepta"
    for name in (r, unit_relative):
        path = candidate / name
        source = path.read_text()
        assert source.count(before) == 1
        updated = source.replace(before, after, 1)
        assert updated.replace(after, before, 1) == source
        path.write_text(updated)
    builder = candidate / "source82/tools/current_runtime/build.py"
    assert identity(builder)["sha256"] == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
    spec = importlib.util.spec_from_file_location("builder", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parsed = module.parse_source((candidate / r).read_bytes())
    unit = module.parse_source((candidate / unit_relative).read_bytes(), unit=True)
    manifest_path = candidate / "source82/tools/current_runtime/source/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["name"] = "current183_query96_directory_page_cache_r47_v1"
    manifest.pop("expected_native_sha256", None)
    manifest["runtime"].update(sha256=identity(candidate / r)["sha256"],
                                **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
    for entry in manifest["units"]:
        if entry["name"] == "scan3920v1_27":
            entry["sha256"] = identity(candidate / unit_relative)["sha256"]
            entry.pop("expected_object_sha256", None)
    manifest_path.write_bytes(module.json_bytes(manifest))
    outputs = {str(path.relative_to(candidate)): identity(path)
               for path in sorted(candidate.rglob("*")) if path.is_file()}
    changed = [name for name in inputs if inputs[name] != outputs[name]]
    assert set(changed) == {r, unit_relative, "source82/tools/current_runtime/source/manifest.json"}
    assert all(identity(a.parent / name) == value for name, value in inputs.items())
    report = {"schema": "heptatorch.query96-page-cache.actual-build.v1", "parent": str(a.parent),
              "candidate": str(candidate), "inputs": inputs, "outputs": outputs, "changed": changed,
              "counts": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
              "unit_counts": {k: unit[k] for k in ("functions", "blocks", "instructions")},
              "limits": module.LIMITS, "wall_limit_seconds": 600,
              "address_space_limit_bytes": 4294967296}
    command = [sys.executable, "-I", "-S", "-B", str(builder), "--source-root", str(manifest_path.parent),
               "--manifest", str(manifest_path), "--compiler", str(a.compiler), "--linker", str(a.linker),
               "--output", str(a.output / "cold")]
    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    report["command"] = command
    started = time.monotonic()
    with (a.output / "build.stdout").open("xb") as out, (a.output / "build.stderr").open("xb") as err:
        process = subprocess.Popen(command, stdout=out, stderr=err, env={},
                                   preexec_fn=limit, start_new_session=True)
        report["pid"] = process.pid
        report["timed_out"] = False
        try:
            process.wait(timeout=600)
        except subprocess.TimeoutExpired:
            report["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        report["exit_code"] = process.returncode
    report["elapsed_seconds"] = time.monotonic() - started
    report["stdout"] = identity(a.output / "build.stdout")
    report["stderr"] = identity(a.output / "build.stderr")
    native_report = a.output / "cold/build.json"
    if native_report.exists():
        report["build_report"] = identity(native_report)
        build = json.loads(native_report.read_text())
        report["native"] = {k: build.get(k) for k in ("status", "native_sha256", "native_bytes", "stack")}
        report["process_count"] = len(build.get("processes", []))
    report["status"] = "PASS_NATIVE_BUILD_ONLY" if report["exit_code"] == 0 and not report["timed_out"] else "FAIL"
    (a.output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "exit_code", "elapsed_seconds", "counts", "unit_counts", "native")}), flush=True)
    return 0 if report["status"] == "PASS_NATIVE_BUILD_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
