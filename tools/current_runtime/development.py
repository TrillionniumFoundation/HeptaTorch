#!/usr/bin/env python3
"""Assemble and cold-build an independently pinned current96 development profile.

The immutable package entries retain their own validation.  This coordinator
provides a single reproducible entry, preserves failed process output, and pairs
the final source, matching client and newly compiled image in BUILD.json.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import subprocess
import sys
import time
import types


REPOSITORY = Path(__file__).resolve().parents[2]
PACKAGES = REPOSITORY / "tools/current_runtime"
PROFILE = "current96-live-dtype-r47"
MISH_PROFILE = "current96-storage-signed-scalar-mish-r46"
UNIFIED_PROFILE = "current96-unified-retained-r47"
CAST_INT64_PROFILE = "current96-cast-int64-r48"
DEFAULT_PROFILE = CAST_INT64_PROFILE
PROFILE_CHOICES = {"cast-int64-r48": CAST_INT64_PROFILE,
                   "unified-retained-r47": UNIFIED_PROFILE,
                   "live-dtype-r47": PROFILE, "mish-r46": MISH_PROFILE}
DEFAULT_PROFILE_CHOICE = next(name for name, profile in PROFILE_CHOICES.items()
                              if profile == DEFAULT_PROFILE)
LIVE_PROFILE_IDENTITY = {
    "bytes": 20675,
    "sha256": "4d85bebc042fbbffda4be4174939e19395d48224d576174f29a73c383ab044be",
}
CAST_INT64_PROFILE_IDENTITY = {
    "bytes": 63178,
    "sha256": "b25a1433309d3870a1461114aa3a88f46e7ffdf066ebf21c557c05bf44002029",
}
LIVE_ENTRY = "current96_live_dtype_audit_r47_v1/apply.py"
PROFILE_FILES = {
    CAST_INT64_PROFILE: ("development_profiles/cast_int64_r48.json", CAST_INT64_PROFILE_IDENTITY),
    PROFILE: ("development_profiles/live_dtype_r47.json", LIVE_PROFILE_IDENTITY),
    UNIFIED_PROFILE: ("development_profiles/unified_retained_r47.json", {'bytes': 53380, 'sha256': 'dd8f4c48a4153578517fed64964b8242b0da64bb54c0c1e22bc11a24166c3b96'}),
}
MISH_PACKAGE = "ordinary_current96_mish_saved_history_r46_v1"
PATCH_IDENTITY = {
    "bytes": 42748,
    "sha256": "bba2e9bfc00870b1b7732ad761a21322e45618ac8a6d365c8205ee947758d0ec",
}
RESTORER = "tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py"
TOOL_IDENTITIES = {
    "stack-module-compiler": {
        "bytes": 729088,
        "sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    },
    "stack-linker-session": {
        "bytes": 450560,
        "sha256": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
    },
}
TREE_NAMES = {
    "source82": "source82",
    "client14": "client14",
    "canonical_client14": "canonical-client14",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read_regular(path, expected=None):
    path = Path(path)
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            "symlink input: " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular input required: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, key) == getattr(after, key) for key in fields),
            "input changed while reading: " + str(path))
    if expected is not None:
        require(identity(raw) == expected, "file identity mismatch: " + str(path))
    return raw


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def read_json(path, expected=None):
    return json.loads(read_regular(path, expected), object_pairs_hook=unique_object)


def write_json(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def member(root, name):
    require(isinstance(name, str) and name and "\\" not in name, "invalid member name")
    relative = PurePosixPath(name)
    require(not relative.is_absolute() and ".." not in relative.parts
            and str(relative) == name, "normalized relative member required")
    path = root.joinpath(*relative.parts)
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink member")
    return path


def verify_tree(root, expected):
    require(root.is_dir() and not root.is_symlink(), "missing source/client tree: " + str(root))
    found = set()
    for parent, directories, files in os.walk(root, followlinks=False):
        for name in directories + files:
            require(not (Path(parent) / name).is_symlink(), "symlink in source/client tree")
        found.update((Path(parent) / name).relative_to(root).as_posix() for name in files)
    require(found == set(expected), "source/client tree membership mismatch: " + str(root))
    for name, pin in expected.items():
        read_regular(member(root, name), pin)


def load_profile(name=DEFAULT_PROFILE):
    """Read independently pinned expectations, never an assembly's own claims."""
    if name == MISH_PROFILE:
        return read_json(PACKAGES / MISH_PACKAGE / "PATCH.json", PATCH_IDENTITY)
    require(name in PROFILE_FILES, "unsupported development profile: " + str(name))
    filename, expected = PROFILE_FILES[name]
    profile = read_json(PACKAGES / filename, expected)
    require(profile.get("profile") == name, "development profile identity mismatch")
    for relative, expected in profile["overlay_files"].items():
        read_regular(member(REPOSITORY, relative), expected)
    if "stages" in profile:
        require(profile.get("schema") == "heptatorch.development-profile.v2"
                and profile.get("base_profile") == MISH_PROFILE, "unsupported successor profile base")
        stages = profile["stages"]
        names = [stage["name"] for stage in stages]
        require(stages and len(names) == len(set(names))
                and all(name and all(character.isalnum() or character == "-" for character in name)
                        for name in names), "unique normalized successor stage names required")
        for stage in stages:
            entry = member(PACKAGES, stage["entry"])
            require(entry.relative_to(REPOSITORY).as_posix() in profile["overlay_files"],
                    "successor entry lacks an independent file pin")
            require(type(stage["timeout_seconds"]) is int and stage["timeout_seconds"] > 0
                    and type(stage["address_space_limit_bytes"]) is int
                    and stage["address_space_limit_bytes"] > 0,
                    "positive successor resource bounds required")
    return profile


