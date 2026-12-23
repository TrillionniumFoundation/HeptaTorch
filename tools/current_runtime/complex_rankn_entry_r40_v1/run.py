"""Restore, cold-build and qualify the published complex rank-N runtime."""
import argparse, hashlib, json, os, signal, stat, subprocess, sys, time
from pathlib import Path, PurePosixPath

FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid",
          "st_size","st_mtime_ns","st_ctime_ns")
SOURCE_NS = "tools/current_runtime/complex_rankn_source_r40_v1"
TEST_NS = "tools/current_runtime/complex_rankn32_r40_v1"
SOURCE_SHA = "5caaee1c84f284800e0c47de58650fa9af3c19e3cbd6648d7f030b5857ce688d"
TEST_SHA = "eeee90af48e6320a5f68f0f0f00df3f9fc7667fb6a8c748fd2d159c79fdad31f"
WATCH = {}

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def physical(value):
    return {key: str(getattr(value, key)) for key in FIELDS}

def direct(path):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlinked path refused")
    return path

def relative(name):
    path = PurePosixPath(name)
    need(type(name) is str and name and not path.is_absolute()
         and path.as_posix() == name and ".." not in path.parts and "\\" not in name,
         "canonical relative path required")
    return path

def read(path, expected=None, watch=True):
    path = direct(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "single regular file required: " + str(path))
    raw = path.read_bytes()
    after = physical(path.lstat())
    need(physical(before) == after, "input changed during complete read")
    pin = {"path": str(path), "bytes": len(raw), "sha256": sha(raw), "physical": after}
    if expected:
        need(pin["bytes"] == expected["bytes"] and pin["sha256"] == expected["sha256"],
             "complete pinned input mismatch: " + str(path))
    if watch:
        need(str(path) not in WATCH or WATCH[str(path)] == pin,
             "previously accepted input changed")
        WATCH[str(path)] = pin
    return raw, pin

