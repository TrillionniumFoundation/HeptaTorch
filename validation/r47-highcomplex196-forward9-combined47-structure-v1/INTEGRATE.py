#!/usr/bin/env python3
"""Prepare the exact highcomplex38 plus same-unit forward9 candidate on bf27.

Read all110 current inputs; replace exactly47 native bodies and two selected
clients; add only required, exact-signature owner imports. Preserve64 units,
4461 aggregate functions and all14 original limits. Run the unchanged full
structure/SSA/declaration/CFG guards within180 seconds and2 GiB. Record complete
route, import, physical-owner and110-file inverses. This controller launches
no compiler, semantic model, SOURCE, cold build or native executable.
"""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path
import resource
import signal
import time
import traceback
import types
import zlib

PARENT_SHA = "bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452"
PATCH_PINS = {
    "COMPOSITION_SPEC.json": {
        "bytes": 1311046,
        "sha256": "55b1d96598840c1e53954eeff6ddf1ded42f6705aa6ae1560583925e3cf31c0f"
    },
    "CAPACITY9_SPEC.json": {
        "bytes": 186578,
        "sha256": "48dfc6c3416af92de8ea145b30421aad5da470254b3cb7bb50fea94340f036ef"
    },
    "CAPACITY9_INPUT.json": {
        "bytes": 942519,
        "sha256": "15eca59aa3040c6a3a30e6fb843b8ee67af9f0c249bd30fde2a89a78c1450bae"
    }
}
EXPECTED_OWNERS = {
    "backward_command": "tools/current_runtime/source/units/scan3920v1_21.hepta",
    "capacity_graph_classification_shared_r46_v1": "tools/current_runtime/source/units/scan3920v1_27.hepta",
    "complex_fill_v1": "tools/current_runtime/source/units/resize_inplace_storage_v1.hepta",
    "f32_grad_fill_previous_tensor_v1": "tools/current_runtime/source/units/scan3920v1_22.hepta",
    "leaf_requires_grad": "tools/current_runtime/source/units/scan3920v1_25.hepta",
    "native_f32_nograd_fill_admit_v1": "tools/current_runtime/source/units/resize_inplace_storage_v1.hepta",
    "native_f32_owned_graph_query_r46_v1": "tools/current_runtime/source/units/scan3920v1_27.hepta",
    "native_half_cast_fill_audit_r47_v1": "tools/current_runtime/source/units/scan3920v1_11.hepta",
    "native_half_owned_graph_type_admit_r47_v1": "tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta",
    "native_tensor_contiguous_is_channels_last": "tools/current_runtime/source/units/scan3920v1_22.hepta",
    "normalization_cast_backward_r46_v1": "tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta",
    "normalization_cast_guard_retired_token_r46_v1": "tools/current_runtime/source/units/f64_normalization_low_r46_v1.hepta",
    "normalization_cast_selected_r46_v1": "tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta",
    "r41_rankn_strided_header": "tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta",
    "r43_view_edge_epoch_valid": "tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta",
    "rank_transition_scatter_body_cast_r46_v1": "tools/current_runtime/source/units/scan3920v1_14.hepta",
    "rank_transition_zero_fresh_cast_r46_v1": "tools/current_runtime/source/units/scan3920v1_14.hepta",
    "rankn_cast_ad_header_r46_v1": "tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta",
    "rankn_clone_ad_identity_fill": "tools/current_runtime/source/units/scan3920v1_08.hepta",
    "rankn_to_copy_tensor": "tools/current_runtime/source/units/scan3920v1_08.hepta",
    "rankn_views_tensor": "tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta",
    "ranknf64suffix_geometry": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "retainedlayout_gradient_valid": "tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta",
    "retainedlayout_leaf_valid": "tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta",
    "scanad3845_basic": "tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta",
    "strided60015_add_gradient": "tools/current_runtime/source/units/scan3920v1_08.hepta",
    "strided60015_allocate_gradient": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "strided60015_gradient_structure": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "strided60015_header": "tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta",
    "strided60015_scatter": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "strided60015_shape_equal": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "strided60015_span": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "stridedlayout60021_gather": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "stridedlayout60021_raw_scatter": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "stridedlayout60021_reduce": "tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta",
    "stridedretain60025_readonly_root_structure": "tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta",
    "stridedretain60025_root_structure": "tools/current_runtime/source/units/scan3920v1_04.hepta",
    "tad218_previous_tensor_row_release": "tools/current_runtime/source/units/scan3920v1_04.hepta",
    "typedviewinline2776_header": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "typedviewinline2776_previous_header": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "u1524_rankn_i64_default_dense": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "u1542_rankn_adview_geometry_valid": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "ua2019_dtype_original_graph_node_release": "tools/current_runtime/source/units/scan3920v1_04.hepta",
    "ua2019_gradient_shape_matches": "tools/current_runtime/source/units/scan3920v1_00.hepta",
    "ua2019_tensor_row_release": "tools/current_runtime/source/units/scan3920v1_04.hepta",
    "ua2019_u1542_rankn_adview_public_state_valid": "tools/current_runtime/source/units/scan3920v1_09.hepta",
    "unifiedhalf2876_previous_tensor_row_release": "tools/current_runtime/source/units/scan3920v1_04.hepta"
}
SELECTED_CLIENTS = ["client14/heptatorch/_rankn.py", "canonical_client14/heptatorch/_rankn.py"]
PREFIX = "tools/current_runtime/source/"
GROUPS = {"source82": ("source82", 82), "client14": ("client14", 14),
          "canonical_client14": ("canonical-client14", 14)}
