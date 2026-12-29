#!/usr/bin/env python3
"""Materialize exact R51 plus strict gradient lifecycle HIA; execute no native tools."""
import argparse
import ast
import copy
import hashlib
import json
import re
import sys
import time
import traceback
import types
from pathlib import Path

HERE = Path(__file__).absolute().parent
STATUS = "PASS_GRADIENT_STATE_SOURCE_ONLY"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base-assembly", "base-index", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("use python3 -I -S -B")
    dependencies = json.loads((HERE / "DEPENDENCIES.json").read_bytes())
    shared_path = HERE.parent / "highrank_half_leaf_source_r47_v1/SOURCE.py"
    shared_raw = shared_path.read_bytes()
    shared_pin = {"bytes": len(shared_raw), "sha256": hashlib.sha256(shared_raw).hexdigest()}
    if shared_pin != dependencies["shared_source"]:
        raise ValueError("pinned source materializer utilities")
    shared = types.ModuleType("_gradient_state_utilities")
    shared.__file__ = str(shared_path)
    exec(compile(shared_raw, str(shared_path), "exec"), shared.__dict__)
    need, read, pin, parse, encode, put = shared.need, shared.read, shared.pin, shared.parse, shared.encode, shared.put
    need(read(shared_path) == shared_raw, "stable regular source utilities")
    base, index_path, output = (p.absolute() for p in (args.base_assembly, args.base_index, args.output))
    need(base.is_dir() and not output.exists() and base != output and base not in output.parents and output not in base.parents and HERE not in output.parents, "fresh separate output")
    need(not any(p.is_symlink() for p in (output, *output.parents)), "regular output path")
    index_raw = read(index_path)
    old_index = parse(index_raw)
    need(pin(index_raw) == dependencies["base_index"], "fixed complete original R51 index")
    original_index_path = HERE.parents[2] / "runtime/retained_cast_r51/SOURCE_INDEX.json"
    original_index_raw = read(original_index_path, dependencies["original_r51_index"])
    need(old_index["original_index"] == pin(original_index_raw), "fixed original R51 manifest identity")
    spec_raw = read(HERE / "PATCH_SPEC.json", dependencies["patch"])
    spec = parse(spec_raw)
    helper_raw = read(HERE / "HELPERS.hepta", dependencies["helpers"])
    need(helper_raw == b"".join(row["whole_after"].encode() for row in spec["added_functions"]), "complete readable helper bodies")
    composition_raw = read(HERE / "COMPOSITION.json", dependencies["composition"])
    origin_raw = {name: read(HERE.parent / "highrank_half_complete_source_r47_v1/source" / name, expected) for name, expected in dependencies["origin"].items()}
    need(spec["origin"] == dependencies["origin"], "fixed whole original high196 recipes")
    dependency_raw = {name: read(HERE.parent / name, expected) for name, expected in dependencies["files"].items()}
    before = {}
    for group, directory, count in shared.GROUPS:
        root = base / directory
        need(len(old_index[group]) == count and not any(p.is_symlink() for p in root.rglob("*")), "complete regular source/client group")
        need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} == set(old_index[group]), "exact source/client tree membership")
        before[group] = {name: read(root / name, expected) for name, expected in old_index[group].items()}
    need(pin(before["source82"][shared.BP]) == shared.BUILDER, "original complete source checker")
    builder = shared.load("_gradient_state_builder", base / "source82" / shared.BP, before["source82"][shared.BP])
    need(builder.LIMITS == old_index["limits"], "all original limits")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.gradient-state.r53.source.v1", "status": "STARTING", "started_time_ns": time.time_ns(), "compiler_executed": False, "native_executed": False, "full_PyTorch_qualified": False, "actual_native": None, "actual_cold": None}
    try:
        def source_read(path, digest=None):
            raw = read(path)
            need(digest is None or pin(raw)["sha256"] == digest, "source identity")
            return raw

        manifest = parse(before["source82"][shared.MP])
        runtime, old_units, old_summary = builder.check_sources(manifest, base / "source82" / shared.PREFIX, source_read)
        old_parsed = builder.parse_source(runtime)
        for name, expected in spec["required_function_preimages"].items():
            need(pin(old_parsed["definitions"][name]) == expected, "reused complete HIA function: " + name)
        added_names = {row["name"] for row in spec["added_functions"]}
        changed_names = {row["name"] for row in spec["functions"]}
        need(added_names == set(['gradient_leaf_state_r53_v1', 'gradient_query_state_r53_v1', 'half_rankn_external_seed_valid_r47_v1']) and not (added_names & old_parsed["definitions"].keys()), "exact original half and strict lifecycle helpers")
        historical_names = set(parse(origin_raw["INNER_SPEC.json"])["functions"]) | set(parse(origin_raw["OUTER_SPEC.json"])["functions"])
        need(historical_names <= changed_names and changed_names == set(['backward_command', 'capacity_graph_classification_shared_r46_v1', 'complex_command_refusal_v1', 'dtype_original_graph_node_release', 'f32_grad_fill_previous_tensor_v1', 'gradient_assign', 'gradient_get_public', 'gradient_unbind', 'half_dtype_audit', 'leaf_requires_grad', 'native_f32_nograd_fill_admit_v1', 'native_f32_owned_graph_query_r46_v1', 'native_half_cast_fill_audit_r47_v1', 'native_half_owned_graph_type_admit_r47_v1', 'normalization_cast_backward_r46_v1', 'normalization_cast_real_gradient_layout_r47_v1', 'normalization_cast_seed_r46_v1', 'normalization_cast_selected_r46_v1', 'r41_rankn_strided_header', 'r43_view_edge_epoch_valid', 'r45_leaf_view_root_basic', 'r45_leaf_view_state_mode', 'rankn_cast_ad_header_r46_v1', 'rankn_descriptor_valid', 'rankn_to_copy_tensor', 'rankn_views_tensor', 'ranknmmad3128_audit_descriptor', 'ranknmmad3128_audit_dtype', 'ranknmmad3128_audit_f64', 'ranknmmad3128_audit_shape', 'ranknmmad3128_gradient_public', 'ranknshared3230_binding_count', 'record_body', 'retainedlayout_gradient_valid', 'retainedlayout_leaf_valid', 'scanad3845_basic', 'scanad3845_grad_get', 'scanad3845_input', 'state_header', 'strided60015_add_gradient', 'strided60015_allocate_gradient', 'strided60015_header', 'strided60015_scatter', 'strided60015_shape_equal', 'strided60015_span', 'strided_numeric_real_add_v1', 'stridedlayout60021_gather', 'stridedlayout60021_raw_scatter', 'stridedlayout60021_reduce', 'stridedretain60025_readonly_root_structure', 'stridedretain60025_root_structure', 'tensor_row_release', 'unifiedhalf2876_previous_tensor_row_release']), "exact full35 and gradient-state complete function set")
        need(len(spec["clients"]) == 3, "exact three new client bodies; both constructor dtype guards already admitted by parent")
        after = {group: dict(files) for group, files in before.items()}
        for row in spec["functions"]:
            old, new = row["whole_before"].encode(), row["whole_after"].encode()
            need(pin(old) == row["before"] and pin(new) == row["after"], "complete changed function identities")
            for name in (shared.RP, row["owner"]):
                after["source82"][name] = shared.replace(after["source82"][name], old, new)
        for row in spec["clients"]:
            group, name = row["group"], row["name"]
            old, new = row["whole_before"].encode(), row["whole_after"].encode()
            need(before[group][name] == old and pin(old) == row["before"] and pin(new) == row["after"], "whole current client preimage and complete final client")
            ast.parse(new, name)
            after[group][name] = new
        added_by_owner = {}
        for row in spec["added_functions"]:
            body = row["whole_after"].encode()
            need(pin(body) == row["after"], "complete new function identity")
            after["source82"][shared.RP] += body
            after["source82"][row["owner"]] += body
            added_by_owner.setdefault(row["owner"], []).append(row["name"])
        export_changes = []
        for owner, names in added_by_owner.items():
            raw = after["source82"][owner]
            match = re.search(rb"^exports\(([^\n]+)\)\n", raw, re.M)
            need(match is not None, "existing complete unit exports")
            old = match.group(0)
            new = old[:-2] + b"," + ",".join(names).encode() + b")\n"
            after["source82"][owner] = shared.replace(raw, old, new)
            export_changes.append((owner, old, new))
        final_parsed = builder.parse_source(after["source82"][shared.RP])
        need(set(final_parsed["definitions"]) == set(old_parsed["definitions"]) | added_names, "exact aggregate function membership")
        changed = {name for name, body in old_parsed["definitions"].items() if body != final_parsed["definitions"][name]}
        need(changed == changed_names, "all other complete HIA bodies unchanged")
        need(all(old_parsed["signatures"][name] == final_parsed["signatures"][name] for name in old_parsed["signatures"]), "all existing function ABIs unchanged")
        import_changes = []
        changed_owners = {row["owner"] for row in spec["functions"]} | set(added_by_owner)
        for owner in sorted(changed_owners):
            raw = after["source82"][owner]
            declared = {m.group(1).decode() for m in re.finditer(rb"^fn (\w+)\(", raw, re.M)}
            called = {m.group(1).decode() for m in re.finditer(rb'\{"function"\s*:\s*"([^"]+)"\}', raw)}
            imports = b""
            for name in sorted(called - declared):
                body = final_parsed["definitions"][name]
                header = body.split(b"\n", 1)[0]
                imports += re.sub(rb"entry\(\w+\)$", b"external()", header) + b"\n"
            if imports:
                anchor = re.search(rb"^exports\([^\n]+\)\n", raw, re.M).group(0)
                after["source82"][owner] = shared.replace(raw, anchor, anchor + imports)
                import_changes.append((owner, anchor, anchor + imports))
        pruned_units = []
        removed_unused_imports = {}
        for owner in sorted(changed_owners):
            old = after["source82"][owner]
            calls = {m.group(1).decode() for m in re.finditer(rb'\{"function"\s*:\s*"([^"]+)"\}', old)}
            raw = old
            removed = []
            for match in re.finditer(rb"^fn (\w+)\([^\n]* external\(\)\n", old, re.M):
                if match.group(1).decode() not in calls:
                    need(raw.count(match.group(0)) == 1, "unique unused declaration")
                    raw = raw.replace(match.group(0), b"", 1)
                    removed.append(match.group(1).decode())
            if removed:
                after["source82"][owner] = raw
                pruned_units.append((owner, old, raw))
                removed_unused_imports[owner] = removed
        expected = {key: final_parsed[key] for key in ("functions", "blocks", "instructions")}
        new_manifest = copy.deepcopy(manifest)
        need("expected_native_sha256" not in new_manifest, "no inherited native qualification")
        new_manifest["name"] = "current_gradient_state_r53_v1"
        new_manifest["runtime"].update(sha256=pin(after["source82"][shared.RP])["sha256"], **expected)
        for row in new_manifest["units"]:
            need("expected_object_sha256" not in row, "no inherited object qualification")
            row["sha256"] = pin(after["source82"][shared.PREFIX + "/" + row["path"]])["sha256"]
        after["source82"][shared.MP] = encode(new_manifest)
        endpoints = {group: {name: put(output / "candidate" / directory / name, raw) for name, raw in after[group].items()} for group, directory, _ in shared.GROUPS}
        final_runtime, units, summary = builder.check_sources(new_manifest, output / "candidate/source82" / shared.PREFIX, source_read)
        need(len(units) == 64 and final_runtime == after["source82"][shared.RP], "original complete 64-unit source gate")
        helpers = "alpha_block_capacity_source_r47_v1/original/"
        guard = shared.load("_gradient_state_ssa", HERE.parent / helpers / "NATIVE_SSA_CAPACITY_GUARD.py", dependency_raw[helpers + "NATIVE_SSA_CAPACITY_GUARD.py"])
        unique_guard = shared.load("_gradient_state_unique", HERE.parent / helpers / "SSA_DECLARATION_UNIQUENESS.py", dependency_raw[helpers + "SSA_DECLARATION_UNIQUENESS.py"])
        ssa = guard.verify(builder, final_runtime, units, dependency_raw[helpers + "SSA_CHECK.original.py"], dependency_raw[helpers + "SSA_PROFILE.json"])
        uniqueness = unique_guard.scan(builder, final_runtime, units)
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and uniqueness["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "native SSA capacity and declaration uniqueness")
        inverse = {group: dict(files) for group, files in after.items()}
        inverse["source82"][shared.MP] = before["source82"][shared.MP]
        for owner, old, new in reversed(pruned_units):
            need(inverse["source82"][owner] == new, "complete inverse of unused declaration pruning")
            inverse["source82"][owner] = old
        for owner, old, new in reversed(import_changes):
            inverse["source82"][owner] = shared.replace(inverse["source82"][owner], new, old)
        for owner, old, new in reversed(export_changes):
            inverse["source82"][owner] = shared.replace(inverse["source82"][owner], new, old)
        for row in reversed(spec["added_functions"]):
            body = row["whole_after"].encode()
            for name in (shared.RP, row["owner"]):
                need(inverse["source82"][name].count(body) == 1, "unique new complete body")
                inverse["source82"][name] = inverse["source82"][name].replace(body, b"", 1)
        for row in reversed(spec["functions"]):
            for name in (shared.RP, row["owner"]):
                inverse["source82"][name] = shared.replace(inverse["source82"][name], row["whole_after"].encode(), row["whole_before"].encode())
        for row in spec["clients"]:
            need(inverse[row["group"]][row["name"]] == row["whole_after"].encode(), "exact integrated client inverse preimage")
            inverse[row["group"]][row["name"]] = row["whole_before"].encode()
        need(inverse == before, "full source82/client28 exact inverse")
        for group, directory, _ in shared.GROUPS:
            for name, raw in before[group].items():
                need(read(base / directory / name) == raw and read(output / "candidate" / directory / name) == after[group][name], "all 110 physical readbacks")
        need(read(index_path) == index_raw and read(HERE / "PATCH_SPEC.json") == spec_raw and read(HERE / "HELPERS.hepta") == helper_raw and read(shared_path) == shared_raw, "unchanged complete recipe and parent index")
        need(read(HERE / "COMPOSITION.json") == composition_raw, "complete unchanged composition declaration")
        for name, raw in origin_raw.items():
            need(read(HERE.parent / "highrank_half_complete_source_r47_v1/source" / name) == raw, "unchanged complete original high196 recipe")
        for name, raw in dependency_raw.items():
            need(read(HERE.parent / name) == raw, "unchanged original source-check dependency")
        index = dict(schema="heptatorch.gradient-state.r53.index.v1", status=STATUS, **expected, unit_count=64, limits=builder.LIMITS, parent_index=dict(path=str(index_path), **pin(index_raw)), actual_source=True, actual_cold=None, actual_native=None, **endpoints)
        index["files"] = {directory + "/" + name: expected for group, directory, _ in shared.GROUPS for name, expected in endpoints[group].items()}
        source_index = put(output / "STATIC_SOURCE_INDEX.json", index)
        report.update(status=STATUS, assembly=str(output / "candidate"), source_index=source_index, counts=expected, limits=builder.LIMITS, changed_functions=sorted(changed), added_functions=sorted(added_names), removed_unused_imports=removed_unused_imports, unchanged_functions=len(old_parsed["definitions"])-len(changed), changed_client_files=len(spec["clients"]), client_changes=[row["group"]+"/"+row["name"] for row in spec["clients"]], original_high196_models_reexecuted=False, all110_exact_inverse=True, all64_original14_passed=True, all_native_ssa_passed=True, all_declarations_unique=True, maximum_ssa_slot=ssa["maximum_highest_slot"], before_module_summary=old_summary, after_module_summary=summary)
    except BaseException as error:
        report.update(status="FAIL_GRADIENT_STATE_SOURCE_ONLY", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    report["finished_time_ns"] = time.time_ns()
    receipt = put(output / "REPORT.json", report)
    put(output / "HANDOFF.json", dict(status=report["status"], report=receipt, source_index=report.get("source_index"), assembly=report.get("assembly")))
    print(json.dumps(dict(status=report["status"], report=receipt), sort_keys=True))
    return 0 if report["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
