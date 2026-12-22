#!/usr/bin/env python3
"""Rebuild the owned-gradient F64/DAG HIA candidate from pinned public source."""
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
HELPER_REL = "tools/current_runtime/f64_joint_native_r39_v1"
BUILDER_SHA = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
ARCHIVE = {"bytes": 37604812, "sha256": "f8b544963efb61fe722b458a4f8adade273732c2792da4524e3dbd80cb51c642"}
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
REQUIRED = [
    "tools/current_runtime/f64_dag_partition_r39_v1/apply.py",
    "tools/current_runtime/f64_dag_partition_r39_v1/candidate-manifest.json",
    "tools/current_runtime/f64_joint_native_r39_v1/INPUTS.json",
    "tools/current_runtime/f64_joint_native_r39_v1/build.py",
    "tools/current_runtime/f64_joint_native_r39_v1/expected-products.json",
    "tools/current_runtime/f64_joint_native_r39_v1/inspect_relocations.py",
    "tools/current_runtime/f64_joint_partition_r39_v1/README.md",
    "tools/current_runtime/f64_joint_partition_r39_v1/apply.py",
    "tools/current_runtime/f64_joint_partition_r39_v1/carrier-index.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/source-0001.b85.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/source-0002.b85.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/source-0003.b85.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/source-0004.b85.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/source-0005.b85.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/validation/source-merge.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/validation/source-partition.json",
    "tools/current_runtime/f64_joint_partition_r39_v1/validation/units.json",
    "tools/current_runtime/grad_owned_f64_dag_r39_v1/apply.py",
    "tools/current_runtime/grad_owned_f64_dag_r39_v1/build.py",
    "tools/current_runtime/grad_owned_f64_dag_r39_v1/expected-products.json",
    "tools/current_runtime/grad_owned_f64_dag_r39_v1/new-function.hepta",
    "tools/current_runtime/grad_owned_f64_dag_r39_v1/old-function.hepta",
    "tools/current_runtime/joint3892_developer_v1/materialize.py",
    "tools/current_runtime/joint_call_partition_r36_v1/README.md",
    "tools/current_runtime/joint_call_partition_r36_v1/SOURCE_INPUTS.json",
    "tools/current_runtime/joint_call_partition_r36_v1/after-manifest.json",
    "tools/current_runtime/joint_call_partition_r36_v1/apply.py",
    "tools/current_runtime/joint_call_partition_r36_v1/before-manifest.json",
    "tools/current_runtime/joint_call_partition_r36_v1/contract.json",
    "tools/current_runtime/joint_call_partition_r36_v1/moves.json",
    "tools/current_runtime/joint_call_partition_r36_v1/provenance/original-generator.py",
    "tools/current_runtime/joint_call_partition_r36_v1/provenance/original-report.json",
    "tools/current_runtime/joint_call_partition_r36_v1/units.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/README.md",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/carrier-index.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/part-000.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/part-001.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/part-002.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/part-003.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/part-004.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/qualification.json",
    "tools/current_runtime/resize_gelu_joint_source_r38_v1/restore_source.py"
]


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def no_links(path):
    for item in (path, *path.parents):
        require(not item.is_symlink(), "symlink path: " + str(item))


def read(path):
    path = Path(path).absolute()
    no_links(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "single-link regular input required: " + str(path))
        before = {k: str(getattr(info, k)) for k in PHYSICAL}
        raw = handle.read()
        require(before == {k: str(getattr(os.fstat(handle.fileno()), k)) for k in PHYSICAL},
                "open input changed: " + str(path))
    no_links(path)
    require(before == {k: str(getattr(path.lstat(), k)) for k in PHYSICAL},
            "input replaced: " + str(path))
    return raw, {"bytes": len(raw), "sha256": digest(raw), "physical": before}


def save(path, value, replace=False):
    raw = encode(value)
    pending = path.with_name(path.name + ".pending") if replace else path
    with pending.open("xb") as handle:
        require(handle.write(raw) == len(raw), "short write")
        handle.flush()
        os.fsync(handle.fileno())
    if replace:
        os.replace(pending, path)
    require(path.read_bytes() == raw, "saved bytes differ")


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def public_inputs(repo, home):
    raw, state = read(home / "INPUTS.json")
    index = json.loads(raw)
    require(index["schema"] == "heptatorch.r39-grad-owned-build-inputs.v1", "wrong input schema")
    rows = index["files"]
    require(len(rows) == len(REQUIRED) and sorted(x["path"] for x in rows) == REQUIRED,
            "complete public dependency set required")
    original = {str(home / "INPUTS.json"): state}
    bodies = {}
    for row in rows:
        relative = PurePosixPath(row["path"])
        require(not relative.is_absolute() and ".." not in relative.parts
                and str(relative) == row["path"], "noncanonical input path")
        path = repo / row["path"]
        raw, state = read(path)
        require({k: state[k] for k in ("bytes", "sha256")} ==
                {k: row[k] for k in ("bytes", "sha256")}, "public input differs: " + row["path"])
        require(str(path) not in original, "duplicate public input")
        original[str(path)] = state
        bodies[row["path"]] = raw
    return original, bodies


