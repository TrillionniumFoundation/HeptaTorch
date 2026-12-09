#!/usr/bin/env python3
"""Portable full33 admission for the sealed1009 successor, pin-index version2.

Only expected digest lookup is cached. Every pinned target is still reopened
and verified in full; source admission rereads the entire closure before/after.
No historical absolute build directory supplies current numerical evidence.
"""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
FUNCTIONS = 1009
OBJECTS = 21
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
OLD_PROJECT = "273f5f94e7c2d1f28add4b0cfa6f079a65e8b50e9b688effd684770df7ee6f6c"
CORE972_PROJECT = "b036dbdc143d4cbd0fed69f48a0564dbf0d5e0618fae19acd74166ec9b2e25d6"
OWNER_PROJECT = "e2f1ae3eaecd4df3093b5e0362880325b544f2dccb90256807cf03c649c18724"
LEGACY_INPUTS = "79f72d8c1f4c0c6679bfe990c5ef9e3501f50d11d3d53e8eb2faea1ef6febb03"
OLD_REPOSITORY = "/home/qq/heptatorch-cbbf7222-20261208/development/"
PIN_INDEX_VERSION = 2


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, digest=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical source path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(after), "source changed during complete read")
    need(digest is None or sha(raw) == digest, "complete source identity: " + str(path))
    return raw


def module(path, name, digest=None):
    raw = read(path, digest)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def contract():
    need(not sys.flags.optimize, "source assertions enabled")
    value = json.loads(read(HERE / "target.json"))
    need(value["schema"] == "heptatorch.successor-extensions.target.v2"
         and value["functions"] == FUNCTIONS and value["objects"] == OBJECTS
         and value["pin_index_version"] == PIN_INDEX_VERSION
         and value["source_project"] == "tools/current_runtime/canonical1009_activations/project.py"
         and value["profile_reader"] == "tools/current_runtime/successor_admission/profile.py"
         and value["configuration_physical_admission_completed"] is True
         and value["numerical_qualification_transferred"] is False,
         "explicit source-bound actual1009 configuration")
    for name in ("source_sha256", "native_sha256", "source_project_sha256", "profile_reader_sha256"):
        need(isinstance(value[name], str) and len(value[name]) == 64
             and set(value[name]) <= set("0123456789abcdef"), "exact source/build SHA256 field")
    return value


TARGET = contract()
SOURCE = TARGET["source_sha256"]
IMAGE = TARGET["native_sha256"]


@lru_cache(maxsize=1)
def parent_module():
    return module(RUNTIME / "parameterized_threshold_integration/project.py",
                  "successor_ext_historical938", OLD_PROJECT)


@lru_cache(maxsize=1)
def core():
    locked = contract()
    read(REPOSITORY / locked["source_contract"], locked["source_contract_sha256"])
    return module(REPOSITORY / locked["source_project"], "successor_ext_complete1009",
                  locked["source_project_sha256"])


def component():
    return core()


def original_inputs():
    locked = json.loads(read(HERE / "legacy-inputs.json", LEGACY_INPUTS))
    need(locked["schema"] == "heptatorch.successor-extensions.frozen972-inputs.v1",
         "frozen original972 wrapper input inventory")
    result = {}
    for name, digest in locked["files"].items():
        need(Path(name).name == name, "one original wrapper filename")
        path = RUNTIME / "canonical972_extensions" / name
        result[str(path)] = sha(read(path, digest))
    original = json.loads(read(RUNTIME / "canonical972_extensions/source-contract.json",
                              locked["files"]["source-contract.json"]))
    for old_path, digest in original["inherited_input_inventory"].items():
        need(old_path.startswith(OLD_REPOSITORY), "one declared historical repository prefix")
        relative = old_path[len(OLD_REPOSITORY):]
        parsed = PurePosixPath(relative)
        need(not parsed.is_absolute() and str(parsed) == relative
             and not {".", ".."} & set(parsed.parts), "canonical historical source role")
        path = REPOSITORY / relative
        result[str(path)] = sha(read(path, digest))
    for relative, digest in original["additional_inputs"].items():
        path = REPOSITORY / relative
        result[str(path)] = sha(read(path, digest))
    # The559 old-host physical entities are not mapped into this source closure.
    # Current physical admission rereads both actual builds through the separate
    # successor_admission reader and the complete actual1009-to800 source inverse.
    return result


def input_inventory():
    locked = contract()
    result = dict(parent_module().input_inventory())
    result.update(original_inputs())
    for path, raw in core().verify_inputs().items():
        need(str(path) not in result or result[str(path)] == sha(raw), "consistent current source identity")
        result[str(path)] = sha(read(path, sha(raw)))
    for relative, digest in locked["local_inputs"].items():
        need(Path(relative).name == relative, "explicit successor-local source role")
        path = HERE / relative
        result[str(path)] = sha(read(path, digest))
    for relative, digest in locked["repository_inputs"].items():
        path = REPOSITORY / relative
        result[str(path)] = sha(read(path, digest))
    result[str(HERE / "target.json")] = sha(read(HERE / "target.json"))
    return dict(sorted(result.items()))


@lru_cache(maxsize=1)
def _pin_index():
    """Cache only the immutable expected identities, never file bytes or PASS."""
    return dict(input_inventory())


def pins():
    # Outer coordinators retain their complete fresh closure enumeration.
    return {Path(path).relative_to(RUNTIME).as_posix(): digest
            for path, digest in input_inventory().items() if Path(path).is_relative_to(RUNTIME)}


