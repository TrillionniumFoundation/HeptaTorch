#!/usr/bin/env python3
"""Compose the native Half/BF16 Parameter owner repair into a complete assembly."""

import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import resource
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import types


HERE = Path(__file__).absolute().parent
GROUPS = {"source82": 82, "client14": 14, "canonical-client14": 14}
PREFIX = "source82/tools/current_runtime/source/"
RUNTIME = PREFIX + "runtime.hepta"
MANIFEST = PREFIX + "manifest.json"
BUILDER = "source82/tools/current_runtime/build.py"
BUILDER_SHA = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
NN_PATHS = ("source82/client/heptatorch/nn.py", "client14/heptatorch/nn.py",
            "canonical-client14/heptatorch/nn.py")
NN_BEFORE = b"            if requires and data.dtype not in (float32, float64):\n"
NN_AFTER = b"            if requires and not data.is_floating_point():\n"
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def clean(path):
    path = Path(path).absolute()
    need(".." not in path.parts and not any(p.is_symlink() for p in (path, *path.parents)),
         "canonical non-symbolic path required: " + str(path))
    return path


def read(path):
    path = clean(path)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "regular file required: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) == getattr(current, k) for k in fields),
         "file changed during read: " + str(path))
    return raw


def write(path, raw):
    if not isinstance(raw, bytes):
        raw = encode(raw)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete output readback: " + str(path))
    return pin(raw)


def snapshot(assembly):
    result = {}
    for group, count in GROUPS.items():
        root = assembly / group
        need(root.is_dir() and not root.is_symlink(), "complete group required: " + group)
        entries = sorted(root.rglob("*"))
        need(not any(p.is_symlink() for p in entries), "symbolic source member")
        files = [p for p in entries if p.is_file()]
        need(len(files) == count, "expected exactly " + str(count) + " files in " + group)
        for path in files:
            result[path.relative_to(assembly).as_posix()] = read(path)
    need(len(result) == 110, "complete 110-file assembly required")
    return result


def index(files):
    return {name: pin(raw) for name, raw in files.items()}


def check_external_index(raw, files):
    supplied = parse(raw)
    if "files" in supplied:
        expected = supplied["files"]
    else:
        expected = {}
        for key, folder in (("source82", "source82"), ("client14", "client14"),
                            ("canonical_client14", "canonical-client14")):
            need(isinstance(supplied.get(key), dict), "complete indexed group: " + key)
            expected.update({folder + "/" + name: value for name, value in supplied[key].items()})
    need(set(expected) == set(files), "indexed assembly membership mismatch")
    need(all(pin(raw) == {k: expected[name][k] for k in ("bytes", "sha256")}
             for name, raw in files.items()), "indexed assembly bytes mismatch")


def replace(raw, before, after):
    need(raw.count(before) == 1, "expected exactly one complete preimage")
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         "complete replacement inverse failed")
    return result


def load_builder(raw, path):
    need(pin(raw)["sha256"] == BUILDER_SHA, "original cold-builder identity required")
    builder = types.ModuleType("_half_parameter_r52_original_builder")
    builder.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), builder.__dict__)
    need(builder.LIMITS == LIMITS, "all fourteen original limits required")
    return builder


def load_patch():
    spec_raw = read(HERE / "PATCH_SPEC.json")
    spec = parse(spec_raw)
    need(spec.get("schema") == "heptatorch.half-parameter.patch.r52.v1"
         and isinstance(spec.get("functions"), list) and spec["functions"], "complete native patch specification")
    need(set(spec["delta"]) == {"blocks", "instructions"}
         and all(type(value) is int for value in spec["delta"].values()), "exact native count deltas")
    bodies = {}
    for row in spec["functions"]:
        need(set(row) == {"name", "owner", "before", "after"} and row["name"] not in bodies,
             "unique complete native function replacement")
        values = []
        for side in ("before", "after"):
            entry = row[side]
            name = PurePosixPath(entry["path"])
            need(set(entry) == {"path", "bytes", "sha256"} and not name.is_absolute()
                 and str(name) == entry["path"] and ".." not in name.parts
                 and "\\" not in entry["path"], "relative pinned function body")
            raw = read(HERE / entry["path"])
            need(pin(raw) == {key: entry[key] for key in ("bytes", "sha256")}, "complete function-body identity")
            need(raw.startswith(("fn " + row["name"] + "(").encode()) and raw.endswith(b"\nend\n"),
                 "complete named native function body")
            values.append(raw)
        bodies[row["name"]] = (row["owner"], *values)
    return spec, spec_raw, bodies


