#!/usr/bin/env python3
"""Project Conv helper block parameters after the complete remaining-nine reader.

Both original mode and post-mode transforms, full fixed-point proof values,
complete callers, typed contracts and historical records remain mandatory.
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_remaining_cfg_v1/apply_source.py","blob_sha":"eabcb25c676c03535db91400e45ac8ea2a32974b","bytes":26626,"sha256":"1244168f052cc2ddb675bfabebb748d73614a2d215eacc897c2723333cda213c"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_remaining_cfg_v1/input.json","blob_sha":"3c4e59b2ab46ae818df1dabb2390182c11b3c6c0","bytes":156111,"sha256":"96caaa3adf87f58716359f64017ff759672db311709c734269f776dcc1ef36f1"}
PREFIX = "continuation/main_f32_current86_conv_parameters_v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86.conv-parameters.input.v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
SOURCE = "tools/current_runtime/source/"
HELPER = "capacity_f32_conv2d_forward_body_r46_v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def bind(repository, input_path, input_sha256):
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "complete_remaining_CFG_parent")
    remaining_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(remaining_binding) == 6 and remaining_binding[0] == root,
            "complete original six-slot remaining-CFG binding")
    R = remaining_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent Conv parameter input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "complete fixed remaining-CFG parent and independent SOURCE profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete Conv parameter producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, P, R, remaining_binding, I, input_fact



def read_capsules(root, A, R, D, facts):
    capsules = []
    for role, item in zip(("mode", "post_mode"), D["original_capsules"]):
        require(item["role"] == role, "ordered original mode then post-mode capsules")
        prefix = item["prefix"]
        raws = {path[len(prefix):]: A.fixed(root, R, pin, facts)
                for path, pin in item["files"].items() if path.startswith(prefix)}
        require(len(raws) == len(item["files"]), "complete original namespace closure")
        E = R.decode(raws["SOURCE_INDEX.json"])
        require(R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14,
                "all14 original limits unchanged")
        variant = "conv-mode" if role == "mode" else "conv-post-mode"
        require(set(E["variants"]) == {variant}, "exact original source variant")
        V = E["variants"][variant]
        transform = V["transform"]
        extraction = R.decode(raws[V["transform_extraction"]["path"]])
        require((extraction["public_prefix"] + extraction["selected_function"]).encode()
                == raws[transform["path"]], "complete original transform extraction")
        G = A.module(raws[transform["path"]], root / prefix / transform["path"],
                     "fixed_Conv_" + role + "_projection")
        J = A.module(raws["rebuild.py"], root / prefix / "rebuild.py",
                     "fixed_historical_Conv_" + role + "_reader")
        CFG = A.module(raws[V["cfg_transform"]["path"]],
                       root / prefix / V["cfg_transform"]["path"],
                       "fixed_Conv_" + role + "_typed_CFG")
        require(set(V["changed"]) == {HELPER}
                and V["changed"][HELPER]["owner"] == "scan3920v1_19",
                "one original helper and original unit owner")
        for key in ("index", "transform", "rebuild", "cfg_transform"):
            pin = item[key]
            require(A.fixed(root, R, pin, facts) == raws[pin["path"][len(prefix):]],
                    "exact fixed complete original program")
        def local_read(path, expected=None, raw_map=raws, reader=J):
            rel = str(path)
            reader.safe(rel)
            require(rel in raw_map, "original transform read stays in declared capsule")
            raw = raw_map[rel]
            if expected is not None:
                require(reader.pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
                        "complete original fixed projection input")
            return raw
        capsules.append((item, E, V, raws, G, J, CFG, local_read))
    require(len(capsules) == len(D["original_capsules"]) == 2
            and capsules[0][3][capsules[0][2]["cfg_transform"]["path"]]
            == capsules[1][3][capsules[1][2]["cfg_transform"]["path"]],
            "two independent capsules share the complete original typed CFG")
    original = A.fixed(root, R, D["original_pair_rebuild"], facts)
    for item, E, _, raws, _, J, _, _ in capsules:
        inverse = R.decode(raws[E["rebuild_inverse"]["path"]])
        require(J.pin(original) == inverse["before"]
                and J.pin(raws["rebuild.py"]) == inverse["after"],
                "complete historical rebuild endpoints")
        work = original
        for edit in inverse["edits"]:
            before, after = edit["before"].encode(), edit["after"].encode()
            require(work.count(before) == 1, "unique complete historical rebuild change")
            work = work.replace(before, after, 1)
        require(work == raws["rebuild.py"], "whole historical rebuild forward")
        for edit in reversed(inverse["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            require(work.count(after) == 1, "unique complete historical rebuild inverse")
            work = work.replace(after, before, 1)
        require(work == original, "whole historical rebuild inverse")
        original = raws["rebuild.py"]
    return capsules


def project_helper(B, capsules, before):
    mode, post = capsules
    _, _, MV, mr, MG, _, _, mread = mode
    _, _, PV, pr, PG, _, _, pread = post
    require(before == mr[MV["changed"][HELPER]["before"]["path"]]
            == pr["functions/history/" + HELPER + ".hepta"],
            "complete current helper equals original pair predecessor")
    middle, mode_proof = MG.conv_projection(mread, MV["projection"], before)
    require(middle == mr[MV["changed"][HELPER]["after"]["path"]]
            == pr[PV["changed"][HELPER]["before"]["path"]],
            "original complete mode projection is exact post-mode predecessor")
    after, post_proof = PG.post_mode_projection(pread, PV["projection"], middle, B)
    require(after == pr[PV["changed"][HELPER]["after"]["path"]]
            and len(mode_proof["dead_mode_parameters"]) == 10
            and mode_proof["removed_edge_arguments"] == 29
            and post_proof["removed_parameter_count"] == 11
            and post_proof["removed_edge_arguments"] == 32
            and not any(v.startswith("cap_mode_")
                        for vs in post_proof["removed_parameters"].values() for v in vs),
            "original two projections and distinct removal populations")
    return middle, after, mode_proof, post_proof


def construct(root, P, R, remaining_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output):
    parent = P.read_source(*remaining_binding, recovery_output, source_output,
                           client_output, adamw_output, fourteen_output, conv_output,
                           remaining_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_REMAINING_CFG_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original remaining-nine SOURCE and current14 readback")
    A = remaining_binding[3][3][1]
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"]),
            "exact complete remaining-nine source82 and separate public14")
    before = A.whole_tree(R, remaining_output / "source82", D["source82_before"])
    client = A.whole_tree(R, remaining_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]), "exact complete output domains")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "all five complete parent after files retained as fixed inputs")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], R.LIMITS),
            "complete declared output identities, census and14 limits")
    capsules = read_capsules(root, A, R, D, facts)
    B = A.module(before[BUILDER], remaining_output / "source82" / BUILDER,
                 "unchanged_Conv_parameter_source_builder")
    require(R.same(B.LIMITS, R.LIMITS) and len(B.LIMITS) == 14,
            "unchanged complete builder with all14 limits")
    old = B.parse_source(before[RUNTIME])
    original = old["definitions"][HELPER]
    middle, projected, mode_proof, post_proof = project_helper(B, capsules, original)
    require(R.same(identity(original), D["changed_function"]["before"])
            and R.same(identity(middle), D["changed_function"]["middle"])
            and R.same(identity(projected), D["changed_function"]["after"]),
            "whole two-stage function identities")
    after = dict(before)
    for rel in (RUNTIME, D["changed_function"]["source_path"]):
        after[rel] = A.replace_whole(after[rel], original, middle, "whole original mode projection")
        after[rel] = A.replace_whole(after[rel], middle, projected, "whole original post-mode projection")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    manifest["name"] += D["manifest_name_suffix"]
    for k in ("functions", "blocks", "instructions"):
        manifest["runtime"][k] = D["after_counts"][k]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])
            and R.same({n: identity(b) for n, b in client.items()}, D["client14"]),
            "all complete candidate82 and unchanged14 identities")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "complete candidate equals fixed whole after file")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 3
            and sum(before[n] == after[n] for n in before) == 79,
            "one whole unit plus runtime and manifest;79 other source files retained")
    inverse = dict(after)
    for rel in (RUNTIME, D["changed_function"]["source_path"]):
        inverse[rel] = A.replace_whole(inverse[rel], projected, middle, "whole post-mode inverse")
        inverse[rel] = A.replace_whole(inverse[rel], middle, original, "whole mode inverse")
    inverse_manifest = copy.deepcopy(R.decode(after[MANIFEST]))
    require(inverse_manifest["name"].endswith(D["manifest_name_suffix"]),
            "exact manifest suffix inverse")
    inverse_manifest["name"] = inverse_manifest["name"][:-len(D["manifest_name_suffix"])]
    for k in ("functions", "blocks", "instructions"):
        inverse_manifest["runtime"][k] = D["before_counts"][k]
    inverse_manifest["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in inverse_manifest["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(inverse_manifest)
    require(inverse == before, "all82 complete source bytes inverse to remaining-nine")
    return before, after, client, D, capsules, parent, facts, middle, mode_proof, post_proof

def verify_typed(R, G, parsed, names):
    rows = []
    for name in names:
        body = parsed["definitions"][name]
        head, entry, blocks = G.parse(body, name)
        _, environments = G.typed(blocks)
        dom = G.dominators(blocks, entry)
        signature = parsed["signatures"][name]
        require(tuple(t.encode() for _, t in blocks[entry]["params"]) == signature[0]
                and signature[1] == (b"u64",), "complete original entry/result ABI")
        calls = []
        for block_name, block in blocks.items():
            env = environments[block_name]
            for line in block["lines"][:-1]:
                _, result, opcode, args, annotation = G.operation(line)
                if opcode != "call":
                    continue
                target = R.decode(annotation.encode())["function"]
                require(target in parsed["signatures"], "complete call target")
                sig = parsed["signatures"][target]
                types_ = tuple(env[a].encode() for a in args)
                require(types_ == sig[0] and (result.encode(),) == sig[1]
                        and set(sig[2]).issubset(set(signature[2])),
                        "all complete call argument/result/effect contracts")
                calls.append({"block": block_name, "function": target,
                              "arguments": [t.decode() for t in types_], "returns": result})
        rows.append({"name": name, "whole_function": identity(body),
                     "blocks": len(blocks), "dominators": dom,
                     "complete_call_ABIs": calls, "SSA_edge_and_return_types": True})
    require(len(rows) == 1 and names == [HELPER], "the same complete Conv helper")
    return rows


def verify_projection_edges(B, CFG, before, after, removed, expected_edges):
    bh, be, old = CFG.parse(before, HELPER)
    ah, ae, new = CFG.parse(after, HELPER)
    require(bh == ah and be == ae == "b4" and list(old) == list(new) and len(old) == 36,
            "all36 blocks, order and original entry ABI retained")
    CFG.typed(old)
    CFG.typed(new)
    require(CFG.dominators(old, be) == CFG.dominators(new, ae),
            "complete original reachability and dominators retained")
    removed_edges = 0
    for name, block in old.items():
        following = new[name]
        gone = set(removed.get(name, []))
        require(following["params"] == [(n, t) for n, t in block["params"] if n not in gone]
                and block["lines"][:-1] == following["lines"][:-1],
                "ordered noncontrol operations and retained block parameters")
        def compare_edge(left, right):
            nonlocal removed_edges
            if "return" in left:
                require(left == right, "same complete return")
                return
            if "condition" in left:
                require(left["condition"] == right["condition"], "same original branch condition")
                compare_edge(left["true"], right["true"])
                compare_edge(left["false"], right["false"])
                return
            require(left["edge"] == right["edge"], "same original successor block")
            target = left["edge"]
            gone_target = set(removed.get(target, []))
            keep = [n not in gone_target for n, _ in old[target]["params"]]
            require(len(left["args"]) == len(keep)
                    and right["args"] == [a for a, k in zip(left["args"], keep) if k]
                    and not (set(right["args"]) & gone),
                    "exact corresponding successor arguments only")
            removed_edges += keep.count(False)
        compare_edge(CFG.term(block["lines"][-1]), CFG.term(following["lines"][-1]))
        for line in following["lines"]:
            require(not any(CFG.re.search(r"\b" + CFG.re.escape(n) + r"\b", line) for n in gone),
                    "removed parameter never remains referenced")
    recovered = ah + "".join(old[n]["header"] + "".join(new[n]["lines"][:-1])
                              + old[n]["lines"][-1] for n in new) + "end\n"
    require(recovered.encode() == before and removed_edges == expected_edges
            and B.CALL.findall(before) == B.CALL.findall(after),
            "complete function inverse and all ordered call sites")
    return {"whole_before": identity(before), "whole_after": identity(after),
            "blocks": len(old), "removed_parameters": removed,
            "removed_edge_arguments": removed_edges,
            "entry_ABI_preserved": True, "all_noncontrol_operations_byte_equal": True,
            "conditions_destinations_and_call_order_preserved": True,
            "whole_inverse_equal": True}


def verify_hia(root, A, R, B, before, after, D, capsules, middle, mode_proof,
               post_proof, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                        (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"], "complete actual SOURCE census")
    require(R.same(D["before_counts"], D["after_counts"])
            and old_external == new_external == 24242,
            "parameter projection preserves all block/instruction/function and call counts")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and set(old["definitions"]) == set(new["definitions"])
            and old_owners[HELPER] == "scan3920v1_19",
            "all4396 original signatures, names and owners retained")
    original, projected = old["definitions"][HELPER], new["definitions"][HELPER]
    mode, post = capsules
    _, _, MV, mr, MG, MJ, CFG, _ = mode
    _, _, PV, pr, PG, PJ, _, _ = post
    require(mode_proof == R.decode(mr[MV["projection"]["details"]["path"]])
            and post_proof == R.decode(pr[PV["projection"]["details"]["path"]]),
            "complete original proof values recomputed by both original transforms")
    mode_removed = {n: [v] for n, v in mode_proof["dead_mode_parameters"].items()}
    mode_edges = verify_projection_edges(B, CFG, original, middle, mode_removed, 29)
    post_edges = verify_projection_edges(B, CFG, middle, projected,
                                         post_proof["removed_parameters"], 32)
    require(identity(original)["bytes"] - identity(middle)["bytes"] == 598
            and identity(middle)["bytes"] - identity(projected)["bytes"] == 718,
            "exact source byte deltas of the separate projections")
    for name, raw in old["definitions"].items():
        require(raw.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0],
                "all original complete function headers")
        if name != HELPER:
            require(new["definitions"][name] == raw, "all4395 other whole functions")
    scopes = {}
    for item, E, V, raws, _, J, _, _ in capsules:
        scope = R.decode(raws[V["projection"]["scope"]["path"]])
        require(scope["owner"] == old_owners[HELPER] == V["changed"][HELPER]["owner"]
                and V["changed"][HELPER]["typed_ABI"] == repr(old["signatures"][HELPER]),
                "complete original helper owner and ABI")
        field = "body" if item["role"] == "mode" else "whole"
        calls = []
        for unit, _, parsed in new_units:
            for caller, raw in parsed["definitions"].items():
                count = B.CALL.findall(raw).count(HELPER.encode())
                if count:
                    calls.append({"owner": unit["name"], "function": caller, "count": count,
                                  field: J.pin(raw), "ABI": repr(parsed["signatures"][caller])})
        require(R.same(calls, scope["all_actual_helper_callers"]) and len(calls) == 2
                and {r["function"]: r["count"] for r in calls}
                == {"conv2d_tracking_core_r46_v1": 1, "conv_first_geometry": 1},
                "all complete original callers, count and typed ABI")
        for name, pin in V["wrappers"].items():
            require(old["definitions"][name] == new["definitions"][name] == raws[pin["path"]],
                    "original whole F32 wrappers and all validity prefixes")
            expected = (scope["wrapper_before"][name] if item["role"] == "mode"
                        else {k: scope["wrappers"][name][k] for k in ("bytes", "sha256")})
            require(J.pin(new["definitions"][name]) == expected, "complete original wrapper pin")
        require(scope["literal_modes"] == {"conv2d_tracking_core_r46_v1": 0,
                                          "conv_first_geometry": 1},
                "the original two literal mode routes")
        J.verify_history(root / item["prefix"], V)
        scopes[item["role"]] = {"complete_scope": scope, "actual_full_callers": calls,
                               "original_history": item["files"][item["prefix"] + V["history"]["path"]],
                               "original_historical_verify_history_called": True}
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine current86 whole repairs preserved")
    for row in D["retained_remaining9_functions"]:
        require(old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine complete remaining-CFG transformations preserved")
    require(old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[D["whole_fourteen_Silu_unit"]["source_path"]]
            == after[D["whole_fourteen_Silu_unit"]["source_path"]],
            "complete AdamW reduce and fourteen-forward unit preserved")
    old_maps = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_maps = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_maps) == list(new_maps) and len(old_maps) == 64,
            "all64 original module names and order")
    changed_units = []
    for name, (_, raw, parsed) in old_maps.items():
        _, following, follow_parsed = new_maps[name]
        require(parsed["imports"] == follow_parsed["imports"]
                and parsed["exports"] == follow_parsed["exports"]
                and parsed["signatures"] == follow_parsed["signatures"],
                "all64 complete imports, exports and typed ABI retained")
        if raw != following:
            changed_units.append(name)
    require(changed_units == ["scan3920v1_19"]
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "one changed unit,63 complete units retained and all module edges unchanged")
    mid = dict(old)
    mid["definitions"] = dict(old["definitions"])
    mid["definitions"][HELPER] = middle
    typed = {"before": verify_typed(R, CFG, old, [HELPER]),
             "mode": verify_typed(R, CFG, mid, [HELPER]),
             "post_mode": verify_typed(R, CFG, new, [HELPER])}
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4395_other_functions_whole_unchanged": True,
            "all63_other_units_whole_unchanged": True,
            "all_current86_AdamW_fourteen_Conv_remaining9_repairs_preserved": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "ordered_projection_functions": ["MODE_TRANSFORM.conv_projection",
                                            "POST_MODE_TRANSFORM.post_mode_projection"],
            "complete_original_mode_proof": identity(MJ.enc(mode_proof)),
            "complete_original_post_mode_proof": identity(PJ.enc(post_proof)),
            "mode_edges": mode_edges, "post_mode_edges": post_edges,
            "complete_caller_and_history_scopes": scopes, "typed_complete_states": typed,
            "original_mode8_history_records_2failures_preserved": True,
            "original_post_mode9_history_records_1failure_preserved": True,
            "original14_limits": B.LIMITS, "source_bytes_removed": 1316,
            "native_image_size_not_measured": True}


def calculate(root, P, R, remaining_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output, output):
    before, after, client, D, capsules, parent, facts, middle, mode_proof, post_proof = construct(
        root, P, R, remaining_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output)
    A = remaining_binding[3][3][1]
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete Conv parameter products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete candidate bytes equal fixed derivation")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "Conv_parameters_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, remaining_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, capsules, middle,
                       mode_proof, post_proof, prior, candidate)
    C = remaining_binding[3][3][3][1]
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.conv-parameters.report.v1",
            "status": "PASS_COMPLETE_CONV_PARAMETERS_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_remaining_CFG_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 3, "source82_unchanged": 79,
            "whole_client14": D["client14"], "client14_count": 14,
            "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
            "public_source_merge_complete": True, "cold_build_executed": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False,
            "independent_capsule_image_savings_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, remaining_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, remaining_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, remaining_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent Conv parameter report bytes and whole value")
    return {"status": "PASS_COMPLETE_STOPPED_CONV_PARAMETERS_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, remaining_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, remaining_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output)),
            "fresh independent output outside all verified source/client trees")
    _, source, client, _, _, _, _, _, _, _ = construct(
        root, P, R, remaining_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output, remaining_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, remaining_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, remaining_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output",
                 "remaining-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output", "remaining_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