def pinned(relative):
    parsed = PurePosixPath(relative)
    need(not parsed.is_absolute() and str(parsed) == relative and not {".", ".."} & set(parsed.parts),
         "canonical relative runtime input")
    path = RUNTIME / relative
    digest = _pin_index().get(str(path))
    need(digest is not None, "declared full33 source input: " + relative)
    # Every lookup reopens the actual target, checks its complete SHA and its
    # physical identity. Only expected-digest lookup benefits from the cache.
    return read(path, digest)


def load(relative):
    return parent_module().load(relative)


def project(parent):
    need(sha(parent) == PARENT, "exact fixed858 source required")
    value = core().project(parent)
    need(sha(value) == SOURCE and len(core().bodies(value)) == FUNCTIONS, "complete actual1009 source")
    return value


def owner_parent(parent):
    result = project(parent)
    owner = module(RUNTIME / "half_view_owner_audit/geometry_v2/project.py",
                   "successor_ext_original_owner", OWNER_PROJECT)
    actual = core().bodies(result)
    old933 = parent_module().parent_module().component().project(parent)
    original = core().bodies(old933)[owner.FUNCTION]
    need(sha(original) == owner.OLD_BODY and sha(actual[owner.FUNCTION]) == owner.NEW_BODY,
         "exact original and repaired owner bodies")
    need(result.count(actual[owner.FUNCTION]) == 1, "unique actual1009 owner body")
    intermediate = result.replace(actual[owner.FUNCTION], original, 1)
    proof = module(HERE / "owner_admission.py", "successor_ext_owner_context").verify(intermediate, result)
    need(proof["whole_source_inverse_verified"] and proof["functions"] == FUNCTIONS,
         "complete one-body actual1009 owner inverse")
    return intermediate


def verify(parent, candidate):
    before = input_inventory()
    proof = core().verify(parent, candidate)
    need(proof["source_sha256"] == SOURCE and proof["functions"] == FUNCTIONS
         and proof.get("complete_source_inverse_chain_verified") is True,
         "complete fixed858-to1009 source proof")
    historical = parent_module().project(parent)
    inherited = parent_module().verify(parent, historical)
    need(inherited["functions"] == 938 and inherited["complete_source_inverse_chain_verified"],
         "complete original938 source-only inverse")
    owner = owner_parent(parent)
    result = dict(proof, schema="heptatorch.successor-extensions.source-admission.v2",
        parent_sha256=sha(parent), whole_source_inverse_verified=True,
        actual1009_owner_parent_sha256=sha(owner), inherited938_source_admission=inherited,
        historical938_source_sha256=sha(historical), historical_source_proof_only=True,
        pin_index_version=PIN_INDEX_VERSION, every_pinned_target_reopened_and_hashed=True,
        numerical_qualification_transferred=False, canonical_credit=False, full_pytorch_rewrite_complete=False)
    need(before == input_inventory(), "complete source inputs unchanged during verification")
    return result


def _extend933(source):
    ancestor = module(RUNTIME / "canonical972_integration/project.py", "successor_ext_restore972",
                      CORE972_PROJECT).apply_extension(source)
    parent1007 = core().component("parent")
    parent1006 = parent1007.parent_module()
    candidate = core().apply_extension(parent1007.apply_extension(parent1006.apply_extension(ancestor)))
    need(sha(candidate) == SOURCE and core().recover972(candidate) == ancestor,
         "full extension and inverse of the independently recovered972 ancestor")
    return candidate


def from_half_scalar(source):
    return _extend933(parent_module().parent_module().from_half_scalar(source))


def from_half_rank2(source):
    return _extend933(parent_module().parent_module().from_half_rank2(source))


def from_sign_frac(source):
    return _extend933(parent_module().parent_module().from_sign_frac(source))


def predecessor(parent, name=None):
    return parent_module().predecessor(parent, name)


def unextended_bodies(source):
    return core().bodies(source)


def derivation(name):
    data = json.loads(pinned("successor_extensions/derivations.json"))
    need(name in data["files"], "declared original observer derivation")
    return data["files"][name]


def snapshot_inputs(output, watched):
    directory = Path(output) / "source-input-snapshots"
    directory.mkdir()
    rows = []
    for spelling, digest in sorted(watched.items()):
        raw = read(Path(spelling), digest)
        target = directory / (digest + ".bin")
        if target.exists():
            need(target.read_bytes() == raw, "equal digest means equal full source bytes")
        else:
            target.write_bytes(raw)
        rows.append(dict(path=spelling, bytes=len(raw), sha256=digest, snapshot=str(target.relative_to(output))))
    path = Path(output) / "source-input-snapshots.json"
    path.write_text(json.dumps(rows, sort_keys=True, indent=2) + "\n")
    return dict(items=len(rows), manifest_sha256=sha(path.read_bytes()), all_original_bytes_saved=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--predecessor", choices=("base898", "abs", "activation"))
    args = parser.parse_args()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    if args.predecessor:
        source = predecessor(parent, None if args.predecessor == "base898" else args.predecessor)
        report = dict(status="SOURCE_CHECKED_NATIVE_NOT_RUN", source_sha256=sha(source),
            functions=len(unextended_bodies(source)), native_execution_performed=False,
            explicit_historical_predecessor=True)
        name, prefix = "parameterized-threshold-integration", "thresholdintegration"
    else:
        source, name, prefix = project(parent), TARGET["partition_name"], TARGET["module_prefix"]
        report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    if not args.predecessor:
        stages = load("native_integration/project.py").compose(parent)[1]
        (args.output / "stages").mkdir()
        for label, raw in stages.items():
            (args.output / "stages" / (label + ".hepta")).write_bytes(raw)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", name, "--prefix", prefix,
        "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    need(read(args.parent_source.resolve(strict=True), PARENT) == parent, "fixed858 source unchanged")
    input_inventory()
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}), flush=True)


if __name__ == "__main__":
    main()
