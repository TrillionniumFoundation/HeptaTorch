"""Developer generator: freeze complete original and successor HIA functions."""
import argparse, copy, hashlib, importlib.util, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
parser.add_argument("--base-assembly", type=Path, required=True)
BASE = parser.parse_args().base_assembly.resolve()
STAGE = HERE
HERE.mkdir(parents=True, exist_ok=True)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()

def need(value, msg):
    if not value:
        raise ValueError(msg)

def functions(raw):
    return {m.group(1): m.group(0) for m in re.finditer(
        r"^fn (\w+)\([^\n]* entry\(\w+\)\n.*?\nend\n", raw, re.M | re.S)}

base_runtime = BASE / "source82/tools/current_runtime/source/runtime.hepta"
original = functions(base_runtime.read_text())
original_index_raw = (REPO / "runtime/retained_cast_r51/SOURCE_INDEX.json").read_bytes()
original_index = json.loads(original_index_raw)
need(len(original_index["files"]) == 110, "fixed complete original assembly")
for name, expected in original_index["files"].items():
    need(pin((BASE / name).read_bytes()) == expected, "R51 input pin: " + name)
owners = {}
for unit in (BASE / "source82/tools/current_runtime/source/units").glob("*.hepta"):
    if unit.name in ("rng03.hepta", "owners.hepta"):
        continue
    relative = str(unit.relative_to(BASE / "source82"))
    for name in functions(unit.read_text()):
        need(name not in owners, "unique original HIA owner")
        owners[name] = relative
need(set(owners) == set(original), "complete physical partition")

origin_dir = REPO / "tools/current_runtime/highrank_half_complete_integrated_r51_v1"
origin_raw = (origin_dir / "PATCH_SPEC.json").read_bytes()
origin = json.loads(origin_raw)
release_dir = REPO / "tools/current_runtime/highrank_half_view_release_r51_v1"
release_raw = (release_dir / "PATCH_SPEC.json").read_bytes()
release = json.loads(release_raw)
spec = copy.deepcopy(origin)
changed = {row["name"]: row for row in spec["functions"]}
current = dict(original)
for row in origin["functions"] + release["functions"]:
    name = row["name"]
    need(current[name] == row["whole_before"], "complete borrowed before: " + name)
    current[name] = row["whole_after"]
    changed[name] = copy.deepcopy(row)
for name, expected in origin["required_function_preimages"].items():
    need(pin(original[name].encode()) == expected, "complete reused function: " + name)

edit_raw = (STAGE / "edits.py").read_text()
edit_raw = edit_raw.replace(
    'if not match or "(start_s:mutbuf,start_node:u64)" not in header:',
    'if not match or not re.match(r"^fn \\w+\\(\\w+:mutbuf,\\w+:u64\\)", header):')
(HERE / "edits.py").write_text(edit_raw)
module_spec = importlib.util.spec_from_file_location("_r53_gradient_edits", HERE / "edits.py")
edits = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(edits)

def modify(name, transform):
    old = current[name]
    new = transform(old)
    need(new != old, "effective HIA edit: " + name)
    current[name] = new

modify("complex_command_refusal_v1", edits.complex_clear_gate)
modify("leaf_requires_grad", edits.half_flag_route)
for name in ("gradient_get_public", "scanad3845_grad_get", "gradient_unbind", "ranknmmad3128_audit_shape"):
    modify(name, lambda source, name=name: edits.lifecycle_query(source, name))
for name in ("rankn_descriptor_valid", "ranknmmad3128_audit_descriptor", "scanad3845_input", "ranknmmad3128_audit_dtype", "ranknmmad3128_audit_f64"):
    modify(name, lambda source, name=name: edits.structural_entry(source, name))
modify("ranknmmad3128_gradient_public", edits.public_entry)
modify("gradient_assign", edits.clear_entry)
modify("dtype_original_graph_node_release", edits.release_entry)
modify("tensor_row_release", edits.row_release_entry)
modify("backward_command", edits.scalar_disabled_seed)
modify("ranknshared3230_binding_count", edits.lifecycle_binding_census)