def successor_stages(profile):
    """Only registered, independently pinned profiles can declare new stages."""
    if "stages" in profile:
        return profile["stages"]
    if profile.get("profile") == PROFILE:
        return [{"name": "live-dtype", "entry": LIVE_ENTRY,
                 "timeout_seconds": 120, "address_space_limit_bytes": 4 << 30}]
    return []


def verify_report_fields(report, expected):
    for key, value in expected.items():
        require(key in report and json.dumps(report[key], sort_keys=True, allow_nan=False)
                == json.dumps(value, sort_keys=True, allow_nan=False),
                "successor assembly gate differs: " + key)


def verify_successor(assembly, stage):
    """Check an intermediate stage against the profile, not its own index alone."""
    index = read_json(assembly / "ASSEMBLED_FILES.json", stage["assembly_index"])
    require(set(index) == set(TREE_NAMES)
            and [len(index[key]) for key in TREE_NAMES] == [82, 14, 14],
            "complete independently pinned successor index required")
    for key, directory in TREE_NAMES.items():
        verify_tree(assembly / directory, index[key])
    report_file = stage.get("report_file", "REPORT.json")
    verify_report_fields(read_json(member(assembly, report_file)), stage["report_fields"])
    return {"name": stage["name"], "assembly_index": identity(read_regular(assembly / "ASSEMBLED_FILES.json")),
            "assembly_report": identity(read_regular(member(assembly, report_file))),
            "report_file": report_file}


