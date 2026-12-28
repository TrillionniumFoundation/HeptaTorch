#!/usr/bin/env python3
"""Connect strictly checked rank-N half leaves to the public descriptor chain."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "tools/current_runtime/source"
RUNTIME = SOURCE + "/runtime.hepta"
MANIFEST = SOURCE + "/manifest.json"
BUILDER = "tools/current_runtime/build.py"
OWNER = SOURCE + "/units/scan3920v1_03.hepta"
FUNCTION = "rankn_descriptor_valid"
BEFORE_SHA256 = "5664b486ff3f4f169589eeab872e8a1ea9f28e2a15107ed69c7a668c852001c6"
BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
DECLARATIONS_SHA256 = "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"
BEFORE = b'''block previous(previous_s:mutbuf,previous_node:u64)
  a5:u64 = call(previous_s,previous_node) {"function":"scanad3845_previous_descriptor_valid"}
  ret(a5)
end
'''
AFTER = b'''block previous(previous_s:mutbuf,previous_node:u64)
  a5:u64 = call(previous_s,previous_node) {"function":"scanad3845_previous_descriptor_valid"}
  h50_old_one:u64 = const() {"value":1}
  h50_old_ok:bool = compare.eq(a5,h50_old_one)
  branch h50_old_ok cast_ad_done(a5) h50_leaf_validate(previous_s,previous_node,a5)
block h50_leaf_validate(h50_vs:mutbuf,h50_vn:u64,h50_old:u64)
  h50_valid:u64 = call(h50_vs,h50_vn) {"function":"u1524_rankn_leaf_descriptor_valid"}
  h50_one:u64 = const() {"value":1}
  h50_ok:bool = compare.eq(h50_valid,h50_one)
  branch h50_ok h50_leaf_select(h50_vs,h50_vn,h50_old) cast_ad_done(h50_old)
block h50_leaf_select(h50_ss:mutbuf,h50_sn:u64,h50_previous:u64)
  h50_p:u64 = call(h50_ss,h50_sn) {"function":"dptr"}
  h50_rank:u64 = call(h50_ss,h50_p) {"function":"getw"}
  h50_dtype_offset:u64 = const() {"value":576}
  h50_dtype_at:u64 = int.add.wrap(h50_p,h50_dtype_offset)
  h50_dtype:u64 = call(h50_ss,h50_dtype_at) {"function":"getw"}
  h50_four:u64 = const() {"value":4}
  h50_five:u64 = const() {"value":5}
  h50_six:u64 = const() {"value":6}
  h50_f16:bool = compare.eq(h50_dtype,h50_five)
  h50_bf16:bool = compare.eq(h50_dtype,h50_six)
  h50_half:bool = bool.or(h50_f16,h50_bf16)
  h50_high:bool = compare.gt(h50_rank,h50_four)
  h50_selected:bool = bool.and(h50_half,h50_high)
  h50_yes:u64 = const() {"value":1}
  h50_result:u64 = select(h50_selected,h50_yes,h50_previous)
  ret(h50_result)
end
'''

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read(path, expected=None):
    path = Path(path)
    need(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)),
         "regular file required: " + str(path))
    raw = path.read_bytes()
    if expected is not None:
        need(pin(raw)["sha256"] == expected, "input digest: " + str(path))
    return raw

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def module(name, path, raw):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def assemble(base, output, nondifferentiable=False):
    base, output = base.resolve(strict=True), output.absolute()
    need(not output.exists() and base not in output.parents and output not in base.parents,
         "fresh separate output required")
    groups = {"source82": 82, "client14": 14, "canonical-client14": 14}
    before = {}
    for group, count in groups.items():
        root = base / group
        files = [p for p in sorted(root.rglob("*")) if p.is_file()]
        need(len(files) == count, "complete assembly membership: " + group)
        before[group] = {p.relative_to(root).as_posix(): read(p) for p in files}
    builder = module("_highrank_half_builder", base / "source82" / BUILDER,
                     read(base / "source82" / BUILDER, BUILDER_SHA256))
    manifest = json.loads(before["source82"][MANIFEST])
    runtime, units, _ = builder.check_sources(manifest, base / "source82" / SOURCE, read)
    parsed = builder.parse_source(runtime)
    need(parsed["functions"] == 4455 and len(units) == 64, "complete HIA population")
    whole_before = parsed["definitions"][FUNCTION]
    need(pin(whole_before)["sha256"] == BEFORE_SHA256, "capacity function preimage")
    need(whole_before.count(BEFORE) == 1, "exact admission tail")
    whole_after = whole_before.replace(BEFORE, AFTER, 1)
    need(whole_after.replace(AFTER, BEFORE, 1) == whole_before, "function inverse")
    after = {group: dict(files) for group, files in before.items()}
    for name in (RUNTIME, OWNER):
        need(after["source82"][name].count(whole_before) == 1, "single whole definition: " + name)
        after["source82"][name] = after["source82"][name].replace(whole_before, whole_after, 1)
    changes = {FUNCTION: {"owner": OWNER, "before": pin(whole_before), "after": pin(whole_after)}}
    if nondifferentiable:
        extension_path = HERE / "nondifferentiable.py"
        extension = module("_highrank_half_nondifferentiable", extension_path, read(extension_path))
        changes.update(extension.apply(after["source82"], parsed, need, pin))
    candidate = builder.parse_source(after["source82"][RUNTIME])
    need(candidate["signatures"] == parsed["signatures"], "unchanged HIA ABI")
    need(set(candidate["definitions"]) == set(parsed["definitions"]), "unchanged functions")
    need(all(candidate["definitions"][n] == body for n, body in parsed["definitions"].items()
             if n not in changes), "all other function bodies unchanged")
    manifest = copy.deepcopy(manifest)
    need("expected_native_sha256" not in manifest, "no inherited executable qualification")
    manifest["name"] = "current98_strict_highrank_half_leaf_r50"
    if nondifferentiable:
        manifest["name"] = "current99_highrank_half_nondifferentiable_r50"
    manifest["runtime"].update(sha256=pin(after["source82"][RUNTIME])["sha256"],
                               **{k: candidate[k] for k in ("functions", "blocks", "instructions")})
    for unit in manifest["units"]:
        need("expected_object_sha256" not in unit, "no inherited object qualification")
        unit["sha256"] = pin(after["source82"][SOURCE + "/" + unit["path"]])["sha256"]
    after["source82"][MANIFEST] = encode(manifest)
    client = module("_highrank_half_client", HERE / "apply.py", read(HERE / "apply.py"))
    for group in ("client14", "canonical-client14"):
        name = "heptatorch/_rankn.py"
        after[group][name] = client.transform(before[group][name])

    def candidate_read(path, expected=None):
        name = Path(path).relative_to(base / "source82").as_posix()
        raw = after["source82"][name]
        if expected is not None:
            need(pin(raw)["sha256"] == expected, "candidate digest")
        return raw
    runtime, units, summary = builder.check_sources(manifest, base / "source82" / SOURCE,
                                                    candidate_read)
    declarations_path = HERE.parent / "alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py"
    declarations = module("_highrank_half_declarations", declarations_path,
                          read(declarations_path, DECLARATIONS_SHA256))
    checked = declarations.scan(builder, runtime, units)
    need(checked["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "complete SSA uniqueness")
    rows = checked["aggregate"] + [row for unit in checked["units"] for row in unit["functions"]]
    need(all(row["unique_names"] <= 2048 for row in rows), "native SSA name limit")
    output.mkdir(parents=True)
    index, changed = {}, []
    for group, files in after.items():
        index[group] = {}
        for name, raw in files.items():
            path = output / group / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            index[group][name] = {"before": pin(before[group][name]), "after": pin(raw)}
            if before[group][name] != raw:
                changed.append(group + "/" + name)
    for group, files in before.items():
        for name, raw in files.items():
            need(read(base / group / name) == raw, "parent assembly unchanged")
    report = {"schema": "heptatorch.strict-highrank-half-leaf.r50.v1",
              "status": "PASS_STATIC_SOURCE_ONLY", "base": str(base), "output": str(output),
              "function": {"name": FUNCTION, "owner": OWNER,
                           "before": pin(whole_before), "after": pin(whole_after)},
              "changed_functions": changes,
              "nondifferentiable_cast_extension": nondifferentiable,
              "counts": {k: candidate[k] for k in ("functions", "blocks", "instructions")},
              "delta": {k: candidate[k] - parsed[k] for k in ("functions", "blocks", "instructions")},
              "unit_count": len(units), "limits": builder.LIMITS,
              "maximum_ssa_names": max(row["unique_names"] for row in rows),
              "source_summary": summary, "changed_files": changed, "files": index,
              "compiler_executed": False, "native_executed": False,
              "original_highrank196_qualification": False}
    (output / "ASSEMBLY.json").write_bytes(encode(report))
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--nondifferentiable-casts", action="store_true")
    args = parser.parse_args()
    report = assemble(args.base_assembly, args.output, args.nondifferentiable_casts)
    print(json.dumps({k: report[k] for k in ("status", "counts", "delta", "changed_files")},
                     sort_keys=True))

if __name__ == "__main__":
    main()

