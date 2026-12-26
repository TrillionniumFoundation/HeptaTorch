#!/usr/bin/env python3
"""Materialize the fourteen-forward SOURCE increment after the complete AdamW reader.

The fixed original scope and effect-transform functions execute on their complete
original source. The real parent and candidate retain the original builder gates.
No compiler, native session, or Torch computation is performed by this producer.
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_adamw_v1/input.json","blob_sha":"dd845b5c9781571f0ccb07d673c034a4bab5f561","bytes":90232,"sha256":"557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af"}
PREFIX = "continuation/main_f32_current86_fourteen_forward_v1"
PROFILE = "main-f32-current86-adamw-fourteen-forward-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86-adamw-fourteen-forward.input.v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
SOURCE = "tools/current_runtime/source/"
UNIT = SOURCE + "units/silu_inplace_f32_forward_v1.hepta"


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
    A = module(initial_read(path, PARENT), path, "fourteen_complete_adamw_parent")
    adamw_binding = A.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(adamw_binding) == 6 and adamw_binding[0] == root,
            "complete original six-slot AdamW binding")
    R = adamw_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent fourteen-forward input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "fixed complete AdamW parent and independent source profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete fourteen-forward producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"],
            "complete declared source runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, A, R, adamw_binding, I, input_fact


def construct(root, A, R, adamw_binding, I, recovery_output,
              source_output, client_output, adamw_output):
    parent = A.read_source(*adamw_binding, recovery_output, source_output,
                           client_output, adamw_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_ADAMW_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete AdamW source and public client readback")
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    AD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    seed = R.decode(A.fixed(root, R, D["root_seed"], facts))
    RI = R.decode(A.fixed(root, R, D["original_recovery_input"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(AD["source82_after"], D["source82_before"])
            and R.same(AD["client14_after"], D["client14"])
            and R.same(AD["after_runtime"], D["before_runtime"])
            and R.same(RI["logical"]["parent82"], D["original_main_source82"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"])
            and R.same(seed["source_metrics"]["runtime"], D["after_runtime"]),
            "exact complete parents, historical main source, and new root seed")
    before = A.whole_tree(R, adamw_output / "source82", D["source82_before"])
    client = A.whole_tree(R, adamw_output / "client14", D["client14"])
    main = A.whole_tree(R, recovery_output / "parent82", D["original_main_source82"])
    require(len(before) == len(main) == 82 and len(client) == 14
            and set(before) == set(main) == set(D["source82_after"]),
            "separate exact historical82/current82/public14 domains")
    original = {rel: A.fixed(root, R, pin, facts)
                for rel, pin in D["original_capsule_files"].items()}
    E = R.decode(original["SOURCE_INDEX.json"])
    require(original["SOURCE_INDEX.json"] == A.fixed(root, R, D["original_source_index"], facts)
            and R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
            and R.same(E["limits"], D["original14_limits"])
            and set(E["variants"]) == {"fourteen-forward"},
            "fixed complete original capsule and all14 limits")
    V = E["variants"]["fourteen-forward"]
    require(len(D["changed_functions"]) == 10
            and D["added_function"]["name"] == "capacity_f32_pointwise_parameter_forward_r46_v1",
            "exact ten old function replacements and one new helper")
    after = dict(before)
    changes = {}
    for row in D["changed_functions"]:
        b = A.fixed(root, R, row["before"], facts)
        a = A.fixed(root, R, row["after"], facts)
        require(row["owner"] == "silu_inplace_f32_forward_v1"
                and row["name"] not in changes, "one exact changed-function owner")
        changes[row["name"]] = (b, a)
        for rel in (RUNTIME, UNIT):
            after[rel] = A.replace_whole(after[rel], b, a, "whole " + row["name"])
    helper = A.fixed(root, R, D["added_function"]["definition"], facts)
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
        for name, (b, a) in reversed(list(changes.items())):
            inverse = A.replace_whole(inverse, a, b, "whole inverse " + name)
        require(inverse == before[rel], "complete runtime/unit inverse")
    return before, after, client, main, D, E, V, original, parent, facts


def verify_hia(root, A, R, B, before, after, main, D, V, original,
               historical_state, old_state, new_state):
    _fixed_call_pattern = B.CALL
    main_raw, main_units, main_summary, main_external = historical_state
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in (
            (main_summary, main_external, D["original_main_counts"]),
            (old_summary, old_external, D["before_counts"]),
            (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in
                    ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"],
                "complete historical, parent, and candidate SOURCE census")
    historical = B.parse_source(main_raw)
    old = B.parse_source(old_raw)
    new = B.parse_source(new_raw)
    def owners(units):
        return {n: u["name"] for u, _, p in units
                if u["name"] not in B.SUPPORT for n in p["definitions"]}
    main_owners, old_owners, new_owners = map(owners, (main_units, old_units, new_units))
    changes = {row["name"]: row for row in D["changed_functions"]}
    added = D["added_function"]
    require(len(historical["definitions"]) == 4374
            and len(old["definitions"]) == 4394
            and len(new["definitions"]) == 4395
            and set(new["definitions"]) == set(old["definitions"]) | {added["name"]},
            "complete4394 parent plus exactly one helper")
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
    raw, _ = R.complete(R.relative(root, added["definition"]["path"]), added["definition"])
    require(new["definitions"][added["name"]] == raw
            and new_owners[added["name"]] == added["owner"],
            "complete new function and declared owner")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine whole current86 repairs preserved")
    require(old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[SOURCE + "units/scan3920v1_19.hepta"]
            == after[SOURCE + "units/scan3920v1_19.hepta"],
            "whole AdamW reduce and unit19 preserved")
    require(R.same(new_summary["module_dependencies"], old_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "all64 parent module dependency edges preserved")
    old_map = {u["name"]: (u, b, p) for u, b, p in old_units}
    new_map = {u["name"]: (u, b, p) for u, b, p in new_units}
    require(list(old_map) == list(new_map) and len(new_map) == 64,
            "original64 module names and order")
    for name, (_, body, parsed) in old_map.items():
        _, following, candidate = new_map[name]
        removed = ({"native_f32_silu_inplace_word_v1"}
                   if name == "silu_inplace_f32_forward_v1" else set())
        require(set(candidate["imports"]) == set(parsed["imports"]) - removed,
                "only the exact fully inlined unused import removed")
        for target in set(parsed["imports"]) & set(candidate["imports"]):
            require(parsed["signatures"][target] == candidate["signatures"][target],
                    "complete retained external ABI")
        for target in removed:
            require(target in parsed["imports"]
                    and all(target.encode() not in B.CALL.findall(b)
                            for b in candidate["definitions"].values())
                    and historical["definitions"][target] == old["definitions"][target]
                    == new["definitions"][target]
                    and main_owners[target] == old_owners[target] == new_owners[target],
                    "only unused candidate import removed; global function preserved")
        require([n for n in candidate["exports"] if n in parsed["exports"]]
                == parsed["exports"], "original complete export relative order")
        if name != "silu_inplace_f32_forward_v1":
            require(body == following, "all63 other whole units unchanged")
    T = A.module(original["TRANSFORM.py"], root / D["original_transform"]["path"],
                 "original_fourteen_forward_transform")
    J = A.module(original["rebuild.py"], root / D["original_rebuild"]["path"],
                 "original_fourteen_forward_scope")
    scope = J.verify_fourteen_scope(root / D["original_capsule_prefix"], V,
                                    historical, main_owners, B, T)
    require(J.enc(scope) == original[V["scope"]["path"]],
            "original whole4374 scope executes without population substitution")
    nine = {n: historical["definitions"][n].decode() for n in T.ALL_KINDS}
    five = {n: historical["definitions"][n].decode() for n in T.OPTIN5_KINDS}
    helper, six, wrappers, proof, inlined, inline_proof = T.transform_fourteen(
        nine, five, historical["definitions"]["native_f32_silu_inplace_v1"].decode(),
        historical["definitions"]["native_f32_silu_inplace_word_v1"].decode())
    require(J.enc(proof) == original[V["effect_proof"]["path"]]
            and J.enc(inline_proof) == original[V["inline_proof"]["path"]],
            "original full ordered-effect and complete inlining proofs recomputed")
    require(new["definitions"][T.EXTENDED_NAME] == helper.encode()
            and new["definitions"][T.SHARED_NAME] == six.encode()
            and new["definitions"]["native_f32_silu_inplace_v1"] == inlined.encode()
            and {n: b.encode() for n, b in wrappers.items()}
            == {n: new["definitions"][n] for n in wrappers},
            "entire original fourteen-forward transform output matches production")
    require(set(wrappers) == set(T.ALL_KINDS) | set(T.OPTIN5_KINDS)
            and len(wrappers) == 14
            and all(old["definitions"][n] == new["definitions"][n] for n in T.KINDS)
            and len(T.KINDS) == 6, "six existing complete wrappers unchanged")
    for name, row in V["changed"].items():
        require(historical["definitions"][name] == original[row["before"]["path"]]
                and new["definitions"][name] == original[row["after"]["path"]]
                and main_owners[name] == old_owners[name] == new_owners[name] == row["owner"],
                "complete original transform predecessors and current owners")
    # Successful ordered tokens are local to this verify_hia invocation.
    # Full bytes are keys; these cache bounds do not change SOURCE limits.
    _call_tokens = {}
    _call_charge = 0
    def callers(parsed, target):
        def has_target(body):
            nonlocal _call_charge
            needle = target.encode()
            if (type(body) is not bytes or type(needle) is not bytes
                    or B.CALL is not _fixed_call_pattern):
                return needle in B.CALL.findall(body)
            tokens = _call_tokens.get(body)
            if tokens is None:
                found = B.CALL.findall(body)
                frozen = tuple(found)
                charged = len(body) + sum(len(item) for item in frozen)
                if (len(_call_tokens) < 13163
                        and _call_charge + charged <= 33554432):
                    _call_tokens[body] = frozen
                    _call_charge += charged
                return needle in found
            return needle in tokens
        return sorted(n for n, body in parsed["definitions"].items()
                      if has_target(body))
    for name in set(T.ALL_KINDS) | set(T.OPTIN5_KINDS):
        require(callers(historical, name) == callers(old, name) == callers(new, name),
                "complete current and candidate entry caller sets preserve original scope")
    six_scope = R.decode(original[V["six_scope"]["path"]])
    guards = set(six_scope["validation_functions"])
    guards.update(g["dispatcher"]["name"] for g in six_scope["gates"].values()
                  if "dispatcher" in g)
    guards.update(scope["additional_complete_definitions"])
    guards.remove("native_f32_silu_inplace_v1")
    for name in guards:
        require(historical["definitions"][name] == old["definitions"][name]
                == new["definitions"][name],
                "all complete original unchanged admission/validation functions")
    actual_scopes = []
    for parsed, count in ((old, 4394), (new, 4395)):
        actual = T.verify_optin5_scope({n: b.decode() for n, b in parsed["definitions"].items()})
        wanted = copy.deepcopy(scope["optin5_scope_replayed"])
        wanted["all_definition_callers_checked"] = count
        require(J.enc(actual) == J.enc(wanted),
                "same complete optin scope on the full current function population")
        actual_scopes.append({"functions": count, "whole_scope": identity(J.enc(actual))})
    return {"source_summary": new_summary, "external_calls": new_external,
            "whole4384_other_functions_unchanged": True,
            "all4394_old_function_ABIs_and_owners_preserved": True,
            "all9_current86_repairs_preserved": True,
            "whole_AdamW_reduce_and_unit19_preserved": True,
            "other63_units_whole_unchanged": True,
            "six_existing_wrappers_whole_unchanged": True,
            "original4374_scope_recomputed": identity(J.enc(scope)),
            "current_complete_scope_recomputed": actual_scopes,
            "original_fourteen_effect_proof_recomputed": identity(J.enc(proof)),
            "original_complete_inline_proof_recomputed": identity(J.enc(inline_proof)),
            "original14_limits": B.LIMITS}


def calculate(root, A, R, adamw_binding, I, input_fact, recovery_output,
              source_output, client_output, adamw_output, output):
    before, after, client, main, D, E, V, original, parent, facts = construct(
        root, A, R, adamw_binding, I, recovery_output, source_output, client_output, adamw_output)
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete fourteen-forward products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical candidate equals fixed derivation")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER, "fourteen_unchanged_builder")
    MB = A.module(main[BUILDER], recovery_output / "parent82" / BUILDER,
                  "fourteen_exact_original_main_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, MB.LIMITS) and R.same(B.LIMITS, R.LIMITS),
            "complete current builder and all14 original limits preserved")
    historical = A.check_sources(MB, R, recovery_output / "parent82", main)
    prior = A.check_sources(B, R, adamw_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, main, D, V, original,
                       historical, prior, candidate)
    C = adamw_binding[1]
    for name, body in client.items():
        compile(body, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete public14 import/export facts unchanged from AdamW parent")
    return {"schema": "heptatorch.main-f32-current86-adamw-fourteen-forward.report.v1",
            "status": "PASS_COMPLETE_FOURTEEN_FORWARD_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_AdamW_source_readback": parent,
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


def read_source(root, A, R, adamw_binding, I, input_fact, recovery_output,
                source_output, client_output, adamw_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, A, R, adamw_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent fourteen-forward report bytes and whole value")
    return {"status": "PASS_COMPLETE_STOPPED_FOURTEEN_FORWARD_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, A, R, adamw_binding, I, input_fact, recovery_output,
               source_output, client_output, adamw_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents
                    and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output, adamw_output)),
            "fresh output independent of all verified source/client trees")
    _, source, client, _, _, _, _, _, _, _ = construct(
        root, A, R, adamw_binding, I, recovery_output, source_output, client_output, adamw_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, A, R, adamw_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, A, R, adamw_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output", "adamw_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