inline_rows = []
for callee, unit, replacements in [
    ("mse3608_selected", "scan3920v1_04.hepta", {}),
    ("runtime_default_scalar_dtype_get", "scan3920v1_28.hepta",
     {"r43_local_getw_integration3941_partition_r40_v1": "getw"}),
]:
    for prior, replacement in replacements.items():
        need(original[prior].replace("fn " + prior + "(", "fn " + replacement + "(", 1) == original[replacement],
             "identical complete read accessor semantics")
    total = 0
    callers = []
    for name in sorted(current):
        if not owners[name].endswith("/" + unit) or '{"function":"' + callee + '"}' not in current[name]:
            continue
        current[name], count = edits.inline_straightline(current[name], original[callee], replacements)
        total += count
        callers.append(name)
    need(total == 1, "one exact pinned capacity inline for " + callee)
    inline_rows.append({"callee": callee, "original_body": pin(original[callee].encode()),
                        "unit": unit, "calls": total, "callers": callers, "identical_accessors": replacements})

setter_path = REPO / "tools/current_runtime/requires_grad_attribute_r53_v2/apply.py"
setter_raw = setter_path.read_bytes()
need(pin(setter_raw) == {"bytes": 6934, "sha256": "9204306bc33a8d44a57f2d72d34379aba77e44fc663f14c3c42f9a61f1d28579"}, "frozen setter v2 identity")
setter_spec = importlib.util.spec_from_file_location("_r53_requires_setter_v2", setter_path)
setter = importlib.util.module_from_spec(setter_spec)
setter_spec.loader.exec_module(setter)
setter_clients = []
for row in spec["clients"]:
    if row["name"] == "heptatorch/_tensor.py":
        row["whole_after"] = setter.transform(row["whole_after"])
        row["after"] = pin(row["whole_after"].encode())
        setter_clients.append(row["group"] + "/" + row["name"])
need(len(setter_clients) == 2, "requires-grad setter in both complete clients")

added = copy.deepcopy(origin["added_functions"])
leaf_body = edits.structural_leaf_helper(original["scanad3845_leaf_body"])
for name, body, owner in [
    ("gradient_leaf_state_r53_v1", leaf_body, owners["scanad3845_leaf_body"]),
    ("gradient_query_state_r53_v1", edits.QUERY_HELPER, owners["scanad3845_chain"]),
]:
    need(name not in original, "new distinct lifecycle helper")
    added.append({"name": name, "owner": owner,
                  "whole_after": body, "after": pin(body.encode())})
spec["added_functions"] = added
spec["functions"] = []
for name, body in sorted(current.items()):
    if body == original[name]:
        continue
    row = {
        "name": name, "owner": owners[name],
        "whole_before": original[name], "whole_after": body,
        "before": pin(original[name].encode()), "after": pin(body.encode()),
    }
    if name in changed:
        row["composed_original"] = {"before": changed[name]["before"],
                                   "after": changed[name]["after"]}
    spec["functions"].append(row)
active_gates = [
    "scanad3845_leaf_body", "scanad3845_leaf_strict", "scanad3845_leaf",
    "scanad3845_chain", "owned_rankn_adam_leaf",
    "owned_rankn_adam_previous_ranknmmad3128_leaf",
]
for name in active_gates:
    need(current[name] == original[name], "active backward validator unchanged")
    spec["required_function_preimages"][name] = pin(original[name].encode())
spec["gradient_state_scope"] = {
    "base": "fixed complete R51 source82/client28",
    "lifecycle_requires": [0, 1], "lifecycle_ranks": [5, 64],
    "complex_assignment_admitted": "opcode 92 with gradient argument exactly zero",
    "unchanged_active_gates": active_gates,
    "original_full35": pin(origin_raw), "original_view_release": pin(release_raw),
    "native_qualified": False, "full_pytorch_rewrite_complete": False,
}
spec_raw = encoded(spec)
(HERE / "PATCH_SPEC.json").write_bytes(spec_raw)
helpers_raw = "".join(row["whole_after"] for row in added).encode()
(HERE / "HELPERS.hepta").write_bytes(helpers_raw)

builder_path = BASE / "source82/tools/current_runtime/build.py"
builder_spec = importlib.util.spec_from_file_location("_r53_fixed_builder", builder_path)
builder = importlib.util.module_from_spec(builder_spec)
builder_spec.loader.exec_module(builder)
groups = {"source82": "source82", "client14": "client14",
          "canonical_client14": "canonical-client14"}
grouped = {
    "schema": "heptatorch.gradient-state.fixed-r51-index.r53.v1",
    "limits": builder.LIMITS, "original_index": pin(original_index_raw),
}
for group, directory in groups.items():
    prefix = directory + "/"
    grouped[group] = {name[len(prefix):]: value for name, value
                      in original_index["files"].items() if name.startswith(prefix)}
