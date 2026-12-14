#!/usr/bin/env python3
"""Bind all locally available 1434 original35 inputs without granting full PASS.

The fixed206 original source files are recovered from existing local git
objects. Actual cold receipts, their physical input closures, every complete
source composition edge, and all seven original-domain projection groups are
checked. The remote predecessor1786/reference12570 closure and numerical
original35/F64 execution remain explicit outstanding obligations.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_COMMIT = "d7130c5ac6125795066b4fd254a46753043026fa"
INVENTORY = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
CONSTRUCTOR = "tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
BUILD_BINDER = "e28e7c84fd68dcb32f940198a4ae8915736747a8e2cd749bb54b57ccc6ed009b"
SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
IMAGE = "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SOURCE_HELPERS = {
    "tools/current_runtime/source/runtime.hepta": CANONICAL,
    "tools/current_runtime/source/units/owners.hepta": "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86",
    "tools/current_runtime/build.py": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",
    "tools/current_runtime/partition.py": None,
    "tools/current_runtime/canonical933_admission/command_routes.py": "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
    "tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta": "3e1e9874407af28920fce076660aa1159f0702fd66959d72e0fa717a3e0f070f",
}
METADATA = ("prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py", "recipes_structural.py", "recipes_dependencies.py", "original-inputs.json")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("rankn1434 local inputs: " + message)


def loaded(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path)
        before = path.lstat()
        need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
             "ordinary canonical physical input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source read")
        need(expected is None or sha(raw) == expected, "complete physical input identity: " + str(path))
        row = dict(sha256=sha(raw), bytes=len(raw), mode=before.st_mode & 0o777, identity=list(identity(before)))
        need(self.records.setdefault(str(path), row) == row, "physical input unchanged since first read")
        return raw

    def recheck(self):
        for spelling, row in list(self.records.items()):
            self.bind(Path(spelling), row["sha256"])


def git_bytes(repository, revision, relative):
    # This stage uses only already available objects; it must not fetch a
    # missing historical blob while claiming a local input inventory.
    environment = dict(os.environ, GIT_NO_LAZY_FETCH="1")
    process = subprocess.run(["git", "--no-replace-objects", "show", revision + ":" + relative],
                             cwd=repository, env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    need(process.returncode == 0, "existing local git object required: " + revision + ":" + relative)
    return process.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=HERE.parents[2])
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--first-build", type=Path, required=True)
    parser.add_argument("--second-build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "unoptimized isolated Python -I -S -B")
    repository, metadata, first, second = [p.resolve(strict=True) for p in
                                        (args.repository, args.metadata, args.first_build, args.second_build)]
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh local source evidence directory")
    need(first != second, "distinct physical cold build directories")
    inputs = Inputs()
    verify_path = HERE / "verify.py"
    verifier = loaded(verify_path, inputs.bind(verify_path), "original35_verified_local_adapter")
    adapter = verifier.verify(inputs.bind)
    chain_path = HERE / "source_chain.py"
    chain = loaded(chain_path, inputs.bind(chain_path), "original35_local_complete_source_chain")
    source, source_proof = chain.compose(repository, inputs.bind)
    binder_path = repository / "tests/rankn_index_select/build_binding.py"
    binder = loaded(binder_path, inputs.bind(binder_path, BUILD_BINDER), "original35_local_exact_cold_binder")
    builds, bindings = [], []
    for root in (first, second):
        built = json.loads(inputs.bind(root / "build.json"))
        binding = binder.bind_build(root / "build.json", root / "heptatorch")
        need((binding["source_sha256"], binding["native_sha256"], binding["functions"], binding["objects"])
             == (SOURCE, IMAGE, 1434, 27), "fixed actual complete cold build subject")
        for spelling, row in built["inputs"].items():
            need(len(inputs.bind(Path(spelling), row["sha256"])) == row["bytes"], "every actual cold producer input")
        for path in root.rglob("*"):
            if path.is_file():
                need(not path.is_symlink(), "cold output files are ordinary physical files")
                inputs.bind(path.resolve(strict=True))
        need(inputs.bind(root / "runtime.hepta", SOURCE) == source, "complete compiled runtime equals current source composition")
        builds.append(built)
        bindings.append(binding)
    need(builds[0]["units"] == builds[1]["units"], "same complete ordered cold source/object identities")
    comparisons = []
    names = ["runtime.hepta", "manifest.json", "heptatorch"] + [row["name"] + suffix for row in builds[0]["units"] for suffix in (".hepta", ".o")]
    for name in names:
        a, b = first / name, second / name
        raw = inputs.bind(a)
        need(inputs.bind(b) == raw and (a.stat().st_dev, a.stat().st_ino) != (b.stat().st_dev, b.stat().st_ino),
             "independent complete identical cold outputs: " + name)
        comparisons.append(dict(name=name, bytes=len(raw), sha256=sha(raw), independent_file_identity=True))
    inventory_raw = inputs.bind(metadata / "original-inputs.json", INVENTORY)
    inventory = json.loads(inventory_raw)
    need(inventory["original_commit"] == ORIGINAL_COMMIT and len(inventory["original_files"]) == 205
         and inventory["original_group_count"] == 35 and inventory["original_case_count"] == 16365,
         "fixed full original source inventory and case denominators")
    fixed = dict(inventory["original_files"])
    need(CONSTRUCTOR not in fixed, "constructor is the separately declared206th original")
    fixed[CONSTRUCTOR] = CONSTRUCTOR_SHA
    originals = {}
    for relative, expected in fixed.items():
        raw = git_bytes(repository, ORIGINAL_COMMIT, relative)
        need(sha(raw) == expected, "complete frozen original git source: " + relative)
        originals[relative] = raw
    output.mkdir(parents=True)
    for relative, raw in originals.items():
        destination = output / "original" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        need(destination.stat().st_nlink == 1, "unique complete original source materialization")
        inputs.bind(destination, fixed[relative])
    for name in METADATA:
        raw = inputs.bind(metadata / name)
        destination = output / "metadata" / name
        destination.parent.mkdir(exist_ok=True)
        destination.write_bytes(raw)
        inputs.bind(destination, sha(raw))
    original_plan_path = output / "metadata/prepare.py"
    original_plan = loaded(original_plan_path, inputs.bind(original_plan_path), "original35_local_fixed_source_inventory")
    checked, checked_inventory = original_plan.originals(output / "original")
    need(checked == {key: value for key, value in originals.items() if key != CONSTRUCTOR}
         and checked_inventory == inventory, "unchanged original205 reader actually admitted every materialized input")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repository).decode().strip()
    helper_repo = output / "source-helper-repository"
    helper_records = {}
    for relative, expected in SOURCE_HELPERS.items():
        raw = git_bytes(repository, revision, relative)
        need(expected is None or sha(raw) == expected, "fixed historical scope helper source")
        destination = helper_repo / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        inputs.bind(destination, expected)
        helper_records[relative] = dict(revision=revision, sha256=sha(raw), bytes=len(raw))
    scope_path = HERE / "scope.py"
    scope = loaded(scope_path, inputs.bind(scope_path), "original35_local_1434_source_scope")
    canonical = inputs.bind(helper_repo / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    partition_path = helper_repo / "tools/current_runtime/partition.py"
    partition = loaded(partition_path, inputs.bind(partition_path), "original35_local_original_partitioner")
    partitioned = partition.partition(source, inputs.bind(first / "rng03.hepta"),
                                      inputs.bind(first / "owners.hepta"), "rankn_index_select1434")
    need(len(partitioned) == 27, "independent original partitioner reconstructs all27 actual source units")
    partition_rows = []
    for (name, raw), row in zip(partitioned, builds[0]["units"], strict=True):
        need(row["name"] == name and row["source_sha256"] == sha(raw)
             and inputs.bind(first / (name + ".hepta"), sha(raw)) == raw,
             "independently reconstructed actual whole partition source")
        partition_rows.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
    scopes = {}
    for name in ("command_chain", "route_map", "resource_map", "parameter_command", "constructor_map", "fe_source", "original_owner_unit"):
        function = getattr(scope, name)
        if name in ("command_chain", "parameter_command"):
            _, proof = function(source, helper_repo, inputs.bind)
        elif name == "original_owner_unit":
            _, proof = function(inputs.bind(first / "owners.hepta"),
                                inputs.bind(helper_repo / "tools/current_runtime/source/units/owners.hepta"),
                                source, helper_repo, inputs.bind)
        else:
            _, proof = function(source, canonical, helper_repo, inputs.bind)
        scopes[name] = proof
    recomposed, repeated_source = chain.compose(repository, inputs.bind)
    need(recomposed == source and repeated_source == source_proof, "complete source graph unchanged after local checks")
    need(verifier.verify(inputs.bind) == adapter, "all exact adapter source bytes unchanged")
    for root, prior in zip((first, second), bindings, strict=True):
        need(binder.bind_build(root / "build.json", root / "heptatorch") == prior, "complete cold output binding unchanged")
    inputs.recheck()
    report = dict(schema="heptatorch.rankn1434-original35.local-input-readiness.v1",
        status="PASS_LOCAL_INPUTS_ONLY", source_sha256=SOURCE, native_sha256=IMAGE,
        functions=1434, units=27, adapter=adapter, complete_source_graph=source_proof,
        cold_build_bindings=bindings, independent_cold_comparisons=comparisons,
        original_commit=ORIGINAL_COMMIT, original_files=206, original_originals_reader_executed=True,
        materialized_originals={relative: dict(sha256=sha(raw), bytes=len(raw)) for relative, raw in originals.items()},
        scope_helpers=helper_records, original_domain_source_predicates=scopes,
        original_partitioner_reexecuted=True, complete_source_partitions=partition_rows,
        original35_groups=35, original35_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        required_predecessor_physical_inputs=1786, required_unique_reference_files=12570,
        outstanding=["Rebind the complete fixed1247 predecessor1786 physical input closure and its original800 source inverse.",
                     "Create and admit the complete unique12570-file reference preparation and all206 final observer derivations.",
                     "Replay original full build predicates, all33 source gates, and the unchanged F64/original35 controllers on1434.",
                     "Read live remote controller and oracle-lock state before starting any new numerical run."],
        full_preparation_performed=False, original800_admission_granted=False,
        original35_qualified=False, F64_qualified=False, native_executed_here=False,
        numerical_qualification_transferred=False, all_inputs_unchanged=True, inputs=inputs.records)
    (output / "local-input-readiness.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256", "original_files", "functions", "units", "original35_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
