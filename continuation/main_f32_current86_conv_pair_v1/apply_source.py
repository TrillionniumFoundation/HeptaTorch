#!/usr/bin/env python3
"""Materialize one Conv-pair SOURCE increment after the complete fourteen-forward reader.

Only the core prerequisite from the original ten-function CFG capsule executes
on the current parent. The original Conv transform retains both complete modes,
prefixes, typed scope, effect proof, and its original preparation failure history.
This producer performs SOURCE checks, not a compiler or numerical qualification.
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_fourteen_forward_v1/input.json","blob_sha":"948708d4aa556cb277717aa5f7e1b1067186a310","bytes":127531,"sha256":"e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c"}
PREFIX = "continuation/main_f32_current86_conv_pair_v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86-adamw-fourteen-conv-pair.input.v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
SOURCE = "tools/current_runtime/source/"
UNIT = SOURCE + "units/scan3920v1_19.hepta"
CORE = "conv2d_tracking_core_r46_v1"
FIRST = "conv_first_geometry"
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
    F = module(initial_read(path, PARENT), path, "conv_complete_fourteen_parent")
    fourteen_binding = F.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(fourteen_binding) == 6 and fourteen_binding[0] == root,
            "complete original six-slot fourteen-forward binding")
    R = fourteen_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent Conv-pair input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "fixed complete fourteen-forward parent and independent source profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete Conv-pair producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared source runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, F, R, fourteen_binding, I, input_fact


def construct(root, F, R, fourteen_binding, I, recovery_output,
              source_output, client_output, adamw_output, fourteen_output):
    parent = F.read_source(*fourteen_binding, recovery_output, source_output,
                           client_output, adamw_output, fourteen_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_FOURTEEN_FORWARD_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete fourteen-forward source and public client readback")
    A = fourteen_binding[1]
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    FD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    seed = R.decode(A.fixed(root, R, D["root_seed"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(FD["source82_after"], D["source82_before"])
            and R.same(FD["client14"], D["client14"])
            and R.same(FD["after_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"])
            and R.same(seed["source_metrics"]["runtime"], D["after_runtime"]),
            "exact complete4395 parent and new root seed")
    before = A.whole_tree(R, fourteen_output / "source82", D["source82_before"])
    client = A.whole_tree(R, fourteen_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "separate exact current82 and public14 domains")
    original = {path: A.fixed(root, R, pin, facts)
                for path, pin in D["original_capsule_files"].items()}
    conv = {path[len(D["original_conv_capsule_prefix"]):]: raw
            for path, raw in original.items()
            if path.startswith(D["original_conv_capsule_prefix"])}
    cfg = {path[len(D["original_cfg_capsule_prefix"]):]: raw
           for path, raw in original.items()
           if path.startswith(D["original_cfg_capsule_prefix"])}
    E, CE = R.decode(conv["SOURCE_INDEX.json"]), R.decode(cfg["SOURCE_INDEX.json"])
    require(conv["SOURCE_INDEX.json"] == A.fixed(root, R, D["original_source_index"], facts)
            and cfg["SOURCE_INDEX.json"] == A.fixed(root, R, D["original_cfg_source_index"], facts)
            and conv["TRANSPARENT_CFG_TRANSFORM.py"] == cfg["TRANSFORM.py"]
            and R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
            and R.same(E["limits"], CE["limits"])
            and R.same(E["limits"], D["original14_limits"])
            and set(E["variants"]) == {"conv-pair"}
            and set(CE["variants"]) == {"ten-transparent-cfg"},
            "complete original Conv/CFG source inputs and all14 limits")
    for rel, expected in E["parent"]["entrypoints"].items():
        require({k: identity(cfg[rel])[k] for k in ("bytes", "sha256")} == expected,
                "complete historical CFG entrypoint identity")
    require(R.same(E["parent82"], CE["variants"]["ten-transparent-cfg"]["after82"])
            and R.same(E["parent14"], CE["parent14"]),
            "original ten-CFG provenance retained separately from actual4395 parent")
    V = E["variants"]["conv-pair"]
    pre = D["prerequisite"]
    require(pre["name"] == CORE and pre["owner"] == "scan3920v1_19"
            and pre["actual_selected_function_count"] == 1
            and pre["other9_CFG_functions_not_applied"] is True
            and [r["name"] for r in D["changed_functions"]] == [CORE, FIRST]
            and D["added_function"]["name"] == HELPER,
            "one exact prerequisite, two complete changed bodies, and one helper")
    before_core = A.fixed(root, R, pre["before"], facts)
    projected_core = A.fixed(root, R, pre["after"], facts)
    require(projected_core == conv[V["changed"][CORE]["before"]["path"]],
            "complete core projection is the original Conv input")
    changes = {}
    after = dict(before)
    for rel in (RUNTIME, UNIT):
        after[rel] = A.replace_whole(after[rel], before_core, projected_core,
                                     "whole core prerequisite")
    for row in D["changed_functions"]:
        b = A.fixed(root, R, row["before"], facts)
        t = A.fixed(root, R, row["transform_before"], facts)
        a = A.fixed(root, R, row["after"], facts)
        require(row["owner"] == "scan3920v1_19" and row["name"] not in changes
                and t == conv[V["changed"][row["name"]]["before"]["path"]]
                and a == conv[V["changed"][row["name"]]["after"]["path"]]
                and (t == projected_core if row["name"] == CORE else t == b),
                "whole original transform predecessor, successor, and owner")
        changes[row["name"]] = (b, t, a)
        for rel in (RUNTIME, UNIT):
            after[rel] = A.replace_whole(after[rel], t, a, "whole " + row["name"])
    helper = A.fixed(root, R, D["added_function"]["definition"], facts)
    require(helper == conv[V["added"][HELPER]["function"]["path"]],
            "complete original shared helper")
    for rel in (RUNTIME, UNIT):
        require(after[rel].count(helper) == 0, "new helper absent before append")
        after[rel] += helper
    require(len(D["unit_header_operations"]) == 1, "one complete physical prefix change")
    for row in D["unit_header_operations"]:
        require(type(row["count"]) is int and row["count"] == 1
                and after[UNIT].startswith(row["before"].encode()),
                "fixed complete original unit prefix")
        after[UNIT] = A.replace_whole(after[UNIT], row["before"].encode(),
                                     row["after"].encode(), "complete unit prefix")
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
            "all complete candidate source82 and unchanged client14 identities")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "whole candidate equals independent immutable root-seed file")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 3
            and sum(before[n] == after[n] for n in before) == 79,
            "exact three source changes and79 complete unchanged files")
    for rel in (RUNTIME, UNIT):
        inverse = after[rel]
        if rel == UNIT:
            for row in reversed(D["unit_header_operations"]):
                inverse = A.replace_whole(inverse, row["after"].encode(),
                                          row["before"].encode(), "complete prefix inverse")
        require(inverse.endswith(helper), "complete appended helper inverse")
        inverse = inverse[:-len(helper)]
        for name, (_, t, a) in reversed(list(changes.items())):
            inverse = A.replace_whole(inverse, a, t, "whole Conv inverse " + name)
        inverse = A.replace_whole(inverse, projected_core, before_core,
                                  "whole single prerequisite inverse")
        require(inverse == before[rel], "complete runtime/unit inverse to4395")
    return before, after, client, D, E, CE, conv, cfg, parent, facts


def verify_typed_scope(R, B, CFG, parsed, names):
    rows = []
    for name in names:
        raw = parsed["definitions"][name]
        head, entry, blocks = CFG.parse(raw, name)
        _, environments = CFG.typed(blocks)
        dominators = CFG.dominators(blocks, entry)
        signature = parsed["signatures"][name]
        require(tuple(t.encode() for _, t in blocks[entry]["params"]) == signature[0]
                and signature[1] == (b"u64",), "complete scoped function entry and result ABI")
        calls = []
        for block_name, block in blocks.items():
            environment = environments[block_name]
            for line in block["lines"][:-1]:
                _, result_type, opcode, arguments, annotation = CFG.operation(line)
                if opcode != "call":
                    continue
                target = R.decode(annotation.encode())["function"]
                require(target in parsed["signatures"], "whole scoped call target")
                target_signature = parsed["signatures"][target]
                argument_types = tuple(environment[a].encode() for a in arguments)
                require(argument_types == target_signature[0]
                        and (result_type.encode(),) == target_signature[1]
                        and set(target_signature[2]).issubset(set(signature[2])),
                        "complete scoped call arguments/results/effects")
                calls.append({"block": block_name, "function": target,
                              "arguments": [t.decode() for t in argument_types],
                              "returns": result_type})
        rows.append({"name": name, "whole_function": identity(raw),
                     "blocks": len(blocks), "complete_call_ABIs": calls,
                     "whole_dominators": dominators,
                     "SSA_edge_and_return_types": True})
    require(len(rows) == 9, "same nine complete Conv scope functions")
    return rows


def verify_hia(root, A, R, B, before, after, D, E, CE, conv, cfg,
               old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in (
            (old_summary, old_external, D["before_counts"]),
            (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in
                    ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"],
                "complete parent and candidate SOURCE census")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    def owners(units):
        return {n: u["name"] for u, _, p in units
                if u["name"] not in B.SUPPORT for n in p["definitions"]}
    old_owners, new_owners = owners(old_units), owners(new_units)
    changes = {row["name"]: row for row in D["changed_functions"]}
    require(len(old["definitions"]) == 4395 and len(new["definitions"]) == 4396
            and set(changes) == {CORE, FIRST}
            and set(new["definitions"]) == set(old["definitions"]) | {HELPER},
            "complete4395 parent plus exactly one shared helper")
    for name, body in old["definitions"].items():
        wanted = (R.complete(R.relative(root, changes[name]["after"]["path"]),
                             changes[name]["after"])[0] if name in changes else body)
        require(new["definitions"][name] == wanted
                and old["signatures"][name] == new["signatures"][name]
                and body.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0]
                and old_owners[name] == new_owners[name],
                "complete old function, ABI, and owner: " + name)
    for name, row in changes.items():
        raw, _ = R.complete(R.relative(root, row["before"]["path"]), row["before"])
        require(old["definitions"][name] == raw and old_owners[name] == row["owner"],
                "exact changed-function full predecessor")
    raw, _ = R.complete(R.relative(root, D["added_function"]["definition"]["path"]),
                        D["added_function"]["definition"])
    require(new["definitions"][HELPER] == raw
            and new_owners[HELPER] == D["added_function"]["owner"] == "scan3920v1_19",
            "complete new function and declared owner")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine whole current86 repairs preserved")
    silu = D["whole_fourteen_Silu_unit"]["source_path"]
    require(old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[silu] == after[silu]
            and R.same(identity(after[silu]), {k: D["whole_fourteen_Silu_unit"]["pin"][k]
                                               for k in ("blob_sha", "bytes", "sha256")}),
            "complete AdamW reduce and fourteen-forward Silu unit preserved")
    require(R.same(new_summary["module_dependencies"], old_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "all64 parent module dependency edges preserved")
    old_map = {u["name"]: (u, b, p) for u, b, p in old_units}
    new_map = {u["name"]: (u, b, p) for u, b, p in new_units}
    require(list(old_map) == list(new_map) and len(new_map) == 64,
            "original64 module names and order")
    for name, (_, body, parsed) in old_map.items():
        _, following, candidate = new_map[name]
        require(candidate["imports"] == parsed["imports"],
                "every complete original unit import map preserved")
        for target, signature in parsed["signatures"].items():
            require(candidate["signatures"][target] == signature,
                    "all old unit signatures preserved")
        if name == "scan3920v1_19":
            require(candidate["exports"] == parsed["exports"] + [HELPER],
                    "original complete export order and one appended helper")
        else:
            require(body == following and candidate["exports"] == parsed["exports"],
                    "all63 other whole units unchanged")

    CFG = A.module(conv["TRANSPARENT_CFG_TRANSFORM.py"],
                   root / D["original_cfg_transform"]["path"], "original_conv_CFG")
    CGJ = A.module(cfg["rebuild.py"], root / D["original_cfg_rebuild"]["path"],
                   "original_CFG_arbitrary_prefix")
    T = A.module(conv["TRANSFORM.py"], root / D["original_transform"]["path"],
                 "original_complete_conv_pair_transform")
    J = A.module(conv["rebuild.py"], root / D["original_rebuild"]["path"],
                 "original_complete_conv_pair_history")
    V, CV = E["variants"]["conv-pair"], CE["variants"]["ten-transparent-cfg"]
    specifications = R.decode(cfg[CV["specifications"]["path"]])
    require(len(specifications) == 10
            and {s["name"] for s in specifications} == set(CV["changed"]),
            "complete ten original specifications retained as distinct provenance")
    selected = [s for s in specifications if s["name"] == CORE]
    require(len(selected) == 1 and selected[0]["gate"] == "b4"
            and selected[0]["tensor_parameters"] == ["v1", "v2"],
            "only the exact core prerequisite selected")
    projected, cfg_effect = CFG.apply(old["definitions"][CORE], selected[0])
    cr = CV["changed"][CORE]
    require(old["definitions"][CORE] == cfg[cr["before"]["path"]]
            and projected == cfg[cr["after"]["path"]]
            == conv[V["changed"][CORE]["before"]["path"]]
            and CGJ.enc(cfg_effect) == cfg[cr["effect"]["path"]],
            "original complete core CFG transform and whole effect recomputed")
    prefix = CGJ.arbitrary_prefix(CFG, old["definitions"][CORE], projected, cfg_effect)
    prefix_original = R.decode(cfg[CV["arbitrary_zero_nonzero_proofs"]["path"]])
    require(CGJ.enc(prefix) == CGJ.enc(prefix_original[CORE]),
            "original arbitrary zero/nonzero core prefix proof recomputed")
    cfg_scope = R.decode(cfg[cr["scope"]["path"]])
    require(cfg_scope["target"] == CORE and cfg_scope["owner"] == old_owners[CORE]
            and cfg_scope["typed_ABI"] == repr(old["signatures"][CORE])
            and cfg_scope["complete_before"] == CGJ.pin(old["definitions"][CORE])
            and cfg_scope["complete_after"] == CGJ.pin(projected)
            and cfg_scope["gate_proof"] == cfg_effect["F32_gate"],
            "complete original single-core ABI and F32 gate scope")
    actual_cfg_callers = {}
    for unit, _, parsed in old_units:
        for name, body in parsed["definitions"].items():
            targets = B.CALL.findall(body)
            if CORE.encode() in targets:
                actual_cfg_callers[unit["name"] + "::" + name] = {
                    "function": CGJ.pin(body), "call_count": targets.count(CORE.encode()),
                    "typed_ABI": repr(parsed["signatures"][name])}
    require(R.same(actual_cfg_callers, cfg_scope["all_actual_unit_callers"]),
            "same complete current core caller population and ABIs")
    for name, expected in cfg_scope["original_guard_helpers"].items():
        require(CGJ.pin(old["definitions"][name]) == expected
                and old["definitions"][name] == new["definitions"][name]
                == cfg[CV["guards"][name]["path"]],
                "whole original CFG guard helper")
    for name in set(CV["changed"]) - {CORE}:
        require(old["definitions"][name] == new["definitions"][name],
                "other nine CFG bodies are not applied to this candidate")

    transformed, added, effect = T.apply(projected, old["definitions"][FIRST], CFG)
    require(set(transformed) == set(V["changed"]) == {CORE, FIRST}
            and set(added) == set(V["added"]) == {HELPER}
            and J.enc(effect) == conv[V["effect"]["path"]],
            "complete original Conv transform and full ordered-effect proof")
    for name, body in transformed.items():
        row = V["changed"][name]
        original_body = projected if name == CORE else old["definitions"][name]
        require(original_body == conv[row["before"]["path"]]
                and body == new["definitions"][name] == conv[row["after"]["path"]]
                and row["typed_ABI"] == repr(old["signatures"][name])
                and row["owner"] == new_owners[name] == "scan3920v1_19",
                "full original Conv predecessor, successor, ABI, and owner")
    row = V["added"][HELPER]
    require(added[HELPER] == new["definitions"][HELPER] == conv[row["function"]["path"]]
            and row["typed_ABI"] == repr(new["signatures"][HELPER])
            and row["owner"] == new_owners[HELPER],
            "full original shared helper and ABI")
    scope = R.decode(conv[V["scope"]["path"]])
    actual_callers = {}
    for target in (CORE, FIRST):
        actual_callers[target] = {}
        for name, body in old["definitions"].items():
            calls = B.CALL.findall(body)
            if target.encode() in calls:
                actual_callers[target][old_owners[name] + "::" + name] = {
                    "function": J.pin(body), "calls": calls.count(target.encode()),
                    "ABI_literal": repr(old["signatures"][name])}
        for label in actual_callers[target]:
            name = label.split("::", 1)[1]
            require(old["definitions"][name] == new["definitions"][name]
                    == conv[V["scope_functions"][name]["path"]],
                    "all complete original Conv caller bodies unchanged")
    require(R.same(actual_callers, scope["all_actual_callers"]),
            "complete original Conv caller population, counts, and ABIs")
    for name, expected in scope["guards"].items():
        require(J.pin(old["definitions"][name]) == expected
                and old["definitions"][name] == new["definitions"][name]
                == conv[V["scope_functions"][name]["path"]],
                "all complete original Conv guard bodies unchanged")
    helper_callers = {name for name, body in new["definitions"].items()
                      if HELPER.encode() in B.CALL.findall(body)}
    require(helper_callers == {CORE, FIRST}
            and scope["only_helper_callers"] == {CORE: 0, FIRST: 1}
            and all(effect["fixed_mode_projections"][name]["fixed_mode"] == mode
                    for mode, name in enumerate((CORE, FIRST))),
            "only two fixed-mode wrapper callers")
    prefixes = {CORE: T.prove_literal_zero_prefix(projected, CORE, CFG),
                FIRST: T.prove_literal_zero_prefix(old["definitions"][FIRST], FIRST, CFG)}
    require(J.enc(prefixes) == conv[V["arbitrary_zero_nonzero_proofs"]["path"]],
            "both full arbitrary zero/nonzero Conv prefix proofs recomputed")
    typed = verify_typed_scope(R, B, CFG, new, D["scope_typed_functions"])
    J.verify_history(root / D["original_conv_capsule_prefix"], V)
    return {"source_summary": new_summary, "external_calls": new_external,
            "whole4393_other_functions_unchanged": True,
            "all4395_old_function_ABIs_and_owners_preserved": True,
            "all9_current86_repairs_preserved": True,
            "whole_AdamW_reduce_and_fourteen_Silu_preserved": True,
            "other63_units_whole_unchanged": True,
            "actual_CFG_prerequisite_functions": [CORE],
            "other9_CFG_functions_whole_unchanged": True,
            "original_CFG_effect_recomputed": identity(CGJ.enc(cfg_effect)),
            "original_CFG_arbitrary_prefix_recomputed": identity(CGJ.enc(prefix)),
            "original_Conv_effect_recomputed": identity(J.enc(effect)),
            "original_Conv_prefix_proofs_recomputed": identity(J.enc(prefixes)),
            "original_Conv_effect_phase_order_text_retained_as_history":
                effect["explicit_phase_order"],
            "actual_phase_order": ["current4395 complete readback",
                                  "only core transparent CFG prerequisite",
                                  "original complete Conv pair transform"],
            "original_scope_callers": actual_callers,
            "complete_typed_source_scope": typed,
            "original8_history_records_and_failed_preparation_preserved": True,
            "original14_limits": B.LIMITS}


def calculate(root, F, R, fourteen_binding, I, input_fact, recovery_output,
              source_output, client_output, adamw_output, fourteen_output, output):
    before, after, client, D, E, CE, conv, cfg, parent, facts = construct(
        root, F, R, fourteen_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output)
    A = fourteen_binding[1]
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete Conv-pair products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical candidate equals fixed derivation")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER, "Conv_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "complete builder and all14 original limits preserved")
    prior = A.check_sources(B, R, fourteen_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, E, CE, conv, cfg,
                       prior, candidate)
    C = fourteen_binding[3][1]
    for name, body in client.items():
        compile(body, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete public14 import/export facts unchanged from4395 parent")
    return {"schema": "heptatorch.main-f32-current86-adamw-fourteen-conv-pair.report.v1",
            "status": "PASS_COMPLETE_CONV_PAIR_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_fourteen_forward_source_readback": parent,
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


def read_source(root, F, R, fourteen_binding, I, input_fact, recovery_output,
                source_output, client_output, adamw_output, fourteen_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, F, R, fourteen_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent Conv-pair report bytes and whole value")
    return {"status": "PASS_COMPLETE_STOPPED_CONV_PAIR_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, F, R, fourteen_binding, I, input_fact, recovery_output,
               source_output, client_output, adamw_output, fourteen_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents
                    and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output)),
            "fresh output independent of all verified source/client trees")
    _, source, client, _, _, _, _, _, _, _ = construct(
        root, F, R, fourteen_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, F, R, fourteen_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, F, R, fourteen_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "fourteen-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