GUARD_PINS = {
    "NATIVE_SSA_CAPACITY_GUARD.py": (3996, "20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"),
    "SSA_CHECK.original.py": (3762, "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
    "SSA_DECLARATION_UNIQUENESS.py": (6089, "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"),
    "SSA_PROFILE.json": (12361, "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"),
    "CFG_EQUIVALENCE.py": (7827, "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd"),
    "SPEC.original.json": (11315, "ec184a9e3a08c9e69594e1dafee19e70ff5cc9ec6edb8fa0beab7c2ea1756e74"),
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read(row):
    path = Path(row["path"])
    need(path.is_file() and not path.is_symlink(), "regular input: " + str(path))
    raw = path.read_bytes()
    need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "complete pin: " + str(path))
    return raw


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete output readback")
    return {"path": str(path), **pin(raw)}


def module(name, raw, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, result.__file__, "exec"), result.__dict__)
    return result


def replacement(body, before, after):
    a, b = before.encode(), after.encode()
    need(body.count(a) == 1, "unique complete edit: " + before[:80])
    offset = body.index(a)
    changed = body[:offset] + b + body[offset + len(a):]
    need(changed[offset:offset + len(b)] == b
         and changed[:offset] + a + changed[offset + len(b):] == body, "complete inverse")
    return changed


def checked_text(row, label):
    raw = row["text"].encode("utf-8")
    need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "whole text pin: " + label)
    return raw


def precise_body(row, label):
    before = checked_text(row["before"], label + "/before")
    after = checked_text(row["after"], label + "/after")
    current = before
    history = []
    for edit in row["exact_edits"]:
        a, b = edit["before"].encode(), edit["after"].encode()
        need(pin(a) == edit["before_pin"] and pin(b) == edit["after_pin"], "precise span pins: " + label)
        # The frozen HIA and Python spans are ASCII; stored offsets are exact byte offsets.
        current.decode("ascii")
        a.decode("ascii")
        b.decode("ascii")
        offset = edit["offset"]
        need(type(offset) is int and offset >= 0 and current.count(a) == 1
             and current[offset:offset + len(a)] == a, "precise unique offset: " + label)
        current = current[:offset] + b + current[offset + len(a):]
        history.append((offset, a, b))
    need(current == after, "complete forward: " + label)
    for offset, a, b in reversed(history):
        need(current[offset:offset + len(b)] == b, "reverse offset: " + label)
        current = current[:offset] + a + current[offset + len(b):]
    need(current == before and row["whole_forward_and_inverse"] is True, "complete inverse: " + label)
    return before, after


