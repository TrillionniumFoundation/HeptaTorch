#!/usr/bin/env python3
"""Compose the exact AdamW source increment with the complete public client.

The complete frozen client/source reader runs first. Original builder,
forward-effect transform, and reduce type/control checks remain executable.
No native build or numerical behavior is performed by this producer.
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_client_union_v1/apply_client.py","blob_sha":"fa708a57ff52e7897d77f76e3021e5c0c3068055","bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_client_union_v1/input.json","blob_sha":"2f50cf40daf1f3c8bb488aee540c26561b4e5212","bytes":73022,"sha256":"af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf"}
PREFIX = "continuation/main_f32_current86_adamw_v1"
PROFILE = "main-f32-current86-adamw-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86-adamw.input.v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
SOURCE = "tools/current_runtime/source/"
OPTIM = "heptatorch/optim.py"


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
    parent_path = root / PARENT["path"]
    C = module(initial_read(parent_path, PARENT), parent_path,
               "adamw_complete_public_client_parent")
    client_binding = C.bind(root, root / PARENT_INPUT["path"],
                            PARENT_INPUT["sha256"])
    require(len(client_binding) == 7 and client_binding[0] == root,
            "complete original seven-slot client binding")
    R = client_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent AdamW source input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete AdamW input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "fixed complete client/source parent and independent profile")
    program_path = R.relative(root, I["program"]["path"])
    R.complete(program_path, I["program"])
    require(program_path.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete AdamW source producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"],
            "complete declared source runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, C, R, client_binding, I, input_fact


def fixed(root, R, pin, facts):
    raw, fact = R.complete(R.relative(root, pin["path"]), pin)
    facts[pin["path"]] = fact
    return raw


def whole_tree(R, base, expected):
    result = {}
    for name, pin in expected.items():
        raw, _ = R.complete(R.relative(base, name))
        require(R.same(identity(raw), pin), "complete fixed logical file: " + name)
        result[name] = raw
    return result


def replace_whole(raw, before, after, message):
    require(before and after and before != after and raw.count(before) == 1,
            message + ": unique complete before")
    result = raw.replace(before, after, 1)
    require(result.count(after) == 1 and result.replace(after, before, 1) == raw,
            message + ": complete local inverse")
    return result


def construct(root, C, R, client_binding, I,
              recovery_output, source_output, client_output):
    parent = C.read_client(*client_binding, recovery_output, source_output, client_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete merged-client source readback")
    facts = {}
    D = R.decode(fixed(root, R, I["derivation"], facts))
    seed = R.decode(fixed(root, R, D["root_seed"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_client_program"], PARENT)
            and R.same(D["parent_client_input"], PARENT_INPUT),
            "exact independent AdamW derivation")
    CP = R.decode(fixed(root, R, D["parent_client_derivation"], facts))
    SP = R.decode(fixed(root, R, D["parent_source_derivation"], facts))
    require(R.same(CP["after_client14"], D["client14_before"])
            and R.same(SP["source82_after"], D["source82_before"])
            and R.same(CP["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14_before"])
            and R.same(seed["source_metrics"]["runtime"], D["after_runtime"]),
            "complete current parents and separate root-seed identity")
    before = whole_tree(R, client_output / "source82", D["source82_before"])
    clients = whole_tree(R, client_output / "client14", D["client14_before"])
    require(len(before) == 82 and len(clients) == 14
            and set(before) == set(D["source82_after"])
            and set(clients) == set(D["client14_after"]),
            "exact complete82 source and complete14 client domains")
    original = {rel: fixed(root, R, pin, facts)
                for rel, pin in D["original_capsule_files"].items()}
    require(len(original) == 49 and original["SOURCE_INDEX.json"]
            == fixed(root, R, D["original_source_index"], facts),
            "complete fixed original AdamW source scope")
    E = R.decode(original["SOURCE_INDEX.json"])
    require(R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
            and R.same(E["limits"], D["original14_limits"]),
            "all14 original builder limits unchanged")
    require(len(E["changed"]) == 7 and len(E["added"]) == 1
            and set(E["changed"]) == set(E["forward_names"]) | {"reduce"}
            and set(E["added"]) == {"capacity_f32_pointwise_forward_r46_v1"},
            "exact original seven replacements and one helper")
    after = dict(before)
    for name, row in E["changed"].items():
        b, a = original[row["before"]["path"]], original[row["after"]["path"]]
        after[RUNTIME] = replace_whole(after[RUNTIME], b, a, "runtime " + name)
    for name, row in E["added"].items():
        helper = original[row["definition"]["path"]]
        require(after[RUNTIME].count(helper) == 0, "new complete helper absent")
        after[RUNTIME] += helper
    for owner, operations in D["unit_header_operations"].items():
        name = SOURCE + "units/" + owner + ".hepta"
        raw = before[name]
        for function, row in E["changed"].items():
            if row["owner"] == owner:
                raw = replace_whole(raw, original[row["before"]["path"]],
                                    original[row["after"]["path"]],
                                    "unit complete function " + function)
        for operation in operations:
            require(type(operation["count"]) is int and operation["count"] == 1,
                    "exact one complete unit header literal")
            raw = replace_whole(raw, operation["before"].encode(),
                                operation["after"].encode(), "unit header " + owner)
        for function, row in E["added"].items():
            if row["owner"] == owner:
                helper = original[row["definition"]["path"]]
                require(raw.count(helper) == 0, "new helper absent from original unit")
                raw += helper
        after[name] = raw
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    manifest["name"] += D["manifest_name_suffix"]
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = D["after_counts"][key]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    current = dict(clients)
    append = original[E["adamw_append"]["path"]]
    require(len(append) == 934 and R.same(identity(clients[OPTIM]),
                                        seed["public_API_increment"]["before"]),
            "whole38177 main Adam/SGD parent and original934-byte append")
    current[OPTIM] += append
    require(len(current[OPTIM]) == 39111 and current[OPTIM][:-len(append)] == clients[OPTIM],
            "complete AdamW client prefix inverse")
    require(R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])
            and R.same({n: identity(b) for n, b in current.items()}, D["client14_after"]),
            "all complete derived source82/client14 identities")
    for row in D["after_files"]:
        candidate = current if row.get("domain") == "client14" else after
        require(fixed(root, R, row["pin"], facts) == candidate[row["source_path"]],
                "complete derived file equals immutable root-seed/public file")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 4
            and sum(before[n] == after[n] for n in before) == 78
            and [n for n in clients if clients[n] != current[n]] == [OPTIM],
            "exact four source changes and one public client append")
    inverse = after[RUNTIME]
    for row in reversed(list(E["added"].values())):
        helper = original[row["definition"]["path"]]
        require(inverse.endswith(helper), "complete final helper inverse")
        inverse = inverse[:-len(helper)]
    for row in reversed(list(E["changed"].values())):
        inverse = replace_whole(inverse, original[row["after"]["path"]],
                                original[row["before"]["path"]], "whole runtime inverse")
    require(inverse == before[RUNTIME], "entire4394-to4393 runtime inverse")
    for owner, operations in D["unit_header_operations"].items():
        name = SOURCE + "units/" + owner + ".hepta"
        inverse = after[name]
        for row in reversed(list(E["added"].values())):
            if row["owner"] == owner:
                helper = original[row["definition"]["path"]]
                require(inverse.endswith(helper), "complete unit helper inverse")
                inverse = inverse[:-len(helper)]
        for operation in reversed(operations):
            inverse = replace_whole(inverse, operation["after"].encode(),
                                    operation["before"].encode(), "whole unit header inverse")
        for row in reversed(list(E["changed"].values())):
            if row["owner"] == owner:
                inverse = replace_whole(inverse, original[row["after"]["path"]],
                                        original[row["before"]["path"]], "whole unit function inverse")
        require(inverse == before[name], "entire unit inverse equals complete parent")
    return before, after, clients, current, D, E, original, parent, facts


def check_sources(B, R, base, expected):
    def bound(path, sha256):
        raw, _ = R.complete(path)
        require(identity(raw)["sha256"] == sha256, "original builder full-file binding")
        return raw
    raw, units, summary = B.check_sources(
        R.decode(expected[MANIFEST]), base / SOURCE, bound)
    require(raw == expected[RUNTIME], "original builder complete aggregate")
    for unit, body, parsed in units:
        require(body == expected[SOURCE + unit["path"]],
                "original builder complete physical unit")
    external = sum(sum(target.decode() in parsed["imports"]
                       for target in B.CALL.findall(body))
                   for _, body, parsed in units)
    return raw, units, summary, external


def verify_hia(root, R, B, before, after, D, E, original, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in (
            (old_summary, old_external, D["before_counts"]),
            (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in
                    ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"],
                "exact original and new complete SOURCE census")
    require(R.same(new_summary["module_dependencies"], old_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "all64 original module dependency edges unchanged")
    old = B.parse_source(old_raw)
    new = B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(set(new["definitions"]) == set(old["definitions"]) | set(E["added"])
            and len(old["definitions"]) == 4393 and len(new["definitions"]) == 4394,
            "complete old4393 plus only the original helper")
    for name, body in old["definitions"].items():
        wanted = original[E["changed"][name]["after"]["path"]] if name in E["changed"] else body
        require(new["definitions"][name] == wanted
                and old["signatures"][name] == new["signatures"][name]
                and old_owners[name] == new_owners[name],
                "complete original function/ABI/owner preservation: " + name)
    for name, row in E["changed"].items():
        require(old["definitions"][name] == original[row["before"]["path"]]
                and new_owners[name] == old_owners[name] == row["owner"],
                "original complete changed-function before and owner")
    for name, row in E["added"].items():
        require(new["definitions"][name] == original[row["definition"]["path"]]
                and new_owners[name] == row["owner"], "complete added function and owner")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine earlier current86 fixes remain whole")
    old_map = {u["name"]: (u, b, p) for u, b, p in old_units}
    new_map = {u["name"]: (u, b, p) for u, b, p in new_units}
    require(list(old_map) == list(new_map) and len(new_map) == 64,
            "all64 modules retain original order")
    for name, (_, body, parsed) in old_map.items():
        _, following, candidate = new_map[name]
        require(set(parsed["imports"]) - set(candidate["imports"])
                == set(E["removed_imports"].get(name, []))
                and set(candidate["imports"]) - set(parsed["imports"])
                == set(E["added_imports"].get(name, [])),
                "exact original import additions/removals")
        for target in set(parsed["imports"]) & set(candidate["imports"]):
            require(parsed["signatures"][target] == candidate["signatures"][target],
                    "complete retained external ABI")
        for target in set(parsed["imports"]) - set(candidate["imports"]):
            require(all(target.encode() not in B.CALL.findall(b)
                        for b in parsed["definitions"].values()),
                    "removed original import was unused")
        require([n for n in candidate["exports"] if n in parsed["exports"]]
                == parsed["exports"], "all original export relative order")
        if name not in D["module_plan"]["changed_units"]:
            require(body == following, "all62 other whole units unchanged")
    T = module(original["capacity/TRANSFORM.py"],
               root / D["original_transform"]["path"], "adamw_original_effect_transform")
    J = module(original["rebuild.py"], root / D["original_rebuild"]["path"],
               "adamw_original_source_checks")
    bodies = {n: old["definitions"][n].decode("utf-8") for n in E["forward_names"]}
    helper, wrappers, proof = T.transform_shared(bodies)
    require(helper.encode() == new["definitions"]["capacity_f32_pointwise_forward_r46_v1"]
            and {n: b.encode() for n, b in wrappers.items()}
            == {n: new["definitions"][n] for n in E["forward_names"]}
            and J.enc(proof) == original[E["forward_effect_proof"]["path"]],
            "original complete forward transform and whole effect proof recomputed")
    scope = R.decode(original[E["forward_scope"]["path"]])
    require(scope["all_unique_real_callers_verified"] is True
            and scope["complete_valid_F32_gates"] is True
            and set(scope["functions"]) == set(E["forward_names"]),
            "complete fixed original F32 caller scope")
    for name, row in scope["functions"].items():
        actual = sorted(n for n, b in old["definitions"].items()
                        if name.encode() in B.CALL.findall(b))
        require(actual == row["actual_callers"] and len(actual) == 1
                and original[row["complete_gate"]["path"]]
                == old["definitions"][actual[0]] == new["definitions"][actual[0]]
                and original[row["function"]["path"]] == old["definitions"][name]
                and new_owners[name] == row["owner"],
                "all complete unchanged F32 admission gates")
    first, following = original[E["sum_block_before"]["path"]], original[E["sum_block_after"]["path"]]
    old_reduce, new_reduce = old["definitions"]["reduce"], new["definitions"]["reduce"]
    require(replace_whole(old_reduce, first, following, "original complete sum block")
            == new_reduce, "exact original reduce body change")
    typed = J.typed_whole(B, new_raw, new_reduce)
    require(R.same(typed, E["reduce_typed_control_proof"]),
            "original whole typed SSA/CFG and domination proof")
    callers = sorted(n for n, b in old["definitions"].items()
                     if b'"function":"reduce"' in b)
    require(callers == E["reduce_callers"], "all original reduce callers exact")
    for collection in (E["unchanged_helpers"], E["reduce_caller_bodies"]):
        for name, pin in collection.items():
            require(original[pin["path"]] == old["definitions"][name]
                    == new["definitions"][name], "all complete unchanged helper/caller bodies")
    require(R.same(E["sum_scope"], D["original_source_proofs"]["sum_scope"]),
            "original finite reduce scope unchanged")
    return {"source_summary": new_summary, "external_calls": new_external,
            "whole4386_other_functions_unchanged": True,
            "all4393_old_function_ABIs_and_owners_preserved": True,
            "all9_current86_repairs_preserved": True,
            "other62_units_whole_unchanged": True,
            "original_forward_effect_proof_recomputed": True,
            "complete_effect_proof": identity(J.enc(proof)),
            "original_reduce_typed_control_proof": typed,
            "original_reduce_scope": E["sum_scope"],
            "original_reduce_callers": callers,
            "original14_limits": B.LIMITS}


def calculate(root, C, R, client_binding, I, input_fact,
              recovery_output, source_output, client_output, output):
    before, after, prior_client, client, D, E, original, parent, facts = construct(
        root, C, R, client_binding, I, recovery_output, source_output, client_output)
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete AdamW public SOURCE products")
    output_facts = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical candidate equals derivation")
        output_facts.append(fact)
    B = module(after[BUILDER], output / "source82" / BUILDER, "adamw_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS),
            "original complete builder and all14 limits unchanged")
    old_state = check_sources(B, R, client_output / "source82", before)
    new_state = check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, R, B, before, after, D, E, original, old_state, new_state)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14_after"])
    require(imports["optim_exports"]
            == parent["report"]["value"]["actual_python_source_import"]["optim_exports"] + ["AdamW"],
            "original complete client import plus only AdamW public optimizer export")
    old_defs, old_classes = C.definitions(prior_client[OPTIM])
    new_defs, new_classes = C.definitions(client[OPTIM])
    require(all(new_defs[n] == body for n, body in old_defs.items())
            and set(new_defs) - set(old_defs) == {"AdamW.__init__", "AdamW.load_state_dict"}
            and set(new_classes) - set(old_classes) == {"AdamW"},
            "all original optimizer functions/classes with only exact AdamW append")
    return {"schema": "heptatorch.main-f32-current86-adamw.report.v1",
            "status": "PASS_COMPLETE_ADAMW_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_public_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 4, "source82_unchanged": 78,
            "whole_client14": D["client14_after"], "client14_count": 14,
            "client_changed": [OPTIM], "other13_clients_whole_unchanged": True,
            "AdamW_append_bytes": 934, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)],
            "output_facts": output_facts, "public_source_merge_complete": True,
            "cold_build_executed": False, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False,
            "original4375_capsule_native_products_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, C, R, client_binding, I, input_fact,
                recovery_output, source_output, client_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, C, R, client_binding, I, input_fact,
                      recovery_output, source_output, client_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent AdamW SOURCE report bytes and whole value")
    return {"status": "PASS_COMPLETE_STOPPED_ADAMW_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, C, R, client_binding, I, input_fact,
               recovery_output, source_output, client_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents
                    and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output)),
            "fresh independent output outside every verified source/client tree")
    _, source, _, client, _, _, _, _, _ = construct(
        root, C, R, client_binding, I, recovery_output, source_output, client_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, C, R, client_binding, I, input_fact,
                      recovery_output, source_output, client_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, C, R, client_binding, I, input_fact,
                       recovery_output, source_output, client_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256",
                 "recovery-output", "source-output", "client-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    recovery_output = Path(args.recovery_output).resolve(strict=True)
    source_output = Path(args.source_output).resolve(strict=True)
    client_output = Path(args.client_output).resolve(strict=True)
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(
        *bound, recovery_output, source_output, client_output, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
