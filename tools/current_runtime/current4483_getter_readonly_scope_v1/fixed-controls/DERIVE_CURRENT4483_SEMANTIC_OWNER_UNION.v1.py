#!/usr/bin/env python3
"""Construct the complete current4483 semantic view and Owner source union.

This source component retains every original147 edit prefix and all original
33 physical-to-semantic projections. It does not authorize a Core child, execute
a model or a compiler, or replace the full SOURCE supervisor. Its exported derive
function makes no changes to the caller's resource limits.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import traceback
import types
import zlib

PINS = {
  "runtime": {
    "bytes": 15674964,
    "sha256": "917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"
  },
  "original_envelope": {
    "bytes": 5902105,
    "sha256": "7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4",
    "git_blob_sha": "10a2b96f9b81fbffc2c823d3988b1d5f60009ee6"
  },
  "original_reader": {
    "bytes": 5359,
    "sha256": "41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991",
    "git_blob_sha": "1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00"
  },
  "original_factory": {
    "bytes": 69653,
    "sha256": "b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8",
    "git_blob_sha": "b6bbdbc75486b406bfb1f74b8566b075a2aa6138"
  },
  "builder": {
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  },
  "restorer": {
    "bytes": 13722,
    "sha256": "1571701f83c1a38666119caa885883e2453f94371fe4618ab69ff270f6e2d1c3",
    "git_blob_sha": "392cdbe5acd03abc27e188ee67f492aec268fb2d"
  },
  "population_spec": {
    "bytes": 104363,
    "sha256": "a929fcd024a73df7e671d9b02c03a38200042da311378152ea29d2e1887f5428",
    "git_blob_sha": "f4e3dd4ef123c7cf0c97876d7758621e24e57e01"
  }
}
ADDED = [
  "adam_scalar65_66_67_shared_ua_entry_v1",
  "purescalar_argument_v1",
  "purescalar_command_v1",
  "purescalar_complex_default_v1",
  "purescalar_default_command_value_v1",
  "purescalar_default_get_v1",
  "purescalar_default_header_valid_v1",
  "purescalar_default_set_v1",
  "purescalar_pair_v1",
  "purescalar_promote_skip_undefined_v1",
  "purescalar_reply_matches_v1",
  "purescalar_type_v1",
  "purescalar_value_v1"
]
CHANGED = [
  "adam_scalar65_ua_entry",
  "adam_scalar66_ua_entry",
  "adam_scalar67_ua_entry",
  "classnll3410_previous_command",
  "getw",
  "scalartypereply3323_valid_size",
  "so_state_migrate",
  "so_uget",
  "state_header",
  "to_view_sync_requires",
  "u1524_rankn_leaf_state_valid"
]
RENAMING = {
  "classnll3410_previous_command": {
    "before": "fn classnll3410_previous_command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)",
    "after": "fn classnll3410_previous_command(psr_r:readbuf,psr_o:mutbuf,psr_s:mutbuf,psr_c:u64,psr_a:u64,psr_f:u64) -> (u64) effects(read,write,trap) entry(purescalar_route)",
    "abi": {
      "name": "classnll3410_previous_command",
      "parameter_types": [
        "readbuf",
        "mutbuf",
        "mutbuf",
        "u64",
        "u64",
        "u64"
      ],
      "result_types": [
        "u64"
      ],
      "effects": [
        "read",
        "write",
        "trap"
      ]
    }
  }
}
OLD_PHYSICAL = {"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"}
OLD_SEMANTIC = {"bytes":15713632,"sha256":"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"}
OLD_UNION = {"bytes":5745332,"sha256":"e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"}
BASELINE = {"bytes":15614669,"sha256":"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"}
COUNTS = {"functions":4483,"blocks":44388,"instructions":210013}
LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,
          "blocks":2560,"blocks_per_function":256,"instructions":8192,
          "parameters":16,"results":3,"objects":64,"link_bytes":33554432,
          "image_bytes":16777216,"stack_path_bytes":8384512,
          "stack_bytes":8388608,"stack_reserve_bytes":4096}
RESOURCE = {"cpu_seconds":60,"wall_seconds":90,"memory_bytes":2147483648}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def plain(value):
    if type(value) is bytes:
        return value.decode("ascii")
    if type(value) in (tuple,list):
        return [plain(x) for x in value]
    if type(value) is dict:
        return {k:plain(v) for k,v in value.items()}
    return value

def body(raw):
    return {**pin(raw),"text":raw.decode("utf-8","strict")}

def whole_module(raw, name, path):
    ast.parse(raw,str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    return module

def once(raw, before, after):
    need(type(before) is bytes and before and raw.count(before)==1,"one exact whole function preimage")
    at = raw.index(before)
    result = raw[:at]+after+raw[at+len(before):]
    need(result[at:at+len(after)]==after
         and result[:at]+before+result[at+len(after):]==raw,
         "complete positional forward and reverse bytes")
    return result

def restore_baseline(F, semantic, union):
    need(pin(semantic)==OLD_SEMANTIC and pin(enc(union))==OLD_UNION,
         "complete original147 semantic and canonical union")
    need(union["parent_runtime"]==BASELINE and len(union["functions"])==147
         and len(union["new_helpers"])==14 and union["current_function_count"]==4470,
         "whole original147/14 union endpoint")
    raw = semantic
    for row in union["functions"].values():
        before = row["before"]["text"].encode()
        after = row["after"]["text"].encode()
        need(pin(before)=={k:row["before"][k] for k in ("bytes","sha256")}
             and pin(after)=={k:row["after"][k] for k in ("bytes","sha256")},
             "original complete function endpoints")
        raw = once(raw,after,before)
    helpers = []
    for name, row in union["new_helpers"].items():
        value = row["text"].encode()
        need(pin(value)=={k:row[k] for k in ("bytes","sha256")} and raw.count(value)==1,
             "one whole original helper")
        helpers.append((raw.index(value),name,value))
    for at, name, value in sorted(helpers,reverse=True):
        need(raw[at:at+len(value)]==value,"original helper at its actual byte position")
        raw = raw[:at]+raw[at+len(value):]
    need(pin(raw)==BASELINE,"entire original4456 baseline restored")
    proof = F.positioned_union_inverse(semantic,union,raw,147,14)
    return raw,proof

def physical_inverse(current_raw, old_raw, current, old):
    value = current_raw
    steps = []
    for name in CHANGED:
        removed = current["definitions"][name]
        inserted = old["definitions"][name]
        need(value.count(removed)==1,"one complete changed current physical function")
        at = value.index(removed)
        before = pin(value)
        value = value[:at]+inserted+value[at+len(removed):]
        steps.append({"kind":"function","function":name,"offset":at,
                      "before":before,"after":pin(value),
                      "removed":body(removed),"inserted":body(inserted)})
    helpers = []
    for name in ADDED:
        raw = current["definitions"][name]
        need(value.count(raw)==1,"one added definition at a real position")
        helpers.append((value.index(raw),name,raw))
    for at,name,raw in sorted(helpers,reverse=True):
        need(value[at:at+len(raw)]==raw,"complete actual added definition")
        before = pin(value)
        value = value[:at]+value[at+len(raw):]
        steps.append({"kind":"addition","function":name,"offset":at,
                      "before":before,"after":pin(value),"removed":body(raw)})
    need(value==old_raw,"entire old4470 physical source reconstructed")
    for row in reversed(steps):
        need(pin(value)==row["after"],"complete physical replay input")
        at = row["offset"]
        removed = row["removed"]["text"].encode()
        if row["kind"]=="function":
            inserted = row["inserted"]["text"].encode()
            need(value[at:at+len(inserted)]==inserted,"whole physical replay preimage")
            value = value[:at]+removed+value[at+len(inserted):]
        else:
            value = value[:at]+removed+value[at:]
        need(pin(value)==row["before"],"complete physical replay output")
    need(value==current_raw,"whole current4483 physical byte inverse")
    return {"before":pin(old_raw),"after":pin(current_raw),"steps":steps,
            "original_function_order_and_nonfunction_bytes_retained":True,
            "all_added_function_positions_observed_from_actual_source":True}

def project33(current_raw, old_semantic, proof):
    rows = proof["complete33_projections"]
    need(type(rows) is list and len(rows)==33
         and len({row["function"] for row in rows})==33,
         "every original33 complete projection")
    names = {row["function"] for row in rows}
    need(names.isdisjoint(CHANGED) and names.isdisjoint(ADDED),
         "original projection roots do not overlap new physical edits or definitions")
    old_physical = old_semantic
    for row in reversed(rows):
        before = row["semantic"]["text"].encode()
        after = row["actual_physical"]["text"].encode()
        need(pin(before)=={k:row["semantic"][k] for k in ("bytes","sha256")}
             and pin(after)=={k:row["actual_physical"][k] for k in ("bytes","sha256")},
             "entire original projection endpoints")
        old_physical = once(old_physical,before,after)
    need(pin(old_physical)==OLD_PHYSICAL,"complete original current147 physical source")
    semantic = current_raw
    replay_old = old_physical
    changed = []
    for row in rows:
        physical = row["actual_physical"]["text"].encode()
        model = row["semantic"]["text"].encode()
        before = pin(semantic)
        semantic = once(semantic,physical,model)
        replay_old = once(replay_old,physical,model)
        changed.append({"function":row["function"],"before":before,"after":pin(semantic),
                        "physical":body(physical),"semantic":body(model)})
    need(replay_old==old_semantic,"all original33 still reconstruct the entire old semantic")
    replay = semantic
    for row in reversed(changed):
        need(pin(replay)==row["after"],"complete current projection inverse input")
        replay = once(replay,row["semantic"]["text"].encode(),row["physical"]["text"].encode())
        need(pin(replay)==row["before"],"complete current projection inverse output")
    need(replay==current_raw,"entire current physical source restored from semantic projection")
    return old_physical,semantic,changed

def full_scope(M, old, current):
    need(old["functions"]==4470 and {k:current[k] for k in COUNTS}==COUNTS,
         "entire old4470 and new4483 function and physical instruction populations")
    prior = set(old["definitions"])
    actual = set(current["definitions"])
    need(prior<=actual and sorted(actual-prior)==ADDED,"exact13 additions and no removed originals")
    changed = sorted(n for n in prior if old["definitions"][n]!=current["definitions"][n])
    need(changed==CHANGED,"all11 complete original body changes")
    rows = []
    for name in sorted(actual):
        raw = current["definitions"][name]
        old_raw = old["definitions"].get(name)
        if old_raw is not None:
            need(old["signatures"][name]==current["signatures"][name],
                 "every original ABI and effect unchanged")
            old_header = old_raw.split(b"\n",1)[0].decode()
            header = raw.split(b"\n",1)[0].decode()
            if name in RENAMING:
                need(old_header==RENAMING[name]["before"] and header==RENAMING[name]["after"],
                     "sole exact original internal parameter and entry-label renaming")
            else:
                need(header==old_header,"all4469 remaining complete original headers unchanged")
        if name not in CHANGED and old_raw is not None:
            need(raw==old_raw and current["calls"][name]==old["calls"][name],
                 "every unmodified complete body and call set")
        rows.append({"function":name,"before":pin(old_raw) if old_raw is not None else None,
                     "after":pin(raw),"ABI_before":plain(old["signatures"][name]) if old_raw is not None else None,
                     "ABI_after":plain(current["signatures"][name]),
                     "calls_before":sorted(old["calls"][name]) if old_raw is not None else None,
                     "calls_after":sorted(current["calls"][name])})
    need(len(rows)==4483 and len(prior)-len(CHANGED)==4459,"all4483 complete source relations")
    return rows

def extend_union(F, baseline, old_semantic, current_semantic, original):
    bp = baseline["definitions"]
    old_defs = old_semantic["definitions"]
    current = current_semantic["definitions"]
    need(F.apply_dictionary(bp,original)==old_defs,"all original147 edits and14 helpers reconstruct old4470")
    union = {
        "schema":"heptatorch.current4483.original4456.complete-owner-union-spec.v1",
        "parent_runtime":BASELINE,
        "functions":copy.deepcopy(original["functions"]),
        "new_helpers":copy.deepcopy(original["new_helpers"]),
        "original_baseline_function_count":4456,
        "current_function_count":4483,
        "original147_union":OLD_UNION,
        "original147_metadata":{k:copy.deepcopy(v) for k,v in original.items()
                                if k not in ("functions","new_helpers")},
        "model_executed":False,"full_SOURCE_admission":None
    }
    retained = []
    for name, before in original["functions"].items():
        need(before["before"]["text"].encode()==bp[name]
             and before["after"]["text"].encode()==old_defs[name],
             "all original147 complete endpoints match actual parsed sources")
        row = union["functions"][name]
        target = current[name]
        if old_defs[name]!=target:
            need(name in CHANGED,"only a declared changed original extends a whole edit chain")
            row["exact_edits"].append({"before":old_defs[name].decode(),"after":target.decode()})
            row["after"] = body(target)
        need(row["exact_edits"][:len(before["exact_edits"])]==before["exact_edits"],
             "every original exact edit remains an unchanged prefix")
        retained.append({"function":name,"original":pin(enc(before)),"current":pin(enc(row)),
                         "original_edits":len(before["exact_edits"]),
                         "current_edits":len(row["exact_edits"]),
                         "full_original_prefix_retained":True})
    new_rows = []
    for name in CHANGED:
        if name in union["functions"] or name in union["new_helpers"]:
            continue
        need(name in bp and old_defs[name]==bp[name],"new edited row comes from original4456 baseline")
        union["functions"][name] = {"before":body(bp[name]),"after":body(current[name]),
                                   "exact_edits":[{"before":bp[name].decode(),"after":current[name].decode()}]}
        new_rows.append(name)
    helper_relations = []
    for name, before in original["new_helpers"].items():
        need(before["text"].encode()==old_defs[name],"entire original helper definition")
        after = current[name]
        if old_defs[name]!=after:
            need(name in CHANGED,"only declared complete helper body updates")
            row = copy.deepcopy(before)
            row.update(body(after))
            union["new_helpers"][name] = row
        helper_relations.append({"function":name,"before":copy.deepcopy(before),
                                 "after":copy.deepcopy(union["new_helpers"][name]),
                                 "unchanged":old_defs[name]==after})
    for name in ADDED:
        need(name not in bp and name not in old_defs and name not in union["new_helpers"],
             "fresh current helper without baseline or old helper collision")
        union["new_helpers"][name] = body(current[name])
    union["functions"] = dict(sorted(union["functions"].items()))
    union["new_helpers"] = dict(sorted(union["new_helpers"].items()))
    expected_functions = set(original["functions"]) | (set(CHANGED)&set(bp))
    need(set(union["functions"])==expected_functions
         and set(union["new_helpers"])==set(original["new_helpers"])|set(ADDED)
         and len(union["new_helpers"])==27,
         "exact retained147 population plus changed originals and all27 helpers")
    need(F.apply_dictionary(bp,union)==current and len(current)==4483,
         "every current4483 complete semantic definition rebuilt from original4456")
    union["owner_function_rows"] = len(union["functions"])
    union["owner_helper_rows"] = 27
    union["all_original147_function_prefixes_retained"] = True
    union["complete_current_original_function_changes"] = list(CHANGED)
    union["complete_current_added_functions"] = list(ADDED)
    return union,retained,helper_relations,new_rows

def additional_negatives(F, baseline, current, union):
    records = []
    for name in ADDED:
        candidate = copy.deepcopy(union)
        removed = candidate["new_helpers"].pop(name)
        error = None
        try:
            need(F.apply_dictionary(baseline,candidate)==current,
                 "every new current semantic definition must be reconstructed")
        except Exception as exc:
            error = {"type":type(exc).__name__,"message":str(exc)}
        need(error is not None,"each missing new helper must actually reject")
        records.append({"case":"missing-new-helper","function":name,
                        "removed":removed,"mutated_union":pin(enc(candidate)),
                        "rejected":True,"error":error})
    for name in CHANGED:
        candidate = copy.deepcopy(union)
        if name in candidate["functions"]:
            row = candidate["functions"][name]
            before = copy.deepcopy(row)
            row["exact_edits"] = row["exact_edits"][:-1]
            change = {"before":before,"after":copy.deepcopy(row)}
        else:
            need(name in candidate["new_helpers"],"changed function is explicitly represented")
            before = copy.deepcopy(candidate["new_helpers"][name])
            candidate["new_helpers"][name]["text"] += "\n"
            change = {"before":before,"after":copy.deepcopy(candidate["new_helpers"][name])}
        error = None
        try:
            need(F.apply_dictionary(baseline,candidate)==current,
                 "every current original body must equal the complete exact edit chain")
        except Exception as exc:
            error = {"type":type(exc).__name__,"message":str(exc)}
        need(error is not None,"each missing current edit or changed helper byte must actually reject")
        records.append({"case":"remove-current-change","function":name,
                        "change":change,"mutated_union":pin(enc(candidate)),
                        "rejected":True,"error":error})
    need(len(records)==24 and all(x["rejected"] for x in records),
         "all13 additions and11 current changes rejected through the original complete constructor")
    return records

def derive(M, F, read_document, current_raw, originals):
    need(pin(current_raw)==PINS["runtime"] and M.LIMITS==LIMITS,
         "fixed complete current physical runtime and all original14 limits")
    old_semantic = originals["CURRENT_SEMANTIC_VIEW.hepta"]
    old_union_raw = originals["OWNER147_UNION_SPEC.json"]
    old_proof_raw = originals["COMPLETE_SOURCE_RELATION.json"]
    need(pin(old_semantic)==OLD_SEMANTIC and pin(old_union_raw)==OLD_UNION,
         "entire original semantic and Owner union input")
    need(pin(old_proof_raw)=={"bytes":5854320,"sha256":"9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"},
         "entire original current147 source relation")
    original = read_document(old_union_raw)
    old_proof = read_document(old_proof_raw)
    need(old_proof["current_semantic"]==OLD_SEMANTIC
         and old_proof["current147_union"]==OLD_UNION
         and old_proof["current_physical"]==OLD_PHYSICAL,
         "all original source construction endpoints")
    baseline_raw, old_inverse = restore_baseline(F,old_semantic,original)
    old_physical_raw, semantic_raw, projections = project33(current_raw,old_semantic,old_proof)
    baseline = M.parse_source(baseline_raw)
    old_model = M.parse_source(old_semantic)
    prior = M.parse_source(old_physical_raw)
    current = M.parse_source(current_raw)
    semantic = M.parse_source(semantic_raw)
    need(baseline["functions"]==4456 and old_model["functions"]==4470
         and {k:prior[k] for k in COUNTS}=={"functions":4470,"blocks":44441,"instructions":210404},
         "entire original baseline and current147 physical populations")
    source_rows = full_scope(M,prior,current)
    physical_relation = physical_inverse(current_raw,old_physical_raw,current,prior)
    projected = {row["function"] for row in projections}
    need(set(semantic["definitions"])==set(current["definitions"])
         and semantic["signatures"]==current["signatures"],
         "all4483 semantic names, ABIs and declared effects remain physical")
    for name in current["definitions"]:
        if name in projected:
            row = next(x for x in projections if x["function"]==name)
            need(current["definitions"][name]==row["physical"]["text"].encode()
                 and semantic["definitions"][name]==row["semantic"]["text"].encode(),
                 "every original physical/semantic projection endpoint")
        else:
            need(semantic["definitions"][name]==current["definitions"][name]
                 and semantic["calls"][name]==current["calls"][name],
                 "all4450 ordinary complete bodies and call sets remain actual physical source")
    need(len(set(current["definitions"])-projected)==4450,"exact complete unprojected population")
    for name in baseline["definitions"]:
        need(name in semantic["definitions"]
             and baseline["signatures"][name]==semantic["signatures"][name],
             "all4456 original function ABIs and effects retained")
    union,retained,helpers,new_rows = extend_union(F,baseline,old_model,semantic,original)
    union["current_semantic"] = pin(semantic_raw)
    union_raw = enc(union)
    inverse = F.positioned_union_inverse(semantic_raw,union,baseline_raw,
                                         len(union["functions"]),27)
    original_controls = F.semantic_negative_controls(M,baseline["definitions"],
                                                     semantic["definitions"],union)
    need(original_controls["count"]==8 and len(original_controls["controls"])==8
         and all(x["rejected"] for x in original_controls["controls"]),
         "unchanged original eight semantic mutation controls actually executed")
    added_controls = additional_negatives(F,baseline["definitions"],semantic["definitions"],union)
    function_rows = []
    for name, value in sorted(semantic["definitions"].items()):
        function_rows.append({"function":name,**body(value),
                              "signature":plain(semantic["signatures"][name]),
                              "calls":sorted(semantic["calls"][name]),
                              "same_physical_body":value==current["definitions"][name]})
    need(len(function_rows)==4483 and sum(x["same_physical_body"] for x in function_rows)==4450,
         "complete current semantic body inventory including exact33 projections")
    proof = {
        "schema":"heptatorch.current4483.complete-physical-semantic-owner-source-relation.v1",
        "status":"PASS_CURRENT4483_COMPLETE_SOURCE_CONSTRUCTION_ONLY",
        "current_physical":pin(current_raw),"current_semantic":pin(semantic_raw),
        "current_union":pin(union_raw),"original4456_baseline":pin(baseline_raw),
        "original147_physical":pin(old_physical_raw),"original147_semantic":pin(old_semantic),
        "original147_union":pin(old_union_raw),"original147_relation":pin(old_proof_raw),
        "original14_limits":LIMITS,"complete_physical_counts":{k:current[k] for k in COUNTS},
        "complete_semantic_counts":{k:semantic[k] for k in COUNTS},
        "whole_physical_source_inverse":physical_relation,
        "complete_original147_positioned_inverse":old_inverse,
        "complete_current_positioned_inverse":inverse,
        "complete33_projections":projections,
        "complete4483_physical_function_relations":source_rows,
        "whole_current_semantic_function_rows":function_rows,
        "all147_original_function_edit_prefixes":retained,
        "all14_original_helper_relations":helpers,
        "added_original_baseline_union_rows":new_rows,
        "added_helpers":list(ADDED),"changed_original_functions":list(CHANGED),
        "sole_fixed_internal_renaming":RENAMING,
        "owner_union_counts":{"functions":len(union["functions"]),"helpers":27},
        "all_original147_function_prefixes_retained":True,
        "all4456_original_ABIs_and_effects_retained":True,
        "all4470_original_ABIs_and_effects_retained":True,
        "all4469_original_full_headers_unchanged":True,
        "all4450_unprojected_bodies_and_calls_are_actual_physical":True,
        "all4483_semantic_definitions_reconstructed":True,
        "original8_construction_mutations":original_controls,
        "additional24_construction_mutations":added_controls,
        "original147_envelope_is_input_only":True,
        "original_previous134_factory_reexecuted":False,
        "original9_fixed_factory_input_refusals_reexecuted":False,
        "original_source_models_executed":False,"Core_grant":False,
        "model_executed":False,"compiler_executed":False,"native_executed":False,
        "full_SOURCE_admission":None,"original32_admission":None
    }
    return {"semantic":semantic_raw,"union":union_raw,"baseline":baseline_raw,
            "proof":proof,"original8":original_controls,"additional24":added_controls}

def bind_populations(R, report_raw, spec_raw):
    spec = R.parse(spec_raw)
    report = R.parse(report_raw)
    need(report["schema"]=="heptatorch.current4483.original210-role-restoration-actual.v1"
         and report["status"]=="PASS_ALL_ORIGINAL_CORE35_QUERY163_ROOT12_COMPLETE_COPIES",
         "genuine complete original-input restoration result")
    need(report["logical_roles"]==210 and report["unique_content_count"]==168
         and report["output_files"]==213 and report["logical_bytes"]==11321563
         and report["unique_content_bytes"]==9075158,"all original input roles")
    need(report["original_SOURCE_budget"]==R.SOURCE_BUDGET
         and report["all_original_input_bytes_unchanged"] is True
         and report["all_original_role_order_retained"] is True
         and report["historical_entity_identity_inherited"] is False
         and report["original_predicates_or_populations_modified"] is False,
         "actual whole copy and unchanged original semantics")
    need(report["Core_grant"] is False and report["SOURCE_executed"] is False
         and report["model_executed"] is False and report["original32_admission"] is None
         and report["full_SOURCE_admission"] is None,"input preparation grants no execution authority")
    root = R.absolute(report["input_root"])
    repository = R.absolute(report["repository_root"])
    need(repository.is_dir() and repository not in root.parents and root not in repository.parents,
         "independent actual repository and new input roots")
    source_roles = []
    need(len(report["copied_roles"])==210 and len(report["manifest_copies"])==3,
         "all actual copied roles retained")
    manifests = {}
    actual = []
    for declared, observed in zip(spec["original_manifests"],report["manifest_copies"]):
        destination = observed["destination"]
        need(observed["group"]==declared["group"]
             and destination["path"]==str(R.member(root,declared["file"])),
             "exact actual original manifest role")
        source_raw,source = R.whole(R.member(repository,declared["repository_path"]),declared)
        need(source==observed["source"],"actual original manifest source entity")
        raw,row = R.whole(destination["path"],declared,single_link=True)
        need(raw==source_raw and row==destination,"original manifest current nine fields and copy")
        source_roles.append(source)
        manifests[declared["group"]] = R.parse(raw)
        actual.append(row)
    R.validate_spec(spec,manifests)
    for declared, observed in zip(spec["roles"],report["copied_roles"]):
        destination = observed["destination"]
        need(all(observed[k]==declared[k] for k in ("group","index","name"))
             and observed["whole_copy_equal"] is True
             and destination["path"]==str(R.member(root,declared["destination"])),
             "exact original manifest order and controlled copy role")
        source_raw,source = R.decoded_source(repository,declared)
        need(source==observed["source"] and observed["transport"]==declared.get("transport"),
             "actual original input source role and exact decoding relation")
        raw,row = R.whole(destination["path"],declared,single_link=True)
        need(raw==source_raw and row==destination,"entire current physical bytes, copy and nine fields")
        source_roles.append(source)
        actual.append(row)
    expected = sorted([x["destination"] for x in spec["roles"]]+
                      [x["file"] for x in spec["original_manifests"]])
    need(R.closed_files(root)==expected,"complete closed original input population")
    need(actual==report["final_output_readbacks"]
         and len({(r["entity"]["device"],r["entity"]["inode"]) for r in actual})==213,
         "all213 independent current entities equal the final actual copy readback")
    unique_sources = list({row["path"]:row for row in source_roles}.values())
    need(unique_sources==report["final_source_readbacks"],"all original source roles match final actual readbacks")
    return {"source_roles":source_roles,"destination_roles":actual,"repository_root":str(repository),
            "input_root":str(root),"original_logical_roles":210,"all213_destinations":True}

def bootstrap(path, want):
    import stat
    path = Path(path)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path)),
         "absolute fixed restorer source path")
    parents = []
    fd = None
    def st(s):
        return {"device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,
                "uid":s.st_uid,"gid":s.st_gid,"bytes":s.st_size,
                "mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
    try:
        current = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        parents.append(current)
        for name in path.parts[1:-1]:
            current = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            parents.append(current)
        fd = os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=current)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary fixed restorer source")
        with os.fdopen(fd,"rb",closefd=False) as stream:
            raw = stream.read(want["bytes"]+1)
        after = os.fstat(fd)
        named = os.stat(path.name,dir_fd=current,follow_symlinks=False)
        need(st(before)==st(after)==st(named) and pin(raw)=={k:want[k] for k in ("bytes","sha256")},
             "complete restorer bytes and unchanged nine fields")
        git = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        need(git==want["git_blob_sha"],"whole fixed restorer Git identity")
    finally:
        if fd is not None:
            os.close(fd)
        for current in reversed(parents):
            os.close(current)
    return raw,{"path":str(path),**pin(raw),"git_blob_sha":git,"entity":st(after),"whole_EOF":True}

def cgroup():
    raw = Path("/proc/self/cgroup").read_text()
    rows = [x[3:] for x in raw.splitlines() if x.startswith("0::")]
    need(len(rows)==1 and rows[0].startswith("/") and ".." not in Path(rows[0]).parts,
         "one actual unified resource cgroup")
    root = Path("/sys/fs/cgroup")/rows[0].lstrip("/")
    memory = (root/"memory.max").read_text()
    need(memory.strip()=="2147483648","actual aggregate2GiB memory bound")
    observed = {n:(root/n).read_text() for n in
                ("memory.current","memory.peak","memory.events","cpu.stat","cpu.max","cgroup.procs")}
    events = dict(line.split() for line in observed["memory.events"].splitlines())
    cpu = dict(line.split() for line in observed["cpu.stat"].splitlines())
    need(events.get("oom_kill")=="0" and int(observed["memory.peak"])<=2147483648,
         "actual aggregate bound and no OOM kill")
    need("usage_usec" in cpu,"actual aggregate CPU usage")
    return {"path":rows[0],"proc_self_cgroup":raw,"memory_max":memory,
            "observed":observed,"cpu_usage_usec":int(cpu["usage_usec"]),
            "cpu_limits":list(resource.getrlimit(resource.RLIMIT_CPU)),
            "address_space_limits":list(resource.getrlimit(resource.RLIMIT_AS))}

def packed(R, path, value):
    raw = enc(value)
    need(len(raw)<=134217728,"unchanged original128MiB complete proof ceiling")
    data = zlib.compress(raw,1)
    reader = zlib.decompressobj()
    inverse = reader.decompress(data,len(raw)+1)
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail
         and reader.flush()==b"" and inverse==raw,"complete canonical proof inverse")
    return {"compressed":R.emit(path,data),"decoded":pin(raw)}

def deadline(signum, frame):
    raise TimeoutError("original semantic construction90-second wall budget")

def run(a):
    need(sys.flags.isolated==1 and sys.flags.no_site==1 and
         sys.dont_write_bytecode and sys.flags.optimize==0,
         "original isolated Python source-only invocation")
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.signal(signal.SIGALRM,deadline)
    signal.alarm(90)
    started = time.monotonic()
    restorer_raw, restorer_row = bootstrap(a.restorer,PINS["restorer"])
    R = whole_module(restorer_raw,"fixed_original210_restorer",a.restorer)
    out = R.absolute(a.output)
    need(not out.exists() and not out.is_symlink(),"new source-construction output identity")
    for parent in out.parents:
        need(parent.is_dir() and not parent.is_symlink(),"ordinary existing output ancestry")
    out.mkdir(mode=0o700)
    result = {
        "schema":"heptatorch.current4483.semantic-owner-source-construction-actual.v1",
        "status":"FAIL_CURRENT4483_SOURCE_CONSTRUCTION",
        "resource":RESOURCE,"original_SOURCE_budget":R.SOURCE_BUDGET,
        "original14_limits":LIMITS,"output_root":str(out),
        "model_executed":False,"compiler_executed":False,"native_executed":False,
        "SOURCE_executed":False,"Core_grant":False,
        "full_SOURCE_admission":None,"original32_admission":None,
        "original_source_models_executed":False,
        "original_previous134_factory_reexecuted":False,
        "original9_fixed_factory_input_refusals_reexecuted":False,
        "historical_entity_identity_inherited":False,
        "current64_physical_gate_inherited":False,
        "prepared_inputs":{},"outputs":{}
    }
    try:
        inputs = {"restorer":restorer_raw}
        observations = {"restorer":restorer_row}
        paths = {"runtime":a.runtime,"original_envelope":a.original_envelope,
                 "original_reader":a.original_reader,"original_factory":a.original_factory,
                 "builder":a.builder,"population_spec":a.population_spec}
        for role,path in paths.items():
            inputs[role],observations[role] = R.whole(path,PINS[role],single_link=True)
            need(out!=Path(path) and out not in Path(path).parents,
                 "new output cannot contain a fixed input")
        inputs["population_report"],observations["population_report"] = R.whole(
            a.population_report,single_link=True)
        inputs["controller"],observations["controller"] = R.whole(
            R.absolute(__file__),single_link=True)
        result["prepared_inputs"] = observations
        populations = bind_populations(R,inputs["population_report"],inputs["population_spec"])
        for root in (populations["repository_root"],populations["input_root"]):
            path = R.absolute(root)
            need(out!=path and path not in out.parents and out not in path.parents,
                 "source construction does not write into the actual original input trees")
        first = cgroup()
        need(first["cpu_limits"]==[60,60] and
             first["address_space_limits"]==[2147483648,2147483648],
             "observed original standalone resource limits")
        result["initial_cgroup"] = first
        child_path = Path("/proc/self/task")/str(os.getpid())/"children"
        first_children = child_path.read_text()
        need(first_children.strip()=="","source-only construction begins with no children")
        E = whole_module(inputs["original_reader"],"fixed_complete_semantic147_reader",
                         a.original_reader)
        originals = E.verify(inputs["original_envelope"])
        result["original147_complete_members"] = {name:pin(raw) for name,raw in originals.items()}
        F = whole_module(inputs["original_factory"],"fixed_original147_factory",a.original_factory)
        M = whole_module(inputs["builder"],"fixed_active_source_parser",a.builder)
        construction = derive(M,F,R.parse,inputs["runtime"],originals)
        result["outputs"]["CURRENT4483_SEMANTIC_VIEW.hepta"] = R.emit(
            out/"CURRENT4483_SEMANTIC_VIEW.hepta",construction["semantic"])
        result["outputs"]["CURRENT4483_OWNER_UNION_SPEC.json"] = R.emit(
            out/"CURRENT4483_OWNER_UNION_SPEC.json",construction["union"])
        result["outputs"]["ORIGINAL4456_BASELINE.hepta"] = R.emit(
            out/"ORIGINAL4456_BASELINE.hepta",construction["baseline"])
        result["outputs"]["COMPLETE_SOURCE_RELATION.json.zlib"] = packed(
            R,out/"COMPLETE_SOURCE_RELATION.json.zlib",construction["proof"])
        result["outputs"]["ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json"] = R.emit(
            out/"ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json",
            enc({"original8":construction["original8"],
                 "additional24":construction["additional24"]}))
        result["outputs"]["COMPLETE_ORIGINAL210_CURRENT_BINDING.json"] = R.emit(
            out/"COMPLETE_ORIGINAL210_CURRENT_BINDING.json",enc(populations))
        result["complete_semantic"] = pin(construction["semantic"])
        result["complete_union"] = pin(construction["union"])
        result["owner_union_counts"] = construction["proof"]["owner_union_counts"]
        result["complete_physical_counts"] = construction["proof"]["complete_physical_counts"]
        result["complete_semantic_counts"] = construction["proof"]["complete_semantic_counts"]
        result["construction_refusal_counts"] = {"original":8,"additional":24}
        result["complete4483_source_relation"] = True
        result["all4450_unprojected_bodies_and_calls_remain_physical"] = True
        result["all33_original_semantic_projections_retained"] = True
        result["all147_original_edit_prefixes_retained"] = True
        result["all27_helpers_complete"] = True
        del construction, originals, E, F, M
        final_inputs = {}
        for role,old in observations.items():
            raw,actual = R.whole(old["path"],old,single_link=True)
            need(raw==inputs[role] and actual==old,
                 "all fixed inputs, executable source and reports retain complete bytes and nine fields")
            final_inputs[role] = actual
        final_populations = bind_populations(R,inputs["population_report"],inputs["population_spec"])
        need(final_populations==populations,"all original210 source and213 copied entities unchanged")
        result["final_input_readbacks"] = final_inputs
        result["all_original213_entities_rechecked"] = True
        closed = sorted(result["outputs"])
        need(R.closed_files(out)==closed,"exact closed complete constructed output population")
        final_outputs = {}
        for name,row in result["outputs"].items():
            wanted = row["compressed"] if name.endswith(".zlib") else row
            raw,actual = R.whole(out/name,wanted,single_link=True)
            need(actual==wanted,"complete output readback retains all nine fields")
            final_outputs[name] = actual
        result["final_output_readbacks"] = final_outputs
        last_children = child_path.read_text()
        need(last_children.strip()=="" and first_children.strip()=="",
             "actual no-child source-only component")
        final = cgroup()
        need(final["path"]==first["path"] and
             final["proc_self_cgroup"]==first["proc_self_cgroup"] and
             final["memory_max"]==first["memory_max"] and
             final["cpu_limits"]==first["cpu_limits"] and
             final["address_space_limits"]==first["address_space_limits"],
             "same actual resource cgroup and unchanged original limits")
        aggregate_cpu = final["cpu_usage_usec"]-first["cpu_usage_usec"]
        usage = resource.getrusage(resource.RUSAGE_SELF)
        self_cpu = usage.ru_utime+usage.ru_stime
        elapsed = time.monotonic()-started
        need(0<=aggregate_cpu<=60000000 and self_cpu<=60 and elapsed<=90,
             "actual original standalone CPU and wall bounds")
        result.update(status="PASS_CURRENT4483_COMPLETE_SOURCE_CONSTRUCTION_ONLY",
                      final_cgroup=final,aggregate_cpu_usec_during_construction=aggregate_cpu,
                      process_cpu_seconds=self_cpu,elapsed_seconds=elapsed,
                      actual_children_before=first_children,actual_children_after=last_children)
        status = 0
    except BaseException as error:
        result["error"] = {"type":type(error).__name__,"message":str(error),
                           "traceback":traceback.format_exc()}
        result["elapsed_seconds"] = time.monotonic()-started
        status = 1
    report = R.emit(out/"REPORT.json",enc(result))
    signal.alarm(0)
    print(json.dumps({"status":result["status"],"report":report,
                      "model_executed":False,"Core_grant":False,
                      "full_SOURCE_admission":None},sort_keys=True),flush=True)
    return status

if __name__=="__main__":
    p = argparse.ArgumentParser()
    for name in ("restorer","runtime","original-envelope","original-reader",
                 "original-factory","builder","population-spec","population-report","output"):
        p.add_argument("--"+name,required=True)
    raise SystemExit(run(p.parse_args()))