def capacity_wrapper(name, canonical, before, canonical_before):
    lines = before.decode("ascii").splitlines()
    match = re.fullmatch(r"fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(u64\) effects\(([^)]*)\) entry\(([^)]*)\)", lines[0])
    need(match is not None and match[1] == name, "capacity single-u64 header")
    need(lines[1] == "block " + match[4] + "(" + match[2] + ")", "capacity entry arguments")
    arguments = [item.split(":")[0] for item in match[2].split(",")] if match[2] else []
    need("r47_same_unit_result" not in arguments, "capacity fresh result")
    need(before.replace(("fn " + name + "(").encode(), b"fn FUNCTION(", 1)
         == canonical_before.replace(("fn " + canonical + "(").encode(), b"fn FUNCTION(", 1),
         "complete canonical body differs only in function name")
    expanded = before.split(b"\n", 1)[0] + b"\n" + canonical_before.split(b"\n", 1)[1]
    need(expanded == before, "whole one-call expansion")
    return (lines[0] + "\n" + lines[1] + "\n  r47_same_unit_result:u64 = call("
            + ",".join(arguments) + ') {"function":"' + canonical
            + '"}\n  ret(r47_same_unit_result)\nend\n').encode()


def route_edits(B, original, old_parsed, groups, inputs):
    packs = {}
    for filename, expected in PATCH_PINS.items():
        path = Path(__file__).with_name(filename)
        raw = read({"path": str(path), **expected})
        inputs[str(path)] = pin(raw)
        packs[filename] = json.loads(raw)
    high = packs["COMPOSITION_SPEC.json"]
    capacity = packs["CAPACITY9_SPEC.json"]
    donor = packs["CAPACITY9_INPUT.json"]
    parent_pin = {"bytes": 39023, "sha256": PARENT_SHA}
    need({k: high["parent_source_index"][k] for k in ("bytes", "sha256")} == parent_pin
         and capacity["parent_index"] == donor["parent_index"] == parent_pin, "common fixed bf27 parent")
    need(set(high["functions"]).isdisjoint(capacity["functions"])
         and len(high["functions"]) == 38 and len(capacity["functions"]) == 9
         and set(high["functions"]) | set(capacity["functions"]) == set(EXPECTED_OWNERS), "exact disjoint38+9 population")
    need(len(high["clients"]) == 2 and set(high["clients"]) == set(SELECTED_CLIENTS), "exact two selected clients")
    need(len(donor["functions"]) == 18 and len(donor["complete_call_graph"]) == 4461, "complete18/body and4461/graph input")
    actual_members = {row["path"]: pin(groups[group][name])
                      for group in GROUPS for name, row in original[group].items()}
    need(len(actual_members) == 110 and actual_members == donor["all110_inputs"], "complete donor110 readback binding")
    need({name: sorted(callees) for name, callees in old_parsed["calls"].items()}
         == donor["complete_call_graph"], "complete actual call graph binding")
    need(len(B.CALL.findall(groups["source82"][PREFIX + "runtime.hepta"]))
         == donor["call_instruction_count"] == donor["call_attribute_count"], "all literal calls accounted")
    result, details = {}, {}
    for name, row in high["functions"].items():
        before, after = precise_body(row, name)
        need(row["owner"] == EXPECTED_OWNERS[name], "highcomplex owner map")
        need(pin(groups["source82"][row["owner"]]) == {k: row["parent_owner"][k] for k in ("bytes", "sha256")}, "highcomplex complete owner pin")
        need(old_parsed["definitions"].get(name) == before, "exact bf27 highcomplex function")
        need(before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0], "highcomplex ABI/effects unchanged")
        result[name] = after
        details[name] = {"kind": "highcomplex38", "exact_edits": row["exact_edits"]}
    capacity_assignments = capacity_blocks = 0
    for name, row in capacity["functions"].items():
        before = checked_text(row["before"], name + "/before")
        after = checked_text(row["after"], name + "/after")
        canonical = row["canonical"]
        canonical_before = checked_text(row["canonical_before"], canonical)
        need(canonical not in EXPECTED_OWNERS, "capacity canonical unchanged by all47")
        need(row["owner"] == EXPECTED_OWNERS[name], "capacity owner map")
        for key, body in ((name, before), (canonical, canonical_before)):
            record = donor["functions"][key]
            need(record["owner"] == row["owner"] and checked_text(record["before"], key) == body
                 and old_parsed["definitions"].get(key) == body, "complete bound capacity body")
            need(pin(groups["source82"][row["owner"]]) == {k: record["owner_input"][k] for k in ("bytes", "sha256")}, "capacity whole owner pin")
        need(after == capacity_wrapper(name, canonical, before, canonical_before), "exact single-call forwarding")
        need(row["exact_edits"] == [{"before": before.decode(), "after": after.decode()}], "capacity exact whole inverse")
        da = after.count(b" = ") - before.count(b" = ")
        db = len(re.findall(rb"^block ", after, re.M)) - len(re.findall(rb"^block ", before, re.M))
        need(da == row["assignments_delta"] and db == row["blocks_delta"], "capacity source delta")
        capacity_assignments += da
        capacity_blocks += db
        result[name] = after
        details[name] = {"kind": "same_unit_forward9", "canonical": canonical, "whole_expansion_identical": True}
    need(capacity_assignments == -355 and capacity_blocks == -52 and len(result) == 47, "exact capacity9 deltas")
    client_changes = {}
    for key, row in high["clients"].items():
        group, name = key.split("/", 1)
        before, after = precise_body(row, key)
        need(groups[group][name] == before == checked_text(donor["clients"][key]["before"], key), "complete selected client before")
        client_changes[key] = (before, after)
    return result, client_changes, details, capacity


