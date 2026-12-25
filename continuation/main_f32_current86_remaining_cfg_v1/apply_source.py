#!/usr/bin/env python3
"""Apply nine still-exact transparent-CFG changes after the complete4396 reader.

Original effects, before-callers, arbitrary zero/nonzero prefixes and historical
repairs remain mandatory. This is SOURCE-only; no image savings are inherited.
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"}
PREFIX = "continuation/main_f32_current86_remaining_cfg_v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86.remaining-cfg9.input.v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
SOURCE = "tools/current_runtime/source/"
EXCLUDED = "conv2d_tracking_core_r46_v1"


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
    P = module(initial_read(path, PARENT), path, "remaining_CFG_complete_conv_parent")
    conv_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(conv_binding) == 6 and conv_binding[0] == root,
            "complete original six-slot Conv binding")
    R = conv_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent remaining-CFG input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "complete fixed4396 parent and independent SOURCE profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete remaining-CFG producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, P, R, conv_binding, I, input_fact


def construct(root, P, R, conv_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output):
    parent = P.read_source(*conv_binding, recovery_output, source_output,
                           client_output, adamw_output, fourteen_output, conv_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_CONV_PAIR_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original4396 SOURCE and current14 readback")
    A = conv_binding[3][1]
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
            "complete current4396 parent, exact source82 and separate public14")
    before = A.whole_tree(R, conv_output / "source82", D["source82_before"])
    client = A.whole_tree(R, conv_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]), "exact complete output domains")
    cp = D["original_capsule_prefix"]
    cfg = {path[len(cp):]: A.fixed(root, R, pin, facts)
           for path, pin in D["original_capsule_files"].items()
           if path.startswith(cp)}
    require(len(cfg) == len(D["original_capsule_files"]),
            "all declared original capsule paths in fixed namespace")
    E = R.decode(cfg["SOURCE_INDEX.json"])
    require(cfg["SOURCE_INDEX.json"] == A.fixed(root, R, D["original_source_index"], facts)
            and cfg["TRANSFORM.py"] == A.fixed(root, R, D["original_transform"], facts)
            and cfg["rebuild.py"] == A.fixed(root, R, D["original_rebuild"], facts)
            and set(E["variants"]) == {"ten-transparent-cfg"}
            and R.same(E["limits"], R.LIMITS)
            and R.same(E["limits"], D["original14_limits"])
            and len(E["limits"]) == 14, "complete original transform and14 limits")
    V = E["variants"]["ten-transparent-cfg"]
    specs = R.decode(cfg[V["specifications"]["path"]])
    selected = [s for s in specs if s["name"] != EXCLUDED]
    require(len(specs) == 10 and len(selected) == 9
            and {s["name"] for s in specs} == set(V["changed"])
            and [s["name"] for s in selected] == D["original_ten_specs_selected_names"]
            and D["original_ten_specs_excluded_names"] == [EXCLUDED]
            and {r["name"] for r in D["changed_functions"]} == {s["name"] for s in selected},
            "only nine remaining original specifications; no core replay")
    after = dict(before)
    for row in D["changed_functions"]:
        n = row["name"]
        b = A.fixed(root, R, row["before"], facts)
        a = A.fixed(root, R, row["after"], facts)
        require(b == cfg[V["changed"][n]["before"]["path"]]
                and a == cfg[V["changed"][n]["after"]["path"]]
                and row["owner"] == V["changed"][n]["owner"]
                and row["source_path"] == SOURCE + "units/" + row["owner"] + ".hepta",
                "whole fixed original predecessor, successor and owner")
        for rel in (RUNTIME, row["source_path"]):
            after[rel] = A.replace_whole(after[rel], b, a, "whole remaining CFG " + n)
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
                "complete candidate equals fixed after file")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 6
            and sum(before[n] == after[n] for n in before) == 76,
            "four whole units plus runtime and manifest;76 unchanged files")
    inverse = dict(after)
    for row in reversed(D["changed_functions"]):
        b, a = cfg[V["changed"][row["name"]]["before"]["path"]], cfg[V["changed"][row["name"]]["after"]["path"]]
        for rel in (RUNTIME, row["source_path"]):
            inverse[rel] = A.replace_whole(inverse[rel], a, b, "whole CFG inverse")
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
    require(inverse == before, "all82 complete source bytes inverse to4396")
    return before, after, client, D, E, cfg, parent, facts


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
    require(len(rows) == 9, "same nine complete selected SOURCE functions")
    return rows


def verify_hia(root, A, R, B, before, after, D, E, cfg, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                        (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"], "complete actual SOURCE census")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and set(old["definitions"]) == set(new["definitions"]),
            "all4396 old signatures, names and owners retained")
    G = A.module(cfg["TRANSFORM.py"], root / D["original_transform"]["path"],
                 "original_remaining_transparent_CFG")
    J = A.module(cfg["rebuild.py"], root / D["original_rebuild"]["path"],
                 "original_remaining_CFG_rebuild")
    V = E["variants"]["ten-transparent-cfg"]
    specs = R.decode(cfg[V["specifications"]["path"]])
    specs = [s for s in specs if s["name"] != EXCLUDED]
    require(len(specs) == 9 and [s["name"] for s in specs]
            == D["original_ten_specs_selected_names"], "exact remaining nine original specs")
    changed = {s["name"] for s in specs}
    effects, prefixes, caller_scopes = {}, {}, {}
    pure = aliases = blocks_before = blocks_after = removed_external = 0
    old_maps = {u["name"]: (u, body, p) for u, body, p in old_units}
    for spec in specs:
        n, row = spec["name"], V["changed"][spec["name"]]
        body = old["definitions"][n]
        require(body == cfg[row["before"]["path"]], "whole current predecessor equals original")
        projected, effect = G.apply(body, spec)
        require(projected == cfg[row["after"]["path"]] == new["definitions"][n]
                and J.enc(effect) == cfg[row["effect"]["path"]],
                "original full transform and complete effect proof recomputed")
        scope = R.decode(cfg[row["scope"]["path"]])
        require(scope["target"] == n and scope["owner"] == old_owners[n] == row["owner"]
                and scope["typed_ABI"] == repr(old["signatures"][n])
                and scope["complete_before"] == J.pin(body)
                and scope["complete_after"] == J.pin(projected)
                and scope["gate_proof"] == effect["F32_gate"],
                "complete original owner/ABI/gate scope")
        actual = {}
        for unit, _, parsed in old_units:
            for caller, raw in parsed["definitions"].items():
                targets = B.CALL.findall(raw)
                if n.encode() in targets:
                    actual[unit["name"] + "::" + caller] = {
                        "function": J.pin(raw), "call_count": targets.count(n.encode()),
                        "typed_ABI": repr(parsed["signatures"][caller])}
        require(R.same(actual, scope["all_actual_unit_callers"]),
                "whole current before caller bodies/counts/ABIs equal original scope")
        for gn, pin in scope["original_guard_helpers"].items():
            require(J.pin(old["definitions"][gn]) == pin
                    and old["definitions"][gn] == new["definitions"][gn]
                    == cfg[V["guards"][gn]["path"]], "complete unchanged original guards")
        prefix = J.arbitrary_prefix(G, body, projected, effect)
        original_prefix = R.decode(cfg[V["arbitrary_zero_nonzero_proofs"]["path"]])[n]
        require(J.enc(prefix) == J.enc(original_prefix),
                "original arbitrary-u64 zero/nonzero prefix recomputed")
        effects[n], prefixes[n], caller_scopes[n] = effect, prefix, actual
        pure += len(effect["pure_removed_blocks"])
        aliases += len(effect["duplicate_terminal_aliases"])
        blocks_before += effect["before_blocks"]
        blocks_after += effect["after_blocks"]
        imports = old_maps[old_owners[n]][2]["imports"]
        removed_external += sum(t.decode() in imports
                                for line in effect["shared_terminal_call_lines"]
                                for t in B.CALL.findall(line.encode()))
    for name, raw in old["definitions"].items():
        require(raw.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0],
                "all complete original function headers")
        if name not in changed:
            require(new["definitions"][name] == raw, "all4387 other whole functions")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine current86 whole repairs preserved")
    for row in D["retained_conv_pair_functions"]:
        require(old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]),
                           {k: row["after"][k] for k in ("blob_sha", "bytes", "sha256")}),
                "complete Conv pair wrappers and helper preserved")
    require(old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[D["whole_fourteen_Silu_unit"]["source_path"]]
            == after[D["whole_fourteen_Silu_unit"]["source_path"]],
            "complete AdamW reduce and fourteen-forward unit retained")
    new_maps = {u["name"]: (u, body, p) for u, body, p in new_units}
    require(list(old_maps) == list(new_maps) and len(new_maps) == 64,
            "all64 original module names and order")
    changed_units = []
    for name, (_, raw, parsed) in old_maps.items():
        _, following, following_parsed = new_maps[name]
        require(parsed["imports"] == following_parsed["imports"]
                and parsed["exports"] == following_parsed["exports"]
                and parsed["signatures"] == following_parsed["signatures"],
                "all64 complete imports, exports and typed ABI unchanged")
        if raw != following:
            changed_units.append(name)
    require(set(changed_units) == {r["owner"] for r in D["changed_functions"]}
            == set(D["module_plan"]["changed_units"]) and len(changed_units) == 4
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "four changed units,60 preserved whole units,unchanged module edges")
    require((pure, aliases, blocks_before, blocks_after, removed_external) == (12, 16, 152, 124, 5)
            and new_external == old_external - removed_external == 24242,
            "exact nine-function source population and removed static external calls")
    typed_before = verify_typed(R, G, old, [s["name"] for s in specs])
    typed_after = verify_typed(R, G, new, [s["name"] for s in specs])
    J.verify_repair_history(root / D["original_capsule_prefix"], V)
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4387_other_functions_whole_unchanged": True,
            "all60_other_units_whole_unchanged": True,
            "all_current86_AdamW_fourteen_Conv_repairs_preserved": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "selected_original_functions": [s["name"] for s in specs],
            "complete_original_effects": {n: identity(J.enc(v)) for n, v in effects.items()},
            "complete_original_arbitrary_prefixes": {n: identity(J.enc(v)) for n, v in prefixes.items()},
            "whole_original_caller_scopes": caller_scopes,
            "caller_scope_domain": "same complete before4396 old_units for all nine",
            "typed_complete_before": typed_before, "typed_complete_after": typed_after,
            "original6_history_records_and2failures_preserved": True,
            "original14_limits": B.LIMITS, "native_image_size_not_measured": True}


def calculate(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, output):
    before, after, client, D, E, cfg, parent, facts = construct(
        root, P, R, conv_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output)
    A = conv_binding[3][1]
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete remaining-CFG products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete candidate bytes equal fixed derivation")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER, "remaining_CFG_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, conv_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, E, cfg, prior, candidate)
    C = conv_binding[3][3][1]
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.remaining-cfg9.report.v1",
            "status": "PASS_COMPLETE_REMAINING_CFG_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_conv_pair_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 6, "source82_unchanged": 76,
            "whole_client14": D["client14"], "client14_count": 14,
            "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
            "public_source_merge_complete": True, "cold_build_executed": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False,
            "independent_capsule_image_savings_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
                      client_output, adamw_output, fourteen_output, conv_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent remaining-CFG report bytes and whole value")
    return {"status": "PASS_COMPLETE_STOPPED_REMAINING_CFG_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output)),
            "fresh independent output outside all verified source/client trees")
    _, source, client, _, _, _, _, _ = construct(
        root, P, R, conv_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
                      client_output, adamw_output, fourteen_output, conv_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, conv_binding, I, input_fact, recovery_output, source_output,
                       client_output, adamw_output, fourteen_output, conv_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
