#!/usr/bin/env python3
"""Two fresh cold builds of the explicitly reviewed empty SavedTensor successor."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import struct
import subprocess
import sys
import time

B = Path("/home/qq/heptatorch-cbbf7222-20261208")
R = B / "development"
P = R / "tools/current_runtime/empty_saved_view_lifetime"
OUT = B / "empty-saved-view-lifetime-build-v1"
PYTHON = B / "python312/python/bin/python3.12"
BASE_NATIVE = B / "native933-full32-preflight-v1/candidate/native"
EXPECTED_SOURCE = "3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9"
PROJECT = "a0fe1089e62f2a11fcfb37bddf38a9ddcdb3702f722680f63fe46f4d24d3d3d9"
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def require(value, message):
    if not value:
        raise ValueError(message)

def dump(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")

def identity(path):
    require(path.is_file() and not path.is_symlink(), "regular explicit input: " + str(path))
    a = path.stat(); raw = path.read_bytes(); z = path.stat()
    stable = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    require(stable(a) == stable(z), "input changed while read")
    return dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(z.st_mode))

def run(name, argv, timeout=1800):
    intent = dict(name=name, argv=argv, cwd=str(R),
        environment=dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8"),
        timeout_seconds=timeout, supervisor_pid=os.getpid(), started=False)
    dump(OUT / (name + ".intent.json"), intent)
    start = time.monotonic()
    child = subprocess.Popen(argv, cwd=R, env=intent["environment"], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True; os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate()
    (OUT / (name + ".stdout")).write_bytes(stdout)
    (OUT / (name + ".stderr")).write_bytes(stderr)
    row = dict(intent, started=True, pid=child.pid, exit_code=child.returncode,
        timed_out=timed_out, seconds=time.monotonic() - start, stdout_EOF=True, stderr_EOF=True,
        stdout_bytes=len(stdout), stdout_sha256=sha(stdout),
        stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
    dump(OUT / (name + ".process.json"), row)
    require(child.returncode == 0 and not timed_out and not stderr, "actual stage failed: " + name)
    print(json.dumps(dict(stage=name, state="ACTUAL_PROCESS_PASS", pid=child.pid), sort_keys=True), flush=True)
    return row

def main():
    require(__debug__, "all source and build assertions required")
    OUT.mkdir(exist_ok=False)
    source = (P / "project.py").read_bytes()
    require(sha(source) == PROJECT, "complete reviewed projector")
    spec = importlib.util.spec_from_file_location("empty_saved_cold_project", P / "project.py")
    project = importlib.util.module_from_spec(spec)
    exec(compile(source, str(P / "project.py"), "exec", dont_inherit=True, optimize=0), project.__dict__)
    snapshots = dict(project.verify_inputs(R))
    for path in (P / "source-contract.json", P / "source-review.json", Path(__file__).resolve(),
                 R / "tools/current_runtime/build.py", R / "tools/current_runtime/partition.py",
                 R / "tools/stack_budget/inspect_stack.py", B / "fixed858/candidate/aggregate.hepta",
                 BASE_NATIVE / "toolchain/stack-module-compiler", BASE_NATIVE / "toolchain/stack-linker-session"):
        snapshots[path] = path.read_bytes()
    freeze = OUT / "inputs"; freeze.mkdir()
    bound = {}
    for path, raw in snapshots.items():
        current = identity(path)
        require(current["sha256"] == sha(raw), "complete input identity before build")
        copy = freeze / (sha(raw) + ".bin")
        if not copy.exists():
            copy.write_bytes(raw); copy.chmod(0o400)
        require(copy.read_bytes() == raw, "complete immutable input snapshot")
        bound[str(path)] = dict(current, snapshot=str(copy.relative_to(OUT)))
    dump(OUT / "input-manifest.json", dict(schema="heptatorch.empty-saved-view-build-inputs.v1", files=bound))
    stages = []
    stages.append(run("project", [str(PYTHON), "-I", "-S", "-B", str(P / "project.py"),
        "--parent-source", str(B / "fixed858/candidate/aggregate.hepta"),
        "--output", str(OUT / "candidate")]))
    candidate = (OUT / "candidate/aggregate.hepta").read_bytes()
    require(sha(candidate) == EXPECTED_SOURCE, "exact reviewed complete successor")
    projection = project.verify((B / "fixed858/candidate/aggregate.hepta").read_bytes(), candidate)
    require(json.loads((OUT / "candidate/projection.json").read_bytes()) == projection,
            "complete source proof equality")
    builds = []
    for i in (1, 2):
        native = OUT / ("native-" + str(i))
        stages.append(run("cold-build-" + str(i), [str(PYTHON), "-I", "-S", "-B",
            str(R / "tools/current_runtime/build.py"),
            "--manifest", str(OUT / "candidate/source/manifest.json"),
            "--source-root", str(OUT / "candidate/source"),
            "--compiler", str(BASE_NATIVE / "toolchain/stack-module-compiler"),
            "--linker", str(BASE_NATIVE / "toolchain/stack-linker-session"),
            "--output", str(native)]))
        report = json.loads((native / "build.json").read_bytes())
        require(report["status"] == "PASS_NATIVE_BUILD_ONLY"
                and report["source_sha256"] == EXPECTED_SOURCE and report["functions"] == 938
                and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
                and report["result_executable_executed"] is False,
                "fresh complete native build without transferred execution qualification")
        require((native / "runtime.hepta").read_bytes() == candidate, "complete physical source")
        objects = []
        for row in report["units"]:
            unit = (native / (row["name"] + ".hepta")).read_bytes()
            obj = (native / (row["name"] + ".o")).read_bytes()
            require(sha(unit) == row["source_sha256"] and sha(obj) == row["object_sha256"]
                    and len(obj) == row["object_bytes"]
                    and (native / (row["name"] + ".stderr")).read_bytes() == b"",
                    "every physical source/object/compiler stream")
            objects.append(obj)
        request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        require((native / "link.request.bin").read_bytes() == request, "complete actual linker input")
        image = (native / "heptatorch").read_bytes()
        require(sha(image) == report["native_sha256"] and len(image) == report["native_bytes"]
                and identity(native / "heptatorch")["mode"] == 0o500
                and (native / "link.stderr").read_bytes() == b"", "complete actual native image and linker stream")
        require(len(report["processes"]) == len(objects) + 1
                and all(p["started"] is True and p["exit_code"] == 0
                        and p["stdout_EOF"] is p["stderr_EOF"] is True and p["stderr_bytes"] == 0
                        for p in report["processes"]), "all actual tool outcomes and complete EOFs")
        for row, process in zip(report["units"], report["processes"][:-1]):
            require(process["name"] == row["name"]
                    and process["input_sha256"] == row["source_sha256"]
                    and process["stdout_sha256"] == row["object_sha256"]
                    and process["stdout_bytes"] == row["object_bytes"], "exact source/object process binding")
        link = report["processes"][-1]
        require(link["name"] == "link" and link["input_sha256"] == sha(request)
                and link["input_bytes"] == len(request) and link["stdout_sha256"] == sha(image)
                and link["stdout_bytes"] == len(image), "exact actual linker process binding")
        builds.append(report)
    require(builds[0]["units"] == builds[1]["units"]
            and (OUT / "native-1/heptatorch").read_bytes() == (OUT / "native-2/heptatorch").read_bytes(),
            "two independent full cold builds converge byte-for-byte")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw and identity(path) ==
                {k: bound[str(path)][k] for k in ("bytes", "sha256", "mode")},
                "all original and successor build inputs unchanged")
    result = dict(schema="heptatorch.empty-saved-view-two-cold-builds.v1",
        status="PASS_NATIVE_BUILD_ONLY", source_sha256=EXPECTED_SOURCE, functions=938,
        native_sha256=builds[0]["native_sha256"], native_bytes=builds[0]["native_bytes"],
        units=len(builds[0]["units"]), native_tool_processes=sum(len(v["processes"]) for v in builds),
        stages=stages, complete_source_admission=projection,
        build_reports=[dict(path=str(OUT / ("native-" + str(i)) / "build.json"),
                            sha256=sha((OUT / ("native-" + str(i)) / "build.json").read_bytes()))
                       for i in (1, 2)],
        all_inputs_unchanged=True, actual_result_native_executed=False, torch_executed=False,
        inherited_failures_reclassified=False, full_pytorch_rewrite_complete=False)
    dump(OUT / "report.json", result)
    print(json.dumps({k: result[k] for k in
        ("status", "source_sha256", "native_sha256", "functions", "units", "native_tool_processes")}, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
