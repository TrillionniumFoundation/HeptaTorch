#!/usr/bin/env python3
"""Four fixed components after the complete physical shared-UA SOURCE4397.

Natural run/read use twenty-two arguments and first read the real original
shared-UA output. The explicit twenty-one-argument stage adapter retains that
parent in a separate sibling and keeps the final source82/client14 directory
shape. It requires an explicit two-hop Batch binding, not a silent pin swap.
All original limits, parent gates and physical cold qualification remain.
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

PREFIX = "continuation/main64_bn_nll_gather_affine_source_v1/production-v1"
SCHEMA = "heptatorch.main64.four-component.production-input.v1"
PROFILE = "main64-bn-nll-gather-affine-source-v1"
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
UNIT19 = SOURCE + "units/scan3920v1_19.hepta"
ALPHA = SOURCE + "units/alpha_view_partition_r40_v1_extra_1.hepta"
HISTORY_BASENAME = "shared-ua-entry-4397-history"
STAGE_BASENAME = "shared-ua-entry"
READ_STATUS = "PASS_COMPLETE_STOPPED_BN_NLL_GATHER_AFFINE_PUBLIC_SOURCE_READBACK"
REPORT_STATUS = "PASS_COMPLETE_BN_NLL_GATHER_AFFINE_PUBLIC_SOURCE_ONLY"
MANIFEST_SUFFIX = "-bn-nll-gather-affine-v1"
TARGETS = ["batchnorm_eval","classnd3595_forward_none","classnd3595_forward_reduced","classnll3410_forward_none","classnll3410_forward_reduced","classweight3471_forward_none","classweight3471_forward_reduced","gather","layernorm","typed_index_select_previous"]
HELPERS = ["capacity_f32_nll_dimensions_r46_v1","capacity_f32_indexed_copy_body_r46_v1","capacity_f32_normalization_affine_tail_r46_v1"]
PARENT = {"path":"continuation/main64_shared_ua_entry_source_v1/apply_source.py","blob_sha":"5012e8c603ad20c51630bba4ea1c6d50bce9e1b0","bytes":43636,"sha256":"5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0"}
PARENT_INPUT = {"path":"continuation/main64_shared_ua_entry_source_v1/input.json","blob_sha":"47bbc3de77ce5a6e600480b157fb3cd6ae500159","bytes":271683,"sha256":"f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7"}
PARENT_READY = {"path":"continuation/main64_shared_ua_entry_source_v1/READY-source.json","blob_sha":"e39664da273c8922cd707f7cccf188979a599d0e","bytes":972973,"sha256":"748bbdbbe54f8b16134d608169c3df53acc1ebfd088f0bd669fb7c2d82ea7cc2"}
SOURCE_ARTIFACT_READY = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/READY-source-artifact.json","blob_sha":"b24c9c4e2d2a82f05cb7ef1704466ea89eaf87e2","bytes":141247,"sha256":"c01c51a0d9782f821ebb3ce8589cc43dbbf2193c9a1286079085fc77a7f94e1c"}
HOSTED_BINDING = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/complete-source-binding.json","blob_sha":"b26ad05a94c86c177f89952a3a8a35e4c24de04d","bytes":555153,"sha256":"753d276729dd5086f0bd0a86e9854f0cd4dbc2e987b995bb7a49afc3c6833d6c"}
PROJECTION = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/four_component_projection.py","blob_sha":"9244fe26b7df9b7d59591f5ad23b947c9b24ffd9","bytes":9892,"sha256":"0d9cc3fb41940922e6afc4a41a554bb8f483d3b4b29a939a9c39239e278d134b"}
STRUCTURAL_AUDITOR = {"path":"continuation/main64_shared_ua_entry_source_v1/shared_component_projection.py","blob_sha":"155a9d09785d1a035b6848ba6ed0699a6f88ff61","bytes":17796,"sha256":"dbbb16effd9c91d0a64d78efa54564acef69dcc4d49450814de7929d805b4816"}
GRAPH = {"path":"continuation/main64_shared_ua_entry_source_v1/complete_source_graph.py","blob_sha":"350dfde54a95bdddbb817a5285b4515dd113643f","bytes":3031,"sha256":"d7d2ce77a8bb96f5f7b17472cbc5535690e78e61b7056d6f25331ee5c122f3cf"}
OBJECT_PROGRAM = {"path":"continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py","blob_sha":"c2b739923def92411b07c0c3d008218b975405e5","bytes":17652,"sha256":"99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"}
OBJECT_CONTRACT = {"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
RETAINED_CONTRACT_INPUT = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json","blob_sha":"dce6602216b975b0682dc978911f8f1207512ecc","bytes":162504,"sha256":"938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"}
COMPONENTS = {"bn":{"ready":{"path":"continuation/main64_batchnorm_dead_params_component_v1/READY-source-component.json","blob_sha":"bfc3723d395634d61b2e8d03bfea1b3ba9f8d485","bytes":27152,"sha256":"f906088efd0c3f9b2cdba202a473e8e3a5cb1d34e6212de0c096f6b97d0079c5"},"derivation":{"path":"continuation/main64_batchnorm_dead_params_component_v1/complete-unit-derivation.json","blob_sha":"4bdeb354d3d5565b30551f977af42776061ae155","bytes":33452,"sha256":"26cf5969622f2e2651569b5e10d5a87b4f39fa0e6d2e1a7400115bfe3b7e3f42"}},"nll":{"ready":{"path":"continuation/main64_nll_forward_dimensions_component_v1/READY-source-component.json","blob_sha":"f62ff0b934fc75c295b2bdca5662b4835fdda575","bytes":40112,"sha256":"0ce0e188428f3b26b2e4de651391eeeb3b3c216c9073e173fd47d3876ca5e161"},"derivation":{"path":"continuation/main64_nll_forward_dimensions_component_v1/complete-two-unit-derivation.json","blob_sha":"3f2ad34613e989bce4eb168658b4ba5f5f86e526","bytes":199667,"sha256":"15840e67c0da533f62408296a314d2d1616aadfc7cf7886755e3426dc6b01c4b"}},"gather":{"ready":{"path":"continuation/main64_gather_index_select_component_v1/unit-on-nll-v1/READY-source-component.json","blob_sha":"06a6e850619edf06c8a595f43046a55ca9ab501c","bytes":14771,"sha256":"825fa66b8e56db73a915c5ec602a4f70cb8c4a6d4ab6cd8a1fb4b767a54a8182"},"derivation":{"path":"continuation/main64_gather_index_select_component_v1/unit-on-nll-v1/complete-unit-derivation.json","blob_sha":"d4a0fcfd8126ea9c225e1622cc285738e5ee27ec","bytes":188486,"sha256":"44eb1732e3abde2ea03870435663bf819dbead1df89ebdb64641f5be4077e7b6"}},"affine":{"ready":{"path":"continuation/main64_normalization_affine_tail_component_v1/READY-source-component.json","blob_sha":"410f7c3d8b99b74ec8f7d75bc1c2221a648f2b4e","bytes":21781,"sha256":"7de092ad96d17b88a2d7bf33f457148531b162ebd70e04ceeffffba6297cc546"},"derivation":{"path":"continuation/main64_normalization_affine_tail_component_v1/complete-unit-derivation.json","blob_sha":"95e30e9a502476d7e41e71bae020e3af7092da1d","bytes":146027,"sha256":"71f26ea84e1920038974b87968bd7a13a26ea780eba04fa3213be62d403dded8"},"peer":{"path":"continuation/main64_normalization_affine_tail_component_v1/peer-native-activation-source-review.json","blob_sha":"22c2913bba3888ffe963d8001f3c871084ac536d","bytes":68882,"sha256":"08794dda9c2f7952788f5c83ed1d731c0042d6bc6314bc7a1037224c1330932e"}}}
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
    pins = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY,
            HOSTED_BINDING, PROJECTION, STRUCTURAL_AUDITOR, GRAPH,
            OBJECT_PROGRAM, OBJECT_CONTRACT, RETAINED_CONTRACT_INPUT]
    pins.extend(pin for component in COMPONENTS.values() for pin in component.values())
    for pin in pins:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "all actual parent, component, graph and source-artifact identities")


def bind(repository, input_path, input_sha256):
    require_bound()
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "unchanged_complete_shared_UA_parent")
    shared_ua_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(shared_ua_binding) == 6 and shared_ua_binding[0] == root,
            "real six-slot unchanged shared-UA binding")
    R = shared_ua_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"), "fixed new production input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete actual input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["execution_ready"] is True
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY)
            and R.same(I["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(I["hosted_source_binding"], HOSTED_BINDING)
            and R.same(I["components"], COMPONENTS)
            and R.same(I["projection"], PROJECTION)
            and R.same(I["structural_auditor"], STRUCTURAL_AUDITOR)
            and R.same(I["graph"], GRAPH),
            "whole explicit shared-UA parent and four-component authorities")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "entire actually executing successor program")
    paths = [pin["path"] for pin in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in I["files"]) == I["python_files"],
            "complete declared runtime paths, bytes and Python inventory")
    fixed = {pin["path"]: pin for pin in I["files"]}
    for pin in shared_ua_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every original shared-UA runtime dependency remains exact")
    roles = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY, HOSTED_BINDING,
             PROJECTION, STRUCTURAL_AUDITOR, GRAPH, OBJECT_PROGRAM, OBJECT_CONTRACT,
             RETAINED_CONTRACT_INPUT, I["derivation"]]
    roles.extend(pin for component in COMPONENTS.values() for pin in component.values())
    for pin in roles:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every added role is in the complete runtime")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    require(R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "unchanged original fourteen toolchain limits")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, shared_ua_binding, I, input_fact


def services(P, shared_ua_binding):
    require(len(shared_ua_binding) == 6 and len(shared_ua_binding[3]) == 6,
            "real shared-UA and closed-round bindings")
    return P.services(shared_ua_binding[1], shared_ua_binding[3])


def pin_occurs(value, pin, R):
    if type(value) is dict:
        if all(k in value for k in ("blob_sha", "bytes", "sha256")):
            if all(value[k] == pin[k] for k in ("blob_sha", "bytes", "sha256")):
                return True
        return any(pin_occurs(v, pin, R) for v in value.values())
    if type(value) is list:
        return any(pin_occurs(v, pin, R) for v in value)
    return False


def fixed_logical(take, R, descriptor):
    if "whole" in descriptor:
        raw = take(descriptor["whole"])
    else:
        manifest = R.decode(take(descriptor["parts_manifest"]))
        require(manifest["schema"] == "heptatorch.complete-utf8-parts.v1"
                and R.same(manifest["original"], descriptor["identity"])
                and R.same(manifest["parts"], descriptor["parts"]),
                "entire physical parts manifest matches the logical authority")
        pieces, offset = [], 0
        for ordinal, row in enumerate(descriptor["parts"]):
            require(row["ordinal"] == ordinal and row["byte_offset"] == offset,
                    "complete ordered logical byte coverage")
            part = take(row["pin"])
            require(len(part) == row["pin"]["bytes"], "whole physical part length")
            pieces.append(part)
            offset += len(part)
        raw = b"".join(pieces)
        require(offset == len(raw) == descriptor["identity"]["bytes"],
                "no missing, duplicated or trailing logical bytes")
    require(R.same(identity(raw), descriptor["identity"]), "all logical three identities")
    return raw


def read_components(root, A, R, I, D, facts):
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete component authority is in the actual runtime")
        return A.fixed(root, R, pin, facts)

    result = {}
    for name in ("bn", "nll", "gather", "affine"):
        pins = COMPONENTS[name]
        ready = R.decode(take(pins["ready"]))
        component = R.decode(take(pins["derivation"]))
        require(pin_occurs(ready, pins["derivation"], R),
                "whole component READY binds its complete derivation")
        result[name] = component
        declared = D["component_runtime_files"][name]
        require(len({p["path"] for p in declared}) == len(declared),
                "complete declared component originals have unique paths")
        for pin in declared:
            take(pin)
    K = A.module(take(PROJECTION), root / PROJECTION["path"],
                 "four_component_whole_forward_inverse")
    T = A.module(take(STRUCTURAL_AUDITOR), root / STRUCTURAL_AUDITOR["path"],
                 "unchanged_complete_HIA_SSA_edge_auditor")
    G = A.module(take(GRAPH), root / GRAPH["path"],
                 "unchanged_complete_unpruned_source_graph")
    return result, K, T, G, take


def construct(root, P, R, shared_ua_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              shared_ua_output):
    parent = P.read_source(
        *shared_ua_binding, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, shared_ua_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"
            and parent["profile"] == P.PROFILE
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete twenty-one-argument shared-UA reader runs first")
    A, C = services(P, shared_ua_binding)
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    SD = R.decode(A.fixed(root, R, HOSTED_BINDING, facts))
    SR = R.decode(A.fixed(root, R, SOURCE_ARTIFACT_READY, facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(D["parent_ready"], PARENT_READY)
            and R.same(D["hosted_source_binding"], HOSTED_BINDING)
            and R.same(D["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(D["parent_derivation"], shared_ua_binding[4]["derivation"])
            and R.same(SD["parent"]["program"], PARENT)
            and R.same(SD["parent"]["input"], PARENT_INPUT)
            and R.same(SD["parent"]["ready"], PARENT_READY)
            and R.same(SD["parent"]["derivation"], D["parent_derivation"]),
            "real complete parent and independently constructed artifact bindings")
    expected_keys = sorted(set(SD) - {"schema", "status",
                                     "production_SOURCE_program", "production_input"})
    require(D["retained_hosted_binding_keys"] == expected_keys,
            "all complete hosted source fields retained without a selective whitelist")
    for key in expected_keys:
        require(R.same(D[key], SD[key]), "entire fixed source-artifact field " + key)
    require(SR["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and SR["source_artifact_complete"] is True
            and SR["execution_ready"] is False
            and R.same(SR["complete_source_binding"], HOSTED_BINDING)
            and R.same(SR["after_runtime"], D["after_runtime"])
            and R.same(SR["after_counts"], D["after_counts"])
            and R.same(SR["source82"], D["source82_after"])
            and R.same(SR["client14"], D["client14"])
            and R.same(SR["original14_limits"], ORIGINAL_LIMITS),
            "pure-source artifact is exact and conveys no execution qualification")
    require(R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(PD["after_counts"], D["before_counts"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"]),
            "whole original shared-UA endpoints are the actual physical parent")
    before = A.whole_tree(R, shared_ua_output / "source82", D["source82_before"])
    client = A.whole_tree(R, shared_ua_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "complete real parent82 and unchanged public14 path sets")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], ORIGINAL_LIMITS)
            and D["manifest_name_suffix"] == MANIFEST_SUFFIX,
            "all input, derivation, original limits and canonical source maps agree")
    B = A.module(before[BUILDER], shared_ua_output / "source82" / BUILDER,
                 "four_component_unchanged_original_builder")
    require(R.same(B.LIMITS, ORIGINAL_LIMITS), "unchanged full original builder limits")
    prior = A.check_sources(B, R, shared_ua_output / "source82", before)
    CD, K, T, G, take = read_components(root, A, R, I, D, facts)
    F = R.decode(fixed_logical(take, R, D["complete_findings_carrier"]))
    require(F["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and R.same(F["source82_before"], D["source82_before"])
            and R.same(F["source82_after"], D["source82_after"])
            and R.same(F["client14"], D["client14"])
            and R.same(F["before_counts"], D["before_counts"])
            and R.same(F["after_counts"], D["after_counts"])
            and R.same(F["module_plan"], D["module_plan"]),
            "whole original hosted finding is bound, not a summary substitute")
    after, projection = K.project_components(B, R, before, CD, take, identity, MANIFEST_SUFFIX)
    require(R.same(projection["whole_unit_operations"],
                   F["complete_forward_and_inverse"]["unit_edits"])
            and R.same(projection["whole_aggregate_operations"],
                       F["complete_forward_and_inverse"]["aggregate_edits"])
            and R.same([{k: row[k] for k in ("stage", "source_path", "pin")}
                        for row in projection["component_stages"]],
                       F["component_stage_units"]),
            "all whole actual forward operations and intermediate identities recomputed")
    require(R.same({n: identity(raw) for n, raw in after.items()}, D["source82_after"])
            and R.same({n: identity(raw) for n, raw in client.items()}, D["client14"]),
            "every derived complete source and unchanged client identity")
    require(sorted(D["changed_source_paths"]) == sorted((RUNTIME, MANIFEST, UNIT19, ALPHA))
            and sorted(n for n in before if before[n] != after[n])
                == sorted((RUNTIME, MANIFEST, UNIT19, ALPHA))
            and sum(before[n] == after[n] for n in before) == 78,
            "exactly two units plus aggregate and manifest change")
    require(set(D["candidate_carriers"]) == {RUNTIME, MANIFEST, UNIT19, ALPHA},
            "complete fixed candidate carrier domain")
    for name, carrier in D["candidate_carriers"].items():
        require(R.same(carrier["identity"], D["source82_after"][name])
                and fixed_logical(take, R, carrier) == after[name],
                "whole original candidate carrier equals current derived source")
    retained = R.decode(take(RETAINED_CONTRACT_INPUT))
    require(R.same(D["retained68"]["input"], RETAINED_CONTRACT_INPUT)
            and retained["retained_commit"] == D["retained68"]["commit"]
            and retained["retained_tree"] == D["retained68"]["tree"]
            and R.same(retained["retained_files"], D["retained68"]["files"])
            and len(retained["retained_files"]) == 68
            and R.same(retained["limits"], ORIGINAL_LIMITS),
            "original retained68 descriptors and all cold tool limits unchanged")
    return before, after, client, D, PD, (CD, K, T, G, take, F), parent, facts, projection


def complete_callers(B, units, targets):
    result = {name: {} for name in targets}
    logical = {}
    for unit, _, parsed in units:
        for caller, body in parsed["definitions"].items():
            counts = {}
            for raw_target in B.CALL.findall(body):
                target = raw_target.decode("ascii")
                logical.setdefault(target, set()).add(unit["name"] + "::" + caller)
                if target in result:
                    counts[target] = counts.get(target, 0) + 1
            for target, count in counts.items():
                sig = parsed["signatures"][caller]
                result[target][unit["name"] + "::" + caller] = {
                    "function": identity(body), "call_count": count,
                    "typed_ABI": [[t.decode("ascii") for t in sig[0]],
                                  [t.decode("ascii") for t in sig[1]],
                                  sorted(t.decode("ascii") for t in sig[2])]}
    return result, logical


def verify_source_maps(R, B, before, after, D, PD, components, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and external == expected["external_calls"],
                "both whole physical source censuses including all support calls")
    require(old_summary["functions"] == 4397 and new_summary["functions"] == 4400
            and R.same(identity(old_raw), D["before_runtime"])
            and R.same(identity(new_raw), D["after_runtime"]),
            "explicit complete SOURCE4397 to4400 identities")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(new_owners == dict(old_owners, **{n: "scan3920v1_19" for n in HELPERS})
            and list(new["definitions"]) == list(old["definitions"]) + HELPERS
            and set(new["signatures"]) == set(old["signatures"]) | set(HELPERS),
            "all original owners, definition order and three actual internal helpers")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(old["signatures"][name] == new["signatures"][name]
                and body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "every complete original ABI/effect/header")
        require((body != following) == (name in TARGETS),
                "exact ten original changed bodies, all4387 others byte-identical")
    require([r["name"] for r in D["changed_functions"]] == TARGETS
            and [r["name"] for r in D["added_functions"]] == HELPERS,
            "all fixed function endpoints and ordered helper additions")
    for row in D["changed_functions"]:
        name = row["name"]
        sig = old["signatures"][name]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == old_owners[name] == new_owners[name]
                and row["source_path"] == SOURCE + "units/" + row["owner"] + ".hepta"
                and R.same(identity(old["definitions"][name]), row["before"])
                and R.same(identity(new["definitions"][name]), row["after"])
                and R.same(abi, row["original_ABI"]) and R.same(abi, row["current_ABI"]),
                "complete original/current function bodies and unchanged actual ABI")
    for row in D["added_functions"]:
        name, sig = row["name"], new["signatures"][row["name"]]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == "scan3920v1_19" and row["source_path"] == UNIT19
                and R.same(identity(new["definitions"][name]), row["identity"])
                and R.same(abi, row["ABI"]),
                "complete unique helper, physical owner and actual typed ABI")
    for row in PD["changed_functions"]:
        require(row["name"] not in TARGETS
                and old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all original shared-UA changes remain byte-identical")
    old_helper = PD["added_function"]
    require(old_helper["name"] not in TARGETS + HELPERS
            and old["definitions"][old_helper["name"]] == new["definitions"][old_helper["name"]]
            and R.same(identity(new["definitions"][old_helper["name"]]), old_helper["identity"]),
            "original shared-UA dispatch helper is wholly retained")
    old_map = {u["name"]: (u, raw, parsed) for u, raw, parsed in old_units}
    new_map = {u["name"]: (u, raw, parsed) for u, raw, parsed in new_units}
    require(list(old_map) == list(new_map) and len(old_map) == 64,
            "all original64 unit names and order")
    records, changed = [], []
    for name, (_, body, parsed) in old_map.items():
        unit, following, current = new_map[name]
        additions = HELPERS if name == "scan3920v1_19" else []
        require(list(current["definitions"]) == list(parsed["definitions"]) + additions
                and current["exports"] == parsed["exports"] + additions
                and list(current["imports"]) == list(parsed["imports"])
                and current["imports"] == parsed["imports"],
                "all original definition/export order and complete unchanged import ABIs")
        for symbol, sig in parsed["signatures"].items():
            require(current["signatures"][symbol] == sig, "every original unit signature")
        for symbol in HELPERS:
            require(symbol not in parsed["signatures"] and symbol not in parsed["exports"]
                    and all(v != symbol.encode("ascii") for fn in parsed["definitions"].values()
                            for v in B.CALL.findall(fn)),
                    "all64 original definition/import/export/call collision domain")
        if name not in ("scan3920v1_19", "alpha_view_partition_r40_v1_extra_1"):
            require(body == following and parsed == current,
                    "all62 other complete units remain exact")
        else:
            require(body != following, "both selected complete units actually changed")
        if body != following:
            changed.append(name)
        external = sum(target.decode("ascii") in current["imports"]
                       for fn in current["definitions"].values() for target in B.CALL.findall(fn))
        records.append({
            "name": name, "path": unit["path"], "identity": identity(following),
            "counts": {"functions": len(current["definitions"]),
                       "signatures": len(current["signatures"]),
                       "imports": len(current["imports"]), "blocks": current["blocks"],
                       "instructions": current["instructions"], "source_bytes": len(following)},
            "external_calls": external})
    require(sorted(changed) == sorted(D["changed_units"])
            and len(changed) == 2 and R.same(records, D["module_plan"]["units"])
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"])
            and R.same(D["module_plan"]["dependencies"], PD["module_plan"]["dependencies"]),
            "two units and full unchanged original64 module dependency graph")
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
            "all original topological module layers preserved")
    CD, K, T, G, take, F = components
    tracked = TARGETS + HELPERS
    actual_before, logical_before = complete_callers(B, old_units, tracked)
    actual_after, logical_after = complete_callers(B, new_units, tracked)
    require(R.same(actual_before, F["current_complete_callers"]["before"])
            and R.same(actual_after, F["current_complete_callers"]["after"]),
            "every whole current caller, actual multiplicity and typed ABI")
    for row in D["added_functions"]:
        require(not logical_before.get(row["name"])
                and R.same(actual_after[row["name"]], row["complete_callers"]),
                "all complete new-helper callers and no earlier collision")
    edge_changes = {}
    for name in sorted(set(logical_before) | set(logical_after)):
        old_callers = sorted(logical_before.get(name, ()))
        new_callers = sorted(logical_after.get(name, ()))
        if old_callers != new_callers:
            edge_changes[name] = {
                "before": old_callers, "after": new_callers,
                "added": sorted(set(new_callers) - set(old_callers)),
                "removed": sorted(set(old_callers) - set(new_callers))}
    require(R.same(edge_changes, F["full_logical_call_edge_changes"]),
            "complete unpruned caller-edge changes, including every unrelated target")
    for units, expected in ((old_units, old_external), (new_units, new_external)):
        counted = sum(target.decode("ascii") in p["imports"] for _, _, p in units
                      for body in p["definitions"].values() for target in B.CALL.findall(body))
        require(counted == expected, "all64 external calls including support units")
    deltas = {
        "runtime_bytes": len(new_raw) - len(old_raw),
        "functions": new_summary["functions"] - old_summary["functions"],
        "blocks": new_summary["blocks"] - old_summary["blocks"],
        "instructions": new_summary["instructions"] - old_summary["instructions"],
        "external_calls": new_external - old_external,
        "call_instructions": sum(len(B.CALL.findall(body)) for body in new["definitions"].values())
                             - sum(len(B.CALL.findall(body)) for body in old["definitions"].values())}
    require(R.same(deltas, D["source_deltas"]), "all actual whole-source deltas")

    # This preserves the original generic SSA/edge/call checker verbatim.
    # It does not claim to execute historical effect/opaque or lifetime engines.
    structural = {"before": {}, "after": {}}
    for label, mapping in (("before", old_map), ("after", new_map)):
        for owner in ("scan3920v1_19", "alpha_view_partition_r40_v1_extra_1"):
            parsed = T.parse_unit(mapping[owner][1].decode("ascii"))
            for name in tracked:
                if name in parsed["definitions"]:
                    structural[label][name] = T.audit_function(
                        parsed["definitions"][name], parsed["signatures"], R.decode)
    require(set(structural["before"]) == set(TARGETS)
            and set(structural["after"]) == set(tracked),
            "whole selected original/current SSA/edge/call domains")

    boundary = CD["affine"]["caller_boundary"]
    current_pin = boundary["current_complete_caller"]
    historical_pin = boundary["historical_complete_caller"]
    current_body, historical_body = take(current_pin), take(historical_pin)
    caller_name = "softmin_protocol_previous_command"
    require(current_body == old["definitions"][caller_name]
            == new["definitions"][caller_name]
            and historical_body != current_body
            and boundary["whole_caller_equal"] is False
            and boundary["whole_scope_acceptance_transferred"] is False,
            "actual complete caller is never relabelled as the historical scope caller")
    for row in boundary["complete_target_blocks"]:
        block = row["whole_block"].encode("ascii")
        require(current_body.count(block) == historical_body.count(block) == 1
                and row["complete_block_equal"] is True
                and row["complete_caller_equal"] is False,
                "complete unchanged target block with explicit full-caller boundary")
    return {
        "source_summary": new_summary, "external_calls": new_external,
        "source_deltas": deltas, "actual_all64_before_callers": actual_before,
        "actual_all64_after_callers": actual_after,
        "complete_caller_edge_changes": edge_changes,
        "selected_full_SSA_edge_call_checks": structural,
        "all4397_original_ABIs_and_owners_preserved": True,
        "all4387_other_runtime_bodies_unchanged": True,
        "all62_other_whole_units_unchanged": True,
        "new_internal_HIA_definitions_and_exports": HELPERS,
        "all64_original_import_declarations_and_module_layers_preserved": True,
        "whole82_inverse_and_current14_gate_completed": True,
        "complete_shared_UA_parent_read_before_transform": True,
        "all_ancestor_capsule_scope_and_effect_gates_retained_in_original_parent": True,
        "new_component_whole_forward_inverse_recomputed": True,
        "historical_affine_complete_caller_is_current": False,
        "original_new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "original14_limits": ORIGINAL_LIMITS,
        "actual_machine_code_size_or_stack_not_inferred": True}


def verify_global_authorities(root, A, R, B, I, D, components,
                              before, after, old_state, new_state, facts):
    CD, K, T, G, take, F = components
    inspector_pin = D["original_authorities"]["stack_inspector"]
    inspector = take(inspector_pin)
    require(inspector == before["tools/stack_budget/inspect_stack.py"]
            == after["tools/stack_budget/inspect_stack.py"],
            "unchanged entire physical stack inspector and direct-self edge rule")
    graphs = {}
    for label, state in (("before", old_state), ("after", new_state)):
        pin = D["complete_static_call_graphs"][label]
        expected = R.decode(take(pin))
        actual = G.complete_graph(B, state[1])
        require(R.same(actual, expected)
                and actual["node_count"] == len(actual["complete_acyclic_topological_resolution"])
                and actual["mode_specialization_used_for_graph"] is False
                and actual["compiled_frames_or_stack_bytes_supplied"] is False,
                "complete all-branch graph and acyclic resolution recomputed")
        graphs[label] = {
            "whole_graph": pin, "canonical_complete_graph_identity": identity(R.encode(actual)),
            "node_count": actual["node_count"], "edge_count": actual["edge_count"],
            "all_graph_values_compared": True, "acyclic": True,
            "direct_self_call_exclusion_matches_original_inspector": True,
            "mode_specialization_used_for_graph": False,
            "actual_physical_object_inspect_and_longest_still_required": True}
    O = A.module(take(OBJECT_PROGRAM), root / OBJECT_PROGRAM["path"],
                 "unchanged_pure_original52_object_domain")
    contract = R.decode(take(OBJECT_CONTRACT))
    require(R.same(contract["limits"], ORIGINAL_LIMITS), "original complete object-domain limits")
    domains = {}
    for label, source in (("before", before), ("after", after)):
        actual = O.derive_domain(contract, {n: identity(raw) for n, raw in source.items()},
                                 R.decode(source[MANIFEST]))
        require(R.same(actual, D["original_object_domain_" + label])
                and actual["counts"]["original_units"] == 52
                and actual["counts"]["current_units"] == 64
                and actual["all_eligible_original_object_gates_retained"] is True
                and actual["qualification_transferred"] is False,
                "complete original52 partition from actual whole source82")
        domains[label] = actual
    require(domains["after"]["counts"]["unchanged_original_objects"] == 22
            and domains["after"]["counts"]["changed_original_units"] == 30
            and domains["after"]["counts"]["new_units"] == 12
            and domains["after"]["counts"]["without_original_object_equality"] == 42,
            "actual four-component original-object domain, no old23 equality fiction")
    return {"complete_source_graphs": graphs, "original_object_domains": domains,
            "source82_whole_read_before_domain_derivation": True,
            "separate_O_physical_admission_executed": False,
            "compiled_stack_metadata_or_maximum_path_measured": False,
            "fresh_two_cold_required": True, "qualification_transferred": False}


def calculate(root, P, R, shared_ua_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              shared_ua_output, output):
    before, after, client, D, PD, components, parent, facts, projection = construct(
        root, P, R, shared_ua_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, shared_ua_output)
    A, C = services(P, shared_ua_binding)
    files = {**{("source82", n): raw for n, raw in after.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete final products and one report; no hidden parent subtree")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "every complete physical successor file equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "four_component_complete_original_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "whole unchanged original builder and all fourteen limits")
    prior = A.check_sources(B, R, shared_ua_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_source_maps(R, B, before, after, D, PD, components, prior, candidate)
    global_proof = verify_global_authorities(
        root, A, R, B, I, D, components, before, after, prior, candidate, facts)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "all14 entire original import/export facts unchanged")
    return {
        "schema": "heptatorch.main64.four-component.production-report.v1",
        "status": REPORT_STATUS, "profile": PROFILE,
        "input": input_fact, "derivation": I["derivation"],
        "source_artifact_ready": SOURCE_ARTIFACT_READY, "hosted_source_binding": HOSTED_BINDING,
        "parent_shared_UA_output": str(shared_ua_output),
        "parent_complete_shared_UA_source_readback": parent,
        "complete_parent_history_preserved": True,
        "source_runtime": D["after_runtime"], "source_checks": proof,
        "complete_component_projection": projection,
        "complete_global_source_authorities": global_proof,
        "source82_count": 82, "source82_changed": 4, "source82_unchanged": 78,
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
        "new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "component_template_savings_are_not_image_or_stack_measurements": True,
        "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, shared_ua_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output,
                remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
                shared_ua_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, shared_ua_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, shared_ua_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independently recomputed report bytes and complete JSON value")
    return {"status": READ_STATUS, "report": {"fact": fact, "value": value},
            "profile": PROFILE, "public_source_merge_complete": True,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False}


def run_source(root, P, R, shared_ua_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
               shared_ua_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output, batchnorm_output, closed_round_output,
                                 shared_ua_output)),
            "fresh independent final output outside every retained parent root")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, shared_ua_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, shared_ua_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, shared_ua_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, shared_ua_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, shared_ua_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output,
                       batchnorm_output, closed_round_output, shared_ua_output, output)


def stage_history(root, previous, output, creating):
    require(len(previous) == 14 and output.name == STAGE_BASENAME
            and output == output.resolve() and not output.is_symlink(),
            "actual final stage root and all fourteen original parent directories")
    history = output.parent / HISTORY_BASENAME
    require(history != output and history.parent == output.parent
            and history == history.resolve() and not history.is_symlink()
            and all(base != history and base not in history.parents and history not in base.parents
                    for base in (root, output, *previous)),
            "distinct disjoint sibling for complete original shared-UA history")
    if creating:
        require(not history.exists() and not output.exists(),
                "both parent history and final stage are fresh")
    else:
        require(history.is_dir() and output.is_dir(),
                "read-only stage requires both complete existing outputs")
    return history


def run_stage(root, P, R, shared_ua_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, True)
    saved_parent = P.run_source(*shared_ua_binding, *previous, history)
    independently_read_parent = P.read_source(*shared_ua_binding, *previous, history)
    require(R.same(saved_parent, independently_read_parent)
            and independently_read_parent["status"]
                == "PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK",
            "entire original parent run equals its real independent read before new projection")
    del saved_parent, independently_read_parent
    return run_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)


def read_stage(root, P, R, shared_ua_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, False)
    # The natural reader invokes the original P5012 reader. No run or repair here.
    return read_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)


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
    result = (run_stage if args.mode == "run" else read_stage)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
