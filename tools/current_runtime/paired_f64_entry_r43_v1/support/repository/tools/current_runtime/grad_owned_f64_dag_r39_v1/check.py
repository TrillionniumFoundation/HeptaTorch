#!/usr/bin/env python3
"""Cold-build the owned-gradient HIA candidate and execute all 31 fixed native controls."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import types

HOME_REL = "tools/current_runtime/grad_owned_f64_dag_r39_v1"
BUILD_SHA = "5d4cd02bdff1c407a77c4c36f1473f63f6b943a196db25aa73ec503113f8e4ea"
READER_INDEX = {"bytes": 12458, "sha256": "2abf1eb3f3353caeea79e65fec4c4930acab239f76aa4d89ce0f3d037ce1679c"}
VERIFY_SAVED = {"bytes": 17473, "sha256": "230ba09ffbef36af5a3051f06d3c6085c509201982825563ed0a81eb9b7903ed"}
SUPERVISOR = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
GROUP_SCHEMAS = {
    "native-only13": "heptatorch.gradient-reference-constructor-control13.r38.v1",
    "owned13": "heptatorch.gradient-reference-constructor-control13.r38.v1",
    "owned5": "heptatorch.gradient-owned-reference-control5.r38.v1",
}
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
GROUPS = (
    ("native-only13", "baseline", "ownership13", 13, 307, 368),
    ("owned13", "owned", "ownership13", 13, 320, 381),
    ("owned5", "owned", "ownership5", 5, 102, 120),
)
TRACE_FILES = ("transport.json", "stderr.bin", "stdout-after-responses.bin",
               "requests.frames.bin", "responses.frames.bin", "frames.jsonl")


def require(value, message):
    if not value:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def unique(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def no_links(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path: " + str(path))


def pin(state):
    return {key: state[key] for key in ("bytes", "sha256")}


def read(path, expected=None):
    path = Path(path).absolute()
    no_links(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "single-link regular file required: " + str(path))
        before = {key: str(getattr(info, key)) for key in PHYSICAL}
        raw = handle.read()
        require(before == {key: str(getattr(os.fstat(handle.fileno()), key)) for key in PHYSICAL},
                "open file changed: " + str(path))
    no_links(path)
    require(before == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL},
            "file replaced: " + str(path))
    state = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "physical": before}
    if expected is not None:
        require(pin(state) == pin(expected), "file content differs: " + str(path))
    return raw, state


def save(path, value, replace=False):
    raw = encode(value)
    pending = path.with_name(path.name + ".pending") if replace else path
    fd = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        require(handle.write(raw) == len(raw), "short write")
        handle.flush()
        os.fsync(handle.fileno())
    if replace:
        os.replace(pending, path)
    require(read(path)[0] == raw, "saved bytes differ")


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def canonical_relative(text):
    require(isinstance(text, str) and bool(text), "relative path required")
    relative = PurePosixPath(text)
    require(not relative.is_absolute() and ".." not in relative.parts and str(relative) == text,
            "noncanonical relative path: " + text)
    return relative


def public_inputs(repo, home):
    build_raw, build_state = read(home / "build.py")
    require(build_state["sha256"] == BUILD_SHA, "public builder differs")
    builder = load_module(home / "build.py", build_raw, "fixed_public_grad_builder")
    reader_raw, reader_state = read(home / "READER_INPUTS.json", READER_INDEX)
    reader = parse(reader_raw)
    require(reader["schema"] == "heptatorch.grad-owned-saved-reader-inputs.r39.v1",
            "saved-reader input schema differs")
    reader_rows = reader["files"]
    require(len(reader_rows) == 58 and len({row["path"] for row in reader_rows}) == 58,
            "all 58 saved-reader inputs required")
    required = set(builder.REQUIRED)
    required.update(HOME_REL + "/" + str(canonical_relative(row["path"])) for row in reader_rows)
    required.update(HOME_REL + "/" + name for name in (
        "INPUTS.json", "READER_INPUTS.json", "verify_saved.py", "check.py", "process_supervisor.py"))
    original, build_bodies = builder.public_inputs(repo, home)
    index_raw, index_state = read(home / "CHECK_INPUTS.json")
    index = parse(index_raw)
    require(index["schema"] == "heptatorch.grad-owned-native31-check-inputs.r39.v1",
            "native-check input schema differs")
    rows = index["files"]
    require(len(rows) == len(required) and {row["path"] for row in rows} == required,
            "complete native-check dependency set required")
    bodies = {}
    for row in rows:
        path = repo / canonical_relative(row["path"])
        raw, state = read(path, row)
        if str(path) in original:
            require(original[str(path)] == state, "build/check input identity differs")
        original[str(path)] = state
        bodies[row["path"]] = raw
    original[str(home / "CHECK_INPUTS.json")] = index_state
    require(original[str(home / "build.py")] == build_state
            and original[str(home / "READER_INPUTS.json")] == reader_state,
            "entry identity changed during validation")
    require(all(bodies[path] == raw for path, raw in build_bodies.items()), "builder inputs changed")
    for row in reader_rows:
        state = original[str(home / row["path"])]
        require(pin(state) == pin(row), "reader/check input pin differs: " + row["path"])
    require(pin(original[str(home / "verify_saved.py")]) == VERIFY_SAVED,
            "fixed saved-reader executable differs")
    require(pin(original[str(home / "process_supervisor.py")]) == SUPERVISOR,
            "fixed phase supervisor differs")
    return builder, original, bodies


def unchanged(states):
    for path, expected in states.items():
        require(read(Path(path), expected)[1] == expected, "nine-field identity changed: " + path)


def run_phase(output, name, argv, timeout, supervise):
    request = {"argv": list(map(str, argv)), "timeout_seconds": timeout,
               "environment": {"PATH": ""}, "automatic_retry": False}
    save(output / (name + "-request.json"), request)
    started = time.monotonic()
    terminal = {"name": name, "started": False, "timed_out": False,
                "interrupted": False, "automatic_retry": False, "exit_code": None}
    receipt = None
    failure = None
    with (output / (name + ".stdout")).open("xb") as stdout:
        with (output / (name + ".stderr")).open("xb") as stderr:
            try:
                receipt = supervise(request["argv"], stdout, stderr, timeout)
                require(isinstance(receipt, dict), "complete supervisor receipt required")
                for key in ("started", "timed_out", "interrupted", "exit_code"):
                    terminal[key] = receipt[key]
            except BaseException as error:
                failure = {"type": type(error).__name__, "message": str(error)}
            stdout.flush()
            stderr.flush()
            os.fsync(stdout.fileno())
            os.fsync(stderr.fileno())
    terminal.update(seconds=time.monotonic() - started,
                    process_exited=terminal["started"] is True and terminal["exit_code"] is not None,
                    stream_files_closed=True,
                    supervision=receipt,
                    stdout=pin(read(output / (name + ".stdout"))[1]),
                    stderr=pin(read(output / (name + ".stderr"))[1]))
    if failure is not None:
        terminal["error"] = failure
    save(output / (name + "-terminal.json"), terminal)
    require(failure is None and isinstance(receipt, dict) and receipt["status"] == "PASS"
            and receipt["automatic_retry"] is False and receipt["started"] is True
            and receipt["timed_out"] is False and receipt["interrupted"] is False
            and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
            and receipt["cleanup_complete"] is True and receipt["all_owned_children_reaped"] is True
            and receipt["supervisor_reaped"] is True and receipt["supervisor_exit_code"] == 0
            and receipt["remaining"] == [] and terminal["stderr"]["bytes"] == 0,
            "phase failed; original request, logs and terminal retained: " + name)
    return terminal

def exact(reference, actual, path="value"):
    require(type(reference) is type(actual), "semantic type differs: " + path)
    count = 1
    if isinstance(reference, dict):
        require(set(reference) == set(actual), "semantic keys differ: " + path)
        for key in sorted(reference):
            count += exact(reference[key], actual[key], path + "." + key)
    elif isinstance(reference, list):
        require(len(reference) == len(actual), "semantic length differs: " + path)
        for i, (left, right) in enumerate(zip(reference, actual)):
            count += exact(left, right, path + "[" + str(i) + "]")
    else:
        require(reference == actual, "semantic value differs: " + path)
    return count


def cold_products(build, expected):
    report_raw, report_state = read(build / "report.json")
    report = parse(report_raw)
    require(report["status"] == "PASS_GRAD_OWNED_F64_DAG_COLD_BUILD"
            and report["native_compilation_performed"] is True, "fresh public cold build required")
    cold_raw, cold_state = read(build / "cold/build.json")
    cold = parse(cold_raw)
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY"
            and cold["all_inputs_unchanged"] is True and cold["objects_reused"] is False,
            "cold build did not validate fresh inputs")
    for key in ("native_sha256", "native_bytes", "source_sha256", "manifest_sha256",
                "functions", "blocks", "instructions", "units_planned", "limits",
                "compiler_sha256", "linker_sha256", "stack_inspector_sha256", "stack"):
        exact(expected[key], cold[key], "cold." + key)
    require(len(cold["processes"]) == 35 and all(
        p["started"] is True and p["exit_code"] == 0 and p["stdout_EOF"] is True
        and p["stderr_EOF"] is True for p in cold["processes"]), "all 35 actual native build exits required")
    require(cold["complete_core_bodies_matched"] == 3878 and len(cold["units"]) == 34,
            "complete 3878-function/34-unit build required")
    objects = {row["name"]: {"bytes": row["object_bytes"], "sha256": row["object_sha256"]}
               for row in cold["units"]}
    exact(expected["objects"], objects, "cold.objects")
    watched = {str(build / "cold/build.json"): cold_state,
               str(build / "report.json"): report_state}
    def bind(path, expected_pin=None):
        raw, state = read(path, expected_pin)
        if str(path) in watched:
            exact(watched[str(path)], state, "product.identity")
        watched[str(path)] = state
        return raw, state
    for path, value in cold["inputs"].items():
        target = Path(path)
        require(target.is_absolute() and build in target.parents, "cold input outside fresh build")
        bind(target, value)
    for name, value in objects.items():
        bind(build / "cold" / (name + ".o"), value)
    products = {}
    for name, filename in (("build", "build.json"), ("image", "heptatorch"),
                           ("runtime", "runtime.hepta"), ("manifest", "manifest.json")):
        path = build / "cold" / filename
        _, state = bind(path)
        products[name] = {"path": str(path), **pin(state)}
    require(products["image"]["sha256"] == expected["native_sha256"]
            and products["image"]["bytes"] == expected["native_bytes"]
            and products["runtime"]["sha256"] == expected["source_sha256"]
            and products["manifest"]["sha256"] == expected["manifest_sha256"], "actual cold product pins differ")
    verified = parse(bind(build / "verified-products.json")[0])
    require(set(verified) == {str(build / "cold" / (name + ".o")) for name in objects}
            | {str(build / "cold/heptatorch")}, "complete verified object/image set required")
    for path, value in verified.items():
        exact(value, watched[path], "builder.product")
    census = parse(bind(build / "elf-census/report.json")[0])
    require(census["status"] == "PASS_EXACT_BUILD_OBJECTS"
            and census["builds"]["joint"]["native_sha256"] == expected["native_sha256"]
            and census["builds"]["joint"]["undefined_symbol_relocations"] == expected["external_calls"] == 32631,
            "actual ELF external-call census differs")
    unchanged(watched)
    return products, watched


def compare_group(directory, saved, name, count, frames, commands, protocol, image, watched):
    def bind(path):
        raw, state = read(path)
        if str(path) in watched:
            exact(watched[str(path)], state, "trace.identity")
        watched[str(path)] = state
        return raw
    actual = parse(bind(directory / "report.json"))
    baseline = parse(bind(saved / "records" / name / "report.json"))
    for record in (actual, baseline):
        require(record["schema"] == GROUP_SCHEMAS[name]
                and record["status"] == "COMPLETE_ACTUAL_NATIVE_OWNERSHIP_OBSERVATIONS",
                "completed fixed probe schema and status required: " + name)
    require(actual["whole_source_bytes_and_nine_fields_unchanged"] is True
            and actual["Torch_executed"] is False and actual["native_sessions"] == count
            and actual["automatic_retry"] is False, "native probe scope differs: " + name)
    exact(image, actual["native_image"], name + ".current_native_image")
    require(len(actual["cases"]) == len(baseline["cases"]) == count, "full fixed population required: " + name)
    seen = set()
    field_count = total_frames = total_commands = 0
    for before, after in zip(baseline["cases"], actual["cases"]):
        semantic_before = {key: value for key, value in before.items() if key != "transport"}
        semantic_after = {key: value for key, value in after.items() if key != "transport"}
        field_count += exact(semantic_before, semantic_after, name + ".semantic")
        case = after["case"]["id"] if "case" in after else after["id"]
        require(isinstance(case, str) and case not in seen and "/" not in case and case not in (".", ".."),
                "distinct fixed case id required")
        seen.add(case)
        trace = directory / "traces" / case
        history = saved / "records" / name / "traces" / case
        current = {filename: bind(trace / filename) for filename in TRACE_FILES}
        previous = {filename: bind(history / filename) for filename in TRACE_FILES}
        field_count += exact(after["transport"], protocol(trace), name + "." + case + ".transport")
        transport = parse(current["transport.json"])
        require(transport["binary_before"] == transport["binary_after"] == pin(image),
                "fresh image must own every actual session")
        for filename in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl",
                         "stderr.bin", "stdout-after-responses.bin"):
            require(current[filename] == previous[filename], "whole wire bytes differ: " + name + "/" + case + "/" + filename)
        for key in ("frames", "commands", "requests", "responses"):
            field_count += exact(before["transport"][key], after["transport"][key],
                                 name + "." + case + ".wire." + key)
        require(after["audit_before"] is True and after["audit_after"] is True and not after.get("errors", []),
                "native audit failed: " + name + "/" + case)
        if name != "native-only13":
            require(all(row["status"] == "REJECTED" and row["native_status"] == 1
                        for row in after["revocation"]), "owned reference revocation differs")
        total_frames += after["transport"]["frames"]
        total_commands += after["transport"]["commands"]
    require(total_frames == frames and total_commands == commands, "whole wire totals differ: " + name)
    return {"name": name, "status": "PASS", "native_sessions": count, "frames": frames,
            "commands": commands, "compared_fields": field_count,
            "all_semantic_fields_and_types_exact": True, "whole_request_and_response_bytes_exact": True,
            "transport_receipts_recomputed_from_current_run": True}


def main():
    require(not sys.flags.optimize, "optimized Python is unsupported")
    home = Path(os.path.abspath(__file__)).parent
    no_links(home)
    repo = home.parents[2]
    require(repo / HOME_REL == home, "entry must remain at its indexed repository path")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True, help="absent absolute output directory outside repository")
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--archive", type=Path, help="verified scientific-atoms.tar.xz")
    transport.add_argument("--packet", type=Path, help="original frozen 836-part packet directory")
    parser.add_argument("--timeout", type=int, default=600, help="positive seconds per phase")
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    require(args.output.is_absolute(), "output must be absolute")
    output = Path(os.path.abspath(args.output))
    no_links(output)
    require(not output.exists() and output.parent.is_dir(), "output must be absent with an existing parent")
    require(output != repo and repo not in output.parents, "output must be outside repository")
    builder, original, bodies = public_inputs(repo, home)
    supervisor = load_module(home / "process_supervisor.py",
                             bodies[HOME_REL + "/process_supervisor.py"], "fixed_native_phase_supervisor")
    extra = []
    if args.archive is not None:
        archive = Path(os.path.abspath(args.archive))
        require(output not in archive.parents, "archive cannot be inside output")
        _, state = read(archive, builder.ARCHIVE)
        original[str(archive)] = state
        extra = ["--archive", str(archive)]
    elif args.packet is not None:
        packet = Path(os.path.abspath(args.packet))
        no_links(packet)
        require(packet.is_dir() and output != packet and output not in packet.parents, "invalid packet directory")
        extra = ["--packet", str(packet)]
    expected = parse(bodies[HOME_REL + "/expected-products.json"])
    output.mkdir(mode=0o700)
    started = time.monotonic()
    report = {"schema": "heptatorch.grad-owned-cold-native31-check.r39.v1", "status": "RUNNING",
              "phases": [], "groups": [], "all17_global_gates": "HOLD",
              "default_runtime_changed": False, "default_frontend_changed": False,
              "full_pytorch_rewrite_complete": False, "torch_executed": False,
              "numerical_qualification": False, "automatic_retry": False}
    save(output / "inputs-before.json", original)
    save(output / "report.json", report)
    watched = {}
    try:
        def run(name, script, arguments):
            argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
            report["phases"].append(run_phase(output, name, argv, args.timeout, supervisor.supervise))
            save(output / "report.json", report, replace=True)
        run("cold-build", home / "build.py", ["--output", output / "build",
            "--timeout", args.timeout, *extra])
        products, product_states = cold_products(output / "build", expected)
        watched.update(product_states)
        save(output / "products-before-native.json", product_states)
        run("saved-wire", home / "verify_saved.py", ["--output", output / "saved"])
        saved_raw, saved_state = read(output / "saved/report.json")
        watched[str(output / "saved/report.json")] = saved_state
        saved_report = parse(saved_raw)
        require(saved_report["status"] == "PASS_SAVED_WIRE_AND_FROZEN_REPORTS"
                and saved_report["sessions"] == 31 and saved_report["frames"] == 729
                and saved_report["commands"] == 869, "complete saved-wire baseline required")
        run("relocate-probes", home / "relocate_probes.py", ["--output", output / "probes"])
        relocation_raw, relocation_state = read(output / "probes/relocation-report.json")
        watched[str(output / "probes/relocation-report.json")] = relocation_state
        relocation = parse(relocation_raw)
        require(relocation["status"] == "PASS", "fixed probe relocation failed")
        runner_path = output / "probes/frozen-v2/source/runner.py"
        runner_raw, runner_state = read(runner_path)
        require(runner_raw == bodies[HOME_REL + "/probes/runner.py"], "whole original runner differs")
        watched[str(runner_path)] = runner_state
        runner = load_module(runner_path, runner_raw, "fixed_complete_wire_reader")
        (output / "profiles").mkdir()
        (output / "runs").mkdir()
        for name, client, probe_set, count, frames, commands in GROUPS:
            module_root = home / "companion" / client / "heptatorch"
            prefix = HOME_REL + "/companion/" + client + "/heptatorch/"
            modules = {path[len(prefix):]: pin(original[str(repo / path)])
                       for path in bodies if path.startswith(prefix)}
            require(len(modules) == 13 and all("/" not in path and path.endswith(".py") for path in modules),
                    "complete 13-module companion required")
            profile_path = output / "profiles" / (name + ".json")
            save(profile_path, {"schema": "heptatorch.grad-owned-native31-profile.r39.v1",
                 "variant": name, "bindings": str(module_root), "modules": modules, "products": products})
            watched[str(profile_path)] = read(profile_path)[1]
            probe_dir = output / "probes" / probe_set
            for filename in ("probe.py", "plan.json"):
                watched[str(probe_dir / filename)] = read(probe_dir / filename)[1]
            run(name, probe_dir / "probe.py", ["--profile", profile_path,
                "--plan", probe_dir / "plan.json", "--output", output / "runs" / name])
            report["groups"].append(compare_group(output / "runs" / name, output / "saved",
                name, count, frames, commands, runner.protocol, products["image"], watched))
            save(output / "report.json", report, replace=True)
        unchanged(original)
        unchanged(watched)
        save(output / "inputs-after.json", {path: read(Path(path))[1] for path in original})
        save(output / "products-and-traces-after.json", watched)
        report.update(status="PASS_GRAD_OWNED_F64_DAG_BUILD_AND_NATIVE31", native_sessions=31,
                      fixed_unique_cases=18, native_frames=729, native_commands=869,
                      fresh_compiler_and_linker_processes=35, whole_objects_verified=34,
                      indexed_public_files=len(bodies), native_image=products["image"],
                      all_semantic_fields_and_types_exact=True, whole_wire_bytes_exact=True,
                      all_input_product_trace_bytes_and_nine_fields_unchanged=True,
                      elapsed_seconds=time.monotonic() - started)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), error_type=type(error).__name__,
                      elapsed_seconds=time.monotonic() - started)
        save(output / "report.json", report, replace=True)
        raise
    save(output / "report.json", report, replace=True)
    print(json.dumps({key: value for key, value in report.items() if key not in ("groups", "phases")},
                     sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)