def run_phase(helper, output, name, argv, timeout, stdin=None):
    for suffix in ("-request.json", "-terminal.json", ".stdout", ".stderr", ".stdin.json"):
        require(not (output / (name + suffix)).exists(), "phase output already exists")
    terminal = helper.phase(output, name, argv, timeout, stdin)
    for stream in ("stdout", "stderr"):
        path = output / (name + "." + stream)
        with path.open("rb") as handle:
            os.fsync(handle.fileno())
        _, state = read(path)
        terminal[stream] = {k: state[k] for k in ("bytes", "sha256")}
    terminal["process_exited_and_stream_files_closed"] = True
    save(output / (name + "-closed-streams.json"), terminal)
    return terminal


def verify_source(output, expected):
    source = output / "source"
    builder_path = source / "tools/current_runtime/build.py"
    raw, state = read(builder_path)
    require(state["sha256"] == BUILDER_SHA, "generated native builder differs")
    builder = load_module(builder_path, raw, "grad_owned_verified_builder")
    root = source / "tools/current_runtime/source"
    before = {}
    def bind(path, expected_sha=None):
        raw, state = read(path)
        if expected_sha is not None:
            require(state["sha256"] == expected_sha,
                    "generated source digest differs: " + str(path))
        if str(path) in before:
            require(before[str(path)] == state, "generated source changed")
        before[str(path)] = state
        return raw
    manifest_raw = bind(root / "manifest.json")
    manifest = json.loads(manifest_raw)
    runtime, units, summary = builder.check_sources(manifest, root, bind)
    require(digest(manifest_raw) == expected["manifest_sha256"]
            and digest(runtime) == expected["source_sha256"], "generated source identity differs")
    require(builder.LIMITS == expected["limits"] and len(builder.LIMITS) == 14,
            "original capacities differ")
    require(len(units) == 34 and summary["complete_core_bodies_matched"] == 3878,
            "whole source validation differs")
    require({p: read(Path(p))[1] for p in before} == before, "source identity changed")
    save(output / "source-identities.json", before)
    save(output / "source-summary.json", summary)
    return builder_path, root


def verify_cold(output, expected):
    raw, _ = read(output / "cold/build.json")
    cold = json.loads(raw)
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY", "cold build failed")
    for key in ("native_sha256", "native_bytes", "source_sha256", "manifest_sha256",
                "functions", "blocks", "instructions", "units_planned", "limits",
                "compiler_sha256", "linker_sha256", "stack_inspector_sha256", "stack"):
        require(cold[key] == expected[key], "cold product differs: " + key)
    require(cold["all_inputs_unchanged"] and not cold["objects_reused"]
            and cold["complete_core_bodies_matched"] == 3878, "cold input/body check differs")
    require(len(cold["processes"]) == 35 and all(
        p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
        for p in cold["processes"]), "fresh compiler/linker terminal states differ")
    objects = {u["name"]: {"bytes": u["object_bytes"], "sha256": u["object_sha256"]}
               for u in cold["units"]}
    require(objects == expected["objects"] and len(objects) == 34, "cold objects differ")
    products = {}
    for name, pin in objects.items():
        path = output / "cold" / (name + ".o")
        _, state = read(path)
        require({k: state[k] for k in ("bytes", "sha256")} == pin, "actual object differs: " + name)
        products[str(path)] = state
    path = output / "cold/heptatorch"
    _, state = read(path)
    require(state["sha256"] == expected["native_sha256"]
            and state["bytes"] == expected["native_bytes"], "actual native image differs")
    products[str(path)] = state
    census = json.loads(read(output / "elf-census/report.json")[0])
    actual = census["builds"]["joint"]
    require(census["status"] == "PASS_EXACT_BUILD_OBJECTS"
            and actual["native_sha256"] == expected["native_sha256"]
            and actual["undefined_symbol_relocations"] == expected["external_calls"] == 32631,
            "actual ELF external-call count differs")
    require({p: read(Path(p))[1] for p in products} == products, "cold artifacts changed")
    save(output / "verified-products.json", products)