grouped_raw = encoded(grouped)
(HERE / "BASE_INDEX.json").write_bytes(grouped_raw)
composition = {
    "schema": "heptatorch.gradient-state.composition.r53.v1",
    "base_original_index": pin(original_index_raw),
    "full35_recipe": pin(origin_raw), "view_release_recipe": pin(release_raw),
    "edits": pin(edit_raw.encode()), "active_gates_unchanged": active_gates,
    "requires_grad_setter_v2": pin(setter_raw), "setter_clients": setter_clients,
    "exact_straightline_capacity_inlining": inline_rows,
    "changed_functions": [row["name"] for row in spec["functions"]],
    "added_functions": [row["name"] for row in added],
    "source_only": True, "native_executed": False,
}
composition_raw = encoded(composition)
(HERE / "COMPOSITION.json").write_bytes(composition_raw)
dependencies = json.loads((origin_dir / "DEPENDENCIES.json").read_bytes())
dependencies.update(patch=pin(spec_raw), helpers=pin(helpers_raw),
                    composition=pin(composition_raw), base_index=pin(grouped_raw),
                    original_r51_index=pin(original_index_raw))
(HERE / "DEPENDENCIES.json").write_bytes(encoded(dependencies))
source = (origin_dir / "SOURCE.py").read_text()
source = source.replace("highrank_half_complete_integrated", "gradient_state")
source = source.replace("HIGHRANK_HALF_COMPLETE_INTEGRATED", "GRADIENT_STATE")
source = source.replace("heptatorch.highrank-half-complete-integrated",
                        "heptatorch.gradient-state.r53")
source = source.replace("current_gradient_state_r51_v1", "current_gradient_state_r53_v1")

source = edits.replace_once(
    source,
    '    old_index = parse(index_raw)\n',
    '    old_index = parse(index_raw)\n'
    '    need(pin(index_raw) == dependencies["base_index"], "fixed complete original R51 index")\n'
    '    original_index_path = HERE.parents[2] / "runtime/retained_cast_r51/SOURCE_INDEX.json"\n'
    '    original_index_raw = read(original_index_path, dependencies["original_r51_index"])\n'
    '    need(old_index["original_index"] == pin(original_index_raw), "fixed original R51 manifest identity")\n',
    "pin entire R51 assembly")
source = edits.replace_once(
    source,
    'need(added_names == {"half_rankn_external_seed_valid_r47_v1"} and not (added_names & old_parsed["definitions"].keys()), "one distinct original full-high196 helper")',
    'need(added_names == set(' + repr(sorted(row["name"] for row in added)) + ')' +
    ' and not (added_names & old_parsed["definitions"].keys()), "exact original half and strict lifecycle helpers")',
    "exact complete helper set")
source = edits.replace_once(
    source,
    'need(changed_names == historical_names and len(changed_names) == 35, "exact integrated original35 complete HIA function set")',
    'need(historical_names <= changed_names and changed_names == set(' +
    repr(sorted(row["name"] for row in spec["functions"])) +
    '), "exact full35 and gradient-state complete function set")',
    "exact complete changed function set")
source = source.replace(
    '"""Materialize the integrated full high-rank half HIA candidate; execute no native tools."""',
    '"""Materialize exact R51 plus strict gradient lifecycle HIA; execute no native tools."""')
source = edits.replace_once(source,
    '        source_index = put(output / "STATIC_SOURCE_INDEX.json", index)\n',
    '        index["files"] = {directory + "/" + name: expected for group, directory, _ in shared.GROUPS for name, expected in endpoints[group].items()}\n'
    '        source_index = put(output / "STATIC_SOURCE_INDEX.json", index)\n',
    "flat complete source manifest for downstream fixed-population tools")
compile(source, str(HERE / "SOURCE.py"), "exec")
(HERE / "SOURCE.py").write_text(source)
(HERE / "apply.py").write_text(
    '#!/usr/bin/env python3\n'
    '"""Public source-only entry for the R53 gradient lifecycle candidate."""\n'
    'from pathlib import Path\nimport runpy\n\n'
    'if __name__ == "__main__":\n'
    '    runpy.run_path(str(Path(__file__).with_name("SOURCE.py")), run_name="__main__")\n')

print(json.dumps({
    "status": "WROTE_GRADIENT_STATE_RECIPE",
    "directory": str(HERE), "functions": len(spec["functions"]),
    "helpers": len(added), "patch": pin(spec_raw), "source": pin(source.encode()),
    "active_gates_unchanged": active_gates,
}, sort_keys=True))

