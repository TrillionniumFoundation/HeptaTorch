#!/usr/bin/env python3
"""Compose the frozen cb5f1b7e high196 source with the exact fb1b capacity base."""
import argparse
import ast
import copy
import difflib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_external_half_core", HERE / "apply_native.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
COMMIT = "cb5f1b7e80a60e1dc535910fb71bdd9f6c16bc93"
BASE_RUNTIME = "68a8d603e39d8cfd348ae33c17b3991d7eefbdefd2c8f41dbe01561c9f5ba19f"
SPECS = {
    "INNER_SPEC.json": (401019, "1df34eedd70f005145c83efc9670738cd80d0de1e4f5e378489f3f4fa5e2bffa"),
    "OUTER_SPEC.json": (663551, "64dbc0e391d35a73bd056e33f31db5517f1a2327c7c0238e6a9e63c7827bcd6f"),
    "CLIENT_SPEC.json": (716279, "c1f3f27a1d118b077627da02bcb78fcff0f58bb1f9d44324c7b9d26edc7645ab"),
}
CAPACITY_FUNCTIONS = {
    "rankn_cast_ad_header_r46_v1": "810001fba6b810a8ef726b7eac41b249c6361631e9feb58aaf4452f92119a972",
    "normalization_cast_backward_r46_v1": "625cf08c4a5514d9fb2c7696924a9c06bb1c1f9e51c88d0da2a6154a6505930e",
    "native_f32_nograd_fill_admit_v1": "49ede0695b378be4b8278a0e089ee30cde1a7fc8d358d4da5eb39fc54e4a8541",
    "f32_grad_fill_previous_tensor_v1": "6f09ee8daa45e066ae31f795b0350d34ca6c7dfb3a8d2df3f43e9e5130fe8701",
    "backward_command": "37e0af221b1e1f07bb46727e6e62b2384c812daea0d89f3bb03d45057fc15c48",
}


def identity(row):
    return {key: row[key] for key in ("bytes", "sha256")}


def replace_once(raw, before, after):
    core.need(raw.count(before) == 1, "one exact edit preimage")
    updated = raw.replace(before, after, 1)
    core.need(updated.count(after) == 1 and updated.replace(after, before, 1) == raw,
              "exact reversible edit")
    return updated