def put(path, raw):
    path = direct(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete write required")
        stream.flush()
        os.fsync(stream.fileno())
    return read(path, watch=False)[1]

def unchanged():
    for name, pin in tuple(WATCH.items()):
        _, actual = read(Path(name), pin)
        need(actual == pin, "input bytes or nine physical fields changed")

def phase(output, label, argv, timeout):
    directory = output / "phases" / label
    directory.mkdir(parents=True)
    request = {"argv": [str(x) for x in argv], "cwd": str(output),
               "environment": {"PATH": "/usr/bin:/bin"}, "stdin_bytes": 0,
               "timeout_seconds": timeout, "automatic_retry": False}
    put(directory / "request.json", encoded(request))
    started = time.monotonic()
    timed_out = False
    with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
        child = subprocess.Popen(request["argv"], stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, cwd=output, env=request["environment"],
            start_new_session=True, close_fds=True)
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                code = child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                code = child.wait(timeout=10)
    terminal = {"exit_code": code, "timed_out": timed_out,
                "elapsed_seconds": time.monotonic() - started,
                "stdout_eof": True, "stderr_eof": True,
                "stdout": read(directory / "stdout", watch=False)[1],
                "stderr": read(directory / "stderr", watch=False)[1],
                "automatic_retry": False}
    terminal_pin = put(directory / "terminal.json", encoded(terminal))
    need(code == 0 and not timed_out, "phase failed: " + label)
    return {"label": label, "request": read(directory / "request.json", watch=False)[1],
            "terminal": terminal_pin, "exit_code": code}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "run with unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--linker", type=Path, required=True)
    parser.add_argument("--inputs-sha256", required=True)
    args = parser.parse_args()
    repository = direct(args.repository)
    root = direct(Path(__file__).absolute().parent)
    output = direct(args.output)
    need(not output.exists() and output.parent.is_dir(), "absent output with existing parent required")
    need(output != root and root not in output.parents, "output must be outside entry package")
    raw, _ = read(root / "INPUTS.json")
    need(sha(raw) == args.inputs_sha256, "fixed entry INPUTS digest")
    index = parse(raw)
    need(index["schema"] == "heptatorch.complex-rankn-entry.inputs.r40.v1", "entry input schema")
    own = {name: read(root / relative(name), pin)[0] for name, pin in index["files"].items()}
    need("run.py" in own and Path(__file__).absolute() == root / "run.py", "pinned runner")
    for name, pin in index["repository_inputs"].items():
        read(repository / relative(name), pin)
    need(len(index["repository_inputs"]) == 86, "complete source and qualification resources")
    for name, path in (("compiler", args.compiler), ("linker", args.linker)):
        read(path, index["tools"][name])
        need(os.access(path, os.X_OK), "native tool is not executable")
    source_index = parse(read(repository / SOURCE_NS / "INPUTS.json")[0])
    test_index = parse(read(repository / TEST_NS / "INPUTS.json")[0])
    need(sha(read(repository / SOURCE_NS / "INPUTS.json")[0]) == SOURCE_SHA, "fixed source index")
    need(sha(read(repository / TEST_NS / "INPUTS.json")[0]) == TEST_SHA, "fixed qualification index")
    expected_members = dict(source_index["source_files"], **source_index["support_files"])
    need(len(expected_members) == 58, "complete 43-source/13-client/2-helper snapshot")
    unchanged()
    output.mkdir(mode=0o700)
    put(output / "entry-inputs.json", raw)
    report = {"schema": "heptatorch.complex-rankn-entry.report.r40.v1", "status": "RUNNING",
              "inputs_sha256": args.inputs_sha256, "phases": [],
              "compiler_executed": False, "torch_executed": False,
              "full_pytorch_rewrite_complete": False}
    try:
        python = [sys.executable, "-I", "-S", "-B"]
        source = output / "source"
        fixture = output / "reference"
        native = output / "native"
        report["phases"].append(phase(output, "restore-source",
            python + [repository / SOURCE_NS / "restore.py", "--output", source,
                      "--inputs-sha256", SOURCE_SHA], 180))
        for name, pin in expected_members.items():
            read(source / relative(name), pin)
        report["phases"].append(phase(output, "restore-reference",
            python + [repository / TEST_NS / "restore.py", "--output", fixture,
                      "--inputs-sha256", TEST_SHA], 180))
        report["phases"].append(phase(output, "cold-build",
            python + [source / "tools/current_runtime/build.py",
                      "--manifest", source / "tools/current_runtime/source/manifest.json",
                      "--source-root", source / "tools/current_runtime/source",
                      "--compiler", args.compiler, "--linker", args.linker,
                      "--output", native], 900))
        build_raw, build_pin = read(native / "build.json")
        build = parse(build_raw)
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 3941
             and build["units_planned"] == 41 and len(build["units"]) == 41
             and len(build["processes"]) == 42 and build["objects_reused"] is False,
             "all 41 native compilations and one link must execute")
        need(build["limits"] == index["limits"], "all fourteen original limits")
        for record in build["processes"]:
            need(record["started"] is True and record["exit_code"] == 0
                 and record["stdout_EOF"] is True and record["stderr_EOF"] is True
                 and record["stderr_bytes"] == 0 and not record.get("timed_out", False),
                 "native tool exit and complete streams")
        objects = {}
        for name, pin in index["objects"].items():
            _, actual = read(native / relative(name), pin)
            objects[name] = actual
        need(len(objects) == 41, "all 41 qualified object bytes")
        products = {}
        for name, basename in (("image", "heptatorch"), ("runtime", "runtime.hepta"),
                               ("manifest", "manifest.json")):
            _, products[name] = read(native / basename, index["products"][name])
        products["build"] = build_pin
        put(output / "products.json", encoded(products))
        report["compiler_executed"] = True
        report["phases"].append(phase(output, "native32",
            python + [repository / TEST_NS / "run.py", "--inputs-sha256", TEST_SHA,
                      "--restored", fixture, "--bindings", source / "client/heptatorch",
                      "--products", output / "products.json",
                      "--output", output / "qualification32"], 900))
        qraw, qpin = read(output / "qualification32/report.json")
        qualification = parse(qraw)
        need(qualification["status"] == "PASS_RESTORED_SOURCE_NATIVE32"
             and qualification["cases"] == 32 and qualification["owned"] == 8
             and qualification["negative_controls"] == 24
             and qualification["torch_reference_cases"] == 8
             and qualification["torch_compared_fields"] == 712
             and qualification["lifetime_pass"] is True
             and qualification["saved_wire_full_bytes_equal"] is True,
             "complete unchanged 32-case qualification")
        descriptor = {"schema": "heptatorch.complex-rankn-entry.runtime.r40.v1",
                      "source_inputs_sha256": SOURCE_SHA,
                      "image": index["products"]["image"],
                      "client": {Path(name).name: pin for name, pin in expected_members.items()
                                 if name.startswith("client/heptatorch/")}}
        put(output / "runtime.json", encoded(descriptor))
        put(output / "python.py", own["launch.py"])
        put(output / "example.py", own["example.py"])
        report["phases"].append(phase(output, "paired-client-example",
            python + [output / "python.py", output / "example.py",
                      "--output", output / "example"], 180))
        eraw, epin = read(output / "example/report.json")
        example = parse(eraw)
        need(example["status"] == "PASS_PAIRED_PUBLIC_COMPLEX_EXAMPLE"
             and example["cases"] == 2 and example["lifetime_pass"] is True
             and example["native_exit_zero_dual_eof"] is True,
             "public launcher and matched frontend example")
        unchanged()
        need({str(p.relative_to(source)) for p in source.rglob("*")
              if p.is_file() or p.is_symlink()} == set(expected_members) | {"restore-report.json"},
             "complete restored source/client membership")
        report.update(status="PASS_COMPLETE_SOURCE_COLD_BUILD_PAIRED_CLIENT_AND_NATIVE32",
            source_files=43, frontend_modules=13, build_helpers=2,
            native_compilations=41, native_links=1, exact_qualified_objects=41,
            original_cases=32, original_negative_controls=24,
            frozen_actual_torch_cases=8, torch_compared_fields=712,
            native_frames=qualification["native_frames"],
            native_commands=qualification["native_commands"],
            paired_example_cases=2, paired_example_frames=example["native_frames"],
            products=products, objects=objects, native32_report=qpin, example_report=epin,
            launcher=read(output / "python.py", watch=False)[1],
            all_inputs_bytes_and_nine_physical_fields_unchanged=True,
            lifetime_pass=True, complete_saved_wire_replay=True,
            frozen_actual_torch_capture_used=True,
            whole_source33_original35_gate_qualified=False,
            default_runtime_promoted=False)
        pin = put(output / "report.json", encoded(report))
        print(json.dumps({"status": report["status"], "report": pin,
                          "image_sha256": products["image"]["sha256"],
                          "native32": 32, "native_processes": 42}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        if not (output / "report.json").exists():
            put(output / "report.json", encoded(report))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
