"""Strict complete common2322 image admission for the unchanged public-step gate."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
NATIVE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"


def bind_application(application, parent_application, repository, inherited_lock, helper, output):
    identity, need, dump = helper.identity, helper.need, helper.dump
    lock_path = HERE / "inputs.json"
    lock = json.loads(lock_path.read_text())
    need(lock["fixed_source_sha256"] == SOURCE and lock["fixed_native_sha256"] == NATIVE,
         "exact fixed common image")
    producers = {str(path): identity(path) for path in (Path(__file__).resolve(), lock_path)}
    for relative, expected in lock["qualification_sources"].items():
        path = repository / relative
        need(identity(path) == expected, "complete frozen qualification source: " + relative)
        producers[str(path)] = expected
    top_path = application / "report.json"
    top_pin = identity(top_path)
    top = json.loads(top_path.read_text())
    need(top["status"] == "PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY"
         and top["functions"] == 2322 and top["source"]["sha256"] == SOURCE
         and top["native_sha256"] == NATIVE, "complete exact common paired-build admission")
    parent, _ = helper.bind_application(parent_application, repository, inherited_lock)
    need({key: top["parent"][key] for key in ("bytes", "sha256")} == parent["source"],
         "the common image and original complete parent binding have the same whole source")
    need(not output.exists(), "fresh complete build recheck output")
    argv = [sys.executable, "-I", "-S", "-B",
            str(repository / "tools/current_runtime/triangle_integrated_v1/recheck.py"),
            "--build-report", str(top_path), "--native-sha256", NATIVE, "--output", str(output)]
    child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300, check=False)
    stdout, stderr = output.with_suffix(".stdout.bin"), output.with_suffix(".stderr.bin")
    stdout.write_bytes(child.stdout)
    stderr.write_bytes(child.stderr)
    dump(output.with_suffix(".process.json"), dict(argv=argv, exit_code=child.returncode,
        stdout_EOF=True, stderr_EOF=True, stdout=identity(stdout), stderr=identity(stderr)))
    need(child.returncode == 0 and not child.stderr, "whole common source/build recheck process must pass")
    checked = json.loads(output.read_text())
    need(checked["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"
         and checked["native_sha256"] == NATIVE and checked["source_sha256"] == SOURCE
         and checked["source_inverse_regenerated"] is True
         and checked["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=4),
         "all complete common cold products, original processes and source inverse")
    need(identity(application / "native-first/heptatorch")["sha256"] == NATIVE
         and identity(application / "native-first/runtime.hepta") == top["source"]
         and identity(top_path) == top_pin
         and all(identity(path) == expected for path, expected in producers.items()),
         "same actual image and all complete binding producers unchanged")
    return dict(report=top_pin, native_sha256=NATIVE, source=top["source"], functions=2322,
        complete_build_recheck=identity(output), inputs=checked["inputs"],
        parent_build=parent, qualification_producers=producers), top
