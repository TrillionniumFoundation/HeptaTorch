#!/usr/bin/env python3
"""Retain strictly validated high-rank half named views during row release."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_highrank_release_core", HERE / "apply_native.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
FUNCTION = "unifiedhalf2876_previous_tensor_row_release"
OWNER = core.SOURCE + "/units/scan3920v1_04.hepta"
PREIMAGE = "345f23614b608be6d70478f87cd6d5a22e1790815570f478739c1dc9a8884c11"
BASE_RUNTIME = "fe099c6e51b96269a40fa26d1ad68dbe619ab9f439a1428733db06adae956b5e"
BEFORE = b'''  branch v18 one() corrupt(validate_s)
block previous(previous_s:mutbuf,previous_node:u64)
'''
AFTER = b'''  branch v18 one() highrank_named_scope(validate_s,validate_node)
block highrank_named_scope(named_s:mutbuf,named_node:u64)
  named_ptr:u64 = call(named_s,named_node) {"function":"dptr"}
  named_rank:u64 = call(named_s,named_ptr) {"function":"r43_local_getw_scan3920v1_04"}
  named_four:u64 = const() {"value":4}
  named_high:bool = compare.gt(named_rank,named_four)
  named_origin_offset:u64 = const() {"value":176}
  named_origin_at:u64 = int.add.wrap(named_ptr,named_origin_offset)
  named_origin:u64 = call(named_s,named_origin_at) {"function":"r43_local_getw_scan3920v1_04"}
  named_permute:u64 = const() {"value":112}
  named_transpose:u64 = const() {"value":113}
  named_is_permute:bool = compare.eq(named_origin,named_permute)
  named_is_transpose:bool = compare.eq(named_origin,named_transpose)
  named_origin_valid:bool = bool.or(named_is_permute,named_is_transpose)
  named_scope:bool = bool.and(named_high,named_origin_valid)
  branch named_scope highrank_named_chain(named_s,named_node) corrupt(named_s)
block highrank_named_chain(chain_s:mutbuf,chain_node:u64)
  named_depth:u64 = call(chain_s,chain_node) {"function":"stridedretain60025_chain_depth"}
  named_zero:u64 = const() {"value":0}
  named_valid:bool = compare.gt(named_depth,named_zero)
  branch named_valid one() corrupt(chain_s)
block previous(previous_s:mutbuf,previous_node:u64)
'''


def apply(sources, parsed):
    """Apply one whole-function checked change, also reusable by composition."""
    old = parsed["definitions"][FUNCTION]
    core.need(core.pin(old)["sha256"] == PREIMAGE, "exact row-release function preimage")
    core.need(old.count(BEFORE) == 1, "one legacy validation branch")
    new = old.replace(BEFORE, AFTER, 1)
    core.need(new.count(AFTER) == 1 and new.replace(AFTER, BEFORE, 1) == old,
              "exact whole-function inverse")
    for name in (core.RUNTIME, OWNER):
        core.need(sources[name].count(old) == 1, "one aggregate/owner definition")
        sources[name] = sources[name].replace(old, new, 1)
    return {FUNCTION: {"owner": OWNER, "before": core.pin(old), "after": core.pin(new),
                       "before_fragment": BEFORE.decode(), "after_fragment": AFTER.decode(),
                       "forward_inverse_verified": True}}


def assemble(base, output):
    base, output = base.resolve(strict=True), output.absolute()
    core.need(not output.exists() and base not in output.parents and output not in base.parents,
              "fresh separate output")
    before = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical-client14", 14)):
        before[group] = {p.relative_to(base / group).as_posix(): core.read(p)
                         for p in sorted((base / group).rglob("*")) if p.is_file()}
        core.need(len(before[group]) == count, "complete 110-file assembly")
    source = before["source82"]
    core.need(core.pin(source[core.RUNTIME])["sha256"] == BASE_RUNTIME,
              "exact external complete196 capacity composition")
    builder = core.module("_highrank_release_builder", base / "source82" / core.BUILDER,
                          core.read(base / "source82" / core.BUILDER, core.BUILDER_SHA256))
    manifest = json.loads(source[core.MANIFEST])
    runtime, units, old_summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, core.read)
    parsed = builder.parse_source(runtime)
    core.need(parsed["functions"] == 4456 and len(units) == 64, "full external source population")
    owner = next(unit for entry, raw, unit in units if core.SOURCE + "/" + entry["path"] == OWNER)
    core.need("stridedretain60025_chain_depth" in owner["signatures"], "existing strict validator dependency")
    after = {group: dict(files) for group, files in before.items()}
    changes = apply(after["source82"], parsed)
    changed = builder.parse_source(after["source82"][core.RUNTIME])
    core.need(changed["signatures"] == parsed["signatures"], "all HIA ABIs unchanged")
    core.need(set(changed["definitions"]) == set(parsed["definitions"]), "no new functions")
    core.need(all(changed["definitions"][n] == body for n, body in parsed["definitions"].items()
                  if n != FUNCTION), "all other complete function bodies unchanged")
    manifest = copy.deepcopy(manifest)
    core.need("expected_native_sha256" not in manifest, "no inherited native qualification")
    manifest["name"] = "current102_highrank_half_named_view_release_r50"
    manifest["runtime"].update(sha256=core.pin(after["source82"][core.RUNTIME])["sha256"],
                               **{k: changed[k] for k in ("functions", "blocks", "instructions")})
    for row in manifest["units"]:
        core.need("expected_object_sha256" not in row, "no inherited object qualification")
        row["sha256"] = core.pin(after["source82"][core.SOURCE + "/" + row["path"]])["sha256"]
    after["source82"][core.MANIFEST] = core.encode(manifest)

    def candidate_read(path, expected=None):
        raw = after["source82"][Path(path).relative_to(base / "source82").as_posix()]
        if expected is not None:
            core.need(core.pin(raw)["sha256"] == expected, "candidate input digest")
        return raw

    runtime, units, summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, candidate_read)
    path = HERE.parent / "alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py"
    checker = core.module("_highrank_release_ssa", path, core.read(path, core.DECLARATIONS_SHA256))
    checked = checker.scan(builder, runtime, units)
    core.need(checked["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "complete SSA uniqueness")
    rows = checked["aggregate"] + [r for u in checked["units"] for r in u["functions"]]
    core.need(max(r["unique_names"] for r in rows) <= 2048, "native SSA bound")
    output.mkdir(parents=True)
    index, changed_files = {}, []
    for group, files in after.items():
        index[group] = {}
        for name, raw in files.items():
            path = output / group / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            core.need(core.read(path) == raw, "whole output readback")
            core.need(core.read(base / group / name) == before[group][name], "parent unchanged")
            index[group][name] = {"before": core.pin(before[group][name]), "after": core.pin(raw)}
            if raw != before[group][name]:
                changed_files.append(group + "/" + name)
    report = {"schema": "heptatorch.highrank-half-named-view-release.r50.v1",
              "status": "PASS_STATIC_SOURCE_ONLY", "base": str(base), "output": str(output),
              "base_runtime_sha256": BASE_RUNTIME, "changed_functions": changes,
              "counts": {k: changed[k] for k in ("functions", "blocks", "instructions")},
              "delta": {k: changed[k] - parsed[k] for k in ("functions", "blocks", "instructions")},
              "limits": builder.LIMITS, "maximum_ssa_names": max(r["unique_names"] for r in rows),
              "source_summary": summary, "original_source_summary": old_summary,
              "files": index, "changed_files": changed_files, "client_files_changed": 0,
              "compiler_executed": False, "native_executed": False,
              "full_highrank196_qualification": False, "whole_owner_wire_qualification": False}
    (output / "ASSEMBLY.json").write_bytes(core.encode(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    core.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "use -I -S -B")
    result = assemble(args.base_assembly, args.output)
    print(json.dumps({k: result[k] for k in ("status", "counts", "delta", "changed_files")}))


if __name__ == "__main__":
    main()
