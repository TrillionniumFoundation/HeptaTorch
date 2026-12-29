#!/usr/bin/env python3
"""Compose the published typed-owner repair onto the fixed R53 joint source."""
import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types


HERE = Path(__file__).absolute().parent
REPOSITORY = HERE.parents[2]
R52 = "tools/current_runtime/half_parameter_r52_v1/"
GUARD = "tools/current_runtime/alpha_block_capacity_source_r47_v1/original/"
BASE_SHA256 = "d8abaf4192fabfabc9da50497ca83111da6ab50c42678039264acc643f303e8b"
STATUS = "PASS_INTEGRATED_TYPED_OWNER_SOURCE_ONLY"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def module(name, path, raw):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def compressed(entry, path, value):
    raw = entry.encode(value)
    packed = gzip.compress(raw, mtime=0)
    entry.write(path, packed)
    need(gzip.decompress(entry.read(path)) == raw, "complete compressed proof readback")
    return {"compressed": pin(packed), "uncompressed": pin(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--base-index", type=Path, default=HERE / "BASE_INDEX.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info >= (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize, "use Python 3.12+ -I -S -B")
    dependency_raw = (HERE / "DEPENDENCIES.json").read_bytes()
    dependencies = json.loads(dependency_raw)
    utility_path = REPOSITORY / R52 / "SOURCE.py"
    utility_raw = utility_path.read_bytes()
    need(pin(utility_raw) == dependencies["files"][R52 + "SOURCE.py"], "fixed original R52 materializer")
    entry = module("_integrated_typed_owner_r52", utility_path, utility_raw)
    need(entry.read(utility_path) == utility_raw, "stable regular materializer input")
    base, index_path, target = (entry.clean(p) for p in (args.base_assembly, args.base_index, args.output))
    need(base.is_dir() and not target.exists() and base != target and base not in target.parents
         and target not in base.parents and REPOSITORY not in target.parents, "fresh separate output")
    target.mkdir(parents=True)
    report = {"schema": "heptatorch.integrated-typed-owner.source.r53.v1", "status": "PREPARING",
              "started_ns": time.time_ns(), "compiler_executed": False, "linker_executed": False,
              "native_executed": False, "runtime_qualified": False, "actual_native": None,
              "actual_cold": None, "full_pytorch_rewrite_complete": False}
    try:
        bound = {REPOSITORY / name: entry.read(REPOSITORY / name) for name in dependencies["files"]}
        need(all(pin(raw) == dependencies["files"][path.relative_to(REPOSITORY).as_posix()]
                 for path, raw in bound.items()), "all original R52 and source-check dependencies")
        bound[HERE / "DEPENDENCIES.json"] = dependency_raw
        bound[HERE / "apply.py"] = entry.read(HERE / "apply.py")
        base_raw = entry.read(HERE / "BASE_INDEX.json")
        index_raw = entry.read(index_path)
        need(index_raw == base_raw and pin(index_raw) == dependencies["base_index"]
             and pin(index_raw)["sha256"] == BASE_SHA256, "frozen joint R53 complete input index")
        bound[HERE / "BASE_INDEX.json"] = base_raw
        bound[index_path] = index_raw
        base_index = entry.parse(index_raw)
        need(base_index["schema"] == "heptatorch.integrated-compat.source110.r53.v1"
             and base_index["status"] == "PASS_INTEGRATED_SOURCE_ONLY"
             and base_index["limits"] == entry.LIMITS and base_index["unit_count"] == 64,
             "qualified joint source with all original limits")
        before = entry.snapshot(base)
        entry.check_external_index(index_raw, before)
        spec, spec_raw, bodies = entry.load_patch()
        need(set(bodies) == {"rankndetach3227_previous_detach", "so_audit_records",
                            "halfclone2806_global_dtype_audit", "dtype_original_object_command"},
             "exact four published R52 HIA functions")
        builder = entry.load_builder(before[entry.BUILDER], base / entry.BUILDER)
        after, function_proof, proof = entry.compose(before, base, builder, spec, bodies)
        manifest = entry.parse(after[entry.MANIFEST])
        manifest["name"] = "integrated_typed_owner_r53_v1"
        after[entry.MANIFEST] = entry.encode(manifest)
        inverse = dict(after)
        inverse[entry.MANIFEST] = before[entry.MANIFEST]
        for owner, old, new in reversed(list(bodies.values())):
            for name in (entry.RUNTIME, owner):
                inverse[name] = entry.replace(inverse[name], new, old)
        for name in entry.NN_PATHS:
            inverse[name] = entry.replace(inverse[name], entry.NN_AFTER, entry.NN_BEFORE)
        need(inverse == before, "full 110-file inverse including original raw manifest")
        candidate = target / "candidate"
        for name, raw in after.items():
            entry.write(candidate / name, raw)

        def source_read(path, expected=None):
            name = path.relative_to(candidate).as_posix()
            need(name in after, "only fully indexed candidate sources")
            raw = entry.read(path)
            need(raw == after[name] and (expected is None or pin(raw)["sha256"] == expected),
                 "complete physical source binding")
            return raw

        runtime, units, summary = builder.check_sources(manifest, candidate / entry.PREFIX, source_read)
        need(runtime == after[entry.RUNTIME] and len(units) == 64, "complete original 64-unit source/import checks")
        physical = []
        for unit, raw, parsed in units:
            name = entry.PREFIX + unit["path"]
            old = builder.parse_source(before[name], unit=True)
            need(parsed["signatures"] == old["signatures"], "complete per-unit declarations unchanged")
            if raw != before[name]:
                physical.append({"name": unit["name"], "path": name, "before": pin(before[name]),
                                 "after": pin(raw), **{key: parsed[key] for key in ("functions", "blocks", "instructions")}})
        guard = module("_integrated_typed_owner_ssa", REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py",
                       bound[REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py"])
        unique = module("_integrated_typed_owner_unique", REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py",
                        bound[REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py"])
        ssa = guard.verify(builder, runtime, units, bound[REPOSITORY / GUARD / "SSA_CHECK.original.py"],
                           bound[REPOSITORY / GUARD / "SSA_PROFILE.json"])
        uniqueness = unique.scan(builder, runtime, units)
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY"
             and uniqueness["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "all native SSA and declaration gates")
        ssa_pin = compressed(entry, target / "SSA_CAPACITY.json.gz", ssa)
        unique_pin = compressed(entry, target / "SSA_UNIQUENESS.json.gz", uniqueness)
        functions_pin = compressed(entry, target / "FUNCTION_PROOF.json.gz", {
            "changed_functions": sorted(bodies), "functions": function_proof,
            "all_four_joint_preimages_identical_to_published_r52": True})
        temporary = target / "source-check-temporary"
        temporary.mkdir()
        entry.tempfile.tempdir = str(temporary)
        process, checked, archive = entry.check_only(candidate, target)
        need(checked["limits"] == base_index["limits"] and checked["units_planned"] == 64,
             "original cold-builder source process retains all fourteen limits")
        final_index = copy.deepcopy(base_index)
        final_index.update(files=entry.index(after), source=manifest["runtime"],
                           parent_index=pin(index_raw), extension="integrated_typed_owner_r53_v1",
                           dependency_index=pin(dependency_raw), actual_native=None, actual_cold=None,
                           runtime_qualified=False, full_pytorch_rewrite_complete=False)
        entry.write(target / "SOURCE_INDEX.json", final_index)
        entry.write(target / "BEFORE_INDEX.json", {"files": entry.index(before), "source_index": pin(index_raw)})
        entry.write(target / "BASE_MANIFEST.json", before[entry.MANIFEST])
        need(entry.snapshot(base) == before and entry.snapshot(candidate) == after,
             "all 110 inputs and outputs unchanged after qualification")
        need(all(entry.read(path) == raw for path, raw in bound.items()), "all recipe dependencies unchanged")
        report.update(status=STATUS, assembly=str(candidate), parent_assembly=str(base),
                      parent_index=pin(index_raw), source_index=pin(entry.read(target / "SOURCE_INDEX.json")),
                      implementation=pin(bound[HERE / "apply.py"]), dependency_index=pin(dependency_raw),
                      patch_spec=pin(spec_raw), source_check_process=process,
                      complete_check_archive=archive["archive"], limits=entry.LIMITS,
                      changed_units=physical, all110_files_rechecked=True, all64_original14_passed=True,
                      all_native_ssa_passed=True, all_declarations_unique=True,
                      maximum_ssa_slot=ssa["maximum_highest_slot"], ssa_proof=ssa_pin,
                      uniqueness_proof=unique_pin, function_proof=functions_pin,
                      all_four_joint_preimages_identical_to_published_r52=True,
                      after_module_summary=summary, **proof)
    except BaseException as error:
        report.update(status="FAIL_INTEGRATED_TYPED_OWNER_SOURCE", error={"type": type(error).__name__,
                      "message": str(error), "traceback": traceback.format_exc()})
    report["finished_ns"] = time.time_ns()
    entry.write(target / "REPORT.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "assembly", "source_index", "error")}, sort_keys=True))
    return 0 if report["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
