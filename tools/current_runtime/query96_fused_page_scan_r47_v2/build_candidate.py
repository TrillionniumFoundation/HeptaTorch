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
    p.add_argument("--parent-index", type=Path)
    p.add_argument("--parent-index-sha256")
    p.add_argument("--expected-runtime-sha256", default="51885f8302c93eb8ff1905dfc690533abca8671640a53b3ae19fc1847099708e")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--compiler", type=Path, required=True)
    p.add_argument("--linker", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    inputs = {str(path.relative_to(a.parent)): identity(path)
              for path in sorted(a.parent.rglob("*")) if path.is_file()}
    assert len(inputs) == 110, len(inputs)
    assert re.fullmatch(r"[0-9a-f]{64}", a.expected_runtime_sha256)
    parent_index_pin = None
    if a.parent_index is not None:
        parent_index_pin = identity(a.parent_index)
        if a.parent_index_sha256 is not None:
            assert parent_index_pin["sha256"] == a.parent_index_sha256, "parent index identity mismatch"
        index = json.loads(a.parent_index.read_text())
        indexed = {}
        for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
            assert len(index[group]) == count, group
            for name, record in index[group].items():
                path = Path(record["path"])
                relative = str(path.relative_to(a.parent))
                assert relative not in indexed
                assert path.is_file() and not path.is_symlink()
                indexed[relative] = {key: record[key] for key in ("bytes", "sha256")}
        assert indexed == inputs, "parent index must bind exactly all 110 input files"
    else:
        assert a.parent_index_sha256 is None
    r = "source82/tools/current_runtime/source/runtime.hepta"
    assert inputs[r]["sha256"] == a.expected_runtime_sha256
    candidate = a.output / "candidate"
    shutil.copytree(a.parent, candidate)
    runtime = (candidate / r).read_text()
    matches = re.findall(r"^fn " + NAME + r"\(.*?^end\n", runtime, re.M | re.S)
    assert len(matches) == 1
    before = matches[0]
    closure = json.loads((Path(__file__).parent / "CLOSURE.json").read_text())
    assert before == closure["function"]
    all_functions = {body.split("(", 1)[0][3:]: body
                     for body in re.findall(r"^fn .*?^end\n", runtime, re.M | re.S)}
    for name, body in closure["read_closure"].items():
        assert all_functions[name] == body, "read closure changed: " + name
        assert "buffer.store" not in body and "buffer.fill" not in body
    assert set(re.findall(r'"function":"([^"]+)"', "".join(closure["read_closure"].values()))) <= set(closure["read_closure"])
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
    manifest["name"] = "query96_fused_page_scan_r47_v2_" + a.expected_runtime_sha256[:8]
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
    _, units, summary = module.check_sources(manifest, manifest_path.parent, module.read_file)
    assert len(units) == 64
    imported_calls = sum(sum(target.decode() in parsed_unit["imports"]
                             for target in module.CALL.findall(body))
                         for _, _, parsed_unit in units for body in parsed_unit["definitions"].values())
    source_index = {"schema": "heptatorch.query96-fused-page-scan.source.v2", "parent_runtime_sha256": a.expected_runtime_sha256,
                    "parent_index": parent_index_pin, "runtime": identity(candidate / r),
                    "limits": module.LIMITS, "external_calls": imported_calls,
                    **{key: parsed[key] for key in ("functions", "blocks", "instructions")}}
    for group, directory in (("source82", "source82"), ("client14", "client14"),
                             ("canonical_client14", "canonical-client14" if (candidate / "canonical-client14").is_dir() else "canonical_client14")):
        source_index[group] = {str(path.relative_to(candidate / directory)): dict(path=str(path), **identity(path))
                               for path in sorted((candidate / directory).rglob("*")) if path.is_file()}
    index_path = a.output / "SOURCE_INDEX.json"
    index_path.write_bytes(module.json_bytes(source_index))
    report = {"schema": "heptatorch.query96-fused-page-scan.actual-build.v2", "parent": str(a.parent),
              "candidate": str(candidate), "inputs": inputs, "outputs": outputs, "changed": changed,
              "expected_parent_runtime_sha256": a.expected_runtime_sha256, "parent_index": parent_index_pin,
              "source_index": identity(index_path), "executed_controller": identity(Path(__file__)),
              "transform": identity(Path(__file__).parent / "transform.py"),
              "page_cache_v1": identity(Path(__file__).parent / "page_cache_v1.py"),
              "read_closure": {name: {"bytes": len(body.encode()), "sha256": hashlib.sha256(body.encode()).hexdigest()}
                               for name, body in closure["read_closure"].items()},
              "external_calls": imported_calls,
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
    if a.parent_index is not None:
        assert identity(a.parent_index) == parent_index_pin, "parent index changed during the build"
    assert all(identity(a.parent / name) == value for name, value in inputs.items()), "parent source changed during the build"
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