def compose(base, spec_directory, output):
    base = base.resolve(strict=True)
    spec_directory = spec_directory.resolve(strict=True)
    output = output.absolute()
    core.need(not output.exists() and base not in output.parents and output not in base.parents,
              "fresh separate output")
    source_specs = {}
    spec_pins = {}
    for name, (size, digest) in SPECS.items():
        raw = core.read(spec_directory / name, digest)
        core.need(len(raw) == size, "exact external specification size")
        source_specs[name] = json.loads(raw)
        spec_pins[name] = core.pin(raw)
    inner, outer, clients = (source_specs[n] for n in SPECS)
    core.need(inner["parent_source_index"] == outer["parent_source_index"] == clients["parent_source_index"],
              "one external parent")
    core.need(not set(inner["functions"]) & set(outer["functions"]), "disjoint external layers")
    functions = {**inner["functions"], **outer["functions"]}
    fresh = inner["new_functions"]
    core.need(len(functions) == 35 and len(fresh) == 1 and not outer["new_functions"], "35 plus one")
    before = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical-client14", 14)):
        before[group] = {p.relative_to(base / group).as_posix(): core.read(p)
                         for p in sorted((base / group).rglob("*")) if p.is_file()}
        core.need(len(before[group]) == count, "complete original assembly")
    core.need(core.pin(before["source82"][core.RUNTIME])["sha256"] == BASE_RUNTIME, "fixed capacity base")
    builder = core.module("_cb5_capacity_builder", base / "source82" / core.BUILDER,
                          core.read(base / "source82" / core.BUILDER, core.BUILDER_SHA256))
    manifest = json.loads(before["source82"][core.MANIFEST])
    runtime, units, old_summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, core.read)
    original = builder.parse_source(runtime)
    unit_map = {core.SOURCE + "/" + entry["path"]: parsed for entry, raw, parsed in units}
    core.need(original["functions"] == 4455 and len(units) == 64, "original complete population")
    after = {g: dict(files) for g, files in before.items()}
    source = after["source82"]
    changes = {}
    for name, row in functions.items():
        old, published = row["before"]["text"].encode(), row["after"]["text"].encode()
        core.need(core.pin(old) == identity(row["before"]) and core.pin(published) == identity(row["after"]),
                  "whole external function endpoints")
        check = old
        for edit in row["exact_edits"]:
            check = replace_once(check, edit["before"].encode(), edit["after"].encode())
        core.need(check == published, "published whole function forward")
        for edit in reversed(row["exact_edits"]):
            check = replace_once(check, edit["after"].encode(), edit["before"].encode())
        core.need(check == old, "published whole function inverse")
        actual = original["definitions"][name]
        core.need(unit_map[row["owner"]]["definitions"][name] == actual, "actual owner matches aggregate")
        if name in CAPACITY_FUNCTIONS:
            core.need(core.pin(actual)["sha256"] == CAPACITY_FUNCTIONS[name], "fixed capacity function")
        else:
            core.need(actual == old, "exact external preimage")
        edits = copy.deepcopy(row["exact_edits"])
        relocated = False
        if name == "native_f32_nograd_fill_admit_v1":
            core.need(len(edits) == 1, "one fill addition")
            for side in ("before", "after"):
                core.need(edits[0][side].count("reduced_fill_graph(rfs,rfn)") == 1, "exact shared-block call")
                edits[0][side] = edits[0][side].replace("reduced_fill_graph(rfs,rfn)", "bf16_fill_graph(rfs,rfn)", 1)
            relocated = True
        updated = actual
        for edit in edits:
            updated = replace_once(updated, edit["before"].encode(), edit["after"].encode())
        check = updated
        for edit in reversed(edits):
            check = replace_once(check, edit["after"].encode(), edit["before"].encode())
        core.need(check == actual, "capacity composition inverse")
        for path in (core.RUNTIME, row["owner"]):
            source[path] = replace_once(source[path], actual, updated)
        changes[name] = {"owner": row["owner"], "before": core.pin(actual), "after": core.pin(updated),
                         "external_before": identity(row["before"]), "external_after": identity(row["after"]),
                         "capacity_difference": "".join(difflib.unified_diff(old.decode().splitlines(True),
                             actual.decode().splitlines(True), fromfile="external41fa", tofile="capacity_fb1b")),
                         "shared_fill_block_relocated": relocated, "composed_edits": edits,
                         "forward_inverse_verified": True}
    additions = {}
    for name, row in fresh.items():
        body = row["body"].encode()
        core.need(core.pin(body) == identity(row) and name not in original["definitions"], "exact new helper")
        owner = row["owner"]
        exports = unit_map[owner]["exports"]
        old = ("exports(" + ",".join(exports) + ")\n").encode()
        new = ("exports(" + ",".join(exports + [name]) + ")\n").encode()
        source[owner] = replace_once(source[owner], old, new) + body
        source[core.RUNTIME] += body
        additions[name] = {"owner": owner, **core.pin(body)}
    parsed = builder.parse_source(source[core.RUNTIME])
    core.need(set(parsed["definitions"]) == set(original["definitions"]) | set(fresh), "one added function")
    core.need(all(parsed["signatures"][n] == original["signatures"][n] for n in original["definitions"]),
              "every original ABI retained")
    core.need(all(parsed["definitions"][n] == body for n, body in original["definitions"].items()
                  if n not in functions), "all other original functions byte-identical")
    imports = {}
    for layer in (inner, outer):
        for owner, names in layer["import_additions"].items():
            imports.setdefault(owner, set()).update(names)
    added_imports = {}
    for owner, names in imports.items():
        added_imports[owner] = []
        for name in sorted(names):
            if name in unit_map[owner]["signatures"]:
                core.need(unit_map[owner]["signatures"][name] == parsed["signatures"][name], "existing import ABI")
                continue
            header = parsed["definitions"][name].split(b"\n", 1)[0]
            declaration = header[:header.index(b" entry(")] + b" external()\n"
            at = source[owner].index(b")\n", source[owner].index(b"exports(")) + 2
            source[owner] = source[owner][:at] + declaration + source[owner][at:]
            added_imports[owner].append(name)
    for key, row in clients["files"].items():
        group = row["group"].replace("canonical_client14", "canonical-client14")
        name = row["name"]
        old, new = row["before"]["text"].encode(), row["after"]["text"].encode()
        core.need(before[group][name] == old and core.pin(old) == identity(row["before"])
                  and core.pin(new) == identity(row["after"]), "four whole client endpoints")
        check = old
        for edit in row["exact_edits"]:
            check = replace_once(check, edit["before"].encode(), edit["after"].encode())
        core.need(check == new, "exact client forward")
        for edit in reversed(row["exact_edits"]):
            check = replace_once(check, edit["after"].encode(), edit["before"].encode())
        core.need(check == old, "exact client inverse")
        ast.parse(new, key)
        after[group][name] = new
    core.need(sum(after[g][n] != before[g][n] for g in ("client14", "canonical-client14")
                  for n in before[g]) == 4, "exact four changed clients")
    manifest = copy.deepcopy(manifest)
    core.need("expected_native_sha256" not in manifest, "no inherited native qualification")
    manifest["name"] = "current101_external_high196_capacity_r50"
    manifest["runtime"].update(sha256=core.pin(source[core.RUNTIME])["sha256"],
                               **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
    for unit in manifest["units"]:
        core.need("expected_object_sha256" not in unit, "no inherited object qualification")
        unit["sha256"] = core.pin(source[core.SOURCE + "/" + unit["path"]])["sha256"]
    source[core.MANIFEST] = core.encode(manifest)
    def candidate_read(path, expected=None):
        raw = source[Path(path).relative_to(base / "source82").as_posix()]
        if expected is not None:
            core.need(core.pin(raw)["sha256"] == expected, "composed source hash")
        return raw
    runtime, units, summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, candidate_read)
    declpath = HERE.parent / "alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py"
    checker = core.module("_cb5_declarations", declpath, core.read(declpath, core.DECLARATIONS_SHA256))
    checked = checker.scan(builder, runtime, units)
    core.need(checked["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "complete declaration uniqueness")
    rows = checked["aggregate"] + [r for u in checked["units"] for r in u["functions"]]
    core.need(max(r["unique_names"] for r in rows) <= 2048, "original native SSA limit")
    output.mkdir(parents=True)
    index, changed = {}, []
    for group, files in after.items():
        index[group] = {}
        for name, raw in files.items():
            p = output / group / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(raw)
            core.need(core.read(p) == raw, "whole output readback")
            index[group][name] = {"before": core.pin(before[group][name]), "after": core.pin(raw)}
            if raw != before[group][name]:
                changed.append(group + "/" + name)
            core.need(core.read(base / group / name) == before[group][name], "parent unchanged")
    for name, (size, digest) in SPECS.items():
        core.need(core.pin(core.read(spec_directory / name, digest)) == spec_pins[name], "specifications unchanged")
    report = {"schema": "heptatorch.external-high196-capacity-composition.r50.v1",
              "status": "PASS_STATIC_SOURCE_ONLY", "external_commit": COMMIT, "specifications": spec_pins,
              "base": str(base), "output": str(output), "base_runtime_sha256": BASE_RUNTIME,
              "changed_functions": changes, "new_functions": additions, "added_imports": added_imports,
              "counts": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
              "limits": builder.LIMITS, "maximum_ssa_names": max(r["unique_names"] for r in rows),
              "source_summary": summary, "original_source_summary": old_summary,
              "files": index, "changed_files": changed, "model_executed": False,
              "compiler_executed": False, "native_executed": False, "qualification_transferred": False,
              "full_highrank196_qualification": False, "full_pytorch_rewrite_complete": False}
    (output / "ASSEMBLY.json").write_bytes(core.encode(report))
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--base-assembly", type=Path, required=True)
    p.add_argument("--spec-directory", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    core.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
              "use -I -S -B")
    r = compose(a.base_assembly, a.spec_directory, a.output)
    print(json.dumps({k: r[k] for k in ("status", "counts", "maximum_ssa_names")}))


if __name__ == "__main__":
    main()
