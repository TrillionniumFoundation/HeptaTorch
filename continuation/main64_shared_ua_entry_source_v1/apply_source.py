#!/usr/bin/env python3
"""Independent shared-UA physical SOURCE successor of the complete finalseven parent.

The original twenty-argument parent reader runs first. Only unit28, the aggregate
and manifest change; all63 other units and all14 clients remain byte-identical.
Every old ABI is retained and one internal HIA helper is explicitly exported.
The complete mode-blind graph uses the unchanged stack inspector's edge rule.
Machine frames and all actual cold/compiler/link/native qualification remain pending.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

PREFIX = "continuation/main64_shared_ua_entry_source_v1"
SCHEMA = "heptatorch.main64.shared-UA-entry.input.v1"
PROFILE = "main64-shared-ua-entry-public-source-v1"
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
UNIT = "scan3920v1_28"
UNIT_PATH = SOURCE + "units/" + UNIT + ".hepta"
HELPER = "shared_ua_entry_dispatch_v1"
TARGETS = ("adam_scalar64_ua_entry", "adam_scalar65_ua_entry",
           "adam_scalar66_ua_entry", "adam_scalar67_ua_entry",
           "publicinspect_ua_entry_v1", "publicstorage_ua_entry_v1")
PARENT = {"path":"continuation/main_f32_current86_closed_round_v1/apply_source.py","blob_sha":"2025a0a878120c2ff452cd54b8714924f64aac78","bytes":49576,"sha256":"5eb6fe312cbbe4c7acded9cf5e47323b81565b6952ffd66af767c29dcf1e773c"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_closed_round_v1/input.json","blob_sha":"9c4bfeb5ad9f79663e0a5ae1593a5a800f829451","bytes":263428,"sha256":"c693a8d5b98a6511db6bb2002fba427d45651a1520f4f0886afab2fd8b07199d"}
PARENT_READY = {"path":"continuation/main_f32_current86_closed_round_v1/READY-source.json","blob_sha":"46a36ed19fce903fdd2eebb590e70d1448e9ae67","bytes":594943,"sha256":"ddc83207a6c773e0ba98c6a26a57ede90dadb3d0e36ad286313bfc630852500e"}
COMPONENT_READY = {"path":"continuation/main64_shared_ua_entry_component_v1/READY-source-component.json","blob_sha":"f40162872ac7f44ddcff5626edcee18f4305980a","bytes":18818,"sha256":"51898f939c2d4e12673757602036ee5e19f1ed3a00adfa03b68cb45d029bae8c"}
COMPONENT_INPUT = {"path":"continuation/main64_shared_ua_entry_component_v1/input.json","blob_sha":"8c83bb962df2f6598ef535626cdd12842f1fb6bf","bytes":7529,"sha256":"7ba3c1f4a2fd8728b4c479ff100e62583b9fd0eb2eeec6b5405c82bb51cb8164"}
COMPONENT_DERIVATION = {"path":"continuation/main64_shared_ua_entry_component_v1/complete-derivation.json","blob_sha":"f6e6aa1453922948524e6101f239564806eb1022","bytes":270568,"sha256":"1f8d781787bfdec36c3f6d7fbb345dd880554df3ef96bd1f8fa83b1b4404f317"}
PROJECTION = {"path":"continuation/main64_shared_ua_entry_source_v1/shared_component_projection.py","blob_sha":"155a9d09785d1a035b6848ba6ed0699a6f88ff61","bytes":17796,"sha256":"dbbb16effd9c91d0a64d78efa54564acef69dcc4d49450814de7929d805b4816"}
GRAPH = {"path":"continuation/main64_shared_ua_entry_source_v1/complete_source_graph.py","blob_sha":"350dfde54a95bdddbb817a5285b4515dd113643f","bytes":3031,"sha256":"d7d2ce77a8bb96f5f7b17472cbc5535690e78e61b7056d6f25331ee5c122f3cf"}
OBJECT_PROGRAM = {"path":"continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py","blob_sha":"c2b739923def92411b07c0c3d008218b975405e5","bytes":17652,"sha256":"99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"}
OBJECT_CONTRACT = {"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
RETAINED_CONTRACT_INPUT = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json","blob_sha":"dce6602216b975b0682dc978911f8f1207512ecc","bytes":162504,"sha256":"938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"}
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}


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


def require_bound():
    for pin in (PARENT, PARENT_INPUT, PARENT_READY, COMPONENT_READY, COMPONENT_INPUT,
                COMPONENT_DERIVATION, PROJECTION, GRAPH, OBJECT_PROGRAM,
                OBJECT_CONTRACT, RETAINED_CONTRACT_INPUT):
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "all real parent, component and whole authority pins required")


def bind(repository, input_path, input_sha256):
    require_bound()
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "complete_finalseven_parent")
    closed_round_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(closed_round_binding) == 6 and closed_round_binding[0] == root,
            "original six-slot finalseven binding")
    R = closed_round_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"), "fixed shared-UA input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete fixed input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["execution_ready"] is True
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY)
            and R.same(I["component"]["ready"], COMPONENT_READY)
            and R.same(I["component"]["input"], COMPONENT_INPUT)
            and R.same(I["component"]["derivation"], COMPONENT_DERIVATION)
            and R.same(I["projection"], PROJECTION) and R.same(I["graph"], GRAPH),
            "whole frozen finalseven parent and distinct shared-UA component")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "actual complete executing successor program")
    paths = [pin["path"] for pin in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in I["files"]) == I["python_files"],
            "complete declared runtime file and byte census")
    fixed = {pin["path"]: pin for pin in I["files"]}
    for pin in closed_round_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every original finalseven runtime dependency remains exact")
    for pin in (PARENT, PARENT_INPUT, PARENT_READY, COMPONENT_READY, COMPONENT_INPUT,
                COMPONENT_DERIVATION, PROJECTION, GRAPH, OBJECT_PROGRAM,
                OBJECT_CONTRACT, RETAINED_CONTRACT_INPUT, I["derivation"]):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every added actual role explicitly belongs to the complete runtime")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    require(R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "unchanged original fourteen toolchain limits")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, closed_round_binding, I, input_fact


def services(P, closed_round_binding):
    require(len(closed_round_binding) == 6 and len(closed_round_binding[3]) == 6,
            "real finalseven and independent BatchNorm bindings")
    return P.services(closed_round_binding[1], closed_round_binding[3])


def read_component(root, A, R, I, D, facts):
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete component input is in the fixed runtime")
        return A.fixed(root, R, pin, facts)

    CI, CR, CD = (R.decode(take(pin))
                  for pin in (COMPONENT_INPUT, COMPONENT_READY, COMPONENT_DERIVATION))
    require(CI["schema"] == "heptatorch.shared-ua-entry.component-input.v1"
            and CI["profile"] == CD["profile"] == "main64-shared-ua-entry-component-v1"
            and CD["schema"] == "heptatorch.main64.shared-six-ua-entry-component.v1"
            and R.same(CI["derivation"], COMPONENT_DERIVATION)
            and R.same(CI["program"], CD["inputs"]["transform"])
            and R.same(CI["original_limits"], ORIGINAL_LIMITS)
            and R.same(CD["original14_limits"], ORIGINAL_LIMITS)
            and R.same(CD["parent_derivation"], D["parent_derivation"])
            and CD["unit_path"] == UNIT_PATH,
            "complete component remains bound to this real parent source and limits")
    require(len(CI["files"]) == CI["selected_files"] == 17
            and len({pin["path"] for pin in CI["files"]}) == 17
            and sum(pin["bytes"] for pin in CI["files"]) == CI["total_selected_bytes"],
            "all seventeen complete original component authorities")
    raws = {pin["path"]: take(pin) for pin in CI["files"]}
    for role in ("before", "after", "helper", "transform"):
        require(R.same(CR["execution_source"][role], CD["inputs"][role]),
                "sealed READY retains exact component source pin")
    require(R.same(CR["execution_source"]["input"], COMPONENT_INPUT)
            and R.same(CR["execution_source"]["derivation"], COMPONENT_DERIVATION),
            "sealed complete READY input and derivation")
    require([row["name"] for row in CD["entry_modes"]] == list(TARGETS)
            and [row["mode"] for row in CD["entry_modes"]] == list(range(6))
            and R.same(CD["parent_counts"], D["before_counts"])
            and R.same(CD["expected_integration_counts"], D["after_counts"]),
            "same exact six entries; component arithmetic must equal actual full counts")
    K = A.module(take(PROJECTION), root / PROJECTION["path"], "shared_UA_u32_projection")
    G = A.module(take(GRAPH), root / GRAPH["path"], "shared_UA_complete_mode_blind_graph")
    return {"input": CI, "derivation": CD, "ready": CR, "raws": raws,
            "project": K, "graph": G}


def construct(root, P, R, closed_round_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output):
    parent = P.read_source(
        *closed_round_binding, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_CLOSED_ROUND_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "real complete twenty-argument finalseven parent read before any projection")
    A, C = services(P, closed_round_binding)
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(D["parent_ready"], PARENT_READY)
            and R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(PD["after_counts"], D["before_counts"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"]),
            "all current finalseven endpoints and full history are the real parent")
    for key in D["retained_parent_keys"]:
        require(key in PD and R.same(D["retained_parent_bindings"][key], PD[key]),
                "every declared complete retained ancestor contract and capsule unchanged")
    before = A.whole_tree(R, closed_round_output / "source82", D["source82_before"])
    client = A.whole_tree(R, closed_round_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "complete physical parent82 and unchanged14 path sets")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "all fixed complete finalseven after carriers equal current physical parent")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], ORIGINAL_LIMITS),
            "entire successor input/derivation maps and original limits agree")
    B = A.module(before[BUILDER], closed_round_output / "source82" / BUILDER,
                 "unchanged_shared_UA_complete_builder")
    require(R.same(B.LIMITS, ORIGINAL_LIMITS), "complete original fourteen builder limits")
    prior = A.check_sources(B, R, closed_round_output / "source82", before)
    component = read_component(root, A, R, I, D, facts)
    CD, raws, K = component["derivation"], component["raws"], component["project"]
    require(before[UNIT_PATH] == raws[CD["inputs"]["before"]["path"]]
            and before[CD["owner_original_path"]] == raws[CD["inputs"]["witness"]["owner"]["path"]]
            and before[BUILDER] == raws[CD["inputs"]["witness"]["builder"]["path"]],
            "complete actual unit28, original owner and unchanged builder witnesses")
    old = B.parse_source(before[RUNTIME])
    require(HELPER not in old["signatures"] and HELPER not in old["definitions"],
            "new helper absent from the whole aggregate")
    for unit, body, parsed in prior[1]:
        require(HELPER not in parsed["signatures"] and HELPER not in parsed["exports"]
                and all(target != HELPER.encode()
                        for fn in parsed["definitions"].values() for target in B.CALL.findall(fn)),
                "whole64 definitions/imports/exports/call-site name collision gate")
    new_unit, helper, projection = K.apply_complete(
        before[UNIT_PATH], before[CD["owner_original_path"]], CD, R.decode, identity)
    require(new_unit == raws[CD["inputs"]["after"]["path"]]
            and helper == raws[CD["inputs"]["helper"]["path"]],
            "whole original component bytes and full typed mode-projection result")
    after = dict(before)
    after[UNIT_PATH] = new_unit
    for row in CD["complete_literal_edits"]["function_routes"]:
        require(old["definitions"][row["name"]] == row["before"].encode("ascii"),
                "every complete aggregate preimage equals the actual unit preimage")
        after[RUNTIME] = A.replace_whole(after[RUNTIME], row["before"].encode("ascii"),
                                         row["after"].encode("ascii"),
                                         "complete shared-UA wrapper projection")
    require(after[RUNTIME].endswith(b"end\n") and helper not in after[RUNTIME],
            "exact independent complete helper append")
    after[RUNTIME] += helper
    new = B.parse_source(after[RUNTIME])
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    suffix = D["manifest_name_suffix"]
    require(suffix == "-shared-ua-entry-v1", "explicit independent manifest name")
    manifest["name"] += suffix
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = new[key]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(raw) for n, raw in after.items()}, D["source82_after"])
            and R.same({n: identity(raw) for n, raw in client.items()}, D["client14"]),
            "all82 actual derived file identities and all14 unchanged clients")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "all fixed complete candidate carriers equal derived whole files")
    require(sorted(D["changed_source_paths"]) == sorted((RUNTIME, MANIFEST, UNIT_PATH))
            and sorted(n for n in before if before[n] != after[n])
                == sorted((RUNTIME, MANIFEST, UNIT_PATH))
            and sum(before[n] == after[n] for n in before) == 79,
            "only complete aggregate, manifest and unit28 change")
    inverse = dict(after)
    require(inverse[RUNTIME].endswith(helper), "whole appended-helper inverse")
    inverse[RUNTIME] = inverse[RUNTIME][:-len(helper)]
    inverse[UNIT_PATH] = inverse[UNIT_PATH][:-len(helper)]
    edits = CD["complete_literal_edits"]
    for row in reversed(edits["function_routes"]):
        for path in (RUNTIME, UNIT_PATH):
            inverse[path] = A.replace_whole(inverse[path], row["after"].encode("ascii"),
                                             row["before"].encode("ascii"),
                                             "complete original function inverse")
    for role in ("import", "export"):
        inverse[UNIT_PATH] = A.replace_whole(
            inverse[UNIT_PATH], edits[role]["after"].encode("ascii"),
            edits[role]["before"].encode("ascii"), "whole declaration inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    require(im["name"].endswith(suffix), "manifest suffix inverse")
    im["name"] = im["name"][:-len(suffix)]
    for key in ("functions", "blocks", "instructions"):
        im["runtime"][key] = old[key]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 complete files inverse to the real finalseven parent")
    retained = R.decode(A.fixed(root, R, RETAINED_CONTRACT_INPUT, facts))
    require(R.same(D["retained68"]["input"], RETAINED_CONTRACT_INPUT)
            and retained["retained_commit"] == D["retained68"]["commit"]
            and retained["retained_tree"] == D["retained68"]["tree"]
            and R.same(retained["retained_files"], D["retained68"]["files"])
            and len(retained["retained_files"]) == 68
            and R.same(retained["limits"], ORIGINAL_LIMITS),
            "all original retained68 descriptors and cold tool limits remain fixed")
    return before, after, client, D, PD, component, parent, facts, projection


def all_unit_callers(B, units, targets):
    result = {name: {} for name in targets}
    logical = {}
    for unit, _, parsed in units:
        for caller, body in parsed["definitions"].items():
            counts = {}
            for raw_target in B.CALL.findall(body):
                target = raw_target.decode()
                logical.setdefault(target, set()).add(caller)
                if target in result:
                    counts[target] = counts.get(target, 0) + 1
            for target, count in counts.items():
                sig = parsed["signatures"][caller]
                result[target][unit["name"] + "::" + caller] = {
                    "function": {k: identity(body)[k] for k in ("bytes", "sha256")},
                    "call_count": count,
                    "typed_ABI": [[t.decode() for t in sig[0]],
                                  [t.decode() for t in sig[1]],
                                  sorted(t.decode() for t in sig[2])]}
    return result, logical



def verify_hia(R, B, before, after, D, PD, component, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and external == expected["external_calls"],
                "both physical SOURCE populations and all support external calls")
    require(old_summary["functions"] == 4396 and new_summary["functions"] == 4397
            and R.same(identity(old_raw), D["before_runtime"])
            and R.same(identity(new_raw), D["after_runtime"]),
            "explicit measured4396 to4397 SOURCE identities")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(new_owners == dict(old_owners, **{HELPER: UNIT})
            and list(new["definitions"]) == list(old["definitions"]) + [HELPER]
            and set(new["signatures"]) == set(old["signatures"]) | {HELPER},
            "whole core owner map and original4396 order plus one actual helper")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(old["signatures"][name] == new["signatures"][name]
                and body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "every old complete header and typed ABI unchanged")
        if name not in TARGETS:
            require(body == following, "all4390 other aggregate definitions unchanged")
    require({n for n in old["definitions"]
             if old["definitions"][n] != new["definitions"][n]} == set(TARGETS),
            "exact six selected old bodies and no other correction changed")
    require([row["name"] for row in D["changed_functions"]] == list(TARGETS),
            "exact six function endpoints in mode order")
    for row in D["changed_functions"]:
        require(row["owner"] == old_owners[row["name"]] == UNIT
                and row["source_path"] == UNIT_PATH
                and R.same(identity(old["definitions"][row["name"]]), row["before"])
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "whole typed source endpoints and unique real owner")
    added = D["added_function"]
    require(added["name"] == HELPER and added["owner"] == UNIT
            and added["source_path"] == UNIT_PATH
            and R.same(identity(new["definitions"][HELPER]), added["identity"])
            and R.same(added["component_definition_pin"],
                       component["derivation"]["inputs"]["helper"]),
            "whole new internal exported HIA helper identity")
    for row in PD["changed_functions"]:
        require(row["name"] not in TARGETS
                and old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all seven finalseven changes stay byte-identical")
    old_map = {u["name"]: (u, raw, parsed) for u, raw, parsed in old_units}
    new_map = {u["name"]: (u, raw, parsed) for u, raw, parsed in new_units}
    require(list(old_map) == list(new_map) and len(old_map) == 64,
            "all original unit names and order")
    records, changed = [], []
    for name, (_, body, p) in old_map.items():
        u, following, q = new_map[name]
        if name == UNIT:
            require(q["exports"] == p["exports"] + [HELPER]
                    and list(q["definitions"]) == list(p["definitions"]) + [HELPER]
                    and list(q["imports"]) == [n for n in p["imports"] if n != "so_saved_live"]
                    and len(p["definitions"]) == 94 and len(p["imports"]) == 162
                    and len(q["definitions"]) == 95 and len(q["imports"]) == 161
                    and len(p["signatures"]) == len(q["signatures"]) == 256,
                    "original94 exports retain order; one helper replaces one unused signature")
            for n, sig in p["signatures"].items():
                if n != "so_saved_live":
                    require(q["signatures"][n] == sig, "all retained unit28 typed signatures")
        else:
            require(body == following and p == q, "all63 other complete units unchanged")
        if body != following:
            changed.append(name)
        external = sum(target.decode() in q["imports"]
                       for fn in q["definitions"].values() for target in B.CALL.findall(fn))
        records.append({
            "name": name, "path": u["path"], "identity": identity(following),
            "counts": {"functions": len(q["definitions"]), "signatures": len(q["signatures"]),
                       "imports": len(q["imports"]), "blocks": q["blocks"],
                       "instructions": q["instructions"], "source_bytes": len(following)},
            "external_calls": external})
    require(changed == [UNIT]
            and R.same(records, D["module_plan"]["complete_units"])
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"])
            and R.same(D["module_plan"]["dependencies"], PD["module_plan"]["dependencies"]),
            "one physical unit change and full original64 module DAG retained")
    manifest = R.decode(after[MANIFEST])
    done, layers = set(), []
    dependencies = new_summary["module_dependencies"]
    while len(done) < 64:
        row = [u["name"] for u in manifest["units"]
               if u["name"] not in done and set(dependencies[u["name"]]) <= done]
        require(row, "complete module graph acyclic")
        layers.append(row)
        done.update(row)
    require(R.same(layers, D["module_plan"]["topological_layers"])
            and R.same(layers, PD["module_plan"]["topological_layers"]),
            "same full topological module layers")
    tracked = sorted(set(TARGETS) | {HELPER, "so_saved_live"}
                     | {r[k] for r in component["derivation"]["entry_modes"]
                        for k in ("frame", "typed", "optimizer")})
    actual_before, logical_before = all_unit_callers(B, old_units, tracked)
    actual_after, logical_after = all_unit_callers(B, new_units, tracked)
    require(R.same(actual_before, D["actual_complete_before_callers"])
            and R.same(actual_after, D["actual_complete_after_callers"])
            and not logical_before.get(HELPER)
            and logical_after.get(HELPER) == set(TARGETS),
            "all64 full caller identities/counts/types and exactly six helper callers")
    edge_changes = {}
    for name in sorted(set(logical_before) | set(logical_after)):
        old_callers, new_callers = logical_before.get(name, set()), logical_after.get(name, set())
        if old_callers != new_callers:
            edge_changes[name] = {
                "before_count": len(old_callers), "after_count": len(new_callers),
                "added": sorted(new_callers - old_callers),
                "removed": sorted(old_callers - new_callers)}
    require(R.same(edge_changes, D["complete_caller_edge_changes"]),
            "every complete caller-edge change, without selector-based pruning")
    for units, expected in ((old_units, old_external), (new_units, new_external)):
        counted = sum(target.decode() in parsed["imports"] for _, _, parsed in units
                      for body in parsed["definitions"].values() for target in B.CALL.findall(body))
        require(counted == expected, "all physical external calls including owners and rng03")
    deltas = {
        "runtime_bytes": len(new_raw) - len(old_raw), "functions": 1,
        "blocks": new_summary["blocks"] - old_summary["blocks"],
        "instructions": new_summary["instructions"] - old_summary["instructions"],
        "external_calls": new_external - old_external,
        "call_instructions": sum(len(B.CALL.findall(b)) for b in new["definitions"].values())
                             - sum(len(B.CALL.findall(b)) for b in old["definitions"].values())}
    require(R.same(deltas, D["source_deltas"]), "all actual complete source-only deltas")
    return {
        "source_summary": new_summary, "external_calls": new_external,
        "source_deltas": deltas, "actual_all64_before_callers": actual_before,
        "actual_all64_after_callers": actual_after, "complete_caller_edge_changes": edge_changes,
        "all4396_original_ABIs_and_owners_preserved": True,
        "new_internal_HIA_definition_and_export": HELPER,
        "all4390_other_runtime_bodies_unchanged": True,
        "all63_other_whole_units_unchanged": True,
        "all94_original_unit28_export_order_and_ABIs_preserved": True,
        "all64_module_dependencies_preserved": True,
        "unit28_signature_count_before_and_after": 256,
        "whole82_inverse_and_current14_gate_completed": True,
        "complete_finalseven_parent_read_before_transform": True,
        "all_original_capsule_scope_and_effect_gates_retained_in_parent": True,
        "original14_limits": ORIGINAL_LIMITS,
        "actual_machine_code_size_or_stack_not_inferred": True}


def verify_global_authorities(root, A, R, B, I, D, component,
                              before, after, old_state, new_state, facts):
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "whole graph/object authority belongs to the complete runtime")
        return A.fixed(root, R, pin, facts)

    inspector = take(D["original_stack_inspector"])
    require(inspector == before["tools/stack_budget/inspect_stack.py"]
            == after["tools/stack_budget/inspect_stack.py"],
            "unchanged entire physical stack inspector and its self-call edge rule")
    graph_proof = {}
    for key, state in (("before", old_state), ("after", new_state)):
        pin = D["complete_static_call_graphs"][key]
        expected = R.decode(take(pin))
        actual = component["graph"].complete_graph(B, state[1])
        require(R.same(actual, expected)
                and actual["node_count"] == len(actual["complete_acyclic_topological_resolution"])
                and actual["mode_specialization_used_for_graph"] is False
                and actual["compiled_frames_or_stack_bytes_supplied"] is False,
                "entire mode-blind call graph and complete topological result recomputed")
        graph_proof[key] = {
            "whole_graph": pin, "canonical_complete_graph_identity": identity(R.encode(actual)),
            "node_count": actual["node_count"], "edge_count": actual["edge_count"],
            "all_graph_values_compared": True, "acyclic": True,
            "direct_self_call_exclusion_matches_original_inspector": True,
            "mode_specialization_used_for_graph": False,
            "actual_physical_object_inspect_and_longest_still_required": True}
    O = A.module(take(OBJECT_PROGRAM), root / OBJECT_PROGRAM["path"],
                 "unchanged_pure_original52_object_domain")
    contract = R.decode(take(OBJECT_CONTRACT))
    require(R.same(contract["limits"], ORIGINAL_LIMITS), "original object-domain limits")
    domains = {}
    for key, source in (("before", before), ("after", after)):
        actual = O.derive_domain(contract, {n: identity(raw) for n, raw in source.items()},
                                 R.decode(source[MANIFEST]))
        require(R.same(actual, D["original_object_domain_" + key])
                and actual["counts"]["original_units"] == 52
                and actual["counts"]["current_units"] == 64
                and actual["all_eligible_original_object_gates_retained"] is True
                and actual["qualification_transferred"] is False,
                "whole original52 expectation partition from actual complete source82")
        domains[key] = actual
    return {"complete_source_graphs": graph_proof, "original_object_domains": domains,
            "source82_whole_read_before_domain_derivation": True,
            "separate_O_physical_admission_executed": False,
            "compiled_stack_metadata_or_maximum_path_measured": False,
            "fresh_two_cold_required": True, "qualification_transferred": False}


def calculate(root, P, R, closed_round_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    before, after, client, D, PD, component, parent, facts, projection = construct(
        root, P, R, closed_round_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output)
    A, C = services(P, closed_round_binding)
    files = {**{("source82", n): raw for n, raw in after.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete source/client products and one report")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "every complete physical successor file equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "shared_UA_unchanged_complete_source_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "whole unchanged original builder and fourteen limits")
    prior = A.check_sources(B, R, closed_round_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(R, B, before, after, D, PD, component, prior, candidate)
    global_proof = verify_global_authorities(
        root, A, R, B, I, D, component, before, after, prior, candidate, facts)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "all14 complete original import and export facts unchanged")
    return {
        "schema": "heptatorch.main64.shared-UA-entry.report.v1",
        "status": "PASS_COMPLETE_SHARED_UA_ENTRY_PUBLIC_SOURCE_ONLY",
        "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
        "parent_complete_closed_round_source_readback": parent,
        "source_runtime": D["after_runtime"], "source_checks": proof,
        "complete_component_projection": projection,
        "complete_global_source_authorities": global_proof,
        "source82_count": 82, "source82_changed": 3, "source82_unchanged": 79,
        "whole_client14": D["client14"], "client14_count": 14,
        "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
        "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
        "retained68_descriptors_preserved": D["retained68"],
        "retained68_physical_checkout_read_in_this_SOURCE": False,
        "original_retained68_and_tool_physical_read_required_before_cold": True,
        "public_source_merge_complete": True, "cold_build_executed": False,
        "native_executed": False, "Torch_executed": False,
        "numerical_qualification": False, "compatibility_qualification": False,
        "qualification_transferred": False,
        "component_template_savings_are_not_image_or_stack_measurements": True,
        "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, closed_round_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output,
                remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, closed_round_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independent successor report bytes and complete JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, closed_round_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output, batchnorm_output, closed_round_output)),
            "fresh independent output outside all verified parent source/client roots")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, closed_round_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, closed_round_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, closed_round_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output,
                       batchnorm_output, closed_round_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "fourteen-output",
                 "conv-output", "remaining-output", "parameters-output", "pool-output",
                 "dropout-output", "gather-output", "pure-shrink-output",
                 "batchnorm-output", "closed-round-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output",
                             "dropout_output", "gather_output", "pure_shrink_output",
                             "batchnorm_output", "closed_round_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