def main():
    require(not sys.flags.optimize, "optimized Python is unsupported")
    home = Path(os.path.abspath(__file__)).parent
    no_links(home)
    repo = home.parents[2]
    require(repo / HOME_REL == home, "entry must remain at its indexed repository path")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True, help="absent output directory")
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--archive", type=Path, help="verified scientific-atoms.tar.xz")
    transport.add_argument("--packet", type=Path, help="original frozen 836-part packet directory")
    parser.add_argument("--source-only", action="store_true", help="validate all source without native compilation")
    parser.add_argument("--timeout", type=int, default=600, help="positive seconds per phase")
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = Path(os.path.abspath(args.output))
    no_links(output)
    require(not output.exists(), "output must be absent")
    require(output.parent.is_dir(), "output parent must already exist")
    require(output != repo and repo not in output.parents, "output must be outside the source repository")
    original, bodies = public_inputs(repo, home)
    archive_path = Path(os.path.abspath(args.archive)) if args.archive else None
    packet = Path(os.path.abspath(args.packet)) if args.packet else repo / "tools/current_runtime/abs_softplus_logsigmoid_joint_v1"
    if archive_path is not None:
        require(output not in archive_path.parents, "archive cannot be inside output")
        _, archive_state = read(archive_path)
        require({k: archive_state[k] for k in ("bytes", "sha256")} == ARCHIVE, "wrong bootstrap archive")
        original[str(archive_path)] = archive_state
    else:
        no_links(packet)
        require(packet.is_dir() and output != packet and output not in packet.parents,
                "invalid frozen packet directory")
    expected = json.loads(bodies[HOME_REL + "/expected-products.json"])
    helper_path = repo / HELPER_REL / "build.py"
    helper = load_module(helper_path, bodies[HELPER_REL + "/build.py"], "pinned_f64_build_helper")
    helper.save = save
    helper.read = read
    output.mkdir(mode=0o700)
    started = time.monotonic()
    report = {"schema": "heptatorch.r39-grad-owned-public-build.v1", "status": "RUNNING",
              "phases": [], "indexed_public_inputs": len(bodies), "source_functions": 3878,
              "compilation_units": 34, "default_runtime_changed": False,
              "native_image_executed": False, "torch_executed": False,
              "runtime_qualified": False, "all17_global_gates": "HOLD/open",
              "full_pytorch_rewrite_complete": False}
    save(output / "inputs-before.json", original)
    save(output / "report.json", report)
    try:
        def run(name, script, argv, stdin=None):
            command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, argv)]
            report["phases"].append(run_phase(helper, output, name, command, args.timeout, stdin))
        current = repo / "tools/current_runtime"
        materialize_args = ["--output", output / "base"]
        materialize_args += ["--archive", archive_path] if archive_path else ["--packet", packet]
        run("materialize", current / "joint3892_developer_v1/materialize.py", materialize_args)
        run("partition", current / "joint_call_partition_r36_v1/apply.py",
            ["--parent", output / "base/source", "--output", output / "partition"])
        run("union", current / "resize_gelu_joint_source_r38_v1/restore_source.py",
            ["--base", output / "partition/candidate", "--output", output / "union"])
        run("f64", current / "f64_joint_partition_r39_v1/apply.py",
            ["--base", output / "union/materialized/03-gelu-v3-union", "--output", output / "joint"])
        run("dag", current / "f64_dag_partition_r39_v1/apply.py",
            ["--base", output / "joint", "--output", output / "dag"])
        run("grad", home / "apply.py", ["--base", output / "dag", "--output", output / "source"])
        builder, source = verify_source(output, expected)
        if not args.source_only:
            run("cold", builder, ["--manifest", source / "manifest.json", "--source-root", source,
                "--compiler", output / "base/toolchain/stack-module-compiler",
                "--linker", output / "base/toolchain/stack-linker-session", "--output", output / "cold"])
            run("elf-census", current / "f64_joint_native_r39_v1/inspect_relocations.py", [],
                {"root": str(output / "elf-census"), "builds": {"joint": str(output / "cold")}})
            verify_cold(output, expected)
        after = {p: read(Path(p))[1] for p in original}
        require(original == after, "indexed inputs or bootstrap archive changed")
        save(output / "inputs-after.json", after)
        report.update(status="PASS_SOURCE_ONLY" if args.source_only else "PASS_GRAD_OWNED_F64_DAG_COLD_BUILD",
                      source_sha256=expected["source_sha256"], manifest_sha256=expected["manifest_sha256"],
                      all_indexed_inputs_and_nine_physical_fields_unchanged=True,
                      bootstrap_transport="archive" if archive_path else "packet",
                      native_compilation_performed=not args.source_only,
                      seconds=time.monotonic() - started)
        if not args.source_only:
            report.update(native_sha256=expected["native_sha256"], native_bytes=expected["native_bytes"],
                          native_processes=35, whole_objects_verified=34,
                          actual_elf_external_calls=32631, external_call_headroom=137)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic() - started)
        save(output / "report.json", report, replace=True)
        raise
    save(output / "report.json", report, replace=True)
    print(json.dumps({k: v for k, v in report.items() if k != "phases"}, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)