def compose(before, assembly, builder, spec, bodies):
    manifest = parse(before[MANIFEST])

    def bound(path, expected=None):
        name = path.relative_to(assembly).as_posix()
        need(name in before, "builder requested an unindexed input")
        raw = before[name]
        need(expected is None or pin(raw)["sha256"] == expected, "complete source identity")
        return raw

    runtime, units, old_summary = builder.check_sources(manifest, assembly / PREFIX, bound)
    need(len(units) == 64, "exact original 64-unit population required")
    old_program = builder.parse_source(runtime)
    after = dict(before)
    owners = set()
    for function, (owner, old_body, new_body) in bodies.items():
        need(old_program["definitions"].get(function) == old_body, "complete function preimage mismatch: " + function)
        definitions = [entry for entry, _, parsed in units if function in parsed["definitions"]]
        need(len(definitions) == 1 and owner == PREFIX + definitions[0]["path"],
             "exact unique physical definition owner: " + function)
        owners.add(owner)
        for name in (RUNTIME, owner):
            after[name] = replace(after[name], old_body, new_body)
    for name in NN_PATHS:
        need(name in before, "complete Parameter client required")
        after[name] = replace(before[name], NN_BEFORE, NN_AFTER)
        compile(after[name], name, "exec")
    new_program = builder.parse_source(after[RUNTIME])
    need(new_program["signatures"] == old_program["signatures"], "unchanged complete runtime ABI")
    call_edge_delta = {}
    for function, old_targets in old_program["calls"].items():
        new_targets = new_program["calls"][function]
        if new_targets != old_targets:
            call_edge_delta[function] = {"added": sorted(new_targets - old_targets),
                                         "removed": sorted(old_targets - new_targets)}
    need(call_edge_delta == spec.get("call_edge_delta", {}), "exact declared call-graph edge changes")
    changed = [name for name in old_program["definitions"]
               if old_program["definitions"][name] != new_program["definitions"][name]]
    need(set(changed) == set(bodies), "only declared native functions may change")
    need(new_program["functions"] == old_program["functions"]
         and all(new_program[key] == old_program[key] + value for key, value in spec["delta"].items()),
         "exact declared native instruction and block deltas")
    proof = {name: {"before": pin(body), "after": pin(new_program["definitions"][name])}
             for name, body in old_program["definitions"].items()}
    new_manifest = copy.deepcopy(manifest)
    removed_native_expectation = new_manifest.pop("expected_native_sha256", None)
    new_manifest["name"] = "half_parameter_r52_v1"
    counts = {key: new_program[key] for key in ("functions", "blocks", "instructions")}
    new_manifest["runtime"].update(sha256=pin(after[RUNTIME])["sha256"], **counts)
    removed_object_expectation = {}
    for entry in new_manifest["units"]:
        name = PREFIX + entry["path"]
        if name in owners:
            entry["sha256"] = pin(after[name])["sha256"]
            removed_object_expectation[name] = entry.pop("expected_object_sha256", None)
    after[MANIFEST] = encode(new_manifest)
    inverse = dict(after)
    inverse[MANIFEST] = before[MANIFEST]
    for owner, old_body, new_body in reversed(list(bodies.values())):
        for name in (RUNTIME, owner):
            inverse[name] = replace(inverse[name], new_body, old_body)
    for name in NN_PATHS:
        inverse[name] = replace(after[name], NN_AFTER, NN_BEFORE)
    need(inverse == before, "complete 110-file inverse failed")
    changed_files = sorted(name for name in before if before[name] != after[name])
    need(changed_files == sorted([RUNTIME, MANIFEST, *owners, *NN_PATHS]), "exact declared file change set")
    return after, proof, {
        "changed_functions": changed, "unchanged_functions": len(proof) - len(bodies),
        "physical_owners": sorted(owners), "changed_files": changed_files,
        "counts_before": {key: old_program[key] for key in counts}, "counts_after": counts,
        "all110_exact_inverse": True, "aggregate_abi_unchanged": True,
        "aggregate_call_graph_unchanged": not call_edge_delta,
        "call_edge_delta": call_edge_delta, "before_module_summary": old_summary,
        "removed_parent_native_expectation": removed_native_expectation,
        "removed_changed_object_expectation": removed_object_expectation,
    }


