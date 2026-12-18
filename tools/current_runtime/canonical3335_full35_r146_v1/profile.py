#!/usr/bin/env python3
"""Admit two actual successor builds using a fixed complete source inverse.

Function and unit denominators come from the supplied source proof and an
independent replay of the immutable source partitioner. This reader does not
execute a compiler, native runtime, reference producer, or numerical observer.
"""
import argparse
import ast
from contextlib import contextmanager
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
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
def source_imports(inputs, locked):
    original = importlib.util.spec_from_file_location

    class Loader(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            path = Path(self.path)
            relative = path.relative_to(ROOT).as_posix()
            need(relative in locked, "module is part of the frozen source closure")
            return compile(inputs.bind(path, locked[relative]), str(path), "exec", dont_inherit=True, optimize=0)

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


POLICY_SHA = "caa02f5070294560b05b3a610d52aba5b69ea6b632bad91b84a5ab1d305db769"

def admit_pair(first, second, source_inverse, *, expected_build_sha256, bind=None):
    """Replay original canonical admit_build on both new actual29 cold builds."""
    need(__debug__ and not sys.flags.optimize and callable(source_inverse), "all original source predicates enabled")
    inputs = Inputs(bind)
    inputs.bind(Path(__file__).resolve())
    policy_raw = inputs.bind(HERE / "policy.json", POLICY_SHA)
    p = json.loads(policy_raw)
    need(p["schema"] == "heptatorch.original35.exact3335-canonical-profile.r138.v1"
         and p["functions"] == 3335 and p["units"] == 29, "fixed complete current profile")
    canonical_root = Path(p["canonical_root"])
    paired = canonical_root / "paired"
    directories = [Path(first).resolve(strict=True), Path(second).resolve(strict=True)]
    need(directories == [paired / "native-first", paired / "native-second"]
         and tuple(expected_build_sha256) == tuple(p["builds"][n]["sha256"] for n in ("first", "second")),
         "both exact independent actual compiler receipts")
    locked = pins(inputs)
    for relative, expected in locked.items():
        inputs.bind(ROOT / relative, expected)
    def fixed(path, record):
        raw = inputs.bind(path, record["sha256"])
        need(len(raw) == record["bytes"], "complete pinned byte length")
        return raw
    def whole_definition(raw, name):
        nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(nodes) == 1, "one original complete Python definition")
        n = nodes[0]
        return b"".join(raw.splitlines(keepends=True)[n.lineno - 1:n.end_lineno])
    def inverse(original, actual, proof):
        need(dict(bytes=len(original), sha256=sha(original)) == proof["original"]
             and dict(bytes=len(actual), sha256=sha(actual)) == proof["derived"]
             and proof["whole_original_inverse"] is True, "complete declared source inverse")
        restored = actual
        for row in reversed(proof["edits"]):
            at, before, after = row["offset"], row["before"].encode(), row["after"].encode()
            need(restored[at:at+len(after)] == after, "exact inverse source offset")
            restored = restored[:at] + before + restored[at+len(after):]
        need(restored == original, "all original bytes restored")
    checkout = paired / "checkout"
    qpath = checkout / "tools/current_runtime/qualification.py"
    bpath = checkout / "tools/current_runtime/build.py"
    qraw = fixed(qpath, p["qualification"])
    braw = fixed(bpath, p["builder"])
    oldq = inputs.bind(ROOT / "tools/current_runtime/qualification.py",
                      "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6")
    oldb = inputs.bind(ROOT / "tools/current_runtime/build.py",
                      "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
    qproof = json.loads(fixed(canonical_root / "source/qualification-inverse.json", p["qualification_inverse"]))
    bproof = json.loads(fixed(canonical_root / "source/build-inverse.json", p["builder_inverse"]))
    inverse(oldq, qraw, qproof)
    inverse(oldb, braw, bproof)
    need(len(qproof["edits"]) == 1 and len(bproof["edits"]) == 4
         and whole_definition(oldq, "admit_build") == whole_definition(qraw, "admit_build"),
         "the entire original canonical admit_build function is unchanged")
    reader = load(qpath, "original35_exact3335_original_canonical_reader", inputs, p["qualification"]["sha256"])
    builder = load(bpath, "original35_exact3335_actual_canonical_builder", inputs, p["builder"]["sha256"])
    builds, manifests = [], []
    for directory, digest in zip(directories, expected_build_sha256, strict=True):
        receipt = inputs.bind(directory / "build.json", digest)
        actual = reader.admit_build(directory, inputs.bind, digest)
        need(actual == json.loads(receipt), "original complete canonical admission result")
        for path, entry in actual["inputs"].items():
            raw = inputs.bind(Path(path), entry["sha256"])
            need(len(raw) == entry["bytes"], "whole actual compiler input")
        need(actual["result_executable_executed"] is False and actual["torch_executed"] is False
             and actual["functions"] == actual["complete_core_bodies_matched"] == 3335
             and actual["units_planned"] == len(actual["units"]) == 29
             and len(actual["processes"]) == 30, "complete actual new compiler population")
        builds.append(actual)
        manifests.append(json.loads(fixed(directory / "manifest.json", p["manifest"])))
    source = fixed(directories[0] / "runtime.hepta", p["source"])
    canonical, ancestry = source_inverse(source, inputs.bind)
    need(isinstance(canonical, bytes) and sha(canonical) == CANONICAL
         and ancestry["source_sha256"] == sha(source)
         and ancestry["functions"] == 3335
         and ancestry["whole_actual_to_original800_source_chain_verified"] is True
         and ancestry["numerical_qualification_transferred"] is False, "complete explicit canonical800 source inverse")
    dense = p["dense"]
    dense_root, dense_source = Path(dense["builder"]), Path(dense["dense_source_root"])
    partition_relative = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
    partition_path = dense_root / partition_relative
    for relative, record in dense["builder_pins"].items():
        fixed(dense_root / relative, record)
    need({x.relative_to(dense_root).as_posix() for x in dense_root.rglob("*") if x.is_file()}
         == set(dense["builder_pins"]), "all eight original dense builder source dependencies")
    raw_partition = fixed(partition_path, dense["partition_source"])
    original_partition = fixed(dense_source / "original-partition.py", dense["partition_basis"])
    partition_proof = json.loads(fixed(dense_source / "partition-inverse.json", dense["partition_proof"]))
    restored = raw_partition
    for row in reversed(partition_proof["edits"]):
        at, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[at:at+len(after)] == after, "dense whole-source inverse offset")
        restored = restored[:at]+before+restored[at+len(after):]
    need(restored == original_partition and partition_proof["whole_original_inverse"] is True,
         "the complete original dense-partitioner predecessor is retained")
    partitioner = load(partition_path, "original35_exact3335_dense_partitioner", inputs,
                       dense["partition_source"]["sha256"])
    stem = dense_root / "tools/current_runtime/integrated_is_set_to1317_v1"
    rng = inputs.bind(stem / "rng03.hepta", builder.SUPPORT["rng03"])
    owners = inputs.bind(stem / "owners.hepta", builder.SUPPORT["owners"])
    planned = partitioner.partition(source, rng, owners, p["prefix"])
    need(len(planned) == 29, "the complete independently replayed dense partition")
    for directory, built, manifest in zip(directories, builds, manifests, strict=True):
        need(built["source_sha256"] == p["source"]["sha256"]
             and built["native_sha256"] == p["native"]["sha256"]
             and built["native_bytes"] == p["native"]["bytes"], "same original observed source and native")
        need([name for name, _ in planned] == [r["name"] for r in manifest["units"]]
             == [r["name"] for r in built["units"]], "complete actual compilation order")
        for (name, raw), unit, row in zip(planned, built["units"], manifest["units"], strict=True):
            need(sha(raw) == unit["source_sha256"] == row["sha256"]
                 and unit["object_sha256"] == row["expected_object_sha256"]
                 and inputs.bind(directory / (name+".hepta"), sha(raw)) == raw,
                 "each independently reconstructed module and pre-fixed actual object")
    pair_raw = fixed(paired / "report.json", p["pair"])
    pair = json.loads(pair_raw)
    need(pair["status"] == "PASS_TWO_COLD_BUILDS_AND_ORIGINAL_CANONICAL_ADMISSION"
         and pair["both_original_admit_build_calls_passed"] is True
         and pair["complete_products_identical"] is True and pair["all_inputs_unchanged"] is True,
         "complete actual original cold-run receipt")
    census, comparisons = [], []
    for label, directory in zip(("native-first", "native-second"), directories, strict=True):
        rows = {}
        for path in sorted(directory.rglob("*")):
            need(not path.is_symlink(), "all ordinary independent cold products")
            if path.is_file() and path.name != "build.json":
                raw = inputs.bind(path)
                rows[path.relative_to(directory).as_posix()] = dict(bytes=len(raw), sha256=sha(raw),
                                                                    mode=stat.S_IMODE(path.stat().st_mode))
        need(len(rows) == 94 and rows == pair["builds"][label]["products"],
             "all and only ninety-four source, object, tool, image and stream products")
        census.append(rows)
    need(census[0] == census[1] and builds[0]["units"] == builds[1]["units"],
         "all complete cold product bytes, permissions and ordered object records")
    for name, record in census[0].items():
        left, right = (d / name for d in directories)
        need(inputs.bind(left) == inputs.bind(right)
             and identity(left.stat())[:2] != identity(right.stat())[:2], "independent full cold product copies")
        comparisons.append(dict(name=name, **record, complete_bytes_equal=True, independent_file_identity=True))
    source_proof = dict(schema="heptatorch.successor.complete-source-partition.v1",
        source_sha256=sha(source), functions=3335, units=29,
        partitioner_sha256=dense["partition_source"]["sha256"], module_prefix=p["prefix"],
        source_units=[dict(name=name, bytes=len(raw), sha256=sha(raw)) for name,raw in planned],
        all_unit_sources_reconstructed_byte_exact=True, compiler_executed=False, native_execution_performed=False)
    profile = dict(schema="heptatorch.successor.actual-two-cold-profile.v1",
        build_directory=str(directories[0]), second_build_directory=str(directories[1]),
        build_sha256=expected_build_sha256[0], second_build_sha256=expected_build_sha256[1],
        source_manifest=str(directories[0] / "manifest.json"), manifest_sha256=p["manifest"]["sha256"],
        original_source_manifest=str(checkout / "tools/current_runtime/source/manifest.json"),
        source_sha256=sha(source), native_sha256=p["native"]["sha256"], functions=3335, units=29,
        object_order=[r["name"] for r in builds[0]["units"]],
        object_sha256={r["name"]:r["object_sha256"] for r in builds[0]["units"]},
        source_partition_proof_sha256=sha(encoded(source_proof)), source_inverse_sha256=sha(encoded(ancestry)),
        numerical_qualification_granted=False, historical_native_PASS_transferred=False)
    inputs.recheck()
    return profile, dict(schema="heptatorch.successor.two-cold-admission.v1",
        status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY", profile=profile,
        profile_sha256=sha(encoded(profile)), source_inverse=ancestry, source_partition_proof=source_proof,
        full_byte_comparisons=comparisons, native_tool_processes=60,
        original_generic_build_reader_sha256=sha(oldq),
        entire_original_admit_build_function_sha256=sha(whole_definition(oldq, "admit_build")),
        original_reader_predicates_unchanged=True, both_original_canonical_readers_reexecuted=True,
        original_repo_modules_loaded_from_bound_source=True, inputs=inputs.records, all_inputs_unchanged=True,
        native_execution_performed=False, compiler_executed=False, Torch_executed=False,
        original35_numerically_qualified=False, f64_view_numerically_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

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
