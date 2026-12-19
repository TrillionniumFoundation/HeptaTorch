#!/usr/bin/env python3
"""Admit two actual successor builds using a fixed complete source inverse.

Function and unit denominators come from the supplied source proof and an
independent replay of the immutable source partitioner. This reader does not
execute a compiler, native runtime, reference producer, or numerical observer.
"""
import argparse
from contextlib import contextmanager
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent.parent / "original35_common3700_profile_v1"
ROOT = HERE.parents[2]
FROZEN_SHA = "352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor admission: " + message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class Inputs:
    def __init__(self, parent_bind=None):
        self.parent_bind = parent_bind
        self.values = {}
        self.identities = {}
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input: " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link input: " + str(path))
        raw = path.read_bytes()
        if self.parent_bind is not None:
            need(self.parent_bind(path, expected) == raw, "caller and physical complete input bytes agree")
        after = path.lstat()
        need(identity(before) == identity(after), "file changed during read")
        need(expected is None or sha(raw) == expected, "complete expected input SHA256: " + str(path))
        if path in self.values:
            need(raw == self.values[path] and identity(after) == self.identities[path], "file changed after first binding")
        self.values[path] = raw
        self.identities[path] = identity(after)
        self.records[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        return raw

    def recheck(self):
        for path, raw in list(self.values.items()):
            need(self.bind(path, sha(raw)) == raw, "all inputs reread unchanged")


def pins(inputs):
    return json.loads(inputs.bind(ROOT / "tools/current_runtime/successor_admission/frozen-inputs.json", FROZEN_SHA))


def load(path, name, inputs, expected):
    raw = inputs.bind(path, expected)
    result = type(sys)(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


@contextmanager
def source_imports(inputs, locked, actual_builder=None):
    original = importlib.util.spec_from_file_location

    class Loader(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            path = Path(self.path)
            relative = path.relative_to(ROOT).as_posix()
            need(relative in locked, "module is part of the frozen source closure")
            raw = inputs.bind(path, locked[relative])
            if actual_builder is not None and relative == "tools/current_runtime/build.py":
                need(sha(raw) == "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
                     and sha(actual_builder) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
                     "complete original and explicitly derived current source checker")
                raw = actual_builder
            return compile(raw, str(path), "exec", dont_inherit=True, optimize=0)

    def source_spec(name, location=None, *args, **kwargs):
        need(location is not None and "loader" not in kwargs, "explicit original source import")
        path = Path(location)
        need(path.is_absolute() and path.is_relative_to(ROOT), "repository source import")
        need(path.relative_to(ROOT).as_posix() in locked, "fixed original module import")
        return original(name, location, *args, loader=Loader(name, str(path)), **kwargs)

    importlib.util.spec_from_file_location = source_spec
    try:
        yield
    finally:
        importlib.util.spec_from_file_location = original


def admit_pair(first, second, source_inverse, *, expected_build_sha256, bind=None):
    """Return one actual profile and its complete two-build physical proof.

source_inverse(source_bytes, bind) returns (canonical800_bytes, proof).
The proof must declare its complete actual source hash, exact function census,
and whole_actual_to_original800_source_chain_verified=True. A caller loading
the callback from a file must pin and bind that implementation beforehand.
"""
    need(not sys.flags.optimize and __debug__, "all frozen source assertions enabled")
    need(callable(source_inverse) and len(expected_build_sha256) == 2,
         "explicit source inverse and both original build receipt identities")
    first, second = [Path(path).resolve(strict=True) for path in (first, second)]
    need(first != second and not first.is_relative_to(second) and not second.is_relative_to(first),
         "two distinct independent build directories")
    inputs = Inputs(bind)
    inputs.bind(Path(__file__).resolve())
    locked = pins(inputs)
    policy_raw = inputs.bind(HERE / "policy.json", 'ac205001773377f7be924d4c3155c69522430e2a67707ce4c2a7e257c210d50a')
    policy = json.loads(policy_raw)
    need(policy["schema"] == "heptatorch.original35.actual3700.full-cold-policy.v1"
         and policy["functions"] == 3700 and policy["units"] == 32
         and policy["products_per_build"] == 103, "exact current full cold policy")
    paired = Path(policy["paired"])
    need((first, second) == (paired / "native-first", paired / "native-second")
         and list(expected_build_sha256) == [row["sha256"] for row in policy["builds"]],
         "both original observed physical cold directories and reports")
    for relative, expected in locked.items():
        inputs.bind(ROOT / relative, expected)
    for name, expected in policy["bridge_files"].items():
        raw = inputs.bind(HERE / name, expected["sha256"])
        need(len(raw) == expected["bytes"], "whole source adapter and original source basis")
    derivation = load(HERE / "derive_profile.py", "full35_complete3700_derivation", inputs,
                      policy["bridge_files"]["derive_profile.py"]["sha256"])
    derivation.verify_all(HERE, inputs.bind, policy_raw)
    bridge = load(HERE / "builder_bridge.py", "full35_actual3700_builder_bridge", inputs,
                  policy["bridge_files"]["builder_bridge.py"]["sha256"])
    checker_raw, checker_inverse = bridge.staged_builder(inputs.bind)
    builds, manifests, builder_proofs = [], [], []
    builder_path = ROOT / "tools/current_runtime/build.py"
    reader_path = ROOT / "tools/current_runtime/unified_cpu/qualify.py"
    with source_imports(inputs, locked, checker_raw):
        original_builder = inputs.bind(builder_path, locked[builder_path.relative_to(ROOT).as_posix()])
        need(original_builder == inputs.bind(HERE / "basis-build.py", bridge.BASIS_BUILD),
             "the immutable original source checker is preserved in full")
        builder = type(sys)("successor_original_builder_with_explicit_actual_capacity")
        builder.__file__ = str(builder_path)
        exec(compile(checker_raw, str(builder_path), "exec", dont_inherit=True, optimize=0), builder.__dict__)
        reader = load(reader_path, "successor_original_build_reader", inputs, locked[reader_path.relative_to(ROOT).as_posix()])
        for directory, digest in zip((first, second), expected_build_sha256, strict=True):
            receipt = inputs.bind(directory / "build.json", digest)
            built, physical = reader.admit_build(ROOT, directory)
            need(built == json.loads(receipt), "unchanged original complete build reader")
            builder_proofs.append(bridge.admit_builder(built, checker_raw, inputs.bind))
            for path, raw in physical.items():
                need(inputs.bind(path, sha(raw)) == raw, "all generic-reader physical inputs bound")
            for path, entry in built["inputs"].items():
                raw = inputs.bind(Path(path), entry["sha256"])
                need(len(raw) == entry["bytes"], "original producer input byte count")
            need(built["result_executable_executed"] is False and built["torch_executed"] is False,
                 "fresh build-only receipts, without inherited numerical execution credit")
            builds.append(built)
            manifests.append(json.loads(inputs.bind(directory / "manifest.json", built["manifest_sha256"])))

    shared_root = HERE / "current-receipt-reader"
    for name, expected in policy["current_reader_files"].items():
        raw = inputs.bind(shared_root / name, expected["sha256"])
        need(len(raw) == expected["bytes"], "all twelve complete current source/resource reader files")
    shared = load(shared_root / "current_pair.py", "full35_complete_actual3700_pair", inputs,
                  policy["current_reader_files"]["current_pair.py"]["sha256"])
    current_pair = shared.admit(Path(policy["resource_root"]),
        expected_policy_sha256=policy["current_reader_files"]["current-policy.json"]["sha256"],
        expected_source_lock_sha256=policy["current_reader_files"]["source-lock.json"]["sha256"],
        bind=inputs.bind)
    need(current_pair["source"] == policy["source"] and current_pair["native"] == policy["native"]
         and current_pair["units_per_build"] == policy["units"]
         and current_pair["products_per_build"] == policy["products_per_build"],
         "the entire real current pair is independently reread")
    for path, expected in current_pair["inputs"].items():
        raw = inputs.bind(Path(path), expected["sha256"])
        need(len(raw) == expected["bytes"], "every full current-source and cold input")
    source = inputs.bind(first / "runtime.hepta", builds[0]["source_sha256"])
    canonical, ancestry = source_inverse(source, inputs.bind)
    need(isinstance(canonical, bytes) and sha(canonical) == CANONICAL,
         "the exact original800 source is physically recovered")
    need(ancestry["source_sha256"] == sha(source)
         and type(ancestry["functions"]) is int
         and ancestry["whole_actual_to_original800_source_chain_verified"] is True
         and ancestry["numerical_qualification_transferred"] is False,
         "explicit complete actual-to-original800 source inverse")
    parsed = builder.parse_source(source)
    need(parsed["functions"] == ancestry["functions"], "entire actual function inventory equals the source proof")
    dense = policy["dense"]
    dense_root = Path(dense["builder"])
    need({path.relative_to(dense_root).as_posix() for path in dense_root.rglob("*") if path.is_file()}
         == set(dense["builder_pins"]), "all eight actual dense builder files without extras")
    for relative, expected in dense["builder_pins"].items():
        raw = inputs.bind(dense_root / relative, expected["sha256"])
        need(len(raw) == expected["bytes"] and stat.S_IMODE((dense_root / relative).lstat().st_mode) == 0o644,
             "complete original dense producer bytes and modes")
    support_root = dense_root / "tools/current_runtime/integrated_is_set_to1317_v1"
    rng = inputs.bind(support_root / "rng03.hepta", builder.SUPPORT["rng03"])
    owners = inputs.bind(support_root / "owners.hepta", builder.SUPPORT["owners"])
    core_names = [entry["name"] for entry in manifests[0]["units"] if entry["name"] not in builder.SUPPORT]
    need(core_names and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*_[0-9]{2}", name) for name in core_names),
         "complete deterministic core partition module names")
    prefix = core_names[0].rsplit("_", 1)[0]
    partition_path = support_root / "partition_portable.py"
    partition_raw = inputs.bind(partition_path, dense["partition_source"]["sha256"])
    dense_source = Path(dense["dense_source_root"])
    basis = inputs.bind(dense_source / "original-partition.py", dense["partition_basis"]["sha256"])
    inverse_raw = inputs.bind(dense_source / "partition-inverse.json", dense["partition_proof"]["sha256"])
    need(len(partition_raw) == dense["partition_source"]["bytes"]
         and len(basis) == dense["partition_basis"]["bytes"]
         and len(inverse_raw) == dense["partition_proof"]["bytes"], "whole dense partition source and inverse")
    partition_inverse = json.loads(inverse_raw)
    restored = partition_raw
    for row in reversed(partition_inverse["edits"]):
        at, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[at:at+len(after)] == after, "exact entire dense partition inverse context")
        restored = restored[:at] + before + restored[at+len(after):]
    need(restored == basis and partition_inverse["whole_original_inverse"] is True,
         "every byte of the original partitioner is recovered")
    partitioner = load(partition_path, "successor_complete_original_dense_partitioner", inputs,
                       dense["partition_source"]["sha256"])
    original_planned = partitioner.partition(source, rng, owners, prefix)
    capacity = load(Path(__file__).resolve().parent.parent / "original35_common3700_profile_v2/capacity_bridge.py",
                    "full35_complete3700_capacity_canonical_json", inputs,
                    "a8bbce809202a52d7bacc9c675deb6844ac4add08b0a1e3c1cc8c152c184a4cd")
    planned, capacity_replay = capacity.replay(source, rng, owners, prefix, dense, inputs.bind)
    original_source_units = []
    for name, raw in original_planned:
        original_parsed_unit = partitioner.build.parse_source(raw, unit=True)
        original_source_units.append(dict(name=name, bytes=len(raw), sha256=sha(raw),
            functions=original_parsed_unit["functions"],
            signatures=len(original_parsed_unit["signatures"]),
            blocks=original_parsed_unit["blocks"],
            instructions=original_parsed_unit["instructions"],
            external_calls=sum(t.decode() in original_parsed_unit["imports"]
                               for t in partitioner.build.CALL.findall(raw))))
    need(capacity_replay["complete_actual_capacity_report"]["original_source_units"] ==
         original_source_units, "all original greedy units independently reproduced")
    source_units = [dict(name=name, bytes=len(raw), sha256=sha(raw)) for name, raw in planned]
    functions, units = ancestry["functions"], len(planned)
    need(functions == policy["functions"] == 3700 and units == policy["units"] == 32
         and prefix == policy["prefix"], "actual function and dense partition census")
    partition_manifest = inputs.bind(paired / "partition/manifest.json", policy["manifest"]["sha256"])
    need(len(partition_manifest) == policy["manifest"]["bytes"]
         and json.loads(partition_manifest) == manifests[0] == manifests[1],
         "the original physical source partition manifest agrees with both original copies")
    need(inputs.bind(paired / "partition/runtime.hepta", sha(source)) == source,
         "the original partition aggregate is read in full")
    for (name, raw), entry in zip(planned, manifests[0]["units"], strict=True):
        need(entry["name"] == name and entry["path"] == "units/" + name + ".hepta",
             "each actual dense partition source path is explicit in the complete original manifest")
        source_path = builder.relative(paired / "partition", entry["path"])
        need(all(built["inputs"].get(str(source_path)) == dict(bytes=len(raw), sha256=sha(raw))
                 for built in builds),
             "both complete original build receipts bind the exact physical partition unit")
        need(inputs.bind(source_path, sha(raw)) == raw,
             "all original physical partition unit files are reconstructed byte exact")
    for built, manifest, directory in zip(builds, manifests, (first, second), strict=True):
        need(built["functions"] == built["complete_core_bodies_matched"] == functions
             and built["units_planned"] == len(built["units"]) == len(manifest["units"]) == units
             and len(built["processes"]) == units + 1,
             "every build denominator equals the independently replayed source partition")
        need(built["source_sha256"] == sha(source)
             and built["native_sha256"] == builds[0]["native_sha256"], "one complete source and ELF for both builds")
        for (name, raw), entry, unit in zip(planned, manifest["units"], built["units"], strict=True):
            need(name == entry["name"] == unit["name"] and sha(raw) == entry["sha256"] == unit["source_sha256"]
                 and inputs.bind(directory / (name + ".hepta"), sha(raw)) == raw,
                 "every complete original partition source is independently reconstructed")
    need(builds[0]["units"] == builds[1]["units"], "ordered complete actual source/object inventories agree")
    names = ["runtime.hepta", "heptatorch"] + [name + suffix for name, _ in planned for suffix in (".hepta", ".o")]
    need(len(names) == len(set(names)) == 2 * units + 2, "complete exact physical output census")
    comparisons = []
    for name in names:
        left, right = first / name, second / name
        raw = inputs.bind(left)
        need(inputs.bind(right) == raw, "all actual output bytes agree: " + name)
        need(identity(left.stat())[:2] != identity(right.stat())[:2], "independently created physical output: " + name)
        comparisons.append(dict(name=name, bytes=len(raw), sha256=sha(raw), complete_bytes_equal=True,
                                 independent_file_identity=True))
    source_proof = dict(schema="heptatorch.successor.complete-source-partition.v1", source_sha256=sha(source),
        functions=functions, units=units, partitioner_sha256=dense["partition_source"]["sha256"],
        module_prefix=prefix, source_units=source_units, all_unit_sources_reconstructed_byte_exact=True,
        compiler_executed=False, native_execution_performed=False)
    profile = dict(schema="heptatorch.successor.actual-two-cold-profile.v1", build_directory=str(first),
        second_build_directory=str(second), build_sha256=expected_build_sha256[0],
        second_build_sha256=expected_build_sha256[1], source_manifest=str(paired / "partition/manifest.json"),
        manifest_sha256=builds[0]["manifest_sha256"], source_sha256=sha(source),
        native_sha256=builds[0]["native_sha256"], functions=functions, units=units,
        object_order=[entry["name"] for entry in builds[0]["units"]],
        object_sha256={entry["name"]: entry["object_sha256"] for entry in builds[0]["units"]},
        source_partition_proof_sha256=sha(encoded(source_proof)), source_inverse_sha256=sha(encoded(ancestry)),
        numerical_qualification_granted=False, historical_native_PASS_transferred=False)
    inputs.recheck()
    return profile, dict(schema="heptatorch.successor.two-cold-admission.v1",
        status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY", profile=profile,
        profile_sha256=sha(encoded(profile)), source_inverse=ancestry, source_partition_proof=source_proof,
        full_byte_comparisons=comparisons, native_tool_processes=2 * (units + 1),
        original_generic_build_reader_sha256=locked[reader_path.relative_to(ROOT).as_posix()],
        original_reader_predicates_unchanged=True, original_repo_modules_loaded_from_bound_source=True,
        original_source_checker_inverse=checker_inverse, actual_image16_producer_proofs=builder_proofs,
        dense_partitioner_inverse=partition_inverse, complete_current_capacity_partition=capacity_replay,
        complete_current_cold_admission=current_pair,
        complete_current_product_comparisons=current_pair["comparison"],
        every_real_build_receipt_returned_unchanged=True, original_source_checks_preserved=True,
        inputs=inputs.records, all_inputs_unchanged=True, native_execution_performed=False,
        compiler_executed=False, Torch_executed=False, original35_numerically_qualified=False,
        f64_view_numerically_qualified=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "source-inverse", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-first-build-sha256", required=True)
    parser.add_argument("--expected-second-build-sha256", required=True)
    parser.add_argument("--expected-source-inverse-sha256", required=True)
    args = parser.parse_args()
    inputs = Inputs()
    callback_path = args.source_inverse.resolve(strict=True)
    callback = load(callback_path, "successor_explicit_source_inverse", inputs, args.expected_source_inverse_sha256)
    profile, report = admit_pair(args.first, args.second, callback.verify,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256), bind=inputs.bind)
    inputs.recheck()
    report["source_inverse_implementation"] = dict(path=str(callback_path), sha256=args.expected_source_inverse_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "profile.json").write_bytes(encoded(profile))
    (args.output / "admission.json").write_bytes(encoded(report))
    print(json.dumps({"status": report["status"], **{key:profile[key] for key in
        ("source_sha256", "native_sha256", "functions", "units")}}, sort_keys=True))


if __name__ == "__main__":
    main()
