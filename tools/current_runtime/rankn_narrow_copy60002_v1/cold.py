#!/usr/bin/env python3
"""Fresh fixed-main2269 -> narrow_copy2276 build; never execute its application."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SOURCE = {"bytes": 7105735, "sha256": "bac325283d202f6c1f65a5fdcce14d8ee56ba09c630028fcb9e5215dca0d8125"}
PARENT = {"bytes": 7087677, "sha256": "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"}
MANIFEST = "26c2f59f3e0726231d75e69afe2981026cdb337ccdc7ac1821b3373f90bd7aea"
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1"
BUILDER = "tools/current_runtime/linker_image16_v1/portable.py"
TOOLS = {"compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
         "linker": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
LIMITS = {"address_space": 1536 << 20, "cpu_seconds": 900, "file_bytes": 64 << 20,
          "free_bytes": 512 << 20, "stage_seconds": 1800, "image_bytes": 16 << 20}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def signature(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

def read(path):
    path = Path(path).absolute(); a = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(a.st_mode) and a.st_nlink == 1,
         "ordinary canonical single-link input: " + str(path))
    with path.open("rb") as f:
        need(signature(os.fstat(f.fileno())) == signature(a), "open input identity")
        raw = f.read()
        need(signature(os.fstat(f.fileno())) == signature(a), "input fd stable")
    need(signature(path.lstat()) == signature(a) and len(raw) == a.st_size, "whole input stable")
    return raw

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("wb") as f:
        f.write(raw)

def child_limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    for kind, name in ((resource.RLIMIT_AS, "address_space"), (resource.RLIMIT_CPU, "cpu_seconds"),
                       (resource.RLIMIT_FSIZE, "file_bytes")):
        resource.setrlimit(kind, (LIMITS[name], LIMITS[name]))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "compiler", "linker", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--check-only", action="store_true")
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "literal isolated Python -I -S -B with assertions")
    root = a.repository.resolve(strict=True)
    out = a.output.absolute()
    need(out.parent.resolve(strict=True) == out.parent and not out.exists(), "canonical new output")
    need(shutil.disk_usage(out.parent).free >= LIMITS["free_bytes"], "original free-disk budget")
    contract = json.loads(read(HERE / "execution-sources.json"))
    inputs = {}
    def bind(path, expected=None):
        path = Path(path).absolute(); raw = read(path); fact = pin(raw)
        if expected is not None:
            need(fact == {k: expected[k] for k in ("bytes", "sha256")}, "exact frozen input " + str(path))
        row = dict(**fact, physical=list(signature(path.lstat())))
        need(inputs.setdefault(str(path), row) == row, "previous input unchanged")
        return raw
    bind(__file__); bind(HERE / "execution-sources.json"); bind(Path(sys.executable).resolve(strict=True))
    for rel, expected in contract["package"].items():
        bind(HERE / rel, expected)
    for rel, expected in contract["repository"].items():
        bind(root / rel, expected)
    parent = a.parent.resolve(strict=True); bind(parent, PARENT)
    tool_paths = {}
    for name, sha in TOOLS.items():
        path = getattr(a, name).resolve(strict=True); raw = bind(path)
        need(pin(raw)["sha256"] == sha and os.access(path, os.X_OK), "original fixed native tool " + name)
        tool_paths[name] = path
    out.mkdir(); (out / "processes").mkdir()
    report = dict(schema="heptatorch.narrow-copy60002.cold.v1", status="RUNNING", inputs=inputs,
                  argv=sys.argv, orig_argv=sys.orig_argv, limits=LIMITS, processes=[],
                  source=SOURCE, native=None, compiler_executed=False, candidate_executed=False,
                  Torch_executed=False, runtime_qualified=False)
    def run(label, script, arguments):
        script = Path(script).resolve(strict=True); bind(script)
        directory = out / "processes" / label; directory.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        row = dict(stage=label, argv=argv, started=False, timed_out=False, stdout_EOF=False, stderr_EOF=False)
        report["processes"].append(row)
        started = time.monotonic()
        with (directory / "stdout.bin").open("xb") as stdout, (directory / "stderr.bin").open("xb") as stderr:
            with subprocess.Popen(argv, cwd=root, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                  start_new_session=True, preexec_fn=child_limits) as proc:
                row.update(started=True, pid=proc.pid)
                try:
                    proc.wait(timeout=LIMITS["stage_seconds"])
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL); proc.wait(); row["timed_out"] = True
                row.update(exit_code=proc.returncode, stdout_EOF=True, stderr_EOF=True)
        row.update(stdout=pin(read(directory / "stdout.bin")), stderr=pin(read(directory / "stderr.bin")),
                   elapsed_seconds=time.monotonic() - started)
        dump(directory / "process.json", row); dump(out / "report.json", report)
        need(row["exit_code"] == 0 and not row["timed_out"] and row["stderr"]["bytes"] == 0,
             "actual successful complete stage: " + label)
    try:
        run("compose", HERE / "compose.py", ["--parent", parent, "--output", out / "composed"])
        need(pin(read(out / "composed/aggregate.hepta")) == SOURCE, "complete new HIA source")
        source_report = json.loads(read(out / "composed/source-admission.json"))
        need(source_report["status"] == "PASS_SOURCE_ONLY" and source_report["functions"] == 2276
             and source_report["unchanged_parent_functions"] == 2268 and source_report["full_parent_inverse"],
             "complete own2269 inverse and exact seven added functions")
        for path, fact in source_report["inputs"].items():
            bind(path, fact)
        run("partition", root / PARTITION / "partition_portable.py", ["--runtime", out / "composed/aggregate.hepta",
            "--rng", root / PARTITION / "rng03.hepta", "--owners", root / PARTITION / "owners.hepta",
            "--name", "rankn_narrow_copy_main7fbd_v1", "--prefix", "rankn_narrow_copy60002_v1", "--output", out / "source"])
        need(pin(read(out / "source/manifest.json"))["sha256"] == MANIFEST, "original41 partition byte identity")
        command = ["--manifest", out / "source/manifest.json", "--source-root", out / "source", "--output", out / "native"]
        command += ["--check-only"] if a.check_only else ["--compiler", tool_paths["compiler"], "--linker", tool_paths["linker"]]
        report["compiler_executed"] = not a.check_only
        run("build", root / BUILDER, command)
        actual = json.loads(read(out / "native/build.json"))
        status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if a.check_only else "PASS_NATIVE_BUILD_ONLY"
        need(actual["status"] == status and actual["functions"] == 2276 and actual["units_planned"] == 41
             and actual["all_inputs_unchanged"] and not actual["objects_reused"], "fresh complete own41 build")
        need(actual["limits"]["link_bytes"] == 32 << 20 and actual["limits"]["image_bytes"] == 16 << 20
             and actual["linker_image16_derivation"]["complete_original_source_inverse"], "fixed-main image16 producer")
        for path, fact in actual["inputs"].items():
            bind(path, fact)
        if not a.check_only:
            native = pin(read(out / "native/heptatorch"))
            need(native == dict(bytes=actual["native_bytes"], sha256=actual["native_sha256"])
                 and native["bytes"] <= LIMITS["image_bytes"] and len(actual["processes"]) == 42,
                 "actual new ELF and all41 compiler plus linker processes")
            report["native"] = native
        for path, fact in list(inputs.items()):
            bind(path, fact)
        report.update(status="PASS_OWN_SOURCE_ONLY" if a.check_only else "PASS_OWN_COLD_BUILD_ONLY",
                      all_inputs_unchanged=True, functions=2276, objects=41,
                      compile_link_processes=0 if a.check_only else 42)
    except BaseException as error:
        report.update(status="FAILED", error_type=type(error).__name__, error=str(error)); raise
    finally:
        dump(out / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "source", "native", "objects", "compile_link_processes", "candidate_executed")}, sort_keys=True))

if __name__ == "__main__":
    main()
