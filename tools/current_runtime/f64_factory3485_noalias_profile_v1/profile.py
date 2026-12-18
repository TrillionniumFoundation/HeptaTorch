#!/usr/bin/env python3
"""Bind final3485 source and both independent cold builds without rewriting receipts."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FUNCTIONS, UNITS, PREFIX = 3485, 30, "hiafactory3485noalias"
COLD_PROFILE = "SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS"
COLD_LOCK_SHA = "2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5"
PARTITION_SHA = "ea264054011184ec4e06df45991c741088588688fcf45509b7756d87444eb496"
RUNNER_SHA = "4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e"
RUNTIME_BINDING_SHA = "b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24"
SOURCE_INTERPRETER_SHA = "1df4d4beda6aa0c3d7757d4a35dbc3dce9d89ddb957f04503160b1145c94b09e"
FROZEN_SHA = "352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok:
        raise ValueError("final3485 actual cold profile: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def physical(info):
    return {name: getattr(info, name) for name in FIELDS}

class Inputs:
    def __init__(self, parent_bind=None):
        self.parent_bind, self.values, self.identities, self.records = parent_bind, {}, {}, {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical absolute input: " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link ordinary file: " + str(path))
        with path.open("rb") as stream:
            need(physical(os.fstat(stream.fileno())) == physical(before), "same opened file")
            raw = stream.read()
            need(physical(os.fstat(stream.fileno())) == physical(before), "stable whole opened file")
        after = path.lstat()
        need(physical(after) == physical(before) and len(raw) == before.st_size, "stable complete input")
        need(expected is None or sha(raw) == expected, "complete expected input SHA256: " + str(path))
        if self.parent_bind is not None:
            need(self.parent_bind(path, expected) == raw, "caller reads the same entire bytes")
        if path in self.values:
            need(self.values[path] == raw and self.identities[path] == physical(after),
                 "input unchanged since first read: " + str(path))
        self.values[path], self.identities[path] = raw, physical(after)
        self.records[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                                       physical_identity=physical(after))
        return raw

    def record(self, path, expected):
        path = Path(path)
        raw = self.bind(path, expected["sha256"])
        need(type(expected["bytes"]) is int and len(raw) == expected["bytes"], "complete record byte count")
        if "mode" in expected:
            need(self.records[str(path)]["mode"] == expected["mode"], "original physical mode")
        identity = expected.get("physical_identity", expected.get("physical"))
        if identity is not None:
            need(identity == self.identities[path], "original physical file identity")
        return raw

    def recheck(self):
        for path, raw in tuple(self.values.items()):
            need(self.bind(path, sha(raw)) == raw, "all complete inputs unchanged")

def load(path, name, inputs, expected):
    path = Path(path)
    raw = inputs.bind(path, expected)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.bind(path, expected) == raw, "whole loaded module unchanged")
    return value

def pins(inputs):
    return parse(inputs.bind(ROOT / "tools/current_runtime/successor_admission/frozen-inputs.json", FROZEN_SHA))

def source_paths():
    return [Path(__file__).resolve(), HERE / "runtime_binding.py", HERE / "source_interpreter.py",
            HERE / "source_partition.py",
            HERE / "basis/source_runner.py", HERE / "basis/build_portable.py",
            HERE / "basis/partition_portable.py", HERE / "basis/rng03.hepta", HERE / "basis/owners.hepta"]

def fixed_sources(inputs):
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "runtime_binding.py", RUNTIME_BINDING_SHA)
    inputs.bind(HERE / "source_interpreter.py", SOURCE_INTERPRETER_SHA)
    partition = load(HERE / "source_partition.py", "final3485_profile_complete_dense_partition",
                     inputs, PARTITION_SHA)
    for relative, digest in partition.PINS.items():
        inputs.bind(HERE / relative, digest)
    inputs.bind(HERE / "basis/source_runner.py", RUNNER_SHA)
    return partition

def backend(inputs, package):
    package = Path(package)
    need(package.is_absolute() and package.resolve(strict=True) == package,
         "the actual fixed cold-consumer package")
    need(re.fullmatch(r"[0-9a-f]{64}", COLD_LOCK_SHA) is not None, "final cold consumer is explicitly fixed")
    lock = parse(inputs.bind(package / "inputs.json", COLD_LOCK_SHA))
    need(lock["profile"] == COLD_PROFILE and type(lock["files"]) is dict
         and {"binding.py", "custody.py", "build.py", "derivation.py"} <= set(lock["files"]),
         "entire fixed final cold-consumer population")
    for name, row in lock["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "ordinary locked consumer path")
        inputs.record(package / relative, row)
    return package, lock

def original_manifest(inputs, directory, native):
    choices = [Path(path) for path, row in native["inputs"].items()
               if Path(path).name == "manifest.json" and row["sha256"] == native["manifest_sha256"]]
    need(len(choices) == 1 and choices[0] != directory / "manifest.json", "one separate actual partition input")
    original = choices[0]
    raw = inputs.bind(original, native["manifest_sha256"])
    need(inputs.bind(directory / "manifest.json", native["manifest_sha256"]) == raw,
         "entire original manifest equals its actual cold copy")
    return original, parse(raw)

def relative_source(root, value):
    relative = Path(value)
    need(not relative.is_absolute() and ".." not in relative.parts, "ordinary complete manifest source path")
    path = root / relative
    need(path.resolve(strict=True) == path, "physical manifest source path")
    return path

def bind_context_records(inputs, value):
    """Bind every complete file record declared by the fixed reader context."""
    count = 0
    if type(value) is dict:
        if {"path", "bytes", "sha256"} <= set(value) and type(value["path"]) is str:
            need(type(value["bytes"]) is int and value["bytes"] >= 0
                 and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None, "whole source-context record")
            inputs.record(Path(value["path"]), value)
            count += 1
        for child in value.values():
            count += bind_context_records(inputs, child)
    elif type(value) is list:
        for child in value:
            count += bind_context_records(inputs, child)
    return count

def tree_paths(root):
    root = Path(root)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
         "actual canonical cold tree")
    names = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            p = Path(directory) / name
            need(not p.is_symlink() and p.is_dir(), "no linked cold directories")
        for name in files:
            p = Path(directory) / name
            info = p.lstat()
            need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "ordinary cold output")
            names.add(p.relative_to(root).as_posix())
    return names

def bind_tree(inputs, root, proof):
    census = proof["whole_cold_census"]
    need(type(census) is dict and tree_paths(root) == set(census), "entire current cold-output population")
    for name, row in census.items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "complete safe cold-census path")
        path = root / relative
        need(row["path"] == str(path), "actual original cold-census location")
        inputs.record(path, row)
    count = bind_context_records(inputs, proof["entire_current_source_context"])
    need(count > 0, "current full source-context file records")
    need(tree_paths(root) == set(census), "entire cold population unchanged")
    return dict(root=str(root), files=sorted(census), source_context_records=count)

def whole_pair_reader(inputs, first, second, top):
    packages = [backend(inputs, row["consumer_package"]) for row in top]
    need(packages[0][0] == packages[1][0]
         and top[0]["source_package"] == top[1]["source_package"],
         "one fixed reader and complete original source package for both independent builds")
    package, lock = packages[0]
    for row in top:
        need(row["consumer_lock_sha256"] == COLD_LOCK_SHA and row["profile"] == COLD_PROFILE,
             "both actual receipts name the exact final cold producer")
    reader = package / "binding.py"
    inputs.record(reader, lock["files"]["binding.py"])
    isolated_package = ROOT / 'tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
    isolated_source_pins = {'basis-binding.py': {'bytes': 25830,
                          'mode': 420,
                          'sha256': '0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a'},
     'basis-custody.py': {'bytes': 10024,
                          'mode': 420,
                          'sha256': 'de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45'},
     'inputs.json': {'bytes': 1094,
                     'mode': 420,
                     'sha256': '11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc'},
     'isolation.py': {'bytes': 48511,
                      'mode': 420,
                      'sha256': '1aa84edc7113695ecada55f56e7d2a8c49f1eb87af0bf452b5e79d6b002886f6'},
     'read_pair.py': {'bytes': 27601,
                      'mode': 420,
                      'sha256': '81b610cf6b94841c6504873cf28ea5955b8ac2d1a1d72bee3eb98bd2777db9b9'},
     'reader-inverse.json': {'bytes': 3176,
                             'mode': 420,
                             'sha256': '2dc300d8e1a5cccc72d20da276dfc5427bb4611c30ae78481a28ed76badf3ba9'}}
    for relative, record in isolated_source_pins.items():
        inputs.record(isolated_package / relative, record)
    isolated_reader = isolated_package / "read_pair.py"
    isolated = load(isolated_reader, "explicit_four_original_reader_processes",
                    inputs, '81b610cf6b94841c6504873cf28ea5955b8ac2d1a1d72bee3eb98bd2777db9b9')
    selector = load(HERE / "source_interpreter.py", "entry3485_original_source_interpreter",
                    inputs, SOURCE_INTERPRETER_SHA)
    source_python, source_interpreter = selector.select(inputs, first, second,
        source=dict(bytes=11598882, sha256=SOURCE), cold_profile=COLD_PROFILE, parse=parse)
    runner = load(HERE / "basis/source_runner.py", "final3485_unchanged_source_process_runner",
                  inputs, RUNNER_SHA)
    output = Path(tempfile.mkdtemp(prefix="heptatorch-final3485-full-pair-")).resolve(strict=True)
    argv = [source_python, "-I", "-S", "-B", str(isolated_reader),
            "--build", str(first), "--second", str(second),
            "--source-package", top[0]["source_package"],
            "--expected-source-report-sha256", top[0]["source_report_sha256"],
            "--expected-successor-report-sha256", top[0]["successor_source_report_sha256"],
            "--expected-second-source-report-sha256", top[1]["source_report_sha256"],
            "--expected-second-successor-report-sha256", top[1]["successor_source_report_sha256"],
            "--expected-lock-sha256", COLD_LOCK_SHA,
            "--expected-reader-lock-sha256", '11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc',
            "--output", str(output / "pair.json")]
    terminal = runner.process(argv, package, output / "process")
    raw = inputs.bind(output / "pair.json")
    result = parse(raw)
    isolated_execution = isolated.verify_execution(output / "pair.json",
        '11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc', bind=inputs.bind)
    need(type(isolated_execution) is dict
         and isolated_execution.get("schema") == "heptatorch.noalias3485.isolated-pair-execution-readback.v2"
         and isolated_execution.get("status") == "PASS_COMPLETE_FOUR_ISOLATED_ORIGINAL_BINDINGS_READBACK_ONLY"
         and isolated_execution.get("original_pair_function_executed") is False
         and isolated_execution.get("binding_reader_reexecuted") is False
         and isolated_execution.get("subprocess_launched") is False
         and isolated_execution.get("permanent_audit_hook_installed") is False
         and isolated_execution["main_pair_result"]["path"] == str(output / "pair.json")
         and isolated_execution["main_pair_result"]["bytes"] == len(raw)
         and isolated_execution["main_pair_result"]["sha256"] == sha(raw),
         "complete source-owned isolated execution readback")
    need(result["profile"] == COLD_PROFILE and result["source"]["sha256"] == SOURCE
         and result["historical_qualification_transferred"] is False
         and result["runtime_qualified"] is False, "actual complete final cold-reader scope")
    for name in ("request.json", "terminal.json", "stdout", "stderr"):
        inputs.bind(output / "process" / name)
    for row in top:
        backend(inputs, row["consumer_package"])
    return result, dict(directory=str(output), report_sha256=sha(raw), report_bytes=len(raw),
                        complete_terminal=terminal, complete_report_retained=True,
                        original_source_interpreter=source_interpreter,
                        isolated_original_reader_execution=isolated_execution,
                        isolated_reader_source_pins=isolated_source_pins,
                        isolated_reader_lock_sha256='11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc',
                        original_pair_function_executed=False), output

def partition_replay(inputs, partition, directories, builds, source):
    planned, complete = partition.reconstruct(source, PREFIX, inputs.bind)
    need(len(planned) == UNITS and complete["complete_core_bodies_matched"] == FUNCTIONS,
         "actual all3485 core bodies and actual dense30 partition")
    originals = []
    for directory, built in zip(directories, builds, strict=True):
        original, manifest = original_manifest(inputs, directory, built)
        originals.append(original)
        need(built["functions"] == built["complete_core_bodies_matched"] == FUNCTIONS
             and built["units_planned"] == len(built["units"]) == len(manifest["units"]) == UNITS
             and len(built["processes"]) == UNITS + 1, "exact actual source, object and native-process populations")
        need(built["source_sha256"] == SOURCE and manifest["runtime"]["functions"] == FUNCTIONS
             and manifest["runtime"]["sha256"] == SOURCE, "entire actual aggregate identity")
        need(inputs.bind(relative_source(original.parent, manifest["runtime"]["path"]), SOURCE) == source
             and inputs.bind(directory / "runtime.hepta", SOURCE) == source
             and inputs.bind(directory.parent / "aggregate.hepta", SOURCE) == source,
             "all original, outer and native aggregate bytes")
        for (name, raw), entry, unit in zip(planned, manifest["units"], built["units"], strict=True):
            need(name == entry["name"] == unit["name"]
                 and sha(raw) == entry["sha256"] == unit["source_sha256"], "all ordered exact partition identities")
            need(inputs.bind(relative_source(original.parent, entry["path"]), sha(raw)) == raw
                 and inputs.bind(directory / (name + ".hepta"), sha(raw)) == raw,
                 "every original and compiled unit reconstructed byte for byte")
    need(builds[0]["units"] == builds[1]["units"], "same ordered complete source/object inventory")
    proof = dict(schema="heptatorch.final3485.actual-dense-source-partition.v1", source_sha256=SOURCE,
        functions=FUNCTIONS, units=UNITS, module_prefix=PREFIX,
        partitioner_sha256=complete["partitioner_sha256"], portable_parser_sha256=complete["parser_sha256"],
        source_units=complete["source_units"], unit_limits=complete["unit_limits"],
        all_unit_sources_reconstructed_byte_exact=True, complete_core_bodies_matched=FUNCTIONS,
        compiler_executed=False, native_execution_performed=False)
    return proof, complete, originals

def physical_inputs(profile, bind):
    """Read actual source roles; this helper alone grants no cold qualification."""
    need(profile["source_sha256"] == SOURCE and profile["functions"] == FUNCTIONS
         and profile["units"] == UNITS, "exact final source layout")
    inputs = Inputs(bind)
    directory = Path(profile["build_directory"])
    built = parse(inputs.bind(directory / "build.json", profile["build_sha256"]))
    original, manifest = original_manifest(inputs, directory, built)
    need(str(original) == profile["original_source_manifest"]
         and built["manifest_sha256"] == profile["manifest_sha256"]
         and [u["name"] for u in manifest["units"]] == profile["object_order"], "actual original physical role map")
    source_path = directory / "runtime.hepta"
    source = inputs.bind(source_path, SOURCE)
    need(len(source) == 11598882 and len(manifest["units"]) == UNITS, "entire actual aggregate and units")
    rows = []
    for unit in manifest["units"]:
        a = relative_source(original.parent, unit["path"])
        b = directory / (unit["name"] + ".hepta")
        need(a != b and inputs.bind(a, unit["sha256"]) == inputs.bind(b, unit["sha256"]),
             "distinct original/compiled sources with equal whole bytes")
        rows.append(dict(name=unit["name"], original_path=str(a), compiled_path=str(b), sha256=unit["sha256"]))
    inputs.recheck()
    return dict(source_path=str(source_path), original_source_manifest=str(original),
                cold_manifest_path=str(directory / "manifest.json"), unit_source_paths=rows)

def admit_pair(first, second, source_inverse, *, expected_build_sha256, bind=None):
    """Accept real native directories and exact original native/build.json hashes."""
    need(__debug__ and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "CPython3.12 with all original assertions enabled")
    need(callable(source_inverse) and len(expected_build_sha256) == 2, "complete source inverse and two actual receipts")
    directories = tuple(Path(p) for p in (first, second))
    need(all(p.is_absolute() and p.resolve(strict=True) == p and p.name == "native" for p in directories),
         "canonical actual inner native directories")
    first, second = directories
    need(first != second and not first.is_relative_to(second) and not second.is_relative_to(first),
         "independent actual cold directories")
    inputs = Inputs(bind)
    partition = fixed_sources(inputs)
    builds = [parse(inputs.bind(p / "build.json", digest))
              for p, digest in zip(directories, expected_build_sha256, strict=True)]
    tops = [p.parent for p in directories]
    outer = [parse(inputs.bind(p / "build.json")) for p in tops]
    for directory, built, row in zip(directories, builds, outer, strict=True):
        need(row["native_build"]["path"] == str(directory / "build.json")
             and parse(inputs.record(directory / "build.json", row["native_build"]))
                 == built, "unchanged entire original native receipt and outer physical binding")
        need(built["source_sha256"] == SOURCE and built["result_executable_executed"] is False
             and built["torch_executed"] is False, "fresh final-source build-only receipt")
    complete_pair, child, child_root = whole_pair_reader(inputs, *tops, outer)
    proofs = [complete_pair["first"], complete_pair["second"]]
    native_pair = complete_pair["complete_original_pair_result"]
    need(native_pair["compared_files"] == 96
         and native_pair["actual_artifacts_compared_byte_for_byte"] is True
         and native_pair["shared_artifact_inodes_rejected"] is True,
         "all96 complete original native artifacts and independent physical identities")
    need(native_pair["native_sha256"] == builds[0]["native_sha256"] == builds[1]["native_sha256"]
         == complete_pair["native_sha256"], "one complete actual image from two cold builds")
    inventories = []
    for directory, top, proof, built in zip(directories, tops, proofs, builds, strict=True):
        need(proof["profile"] == COLD_PROFILE and proof["source"]["sha256"] == SOURCE
             and proof["functions"] == FUNCTIONS and proof["units"] == UNITS
             and proof["native_compile_and_link_processes"] == UNITS + 1,
             "complete actual final cold proof")
        need(proof["build_report"]["path"] == str(top / "build.json"), "actual outer receipt role")
        inputs.record(top / "build.json", proof["build_report"])
        inventories.append(bind_tree(inputs, top, proof))
        for spelling, row in built["inputs"].items():
            inputs.record(Path(spelling), row)
        need(parse(inputs.bind(directory / "build.json")) == built, "actual receipt unchanged after full source reader")
    source = inputs.bind(first / "runtime.hepta", SOURCE)
    canonical, ancestry = source_inverse(source, inputs.bind)
    need(type(canonical) is bytes and sha(canonical) == CANONICAL
         and ancestry["source_sha256"] == SOURCE and ancestry["functions"] == FUNCTIONS
         and ancestry["whole_actual_to_original800_source_chain_verified"] is True
         and ancestry["numerical_qualification_transferred"] is False,
         "complete exact final3485 to canonical800 inverse")
    source_proof, source_report, originals = partition_replay(inputs, partition, directories, builds, source)
    inputs.recheck()
    stable = {path: row for path, row in inputs.records.items() if not Path(path).is_relative_to(child_root)}
    profile = dict(schema="heptatorch.successor.actual-two-cold-profile.v1",
        build_directory=str(first), second_build_directory=str(second),
        build_sha256=expected_build_sha256[0], second_build_sha256=expected_build_sha256[1],
        top_build_directory=str(tops[0]), second_top_build_directory=str(tops[1]),
        top_build_sha256=sha(inputs.bind(tops[0] / "build.json")),
        second_top_build_sha256=sha(inputs.bind(tops[1] / "build.json")),
        source_path=str(first / "runtime.hepta"), native_path=str(first / "heptatorch"),
        source_manifest=str(first / "manifest.json"), original_source_manifest=str(originals[0]),
        second_original_source_manifest=str(originals[1]), manifest_sha256=builds[0]["manifest_sha256"],
        second_manifest_sha256=builds[1]["manifest_sha256"],
        source_sha256=SOURCE, native_sha256=builds[0]["native_sha256"], functions=FUNCTIONS, units=UNITS,
        object_order=[u["name"] for u in builds[0]["units"]],
        object_sha256={u["name"]: u["object_sha256"] for u in builds[0]["units"]},
        source_partition_proof_sha256=sha(encoded(source_proof)), source_inverse_sha256=sha(encoded(ancestry)),
        profile_implementation_sha256=sha(inputs.bind(Path(__file__).resolve())),
        runtime_binding_sha256=RUNTIME_BINDING_SHA,
        cold_consumer_lock_sha256=COLD_LOCK_SHA, cold_profile=COLD_PROFILE,
        complete_cold_tree_inventories=inventories, complete_physical_input_records=stable,
        complete_artifact_binding_sha256=[sha(encoded(p["complete_native_artifact_binding"])) for p in proofs],
        complete_source_context_sha256=[sha(encoded(p["entire_current_source_context"])) for p in proofs],
        numerical_qualification_granted=False, historical_native_PASS_transferred=False,
        original_receipt_bytes_modified=False)
    runtime_reader = load(HERE / "runtime_binding.py", "final3485_actual_runtime_reader_preflight",
                          inputs, RUNTIME_BINDING_SHA)
    _, _, runtime_builds, runtime_proof = runtime_reader.verify(profile, inputs.bind)
    need(runtime_builds == builds, "the current artifact-only entry returns both unchanged original receipts")
    inputs.recheck()
    profile["complete_physical_input_records"] = {
        path: row for path, row in inputs.records.items() if not Path(path).is_relative_to(child_root)}
    report = dict(schema="heptatorch.final3485.actual-two-cold-admission.v1",
        status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY", profile=profile,
        profile_sha256=sha(encoded(profile)), source_inverse=ancestry, source_partition_proof=source_proof,
        complete_dense_partition_report=source_report, complete_original_pair=native_pair,
        complete_final_cold_pair_binding=complete_pair, actual_top_build=outer, actual_native_build=builds,
        complete_artifact_only_runtime_replay=runtime_proof,
        complete_source_reader_child=child, original_source_reader_isolated_from_caller=True,
        native_tool_processes=62, original_reader_predicates_unchanged=True,
        original_generic_build_reader_executed=False, all_inputs_unchanged=True, inputs=inputs.records,
        compiler_executed=False, native_execution_performed=False, Torch_executed=False,
        original35_numerically_qualified=False, f64_view_numerically_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    inputs.recheck()
    return profile, report

def metadata_entry(profile):
    """Return a whole replacement entry with an explicit complete profile value."""
    need(profile["profile_implementation_sha256"] == sha(Path(__file__).read_bytes())
         and profile["runtime_binding_sha256"] == RUNTIME_BINDING_SHA,
         "the actual generating profile and runtime sources")
    return ("def admit_build(directory, bind, expected=None):\n"
            "    path = ROOT / 'tools/current_runtime/f64_factory3485_noalias_profile_v1/runtime_binding.py'\n"
            "    raw = bind(path, " + repr(RUNTIME_BINDING_SHA) + ")\n"
            "    implementation = types.ModuleType('final3485_actual_native_artifact_binding')\n"
            "    implementation.__file__ = str(path)\n"
            "    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), implementation.__dict__)\n"
            "    return implementation.admit_build(directory, bind, expected,\n"
            "        profile=" + repr(profile) + ",\n"
            "        manifest_path=PROFILE_PATH, manifest_raw=PROFILE_BYTES,\n"
            "        source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS)")

def materializer_metadata_replacements(name, after_standard, profile):
    names = {"prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py",
             "recipes_dependencies.py", "recipes_structural.py"}
    need(name in names, "one original metadata module")
    if name != "recipes_core.py":
        return []
    text = after_standard.decode()
    nodes = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "qualification"]
    need(len(nodes) == 1, "one whole original qualification recipe")
    before = ast.get_source_segment(text, nodes[0])
    entry = metadata_entry(profile)
    after = ("def qualification(original, profile):"
             "\n    assert profile['functions'] == 3485 and profile['units'] == len(profile['object_sha256']) == 30\n"
             "    replacements = [\n"
             "        edit('explicit actual source partition manifest',\n"
             "             'PROFILE_PATH = ROOT / \"tools/current_runtime/source/manifest.json\"',\n"
             "             'PROFILE_PATH = Path(' + repr(profile['original_source_manifest']) + ')'),\n"
             "        edit('exact actual native image', 'IMAGE = PROFILE[\"expected_native_sha256\"]',\n"
             "             'IMAGE = ' + repr(profile['native_sha256'])),\n"
             "        edit('complete actual image16 linker',\n"
             "             'LINKER = \"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e\"',\n"
             "             'LINKER = \"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"'),\n"
             "    ]\n"
             "    replacements.append(edit('whole actual final3485 artifact entry',\n"
             "                             function(original, 'admit_build'), " + repr(entry) + "))\n"
             "    return dict(changed_definitions=['admit_build'], injection=False, replacements=replacements)\n")
    return [("whole final3485 qualification backend recipe", before, after)]

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("first", "second", "source-inverse", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256", "expected-source-inverse-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    outer = Inputs()
    inverse_path = args.source_inverse.resolve(strict=True)
    inverse = load(inverse_path, "final3485_whole_canonical_inverse", outer, args.expected_source_inverse_sha256)
    profile, report = admit_pair(args.first, args.second, inverse.verify,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=outer.bind)
    outer.recheck()
    report["source_inverse_implementation"] = dict(path=str(inverse_path), sha256=args.expected_source_inverse_sha256)
    report["complete_caller_inputs"] = outer.records
    args.output.mkdir(parents=True, exist_ok=False)
    for name, value in (("profile.json", profile), ("admission.json", report)):
        path = args.output / name
        raw = encoded(value)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o644)
        need(path.read_bytes() == raw, "complete saved profile/report readback")
    print(json.dumps({key: profile[key] for key in ("source_sha256", "native_sha256", "functions", "units")} |
                     dict(status=report["status"]), sort_keys=True))

if __name__ == "__main__":
    main()

