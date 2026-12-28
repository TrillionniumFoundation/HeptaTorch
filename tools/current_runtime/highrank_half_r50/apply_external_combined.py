#!/usr/bin/env python3
"""Explicitly compose external high196 and named-view release with combined v3."""
import argparse
import ast
import copy
import difflib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("_combined_highrank_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


external = load("apply_external_complete")
release = load("apply_view_release")
core = external.core
BASE_RUNTIME = "725c45396a6bf64b86d4832688fea424ade3e0a4fcd8f756682752eb027d867d"
BACKWARD_BEFORE = '''  origin_present:bool = compare.ne(origin_seed,v26)
  branch origin_present seed_storage_lookup(v19,v20,v21,v22,v23,v25,v26,origin_seed) loop(v19,v20,v21,v22,v23,v25,v26,v26)
'''
BACKWARD_AFTER = '''  hhi_pointer:u64 = call(v19,v20) {"function":"dptr"}
  hhi_kind_offset:u64 = const() {"value":40}
  hhi_kind_at:u64 = int.add.wrap(hhi_pointer,hhi_kind_offset)
  hhi_kind:u64 = call(v19,hhi_kind_at) {"function":"getw"}
  hhi_leaf:bool = compare.eq(hhi_kind,v26)
  hhi_layout:u64 = select(hhi_leaf,v24,v26)
  origin_present:bool = compare.ne(origin_seed,v26)
  branch origin_present seed_storage_lookup(v19,v20,v21,v22,v23,v25,hhi_layout,origin_seed) loop(v19,v20,v21,v22,v23,v25,hhi_layout,v26)
'''


def compose(base, spec_directory, output):
    base, spec_directory, output = base.resolve(strict=True), spec_directory.resolve(strict=True), output.absolute()
    core.need(not output.exists() and base not in output.parents and output not in base.parents, "fresh separate output")
    specs, spec_pins = {}, {}
    for name, (size, digest) in external.SPECS.items():
        raw = core.read(spec_directory / name, digest)
        core.need(len(raw) == size, "exact external specification size")
        specs[name], spec_pins[name] = json.loads(raw), core.pin(raw)
    inner, outer, clients = (specs[n] for n in external.SPECS)
    core.need(inner["parent_source_index"] == outer["parent_source_index"] == clients["parent_source_index"], "one external parent")
    core.need(not set(inner["functions"]) & set(outer["functions"]), "disjoint external source layers")
    functions = {**inner["functions"], **outer["functions"]}
    fresh = inner["new_functions"]
    core.need(len(functions) == 35 and len(fresh) == 1 and not outer["new_functions"], "35 functions and one helper")
    before = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical-client14", 14)):
        before[group] = {p.relative_to(base / group).as_posix(): core.read(p)
                         for p in sorted((base / group).rglob("*")) if p.is_file()}
        core.need(len(before[group]) == count, "complete original assembly")
    core.need(core.pin(before["source82"][core.RUNTIME])["sha256"] == BASE_RUNTIME, "exact combined v3 base")
    builder = core.module("_combined_high196_builder", base / "source82" / core.BUILDER,
                          core.read(base / "source82" / core.BUILDER, core.BUILDER_SHA256))
    manifest = json.loads(before["source82"][core.MANIFEST])
    runtime, units, old_summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, core.read)
    original = builder.parse_source(runtime)
    unit_map = {core.SOURCE + "/" + entry["path"]: parsed for entry, raw, parsed in units}
    core.need(original["functions"] == 4455 and len(units) == 64, "full combined v3 population")
    after = {group: dict(files) for group, files in before.items()}
    source, changes = after["source82"], {}
    for name, row in functions.items():
        old, published = row["before"]["text"].encode(), row["after"]["text"].encode()
        core.need(core.pin(old) == external.identity(row["before"]) and core.pin(published) == external.identity(row["after"]), "published whole endpoints")
        check = old
        for edit in row["exact_edits"]:
            check = external.replace_once(check, edit["before"].encode(), edit["after"].encode())
        core.need(check == published, "published whole forward")
        for edit in reversed(row["exact_edits"]):
            check = external.replace_once(check, edit["after"].encode(), edit["before"].encode())
        core.need(check == old, "published whole inverse")
        actual = original["definitions"][name]
        core.need(unit_map[row["owner"]]["definitions"][name] == actual, "full aggregate/owner equality")
        edits = copy.deepcopy(row["exact_edits"])
        adaptation = None
        if name == "native_f32_nograd_fill_admit_v1":
            core.need(len(edits) == 1, "one exact shared-block addition")
            for side in ("before", "after"):
                core.need(edits[0][side].count("reduced_fill_graph(rfs,rfn)") == 1, "exact capacity label")
                edits[0][side] = edits[0][side].replace("reduced_fill_graph(rfs,rfn)", "bf16_fill_graph(rfs,rfn)", 1)
            adaptation = "existing fb1b shared fill block label"
        if name == "normalization_cast_backward_r46_v1":
            core.need(len(edits) == 3 and edits[2]["before"] == "  jump loop(v19,v20,v21,v22,v23,v25,v26)\n", "one known backward arity intersection")
            core.need(edits[2]["after"].rsplit("  jump loop", 1)[0] == BACKWARD_AFTER.split("  origin_present:", 1)[0], "identical external initial-layout computation")
            edits[2] = {"before": BACKWARD_BEFORE, "after": BACKWARD_AFTER}
            adaptation = "carry external leaf layout through existing seed-storage paths; preserve seed identity"
        updated = actual
        for edit in edits:
            updated = external.replace_once(updated, edit["before"].encode(), edit["after"].encode())
        check = updated
        for edit in reversed(edits):
            check = external.replace_once(check, edit["after"].encode(), edit["before"].encode())
        core.need(check == actual, "complete composed inverse preserves low-rank source")
        for path in (core.RUNTIME, row["owner"]):
            source[path] = external.replace_once(source[path], actual, updated)
        changes[name] = {"owner": row["owner"], "before": core.pin(actual), "after": core.pin(updated),
                         "external_before": external.identity(row["before"]), "external_after": external.identity(row["after"]),
                         "existing_difference": "".join(difflib.unified_diff(old.decode().splitlines(True), actual.decode().splitlines(True), fromfile="external41fa", tofile="combined_v3")),
                         "composed_edits": edits, "adaptation": adaptation, "forward_inverse_verified": True}
    additions = {}
    for name, row in fresh.items():
        body, owner = row["body"].encode(), row["owner"]
        core.need(core.pin(body) == external.identity(row) and name not in original["definitions"], "exact new helper")
        exports = unit_map[owner]["exports"]
        old = ("exports(" + ",".join(exports) + ")\n").encode()
        new = ("exports(" + ",".join(exports + [name]) + ")\n").encode()
        source[owner] = external.replace_once(source[owner], old, new) + body
        source[core.RUNTIME] += body
        additions[name] = {"owner": owner, **core.pin(body)}
    changes.update(release.apply(source, original))
    parsed = builder.parse_source(source[core.RUNTIME])
    core.need(set(parsed["definitions"]) == set(original["definitions"]) | set(fresh), "one added helper")
    core.need(all(parsed["signatures"][n] == original["signatures"][n] for n in original["definitions"]), "every original ABI preserved")
    core.need(all(parsed["definitions"][n] == body for n, body in original["definitions"].items() if n not in changes), "all other original bodies byte-identical")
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
    client_changes = {}
    for key, row in clients["files"].items():
        group, name = row["group"].replace("canonical_client14", "canonical-client14"), row["name"]
        old, new = row["before"]["text"].encode(), row["after"]["text"].encode()
        core.need(core.pin(old) == external.identity(row["before"]) and core.pin(new) == external.identity(row["after"]), "external client endpoints")
        checked = old
        for edit in row["exact_edits"]:
            checked = external.replace_once(checked, edit["before"].encode(), edit["after"].encode())
        core.need(checked == new, "published client forward")
        actual = before[group][name]
        updated, applied, satisfied = actual, [], []
        for edit in row["exact_edits"]:
            b, a = edit["before"].encode(), edit["after"].encode()
            if updated.count(b) == 0:
                core.need(name == "heptatorch/_rankn.py" and b == b"    if requires_grad and dtype.value not in (0, 4):\n" and updated.count(a) == 1, "only existing exact half constructor guard")
                satisfied.append(edit)
            else:
                updated = external.replace_once(updated, b, a)
                applied.append(edit)
        checked = updated
        for edit in reversed(applied):
            checked = external.replace_once(checked, edit["after"].encode(), edit["before"].encode())
        core.need(checked == actual, "client inverse preserves complete low-rank changes")
        ast.parse(updated, key)
        after[group][name] = updated
        client_changes[key] = {"before": core.pin(actual), "after": core.pin(updated), "applied": applied, "already_satisfied": satisfied}
    manifest = copy.deepcopy(manifest)
    core.need("expected_native_sha256" not in manifest, "no inherited native qualification")
    manifest["name"] = "current103_combined_cast_high196_r50"
    manifest["runtime"].update(sha256=core.pin(source[core.RUNTIME])["sha256"],
                               **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
    for row in manifest["units"]:
        core.need("expected_object_sha256" not in row, "no inherited object qualification")
        row["sha256"] = core.pin(source[core.SOURCE + "/" + row["path"]])["sha256"]
    source[core.MANIFEST] = core.encode(manifest)

    def candidate_read(path, expected=None):
        raw = source[Path(path).relative_to(base / "source82").as_posix()]
        if expected is not None:
            core.need(core.pin(raw)["sha256"] == expected, "composed input digest")
        return raw

    runtime, units, summary = builder.check_sources(manifest, base / "source82" / core.SOURCE, candidate_read)
    path = HERE.parent / "alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py"
    checker = core.module("_combined_high196_ssa", path, core.read(path, core.DECLARATIONS_SHA256))
    checked = checker.scan(builder, runtime, units)
    core.need(checked["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "complete declaration uniqueness")
    rows = checked["aggregate"] + [r for u in checked["units"] for r in u["functions"]]
    core.need(max(r["unique_names"] for r in rows) <= 2048, "original native SSA limit")
    output.mkdir(parents=True)
    index, changed_files = {}, []
    for group, files in after.items():
        index[group] = {}
        for name, raw in files.items():
            path = output / group / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            core.need(core.read(path) == raw, "whole output readback")
            core.need(core.read(base / group / name) == before[group][name], "parent source unchanged")
            index[group][name] = {"before": core.pin(before[group][name]), "after": core.pin(raw)}
            if raw != before[group][name]:
                changed_files.append(group + "/" + name)
    for name, (size, digest) in external.SPECS.items():
        core.need(core.pin(core.read(spec_directory / name, digest)) == spec_pins[name], "specifications unchanged")
    report = {"schema": "heptatorch.combined-cast-high196-composition.r50.v1",
              "status": "PASS_STATIC_SOURCE_ONLY", "base": str(base), "output": str(output),
              "base_runtime_sha256": BASE_RUNTIME, "external_commit": external.COMMIT,
              "specifications": spec_pins, "changed_functions": changes, "new_functions": additions,
              "added_imports": added_imports, "client_changes": client_changes,
              "counts": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
              "delta": {k: parsed[k] - original[k] for k in ("functions", "blocks", "instructions")},
              "limits": builder.LIMITS, "maximum_ssa_names": max(r["unique_names"] for r in rows),
              "source_summary": summary, "original_source_summary": old_summary,
              "files": index, "changed_files": changed_files,
              "implementation": {n: core.pin(core.read(HERE / n)) for n in ("apply_external_combined.py", "apply_external_complete.py", "apply_view_release.py", "apply_native.py")},
              "compiler_executed": False, "native_executed": False,
              "qualification_transferred": False, "full_highrank196_qualification": False,
              "whole_owner_wire_qualification": False, "full_pytorch_rewrite_complete": False}
    (output / "ASSEMBLY.json").write_bytes(core.encode(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("base-assembly", "spec-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    core.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
              "use -I -S -B")
    result = compose(args.base_assembly, args.spec_directory, args.output)
    print(json.dumps({k: result[k] for k in ("status", "counts", "delta", "maximum_ssa_names")}))


if __name__ == "__main__":
    main()