def added_imports(B, unit_name, before_raw, after_raw, old_unit, replacements, runtime_definitions):
    expected_definitions = {n: replacements.get(n, body) for n, body in old_unit["definitions"].items()}
    needed = {t.decode() for body in expected_definitions.values() for t in B.CALL.findall(body)}
    missing = sorted(needed - old_unit["signatures"].keys())
    declarations = []
    for target in missing:
        need(target in runtime_definitions and target not in expected_definitions, "new imported target has aggregate definition")
        header = runtime_definitions[target].split(b"\n", 1)[0]
        line, count = re.subn(rb" entry\([A-Za-z_][A-Za-z0-9_]*\)$", b" external()", header)
        need(count == 1, "new import signature source")
        declaration = line + b"\n"
        match = B.HEADER.fullmatch(declaration)
        need(match is not None and B.signature(match) == B.signature(B.HEADER.match(runtime_definitions[target])), "exact new import ABI/effects")
        need(declaration not in before_raw and declaration not in after_raw, "new import absent in both bodies")
        declarations.append((target, declaration))
    if declarations:
        match = B.HEADER.search(after_raw)
        need(match is not None, "physical first declaration")
        offset = match.start()
        inserted = b"".join(raw for _, raw in declarations)
        after_raw = after_raw[:offset] + inserted + after_raw[offset:]
    else:
        offset, inserted = 0, b""
    new_unit = B.parse_source(after_raw, unit=True)
    need(new_unit["definitions"] == expected_definitions and new_unit["exports"] == old_unit["exports"], "complete physical definitions and exports")
    need(set(new_unit["signatures"]) == set(old_unit["signatures"]) | set(missing), "only required import declarations added")
    need(all(new_unit["signatures"][n] == signature for n, signature in old_unit["signatures"].items()), "all original declarations/ABIs retained")
    need(set(new_unit["imports"]) == set(old_unit["imports"]) | set(missing), "no existing import removed")
    if inserted:
        need(after_raw[offset:offset + len(inserted)] == inserted, "exact import forward")
    return after_raw, {"unit": unit_name, "added_symbols": missing, "offset": offset,
                       "inserted_utf8": inserted.decode(), "inserted": pin(inserted),
                       "declarations": [{"name": name, "utf8": raw.decode(), **pin(raw)} for name, raw in declarations]}


