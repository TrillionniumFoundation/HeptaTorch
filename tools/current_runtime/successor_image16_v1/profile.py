#!/usr/bin/env python3
"""Admit two actual image16 cold builds without changing their original receipts.

This fixed 2831 adapter retains the complete original artifact reader, the
current full outer-build reader and an independent deterministic partition
replay. It does not execute a compiler, Torch, or the tensor runtime.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FUNCTIONS, UNITS, PREFIX = 2831, 54, "hiatypedseed2831"
BINDING_SHA = "eadb38da6aaa3c2fbea5aad1b917f6a616d75ad87c22c13baadd532421988a86"
READER_SHA = "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
PAIR_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PARTITION_SHA = "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
PORTABLE_SHA = "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
RNG_SHA = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
OWNERS_SHA = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"

def need(value, message):
    if not value:
        raise ValueError("image16 successor admission: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)

class Inputs:
    def __init__(self, parent_bind=None):
        self.parent_bind = parent_bind
        self.values = {}
        self.identities = {}
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link input")
        raw = path.read_bytes()
        after = path.lstat()
        need(identity(before) == identity(after) and len(raw) == before.st_size, "stable full input")
        need(expected is None or sha(raw) == expected, "whole expected input SHA256: " + str(path))
        if self.parent_bind is not None:
            need(self.parent_bind(path, expected) == raw, "caller reads the same complete physical bytes")
        if path in self.values:
            need(raw == self.values[path] and identity(after) == self.identities[path],
                 "input remains unchanged after first binding: " + str(path))
        self.values[path] = raw
        self.identities[path] = identity(after)
        self.records[str(path)] = dict(bytes=len(raw), sha256=sha(raw),
                                      mode=stat.S_IMODE(after.st_mode))
        return raw

    def recheck(self):
        for path, raw in tuple(self.values.items()):
            need(self.bind(path, sha(raw)) == raw, "all complete inputs reread")

def load(path, name, inputs, expected):
    raw = inputs.bind(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.bind(path, expected) == raw, "loaded source remains unchanged")
    return module

def readers(inputs):
    binding = load(HERE / "binding2831.py", "image16_whole_2831_outer_binding",
                   inputs, BINDING_SHA)
    base = HERE / "reader-repository"
    reader_path = base / "tools/current_runtime/linker_image16_v1/application_reader.py"
    pair_path = base / "tests/native_extensions_v3/cold_pair.py"
    inputs.bind(pair_path, PAIR_SHA)
    reader = load(reader_path, "image16_unchanged_application_reader", inputs, READER_SHA)
    reader.PROFILES["successor2831"] = dict(binding.PROFILE)
    pair, inverse = reader.reader("successor2831")
    need(inverse["complete_original_source_inverse"] is True
         and inverse["all_original_source_object_request_stream_tool_and_inode_predicates_preserved"] is True,
         "whole original artifact predicate is preserved")
    return binding, reader, pair, inverse

def bind_tree(inputs, top, proof):
    for relative, row in proof["cold_census"].items():
        path = top / relative
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"],
             "complete outer cold-tree census")
    for spelling, row in proof["actual_external_inputs"].items():
        need(len(inputs.bind(Path(spelling), row["sha256"])) == row["bytes"],
             "all fourteen outer producer inputs")
    native = json.loads(inputs.bind(top / "native/build.json"))
    for spelling, row in native["inputs"].items():
        need(len(inputs.bind(Path(spelling), row["sha256"])) == row["bytes"],
             "every original inner compiler and linker input")
    return native

def partition_replay(inputs, top, native, source):
    top_report = json.loads(inputs.bind(top / "build.json"))
    support = Path(top_report["support_root"]) / "tools/current_runtime/integrated_is_set_to1317_v1"
    inputs.bind(support / "build_portable.py", PORTABLE_SHA)
    rng = inputs.bind(support / "rng03.hepta", RNG_SHA)
    owners = inputs.bind(support / "owners.hepta", OWNERS_SHA)
    partitioner = load(support / "partition_portable.py", "image16_original_partition_replay",
                       inputs, PARTITION_SHA)
    planned = partitioner.partition(source, rng, owners, PREFIX)
    parsed = partitioner.build.parse_source(source)
    need(parsed["functions"] == FUNCTIONS and len(planned) == UNITS, "actual complete source census")
    manifest_raw = inputs.bind(top / "native/manifest.json", native["manifest_sha256"])
    manifest = json.loads(manifest_raw)
    originals = [Path(p) for p, row in native["inputs"].items()
                 if Path(p).name == "manifest.json" and row["sha256"] == native["manifest_sha256"]]
    need(len(originals) == 1, "one actual original partition manifest")
    original = originals[0]
    need(inputs.bind(original, native["manifest_sha256"]) == manifest_raw,
         "original manifest and the native producer's copy agree")
    need(len(native["units"]) == len(manifest["units"]) == UNITS, "all actual units")
    rows = []
    for (name, raw), entry, unit in zip(planned, manifest["units"], native["units"], strict=True):
        rel = Path(entry["path"])
        need(not rel.is_absolute() and ".." not in rel.parts, "ordinary manifest unit path")
        need(name == entry["name"] == unit["name"]
             and sha(raw) == entry["sha256"] == unit["source_sha256"], "exact deterministic unit")
        native_source = top / "native" / (name + ".hepta")
        need(inputs.bind(native_source, sha(raw)) == raw
             and inputs.bind(original.parent / rel, sha(raw)) == raw,
             "all compiled and original unit source bytes are independently reconstructed")
        rows.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
    need(inputs.bind(top / "native/runtime.hepta", SOURCE) == source
         and inputs.bind(top / "aggregate.hepta", SOURCE) == source
         and inputs.bind(original.parent / manifest["runtime"]["path"], SOURCE) == source,
         "one complete aggregate at all actual producer source paths")
    proof = dict(schema="heptatorch.successor-image16.complete-source-partition.v1",
        source_sha256=SOURCE, functions=FUNCTIONS, units=UNITS, module_prefix=PREFIX,
        partitioner_sha256=PARTITION_SHA, portable_parser_sha256=PORTABLE_SHA,
        source_units=rows, all_unit_sources_reconstructed_byte_exact=True,
        compiler_executed=False, native_execution_performed=False)
    return proof, manifest, original

def admit_pair(first, second, source_inverse, *, expected_build_sha256, bind=None):
    """Accept real native directories and their original native/build.json SHA256s."""
    need(__debug__ and not sys.flags.optimize, "all original assertions enabled")
    need(callable(source_inverse) and len(expected_build_sha256) == 2, "explicit full source inverse")
    first, second = [Path(p).resolve(strict=True) for p in (first, second)]
    need(first.name == second.name == "native" and first != second
         and not first.is_relative_to(second) and not second.is_relative_to(first),
         "two distinct actual image16 native directories")
    inputs = Inputs(bind)
    inputs.bind(Path(__file__).resolve())
    binding, reader, pair_reader, reader_inverse = readers(inputs)
    tops = (first.parent, second.parent)
    before = [binding.verify_build(top) for top in tops]
    builds = [bind_tree(inputs, top, proof) for top, proof in zip(tops, before, strict=True)]
    for directory, digest, native in zip((first, second), expected_build_sha256, builds, strict=True):
        need(json.loads(inputs.bind(directory / "build.json", digest)) == native,
             "the unchanged actual native producer receipt")
        need(native["source_sha256"] == SOURCE and native["native_sha256"] == IMAGE,
             "same complete actual source and image")
    source = inputs.bind(first / "runtime.hepta", SOURCE)
    canonical, ancestry = source_inverse(source, inputs.bind)
    need(type(canonical) is bytes and sha(canonical) == CANONICAL
         and ancestry["source_sha256"] == SOURCE and ancestry["functions"] == FUNCTIONS
         and ancestry["whole_actual_to_original800_source_chain_verified"] is True
         and ancestry["numerical_qualification_transferred"] is False,
         "exact entire canonical800 source inverse, with no behavioral transfer")
    replayed = [partition_replay(inputs, top, built, source)
                for top, built in zip(tops, builds, strict=True)]
    need(replayed[0][0] == replayed[1][0] and builds[0]["units"] == builds[1]["units"],
         "both independently replayed partition and object inventories agree")
    pair = pair_reader.check(first, second, FUNCTIONS, PREFIX)
    need(pair["status"] == "PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY"
         and pair["compared_files"] == 168 and pair["shared_artifact_inodes_rejected"] is True,
         "all 168 original artifacts are byte-equal independent physical files")
    bounds = [reader.bind(directory, "successor2831") for directory in (first, second)]
    need(all(b["external_inputs_rechecked"] is True for b in bounds), "all inner original inputs")
    after = [binding.verify_build(top) for top in tops]
    need(before == after, "both entire outer cold builds and external inputs remain unchanged")
    partition = replayed[0][0]
    profile = dict(schema="heptatorch.successor.image16-actual-two-cold-profile.v1",
        build_directory=str(first), second_build_directory=str(second),
        build_sha256=expected_build_sha256[0], second_build_sha256=expected_build_sha256[1],
        top_build_directory=str(tops[0]), second_top_build_directory=str(tops[1]),
        top_build_sha256=sha(inputs.bind(tops[0] / "build.json")),
        second_top_build_sha256=sha(inputs.bind(tops[1] / "build.json")),
        source_path=str(first / "runtime.hepta"), top_source_path=str(tops[0] / "aggregate.hepta"),
        source_manifest=str(first / "manifest.json"),
        original_source_manifest=str(replayed[0][2]),
        second_original_source_manifest=str(replayed[1][2]),
        native_path=str(first / "heptatorch"),
        manifest_sha256=builds[0]["manifest_sha256"],
        second_manifest_sha256=builds[1]["manifest_sha256"],
        source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
        object_order=[u["name"] for u in builds[0]["units"]],
        object_sha256={u["name"]:u["object_sha256"] for u in builds[0]["units"]},
        unit_source_paths={u["name"]:str(first/(u["name"]+".hepta")) for u in builds[0]["units"]},
        object_paths={u["name"]:str(first/(u["name"]+".o")) for u in builds[0]["units"]},
        source_partition_proof_sha256=sha(encoded(partition)),
        source_inverse_sha256=sha(encoded(ancestry)),
        numerical_qualification_granted=False, historical_native_PASS_transferred=False,
        original_receipt_bytes_modified=False)
    inputs.recheck()
    report = dict(schema="heptatorch.successor.image16-two-cold-admission.v1",
        status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY",
        profile=profile, profile_sha256=sha(encoded(profile)),
        source_inverse=ancestry, source_partition_proof=partition,
        complete_original_pair=pair, original_artifact_reader_inverse=reader_inverse,
        actual_outer_build_proofs=before, actual_native_artifact_proofs=bounds,
        actual_top_build=[json.loads(inputs.bind(top/"build.json")) for top in tops],
        actual_native_build=builds, native_tool_processes=110,
        actual_outer_processes=6, original_outer_inputs_per_build=14,
        original_reader_predicates_unchanged=True, complete_source_partition_replayed=True,
        all_inputs_unchanged=True, inputs=inputs.records,
        compiler_executed=False, native_execution_performed=False, Torch_executed=False,
        original35_numerically_qualified=False, f64_view_numerically_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return profile, report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("first", "second", "source-inverse", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256", "expected-source-inverse-sha256"):
        parser.add_argument("--"+name, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    outer = Inputs()
    callback_path = args.source_inverse.resolve(strict=True)
    callback = load(callback_path, "image16_explicit_entire_source_inverse", outer,
                    args.expected_source_inverse_sha256)
    profile, report = admit_pair(args.first, args.second, callback.verify,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256),
        bind=outer.bind)
    outer.recheck()
    report["source_inverse_implementation"] = dict(path=str(callback_path),
        sha256=args.expected_source_inverse_sha256)
    report["complete_caller_inputs"] = outer.records
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"profile.json").write_bytes(encoded(profile))
    (args.output/"admission.json").write_bytes(encoded(report))
    print(json.dumps({k:profile[k] for k in ("source_sha256","native_sha256","functions","units")} |
        dict(status=report["status"], actual_native_artifact_pairs=168), sort_keys=True))

if __name__ == "__main__":
    main()