def materialize_successor_index(assembly, stage):
    """Add the independently pinned index omitted by an immutable source entry.

    This is only called during a new assembly. Read-only build validation never
    recreates a missing index, and an existing index is never overwritten.
    """
    if "synthesized_index" not in stage:
        return
    expected = stage["synthesized_index"]
    require(set(expected) == set(TREE_NAMES)
            and [len(expected[key]) for key in TREE_NAMES] == [82, 14, 14],
            "complete pinned successor index required")
    verify_report_fields(read_json(member(assembly, stage.get("report_file", "REPORT.json"))),
                         stage["report_fields"])
    for key, directory in TREE_NAMES.items():
        verify_tree(assembly / directory, expected[key])
    raw = (json.dumps(expected, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    require(identity(raw) == stage["assembly_index"], "synthesized successor index pin mismatch")
    path = assembly / "ASSEMBLED_FILES.json"
    require(not path.exists() and not path.is_symlink(), "existing successor index cannot be overwritten")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    read_regular(path, stage["assembly_index"])


def successor_location(output, stages, position):
    return output / ("assembly" if position == len(stages) - 1
                     else "stages/" + stages[position]["name"])


def profile_index(profile):
    return {
        "source82": profile["after_source82"],
        "client14": profile["client14"]["matching"],
        "canonical_client14": profile["client14"]["canonical"],
    }


def verify_assembly(assembly, profile, allow_omitted_index=False):
    expected = profile_index(profile)
    require([len(expected[key]) for key in TREE_NAMES] == [82, 14, 14],
            "complete published 82+14+14 profile required")
    index_path = assembly / "ASSEMBLED_FILES.json"
    if index_path.exists() or index_path.is_symlink():
        index = read_json(index_path)
    else:
        successors = successor_stages(profile)
        require(allow_omitted_index and successors
                and successors[-1].get("synthesized_index") == expected,
                "missing required assembly index")
        index = expected
    require(index == expected, "assembly index differs from published profile source/client identities")
    for key, directory in TREE_NAMES.items():
        verify_tree(assembly / directory, expected[key])
    report = read_json(member(assembly, profile.get("assembly_report_file", "REPORT.json")))
    if "assembly_report_fields" in profile:
        verify_report_fields(report, profile["assembly_report_fields"])
        return index
    require(report.get("status") == profile.get("assembly_status", "PASS_CURRENT96_MISH_P1_ASSEMBLY"),
            "successful original source assembly required")
    flags = profile.get("assembly_true_fields", (
        "all110_expected_bytes_equal", "complete_source82_forward_inverse",
        "both_P1_client14_unchanged", "original_typed64_checked"))
    require(all(report.get(key) is True for key in flags), "original assembly gates are incomplete")
    require(report.get(profile.get("assembly_limits_key", "original14_limits")) == profile["limits"],
            "assembly changed the original fourteen limits")
    if "assembly_schema" in profile:
        require(report.get("schema") == profile["assembly_schema"]
                and report.get("instruction_delta") == profile["assembly_instruction_delta"]
                and report.get("source_files") == 82, "successor assembly record mismatch")
    else:
        require(report.get("counts") == profile["counts"] and report.get("recorded_native") == profile["native"],
                "assembly counts or image pairing differ from the published profile")
    return index


def copy_assembly(source, destination, profile):
    """Copy verified source/client bytes; never reuse object files or a native image."""
    index = verify_assembly(source, profile)
    destination.mkdir()
    for key, directory in TREE_NAMES.items():
        for name, pin in index[key].items():
            target = member(destination / directory, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read_regular(member(source / directory, name), pin))
    for name in ("ASSEMBLED_FILES.json", profile.get("assembly_report_file", "REPORT.json")):
        (destination / name).write_bytes(read_regular(source / name))
    verify_assembly(destination, profile)
    verify_assembly(source, profile)


def copy_selected_assembly(source, destination, profile):
    """Copy a fully assembled profile after independent source/client checks.

    A retained-rank source entry may omit its index. Only its registered final
    110-file index can authorize that omission, and only the new copy receives
    normalized metadata. No object files or build artifacts are copied.
    """
    index = verify_assembly(source, profile, allow_omitted_index=True)
    had_index = (source / "ASSEMBLED_FILES.json").is_file()
    destination.mkdir()
    for key, directory in TREE_NAMES.items():
        for name, pin in index[key].items():
            target = member(destination / directory, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read_regular(member(source / directory, name), pin))
    report_file = profile.get("assembly_report_file", "REPORT.json")
    (destination / report_file).write_bytes(read_regular(member(source, report_file)))
    write_json(destination / "ASSEMBLED_FILES.json", index)
    verify_assembly(destination, profile)
    verify_assembly(source, profile, allow_omitted_index=True)
    return {"source_index_present": had_index, "source_files": 82, "client_files": 28,
            "objects_copied": False, "native_copied": False,
            "all_files_match_registered_profile": True,
            "assembly_report_file": report_file}


class StageError(RuntimeError):
    pass


class StageRunner:
    """Keep complete stdout/stderr and a receipt for success, failure or timeout."""

    def __init__(self, output, report):
        self.output = output
        self.report = report
        (output / "logs").mkdir(exist_ok=True)

    def save(self):
        write_json(self.output / "BUILD.json", self.report)

    def run(self, name, argv, timeout, address_space_bytes=None):
        require(name and all(c.isalnum() or c in "-_" for c in name), "invalid stage name")
        stdout_path = self.output / "logs" / (name + ".stdout")
        stderr_path = self.output / "logs" / (name + ".stderr")
        require(not stdout_path.exists() and not stderr_path.exists(), "stage already exists")
        record = {
            "name": name, "argv": [str(value) for value in argv], "status": "STARTING",
            "timeout_seconds": timeout, "address_space_limit_bytes": address_space_bytes,
            "stdout": stdout_path.relative_to(self.output).as_posix(),
            "stderr": stderr_path.relative_to(self.output).as_posix(), "exit_code": None,
        }
        self.report["stages"].append(record)
        self.save()
        process = None
        started = time.monotonic()
        error = None

        def limits():
            if address_space_bytes is not None:
                resource.setrlimit(resource.RLIMIT_AS, (address_space_bytes, address_space_bytes))

        def stop():
            if process is not None and process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()

        print("Starting " + name, flush=True)
        try:
            with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
                process = subprocess.Popen(record["argv"], cwd=REPOSITORY,
                                           stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                           start_new_session=True, preexec_fn=limits)
                record["status"] = "RUNNING"
                self.save()
                try:
                    code = process.wait(timeout=timeout)
                    record["status"] = "PASS" if code == 0 else "FAIL"
                    if code != 0:
                        error = StageError("stage %s exited %s; see %s" % (name, code, stderr_path))
                except subprocess.TimeoutExpired:
                    record["status"] = "TIMED_OUT"
                    stop()
                    error = StageError("stage %s exceeded %s seconds" % (name, timeout))
                except KeyboardInterrupt:
                    record["status"] = "INTERRUPTED"
                    stop()
                    error = KeyboardInterrupt()
        except Exception as failure:
            stop()
            record["status"] = "LAUNCH_FAILED"
            error = failure
        finally:
            record["elapsed_seconds"] = time.monotonic() - started
            record["exit_code"] = None if process is None else process.poll()
            for path, key in ((stdout_path, "stdout_identity"), (stderr_path, "stderr_identity")):
                if path.exists():
                    record[key] = identity(read_regular(path))
            self.save()
            write_json(self.output / "logs" / (name + ".json"), record)
        if error is not None:
            raise error
        print("Finished " + name, flush=True)
        return record


def verify_cold(cold, profile):
    report = read_json(cold / "build.json")
    require(report.get("status") == "PASS_NATIVE_BUILD_ONLY"
            and report.get("objects_reused") is False
            and report.get("all_inputs_unchanged") is True, "a complete fresh native build is required")
    require(report.get("limits") == profile["limits"], "cold build changed original fourteen limits")
    require(all(report.get(key) == profile["counts"][key]
                for key in ("functions", "blocks", "instructions")),
            "wrong native source counts")
    source_prefix = "tools/current_runtime/source/"
    require(report.get("source_sha256") == profile["after_source82"][source_prefix + "runtime.hepta"]["sha256"]
            and report.get("manifest_sha256") == profile["after_source82"][source_prefix + "manifest.json"]["sha256"],
            "native build report is bound to different source")
    require(report.get("compiler_sha256") == TOOL_IDENTITIES["stack-module-compiler"]["sha256"]
            and report.get("linker_sha256") == TOOL_IDENTITIES["stack-linker-session"]["sha256"],
            "native build report uses a different toolchain")
    require(len(report.get("units", [])) == 64 and len(report.get("processes", [])) == 65,
            "all 64 compiler processes and the linker are required")
    for child in report["processes"]:
        require(child.get("started") is True and child.get("exit_code") == 0
                and child.get("stdout_EOF") is True and child.get("stderr_EOF") is True
                and child.get("stderr_bytes") == 0, "incomplete or failed compiler/linker child")
    require({"bytes": report.get("native_bytes"), "sha256": report.get("native_sha256")}
            == profile["native"], "cold image does not match the published profile endpoint")
    read_regular(cold / "heptatorch", profile["native"])
    for unit in report["units"]:
        name = unit["name"]
        source_pin = profile["after_source82"][source_prefix + "units/" + name + ".hepta"]
        require(unit.get("source_sha256") == source_pin["sha256"], "native unit/source pairing differs")
        read_regular(member(cold, name + ".hepta"), source_pin)
        read_regular(member(cold, name + ".o"), {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]})
    for name, pin in TOOL_IDENTITIES.items():
        read_regular(cold / "toolchain" / name, pin)
    binding_path = PACKAGES / "native_build_binding_r48.py"
    binding = types.ModuleType("heptatorch_native_build_binding")
    binding.__file__ = str(binding_path)
    exec(compile(read_regular(binding_path), str(binding_path), "exec"), binding.__dict__)
    binding.check_unit_binding(cold.parent / "assembly", cold / "heptatorch")
    return report


def record_native_execution(output, report):
    """Keep partial execution truthful even when the cold build fails."""
    path = output / "cold/build.json"
    if not path.exists():
        return
    cold = read_json(path)
    children = cold.get("processes", [])
    compilers = [child for child in children if child.get("name") != "link"]
    linkers = [child for child in children if child.get("name") == "link"]
    for key, processes in (("compiler_executed", compilers), ("linker_executed", linkers)):
        report[key] = (True if any(child.get("started") is True for child in processes)
                       else None if processes else False)
    report["native_build_status"] = cold.get("status")
    report["native_processes_recorded"] = len(children)


def verify_stage_receipts(output, stages):
    """Require each successful manifest entry to match its saved process receipt."""
    require(isinstance(stages, list), "stage process list required")
    for stage in stages:
        require(isinstance(stage, dict), "stage process record required")
        name = stage.get("name")
        require(isinstance(name, str) and name
                and all(character.isalnum() or character in "-_" for character in name),
                "invalid stage process name")
        require(stage.get("status") == "PASS" and type(stage.get("exit_code")) is int
                and stage["exit_code"] == 0, "successful zero-exit stage required")
        saved = read_json(member(output, "logs/" + name + ".json"))
        require(json.dumps(saved, sort_keys=True, allow_nan=False)
                == json.dumps(stage, sort_keys=True, allow_nan=False),
                "stage process receipt differs from build manifest")
        for stream in ("stdout", "stderr"):
            require(stage.get(stream) == "logs/" + name + "." + stream,
                    "stage stream location differs from its process receipt")
            read_regular(member(output, stage[stream]), stage[stream + "_identity"])


def validate_build(output, require_native=True):
    """Validate a saved build before loading its Python client or native image."""
    output = Path(output).absolute()
    report = read_json(output / "BUILD.json")
    require(report.get("schema") == "heptatorch.development-build.v1"
            and report.get("profile") in (MISH_PROFILE, *PROFILE_FILES), "unsupported development build manifest")
    profile = load_profile(report["profile"])
    expected_status = "PASS_NATIVE_BUILD" if require_native else "PASS_SOURCE_ASSEMBLY"
    require(report.get("status") == expected_status
            or (not require_native and report.get("status") == "PASS_NATIVE_BUILD"),
            "development build did not complete successfully")
    require(report.get("assembly") == "assembly", "invalid assembly location")
    index = verify_assembly(output / "assembly", profile)
    require(report.get("files") == index, "build manifest source/client identities differ")
    read_regular(output / "assembly/ASSEMBLED_FILES.json", report["assembly_index"])
    read_regular(member(output / "assembly", profile.get("assembly_report_file", "REPORT.json")),
                 report["assembly_report"])
    verify_stage_receipts(output, report.get("stages", []))
    source_reused = bool(report.get("assembled_source"))
    expected_stages = ([] if source_reused or report.get("base_assembly")
                       else ["current96", "storage", "signed-scalar", "mish"])
    successors = successor_stages(profile)
    if not source_reused:
        expected_stages += [stage["name"] for stage in successors]
    else:
        require(report.get("base_assembly") is None
                and report.get("immutable_assembly_entries_executed") is False
                and report.get("successor_entries_executed") is False,
                "reused final source cannot claim assembly entry execution")
        reused = report.get("source_reuse", {})
        require(type(reused.get("source_index_present")) is bool
                and reused.get("source_files") == 82 and reused.get("client_files") == 28
                and reused.get("objects_copied") is False and reused.get("native_copied") is False
                and reused.get("all_files_match_registered_profile") is True
                and reused.get("assembly_report_file") == profile.get("assembly_report_file", "REPORT.json"),
                "complete independently checked source reuse receipt required")
    expected_stages += ["source-check"] if report.get("source_only") else ["toolchain", "cold64"]
    require([stage.get("name") for stage in report.get("stages", [])] == expected_stages,
            "development build stages are incomplete or out of order")
    if "stages" in profile and not source_reused:
        checked_successors = []
        for position, stage in enumerate(successors):
            path = successor_location(output, successors, position)
            checked_successors.append({"path": path.relative_to(output).as_posix(),
                                       **verify_successor(path, stage)})
        require(report.get("successor_assemblies") == checked_successors,
                "successor stage receipts are incomplete or changed")
    if report.get("source_only"):
        checked = read_json(output / "source-check/build.json", report["source_check_report"])
        require(checked.get("status") == "SOURCE_CHECKED_NATIVE_NOT_RUN"
                and checked.get("all_inputs_unchanged") is True
                and checked.get("limits") == profile["limits"], "source check did not complete")
        require(checked.get("source_sha256")
                == profile["after_source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"],
                "source check is bound to different source")
    if require_native or report.get("status") == "PASS_NATIVE_BUILD":
        require(report.get("compiler_executed") is True and report.get("linker_executed") is True
                and report.get("objects_reused") is False, "native build execution missing")
        require(report.get("native") == {"path": "cold/heptatorch", **profile["native"]},
                "manifest native/client pairing mismatch")
        read_regular(output / "cold/build.json", report["cold_report"])
        verify_cold(output / "cold", profile)
        for name, pin in TOOL_IDENTITIES.items():
            read_regular(output / "toolchain" / name, pin)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True, help="new development build directory")
    parser.add_argument("--source-only", action="store_true", help="assemble and check source without native tools")
    parser.add_argument("--profile", choices=tuple(PROFILE_CHOICES), default=DEFAULT_PROFILE_CHOICE,
                        help="registered pinned endpoint; " + DEFAULT_PROFILE_CHOICE + " is the default")
    reuse = parser.add_mutually_exclusive_group()
    reuse.add_argument("--base-assembly", type=Path,
                       help="reuse exact Mish source/client bytes, then apply the selected successor")
    reuse.add_argument("--assembled-source", type=Path,
                       help="reuse the exact selected final source/client profile; always cold-build objects")
    args = parser.parse_args(argv)
    require(sys.version_info >= (3, 12) and not sys.flags.optimize,
            "use unoptimized CPython 3.12 or newer")
    output = args.output.absolute()
    require(not any(p.is_symlink() for p in (output, *output.parents)), "symlink output refused")
    output.mkdir(parents=True, exist_ok=False)
    selected = PROFILE_CHOICES[args.profile]
    report = {
        "schema": "heptatorch.development-build.v1", "profile": selected, "status": "BUILDING",
        "assembly": "assembly", "source_only": args.source_only,
        "base_assembly": str(args.base_assembly.absolute()) if args.base_assembly else None,
        "assembled_source": str(args.assembled_source.absolute()) if args.assembled_source else None,
        "immutable_assembly_entries_executed": not bool(args.base_assembly or args.assembled_source),
        "successor_entries_executed": not bool(args.assembled_source),
        "compiler_executed": False, "linker_executed": False, "native_executed": False,
        "objects_reused": False, "full_pytorch_rewrite_complete": False, "stages": [],
    }
    runner = StageRunner(output, report)
    runner.save()
    python = [sys.executable, "-I", "-S", "-B"]
    try:
        profile = load_profile(selected)
        successors = successor_stages(profile)
        assembly = output / "assembly"
        (output / "stages").mkdir()
        if args.assembled_source:
            report["source_reuse"] = copy_selected_assembly(args.assembled_source.absolute(), assembly, profile)
            runner.save()
        else:
            mish = output / "stages/mish" if successors else assembly
            if args.base_assembly:
                copy_assembly(args.base_assembly.absolute(), mish, load_profile(MISH_PROFILE))
            else:
                stages = [
                    ("current96", "ordinary_hia_current96_entry_r46_v1/assemble_current.py", 3000, 4 << 30),
                    ("storage", "ordinary_current96_storage_dtypes_r46_v1/apply.py", 1200, 4 << 30),
                    ("signed-scalar", "ordinary_current96_signed_scalar_r46_v1/apply.py", 120, 2 << 30),
                    ("mish", MISH_PACKAGE + "/apply.py", 1200, 4 << 30),
                ]
                previous = None
                for name, entry, timeout, memory in stages:
                    target = mish if name == "mish" else output / "stages" / name
                    command = python + [PACKAGES / entry, "--output", target]
                    if previous is not None:
                        command += ["--base-assembly", previous]
                    runner.run(name, command, timeout, memory)
                    previous = target
            previous = mish
            if "stages" in profile:
                report["successor_assemblies"] = []
            for position, stage in enumerate(successors):
                target = successor_location(output, successors, position)
                runner.run(stage["name"], python + [PACKAGES / stage["entry"], "--base-assembly", previous,
                                                    "--output", target], stage["timeout_seconds"],
                           stage["address_space_limit_bytes"])
                if "stages" in profile:
                    materialize_successor_index(target, stage)
                    report["successor_assemblies"].append({"path": target.relative_to(output).as_posix(),
                                                           **verify_successor(target, stage)})
                    runner.save()
                previous = target
        index = verify_assembly(assembly, profile)
        report.update(files=index,
                      assembly_index=identity(read_regular(assembly / "ASSEMBLED_FILES.json")),
                      assembly_report=identity(read_regular(member(assembly, profile.get("assembly_report_file", "REPORT.json")))))
        runner.save()
        source = assembly / "source82"
        command = python + [source / "tools/current_runtime/build.py",
                            "--manifest", source / "tools/current_runtime/source/manifest.json",
                            "--source-root", source / "tools/current_runtime/source"]
        if args.source_only:
            runner.run("source-check", command + ["--check-only", "--output", output / "source-check"], 120, 4 << 30)
            checked = read_json(output / "source-check/build.json")
            require(checked["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
                    and checked["all_inputs_unchanged"] is True, "source verification failed")
            report["status"] = "PASS_SOURCE_ASSEMBLY"
            report["source_check_report"] = identity(read_regular(output / "source-check/build.json"))
        else:
            runner.run("toolchain", python + [REPOSITORY / RESTORER, "--repository", REPOSITORY,
                                               "--output", output / "toolchain"], 120, 1 << 30)
            report.update(compiler_executed=None, linker_executed=None)
            try:
                runner.run("cold64", command + ["--compiler", output / "toolchain/stack-module-compiler",
                                                "--linker", output / "toolchain/stack-linker-session",
                                                "--output", output / "cold"], 600, 4 << 30)
            finally:
                record_native_execution(output, report)
            verify_cold(output / "cold", profile)
            report.update(status="PASS_NATIVE_BUILD", compiler_executed=True, linker_executed=True,
                          native={"path": "cold/heptatorch", **profile["native"]},
                          cold_report=identity(read_regular(output / "cold/build.json")))
        runner.save()
        validate_build(output, require_native=not args.source_only)
        print(json.dumps({"status": report["status"], "profile": selected,
                          "manifest": str(output / "BUILD.json"), "native": report.get("native")}, sort_keys=True))
        return 0
    except (Exception, KeyboardInterrupt) as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        runner.save()
        print(json.dumps({"status": "FAIL", "error": str(error), "manifest": str(output / "BUILD.json")}),
              file=sys.stderr, flush=True)
        return 130 if isinstance(error, KeyboardInterrupt) else 1


if __name__ == "__main__":
    raise SystemExit(main())