def combined_capacity_graph(B, parsed, capacity):
    graph = parsed["calls"]
    proof = {}
    for alias, row in sorted(capacity["functions"].items()):
        canonical = row["canonical"]
        need(graph[alias] == {canonical}, "actual capacity forwarding graph")
        before = checked_text(row["canonical_before"], canonical)
        need(parsed["definitions"][canonical] == before, "actual canonical unchanged")
        gray, done, order = set(), set(), []
        def visit(name):
            need(name != alias, "capacity alias reentry")
            need(name in graph, "unknown capacity reachable callee: " + name)
            if name in done:
                return
            need(name not in gray, "cycle in capacity reachable graph: " + name)
            gray.add(name)
            for target in sorted(graph[name]):
                visit(target)
            gray.remove(name)
            done.add(name)
            order.append(name)
        visit(canonical)
        proof[alias] = {"canonical": canonical, "reachable": sorted(done), "nodes": len(done),
                        "reverse_topological_order": order, "unknown": [], "cycles": []}
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-index", required=True, type=Path)
    parser.add_argument("--source-index-sha256", default=PARENT_SHA)
    parser.add_argument("--guards", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    started = time.monotonic()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    phase = "whole110 input"
    inputs = {}
    try:
        index_raw = args.source_index.read_bytes()
        need(pin(index_raw) == {"bytes": 39023, "sha256": PARENT_SHA}
             and args.source_index_sha256 == PARENT_SHA, "immutable selected parent endpoint")
        inputs[str(args.source_index)] = pin(index_raw)
        original = json.loads(index_raw)
        groups = {}
        for group, (_, count) in GROUPS.items():
            need(len(original[group]) == count, "exact group population")
            groups[group] = {}
            for name, row in original[group].items():
                groups[group][name] = read(row)
                inputs[row["path"]] = pin(groups[group][name])
        bpath = original["source82"]["tools/current_runtime/build.py"]["path"]
        B = module("original_c32_builder", groups["source82"]["tools/current_runtime/build.py"], bpath)
        need(len(B.LIMITS) == 14 and B.LIMITS == original["limits"], "same original14")
        manifest = json.loads(groups["source82"][PREFIX + "manifest.json"])
        runtime_name = PREFIX + manifest["runtime"]["path"]
        old_parsed = B.parse_source(groups["source82"][runtime_name])
        need(all(old_parsed[k] == original[k] for k in ("functions", "blocks", "instructions")), "exact indexed parent counts")
        need(original["functions"] == 4461 and original["unit_count"] == 64
             and len(manifest["units"]) == 64, "fixed4461 functions and64 physical units")
        need(set(manifest) == {"name", "runtime", "schema", "units"}
             and all(set(entry) == {"name", "path", "sha256"} for entry in manifest["units"]),
             "source-only manifest without stale object/native expectations")
        old_units, physical_owners = {}, {}
        for entry in manifest["units"]:
            name = PREFIX + entry["path"]
            unit = B.parse_source(groups["source82"][name], unit=True)
            old_units[name] = unit
            for function in unit["definitions"]:
                physical_owners.setdefault(function, []).append(name)
        phase = "whole47 native and selected2 client edits"
        replacements, client_changes, route_details, capacity = route_edits(B, original, old_parsed, groups, inputs)
        need(len(replacements) == 47 and set(replacements) == set(EXPECTED_OWNERS), "frozen exact47 names")
        newgroups = {g: dict(rows) for g, rows in groups.items()}
        inverse = {"native_functions": {}, "client_methods": {}, "owner_imports": {}, "capacity_graph": {}}
        for function, after in replacements.items():
            before = old_parsed["definitions"][function]
            owners = physical_owners.get(function, [])
            need(owners == [EXPECTED_OWNERS[function]], "one exact physical owner for " + function)
            need(old_units[owners[0]]["definitions"][function] == before, "entire original owner body")
            for name in [runtime_name] + owners:
                newgroups["source82"][name] = replacement(newgroups["source82"][name], before.decode(), after.decode())
            inverse["native_functions"][function] = {
                "before": pin(before), "after": pin(after),
                "whole_before_utf8": before.decode(), "whole_after_utf8": after.decode(),
                "physical_owners": owners, "route": route_details[function]}
        changed_owners = set(EXPECTED_OWNERS.values())
        need(len(changed_owners) == 19, "exact19 existing physical owners")
        candidate_definitions = {name: replacements.get(name, body) for name, body in old_parsed["definitions"].items()}
        for entry in manifest["units"]:
            owner = PREFIX + entry["path"]
            raw, import_record = added_imports(B, owner, groups["source82"][owner], newgroups["source82"][owner],
                                               old_units[owner], replacements, candidate_definitions)
            need(owner in changed_owners or (raw == groups["source82"][owner] and not import_record["added_symbols"]),
                 "no extra physical owner changed")
            newgroups["source82"][owner] = raw
            inverse["owner_imports"][owner] = import_record
            restored = raw
            inserted = import_record["inserted_utf8"].encode()
            if inserted:
                offset = import_record["offset"]
                need(restored[offset:offset + len(inserted)] == inserted, "complete import reverse")
                restored = restored[:offset] + restored[offset + len(inserted):]
            for function, after in reversed(list(replacements.items())):
                if EXPECTED_OWNERS[function] == owner:
                    restored = replacement(restored, after.decode(), old_parsed["definitions"][function].decode())
            need(restored == groups["source82"][owner], "whole physical unit inverse including imports")
        restored_runtime = newgroups["source82"][runtime_name]
        for name, after in reversed(list(replacements.items())):
            restored_runtime = replacement(restored_runtime, after.decode(), old_parsed["definitions"][name].decode())
        need(restored_runtime == groups["source82"][runtime_name], "entire aggregate inverse")
        for key, (before, after) in client_changes.items():
            group, name = key.split("/", 1)
            need(newgroups[group][name] == before, "selected whole client source")
            newgroups[group][name] = after
            need(replacement(after, after.decode(), before.decode()) == before, "selected whole client inverse")
            inverse["client_methods"][key] = {"before": pin(before), "after": pin(after),
                                             "whole_before_utf8": before.decode(), "whole_after_utf8": after.decode()}
        for group in ("client14", "canonical_client14"):
            need({name for name in groups[group] if groups[group][name] != newgroups[group][name]}
                 == {"heptatorch/_rankn.py"}, "exactly one selected client member changes per group")
        need(newgroups["source82"]["client/heptatorch/_rankn.py"] == groups["source82"]["client/heptatorch/_rankn.py"],
             "preserve the distinct third source82 historical rankn mirror")
        runtime = newgroups["source82"][runtime_name]
        parsed = B.parse_source(runtime)
        need(parsed["signatures"] == old_parsed["signatures"], "all aggregate ABIs unchanged")
        need({n for n in parsed["definitions"] if parsed["definitions"][n] != old_parsed["definitions"][n]} == set(replacements), "exact47 complete native function changes")
        need(parsed["functions"] == old_parsed["functions"] == 4461
             and parsed["blocks"] == old_parsed["blocks"] - 20
             and parsed["instructions"] == old_parsed["instructions"] - 61
             and len(runtime) == len(groups["source82"][runtime_name]) + 6757, "exact47 combined source deltas")
        inverse["capacity_graph"] = combined_capacity_graph(B, parsed, capacity)
        need({name: row["nodes"] for name, row in inverse["capacity_graph"].items()} == {
            "native_tensor_contiguous_is_channels_last": 6,
            "normalization_cast_guard_retired_token_r46_v1": 4,
            "tad218_previous_tensor_row_release": 345,
            "typedviewinline2776_header": 21,
            "typedviewinline2776_previous_header": 21,
            "u1524_rankn_i64_default_dense": 12,
            "ua2019_dtype_original_graph_node_release": 559,
            "ua2019_gradient_shape_matches": 6,
            "ua2019_u1542_rankn_adview_public_state_valid": 208}, "exact combined47 capacity reachable populations")
        manifest["name"] = "highcomplex196_forward9_combined47_on_bf27_r47_v1"
        manifest["runtime"] = {**manifest["runtime"], "sha256": pin(runtime)["sha256"], **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        for entry in manifest["units"]:
            entry["sha256"] = pin(newgroups["source82"][PREFIX + entry["path"]])["sha256"]
        newgroups["source82"][PREFIX + "manifest.json"] = enc(manifest)
        index = {**original, "schema": "r47.highcomplex196-forward9-combined47-on-bf27.index.v1",
                 "parent_index": {"path": str(args.source_index), **pin(index_raw)},
                 "compiler": None, "native": None, "full_SOURCE_admission": None,
                 "actual_structure": True, "actual_source": False, "actual_model": None, "actual_cold": None, "actual_native": None,
                 "highrank_C32_qualification": None, "highcomplex196_qualification": None, "actual_image_bytes": None, "actual_stack": None,
                 "warning_scope": "Structure-only combined47 candidate; all semantic, Owner, cold and native observations must be obtained on this candidate.",
                 "limits": B.LIMITS, **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        changes = []
        for group, (directory, _) in GROUPS.items():
            index[group] = {}
            for name, raw in newgroups[group].items():
                need(not Path(name).is_absolute() and ".." not in Path(name).parts, "safe member path")
                index[group][name] = put(out / "candidate" / directory / name, raw)
                if name.endswith(".py"):
                    ast.parse(raw, filename=name)
                if raw != groups[group][name]:
                    changes.append({"group": group, "name": name, "before": pin(groups[group][name]), "after": pin(raw)})
        expected_changes = {("source82", name) for name in {runtime_name, PREFIX + "manifest.json", *EXPECTED_OWNERS.values()}}
        expected_changes |= {tuple(key.split("/", 1)) for key in SELECTED_CLIENTS}
        need(len(expected_changes) == 23 and len(changes) == 23
             and {(x["group"], x["name"]) for x in changes} == expected_changes, "exact23 changed physical members and87 unchanged")
        source_root = out / "candidate" / "source82" / PREFIX
        runtime, units, summary = B.check_sources(manifest, source_root,
             lambda p, sha: read({"path": str(p), "bytes": p.stat().st_size, "sha256": sha}))
        index["external_calls"] = sum(sum(t.decode() in u["imports"] for t in B.CALL.findall(body)) for _, _, u in units for body in u["definitions"].values())
        index["external_calls_definition"] = "all64 imported call occurrences, including both support units"
        old_external_calls = sum(sum(t.decode() in unit["imports"] for t in B.CALL.findall(body))
                                 for unit in old_units.values() for body in unit["definitions"].values())
        need(old_external_calls == original["external_calls"], "actual all64 parent external count")
        need(len(units) == 64 and summary["complete_core_bodies_matched"] == 4461
             and B.LIMITS == original["limits"] and len(B.LIMITS) == 14, "full original64/14 checks remain fixed")
        phase = "complete original SSA declaration CFG guards"
        guards = {}
        for name, (size, sha) in GUARD_PINS.items():
            row = {"path": str(args.guards / name), "bytes": size, "sha256": sha}
            guards[name] = read(row)
            inputs[row["path"]] = pin(guards[name])
        SG = module("original_ssa_capacity", guards["NATIVE_SSA_CAPACITY_GUARD.py"], args.guards / "NATIVE_SSA_CAPACITY_GUARD.py")
        DU = module("original_unique_declarations", guards["SSA_DECLARATION_UNIQUENESS.py"], args.guards / "SSA_DECLARATION_UNIQUENESS.py")
        CFG = module("original_complete_cfg", guards["CFG_EQUIVALENCE.py"], args.guards / "CFG_EQUIVALENCE.py")
        negative_decl = DU.negative_controls()
        negative_cfg = CFG.negative_controls(json.loads(guards["SPEC.original.json"]))
        ssa = SG.verify(B, runtime, units, guards["SSA_CHECK.original.py"], guards["SSA_PROFILE.json"])
        declarations = DU.scan(B, runtime, units)
        cfg = CFG.all_cfg(B, runtime, units)
        proof_raw = enc(dict(ssa=ssa, declarations=declarations, cfg=cfg, negative_declarations=negative_decl,
                             negative_cfg=negative_cfg, capacity9_combined_graph=inverse["capacity_graph"]))
        proof = put(out / "COMPLETE_ORIGINAL_STRUCTURE_PROOF.json.zlib", zlib.compress(proof_raw, 1))
        need(zlib.decompress(Path(proof["path"]).read_bytes()) == proof_raw, "complete structure proof readback")
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and ssa["maximum_highest_slot"] <= 2047, "original SSA capacity")
        need(declarations["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "whole declarations")
        need(cfg["status"] == "PASS_ALL_NATIVE_CFG_REACHABILITY", "all original CFGs")
        need(all(x["aggregate_functions"] == parsed["functions"] and x["unit_function_instances"] == sum(unit["functions"] for _, _, unit in units) for x in (ssa, declarations, cfg)), "complete aggregate and all64 function populations")
        inverse_raw = enc(inverse)
        inverse_pin = put(out / "WHOLE_ROUTES_INVERSE.json.zlib", zlib.compress(inverse_raw, 1))
        need(zlib.decompress(Path(inverse_pin["path"]).read_bytes()) == inverse_raw, "whole route inverse readback")
        whole_inverse = {"schema": "r47.highcomplex196-forward9-combined47.complete110-inverse.v1",
                         "before_index": original, "after_index": index, "groups": {},
                         "changed_members": [], "whole_forward_inverse": True}
        for group in GROUPS:
            whole_inverse["groups"][group] = {}
            for name, before in groups[group].items():
                after = newgroups[group][name]
                whole_inverse["groups"][group][name] = {"before": pin(before), "after": pin(after),
                    "before_utf8": before.decode(), "after_utf8": after.decode()}
                if before != after:
                    whole_inverse["changed_members"].append(group + "/" + name)
        whole_raw = enc(whole_inverse)
        whole_packed = put(out / "COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib", zlib.compress(whole_raw, 1))
        decoded_whole = zlib.decompress(Path(whole_packed["path"]).read_bytes())
        need(decoded_whole == whole_raw, "whole110 inverse encoded and decoded readback")
        checked_whole = json.loads(decoded_whole)
        checked_count = 0
        for group in GROUPS:
            need(set(checked_whole["groups"][group]) == set(groups[group]), "whole inverse complete group membership")
            for name, record in checked_whole["groups"][group].items():
                before, after = record["before_utf8"].encode(), record["after_utf8"].encode()
                need(before == groups[group][name] and after == newgroups[group][name]
                     and pin(before) == record["before"] and pin(after) == record["after"], "whole inverse endpoint identity")
                checked_count += 1
        need(checked_count == 110, "all110 before and after bodies decoded")
        whole_pin = {"compressed": whole_packed, "decoded": pin(whole_raw)}
        target = put(out / "STATIC_SOURCE_INDEX.json", enc(index))
        for group in GROUPS:
            for name, row in original[group].items():
                need(read(row) == groups[group][name], "parent final readback")
                need(read(index[group][name]) == newgroups[group][name], "fresh final readback")
        report = {"status": "PASS_HIGHCOMPLEX196_FORWARD9_COMBINED47_COMPLETE110_ORIGINAL64_14_STRUCTURE_ONLY",
                  "source_index": target, "parent_index": index["parent_index"], "summary": summary,
                  "limits": B.LIMITS, "changed_members": changes, "changed_native_functions": sorted(replacements),
                  "structure_proof": {"compressed": proof, "decoded": pin(proof_raw)}, "whole_routes_inverse": inverse_pin,
                  "full_source_inverse": whole_pin, "all64_units": len(units), "original14limits": B.LIMITS,
                  "counts": {k: parsed[k] for k in ("functions", "blocks", "instructions")},
                  "unit_function_instances": sum(unit["functions"] for _, _, unit in units),
                  "whole110_inverse_checked": True, "unchanged_members": 87, "all28_clients_unchanged": False,
                  "selected_client_changes": sorted(SELECTED_CLIENTS), "unchanged_selected_group_clients": 26,
                  "source82_historical_rankn_client_unchanged": True, "changed_physical_owners": sorted(changed_owners),
                  "capacity9_graph": inverse["capacity_graph"],
                  "owner_import_changes": {name: row for name, row in inverse["owner_imports"].items() if row["added_symbols"]},
                  "external_calls_before": old_external_calls, "external_calls_after": index["external_calls"],
                  "source_deltas": {"assignments": -61, "blocks": -20, "runtime_text_bytes": 6757},
                  "actual_image_bytes": None, "actual_stack": None, "Owner": None, "original196": None,
                  "semantic_models_executed": False, "full_SOURCE_gate_executed": False,
                  "maximum_ssa_slot": ssa["maximum_highest_slot"], "original_guard_inputs": inputs,
                  "all110_input_output_readback": True, "full_SOURCE_admission": None,
                  "compiler_executed": False, "native_executed": False, "elapsed_seconds": time.monotonic() - started}
        report_pin = put(out / "REPORT.json", enc(report))
        put(out / "HANDOFF.json", enc({"status": report["status"], "source_index": target, "report": report_pin,
            "parent_index": index["parent_index"], "assembly": str(out / "candidate"),
            "full_source_inverse": whole_pin, "structure_proof": report["structure_proof"],
            "compiler_executed": False, "native_executed": False, "full_SOURCE_admission": None}))
        print(json.dumps({k: report[k] for k in ("status", "source_index", "maximum_ssa_slot", "changed_native_functions", "elapsed_seconds")} | {"report": report_pin}, sort_keys=True), flush=True)
    except BaseException as error:
        put(out / "FAILURE.json", enc({"phase": phase, "type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc(), "inputs": inputs}))
        raise


if __name__ == "__main__":
    main()
