#!/usr/bin/env python3
"""Admit the full33 run's two fresh complete1009 cold builds.

The common reader reconstructs every original partition unit, verifies both
physical producer/process receipts, and reverses the actual source to800.
This reader also compares every aggregate/unit/object/ELF byte with the actual
configuration pair and retains the exact second-build expected pins.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name, expected=None):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "single-link physical reader source")
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "entire frozen reader identity")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run(first, second, output):
    need(not sys.flags.optimize, "all source and physical reader assertions enabled")
    p = load(HERE / "project.py", "successor_extensions_fresh_cold_project")
    watched = p.input_inventory()
    target = p.contract()
    reader = load(ROOT / target["profile_reader"], "successor_extensions_fresh_cold_reader",
                  target["profile_reader_sha256"])
    inputs = reader.Inputs()
    for spelling, digest in watched.items():
        inputs.bind(Path(spelling), digest)
    first, second = [Path(path).resolve(strict=True) for path in (first, second)]
    configured = target["configuration_profile"]
    config_dirs = [Path(configured[key]).resolve(strict=True)
                   for key in ("build_directory", "second_build_directory")]
    directories = [first, second, *config_dirs]
    need(len(set(directories)) == 4
         and all(not a.is_relative_to(b) for a in directories for b in directories if a != b),
         "the two full33 cold outputs are independent of both actual configuration builds")
    digests = [sha(inputs.bind(directory / "build.json")) for directory in (first, second)]
    profile, admission = reader.admit_pair(first, second, p.core().verify_source,
        expected_build_sha256=tuple(digests), bind=inputs.bind)
    need(admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and profile["source_sha256"] == p.SOURCE and profile["native_sha256"] == p.IMAGE
         and profile["functions"] == 1009 and profile["units"] == 21
         and profile["object_order"] == target["object_order"]
         and profile["object_sha256"] == target["object_sha256"]
         and admission["native_tool_processes"] == 44,
         "all real1009/21/44 source/object/ELF and process identities")
    manifests = [json.loads(inputs.bind(directory / "manifest.json")) for directory in (first, second)]
    expected = json.loads(json.dumps(target["source_manifest"]))
    for unit in expected["units"]:
        unit["expected_object_sha256"] = target["object_sha256"][unit["name"]]
    expected["expected_native_sha256"] = p.IMAGE
    need(manifests == [target["source_manifest"], expected],
         "the exact unpinned first source partition and all second-build source/object/ELF expected pins")
    need(admission["source_partition_proof"]["module_prefix"] == target["module_prefix"]
         and admission["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
         "current source-derived complete partition and original800 source inverse")
    # Re-open the configuration receipts and all44 complete physical entities.
    # Neither a current pathname nor a prior PASS substitutes for these bytes.
    for directory, key in zip(config_dirs, ("build_sha256", "second_build_sha256"), strict=True):
        inputs.bind(directory / "build.json", configured[key])
    names = ["runtime.hepta", "heptatorch"] + [
        name + suffix for name in profile["object_order"] for suffix in (".hepta", ".o")]
    need(len(names) == len(set(names)) == 44, "all aggregate/ELF/unit source/object entities")
    comparisons = []
    for name in names:
        paths = [directory / name for directory in directories]
        raw = inputs.bind(paths[0])
        need(all(inputs.bind(path) == raw for path in paths[1:]),
             "whole physical bytes equal across fresh and configuration builds: " + name)
        identities = {(path.stat().st_dev, path.stat().st_ino) for path in paths}
        need(len(identities) == 4, "four distinct physical files: " + name)
        comparisons.append(dict(name=name, bytes=len(raw), sha256=sha(raw), complete_bytes_equal=True,
            independent_file_identity=True, compared_builds=4, configuration_builds=2))
    need(watched == p.input_inventory(), "entire current source closure unchanged after physical admission")
    inputs.recheck()
    report = dict(schema="heptatorch.successor-extensions.two-cold.v2",
        status="PASS_TWO_FRESH_EXTENSION_COLD_BUILDS", source_sha256=p.SOURCE, native_sha256=p.IMAGE,
        functions=1009, units=21, native_tool_processes=44,
        first_build_sha256=digests[0], second_build_sha256=digests[1],
        first_directory=str(first), second_directory=str(second),
        configuration_directories=[str(path) for path in config_dirs],
        actual_profile=profile, complete_current_two_cold_admission=admission,
        full_byte_comparisons=comparisons, inputs=inputs.records,
        all_inputs_unchanged=True, objects_reused=False, numerical_qualification_transferred=False,
        earlier_lost_execution_reports_reconstructed=False,
        native_runtime_executed_by_this_reader=False, Torch_executed=False,
        compiler_executed_by_this_reader=False, full_pytorch_rewrite_complete=False)
    with Path(output).open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return report