def archive_checked_sources(directory, output):
    files = {p.relative_to(directory).as_posix(): read(p)
             for p in sorted(directory.rglob("*")) if p.is_file()}
    need("build.json" in files, "original check-only process record required")
    archive_path = output / "SOURCE_CHECK_COMPLETE.tar.xz"
    with tarfile.open(archive_path, "w:xz", format=tarfile.USTAR_FORMAT) as archive:
        for name, raw in files.items():
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            archive.addfile(info, io.BytesIO(raw))
    restored = {}
    with tarfile.open(archive_path, "r:xz") as archive:
        for member in archive:
            need(member.isfile() and member.name in files and member.name not in restored,
                 "complete ordinary source-check archive")
            restored[member.name] = archive.extractfile(member).read()
    need(restored == files, "source-check archive differs from complete process outputs")
    need(all(read(directory / name) == raw for name, raw in files.items()), "source-check output changed")
    receipt = {"archive": pin(read(archive_path)), "files": index(files)}
    write(output / "SOURCE_CHECK_FILES.json", receipt)
    write(output / "SOURCE_CHECK.json", files["build.json"])
    return parse(files["build.json"]), receipt


def check_only(candidate, output):
    temporary = Path(tempfile.mkdtemp(prefix="heptatorch-half-parameter-r52-check-"))
    command = [sys.executable, "-I", "-S", "-B", str(candidate / BUILDER),
               "--source-root", str(candidate / PREFIX), "--manifest", str(candidate / MANIFEST),
               "--check-only", "--output", str(temporary / "check")]
    record = {"command": command, "environment": {}, "wall_limit_seconds": 600,
              "address_space_limit_bytes": 4294967296, "timed_out": False,
              "compiler_executed": False, "linker_executed": False}

    def limits():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))

    started = time.monotonic()
    with (output / "source-check.stdout").open("xb") as stdout, \
            (output / "source-check.stderr").open("xb") as stderr:
        process = subprocess.Popen(command, env={}, stdin=subprocess.DEVNULL, stdout=stdout,
                                   stderr=stderr, start_new_session=True, preexec_fn=limits)
        try:
            process.wait(timeout=600)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        except BaseException:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            raise
        record["exit_code"] = process.returncode
    record["elapsed_seconds"] = time.monotonic() - started
    record["stdout"] = pin(read(output / "source-check.stdout"))
    record["stderr"] = pin(read(output / "source-check.stderr"))
    write(output / "SOURCE_CHECK_PROCESS.json", record)
    checked, archive = archive_checked_sources(temporary / "check", output)
    # Only this entry's fresh temporary tree is removed. Every original byte
    # has already been retained and independently read from the complete archive.
    shutil.rmtree(temporary)
    need(record["exit_code"] == 0 and not record["timed_out"] and record["stderr"]["bytes"] == 0,
         "original cold-builder source check failed")
    need(checked["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and checked["limits"] == LIMITS
         and checked["units_planned"] == 64 and checked["all_inputs_unchanged"]
         and checked["processes"] == [], "complete original 64-unit/14-limit source check required")
    return record, checked, archive


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", "--base-assembly", dest="assembly", required=True, type=Path)
    parser.add_argument("--base-index", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    output = None
    report = {"schema": "heptatorch.half-parameter.source.r52.v1", "status": "PREPARING",
              "compiler_executed": False, "linker_executed": False, "native_executed": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    try:
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and not sys.flags.optimize and sys.version_info >= (3, 12) and sys.platform == "linux",
             "use Python 3.12+ -I -S -B on Linux with assertions enabled")
        assembly, target = clean(args.assembly), clean(args.output)
        need(assembly.is_dir() and not target.exists() and assembly != target
             and assembly not in target.parents and target not in assembly.parents
             and HERE not in target.parents, "fresh output outside the input assembly and package required")
        before = snapshot(assembly)
        base_index_raw = read(args.base_index) if args.base_index else None
        if base_index_raw is not None:
            check_external_index(base_index_raw, before)
        spec, spec_raw, bodies = load_patch()
        builder = load_builder(before[BUILDER], assembly / BUILDER)
        after, functions, proof = compose(before, assembly, builder, spec, bodies)
        target.mkdir(parents=True, exist_ok=False)
        output = target
        candidate = output / "candidate"
        for name, raw in after.items():
            write(candidate / name, raw)
        write(output / "BASE_MANIFEST.json", before[MANIFEST])
        write(output / "BEFORE_INDEX.json", {"schema": "heptatorch.complete110.before.v1", "files": index(before)})
        write(output / "FUNCTION_PROOF.json", {"changed_functions": list(bodies), "functions": functions})
        process, checked, archive = check_only(candidate, output)
        need(snapshot(assembly) == before and snapshot(candidate) == after, "all 110 input/output files must remain exact")
        checked_spec, checked_spec_raw, checked_bodies = load_patch()
        need(checked_spec_raw == spec_raw and checked_bodies == bodies, "native function inputs changed")
        if args.base_index:
            need(read(args.base_index) == base_index_raw, "base index changed")
        final_index = {"schema": "heptatorch.half-parameter.index.r52.v1", "files": index(after),
                       "limits": LIMITS, "unit_count": 64, **proof["counts_after"]}
        for key, folder in (("source82", "source82"), ("client14", "client14"),
                            ("canonical_client14", "canonical-client14")):
            prefix = folder + "/"
            final_index[key] = {name[len(prefix):]: pin(raw) for name, raw in after.items() if name.startswith(prefix)}
        write(output / "STATIC_SOURCE_INDEX.json", final_index)
        report.update(status="PASS_HALF_PARAMETER_SOURCE_ONLY", assembly=str(candidate),
                      parent_assembly=str(assembly), parent_index=None if base_index_raw is None else pin(base_index_raw),
                      controller=pin(read(Path(__file__))), source_index=pin(read(output / "STATIC_SOURCE_INDEX.json")),
                      patch_spec=pin(spec_raw), native_functions=spec["functions"],
                      limits=LIMITS, all110_files_rechecked=True, all64_original14_passed=True,
                      source_check_process=process, complete_check_archive=archive["archive"],
                      after_module_summary={key: checked[key] for key in ("source_sha256", "functions", "blocks", "instructions", "units_planned", "complete_core_bodies_matched", "global_exports", "module_dependencies")},
                      **proof)
        write(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "assembly": str(candidate),
                          "report": str(output / "REPORT.json"), "changed_files": proof["changed_files"]}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL_HALF_PARAMETER_SOURCE_ONLY", error={"type": type(error).__name__, "message": str(error)})
        if output is not None and not (output / "REPORT.json").exists():
            write(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
