#!/usr/bin/env python3
"""Check every current physical HIA unit with unchanged original source predicates.

This is a new source component. It never issues a Core grant or runs a compiler,
native image, Torch, or the original full SOURCE supervisor. The original total
SOURCE limits and its remaining one-time physical/semantic authorization stay
separate. Complete original guard results are preserved, including a failure.
"""
import argparse
import copy
import gc
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import signal
import stat
import subprocess
import sys
import time
import traceback
import types

CONTROL_PINS = {
  "SPEC.original.json": {
    "bytes": 11315,
    "sha256": "ec184a9e3a08c9e69594e1dafee19e70ff5cc9ec6edb8fa0beab7c2ea1756e74",
    "git_blob_sha": "8702a5d825854e362a64fe3f33691fa8cd63c49d"
  },
  "BASELINE_EXECUTED_BUILDER.py": {
    "bytes": 18797,
    "sha256": "1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717",
    "git_blob_sha": "38b77ef16562feffe6a15101eddd538c783c66a7"
  },
  "BASELINE_SOURCE_BUILDER.py": {
    "bytes": 18797,
    "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
    "git_blob_sha": "318f01d8325f93a17b077856719c7fa4197c040e"
  },
  "ACTIVE_BUILDER.py": {
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  },
  "SOURCE_BUILDER.py": {
    "bytes": 18797,
    "sha256": "96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051",
    "git_blob_sha": "855626bfd97dbe39a7fdcf02c3b8df7865c680e6"
  },
  "OWNER_FULL_RELATION.json": {
    "bytes": 109754,
    "sha256": "2e55e3839201fa3a673ac8e9eed9abd047e558e2a3f54f1acb228f9312367b5b",
    "git_blob_sha": "9c5ac940f99ec3aec61347bad12de83c825b9554"
  },
  "FRESH_READER.py": {
    "bytes": 33636,
    "sha256": "d84d3cd498b1a6605104cfaa3152b55e5c50ce8c65af8dd65840c7395c4942a8",
    "git_blob_sha": "263240ebe991a475b0c09f0406738223dab7b997"
  },
  "FRESH_PRODUCER.py": {
    "bytes": 24359,
    "sha256": "675271bbb39deba6b29f1c6a53f7dcb72c2daac80dad8f0d60c5bce8dc1653a0",
    "git_blob_sha": "c73b87a3bfa303c9cf86a294227dabd57ce56835"
  },
  "CFG_EQUIVALENCE.py": {
    "bytes": 7827,
    "sha256": "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd",
    "git_blob_sha": "6ba5d36b3aa366c1807739e05bed38e513ae25e9"
  },
  "NATIVE_SSA_CAPACITY_GUARD.py": {
    "bytes": 3996,
    "sha256": "20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f",
    "git_blob_sha": "502c4814b14d8b98ebef2d174df469dc08b6c912"
  },
  "SSA_CHECK.original.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7",
    "git_blob_sha": "fdd8acf28fee1fcdbda103a949219073e50695b4"
  },
  "SSA_DECLARATION_UNIQUENESS.py": {
    "bytes": 6089,
    "sha256": "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3",
    "git_blob_sha": "8d4089e6c2ff3300a217c3f05368781e454b7d10"
  },
  "SSA_PROFILE.json": {
    "bytes": 12361,
    "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3",
    "git_blob_sha": "0f533b6f99a259d8234652a04a6dce301360fd78"
  }
}
PROFILE = {"bytes":22499,"sha256":"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"}
RUNTIME = {"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
PACKAGE = {"bytes":32557,"sha256":"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747"}
OLD_OWNER = {"bytes":20509,"sha256":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}
NEW_OWNER = {"bytes":47552,"sha256":"fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb"}
COUNTS = {"functions":4483,"blocks":44388,"instructions":210013,"units_planned":64}
PHYSICAL = {"function_instances":4513,"blocks":44573,"instructions":210904,
            "calls":51476,"external_calls":26550}
LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,
          "blocks":2560,"blocks_per_function":256,"instructions":8192,
          "parameters":16,"results":3,"objects":64,"link_bytes":33554432,
          "image_bytes":16777216,"stack_path_bytes":8384512,
          "stack_bytes":8388608,"stack_reserve_bytes":4096}
GROUPS = (("source82","source82",82),("client14","client14",14),
          ("canonical_client14","canonical-client14",14))
SOURCE_PREFIX = "source82/tools/current_runtime/source/"
WATCH = {}

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def git_id(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def document(raw):
    def pairs(rows):
        out = {}
        for key, value in rows:
            need(key not in out,"duplicate JSON key")
            out[key] = value
        return out
    def bad(value):
        raise ValueError("nonfinite JSON constant: "+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)

def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def version(s):
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=s.st_mode,
                uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,
                mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)

def absolute(path):
    path = Path(path)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path))
         and all(p not in (".","..") for p in path.parts),"absolute normalized path")
    return path

def relative(root, name):
    need(type(name) is str and name and "\\" not in name,"relative member string")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix()==name
         and all(p not in ("",".","..") for p in path.parts),"strict relative member")
    return root.joinpath(*path.parts)

def whole(path, expected=None):
    path = absolute(path)
    parents = []
    fd = None
    try:
        current = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        parents.append(current)
        for name in path.parts[1:-1]:
            current = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            parents.append(current)
        fd = os.open(path.parts[-1],os.O_RDONLY|os.O_NOFOLLOW,dir_fd=current)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode),"regular whole input")
        blocks = []
        while True:
            block = os.read(fd,262144)
            if not block:
                break
            blocks.append(block)
        raw = b"".join(blocks)
        after = os.fstat(fd)
        at_path = os.stat(path.parts[-1],dir_fd=current,follow_symlinks=False)
        need(version(before)==version(after)==version(at_path)
             and len(raw)==before.st_size,"whole EOF and unchanged nine-field entity")
    finally:
        if fd is not None:
            os.close(fd)
        for current in reversed(parents):
            os.close(current)
    row = {"path":str(path),**pin(raw),"git_blob_sha":git_id(raw),"entity":version(after)}
    if expected is not None:
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"entire expected input "+str(path))
        if "git_blob_sha" in expected:
            need(row["git_blob_sha"]==expected["git_blob_sha"],"complete Git blob "+str(path))
    if str(path) in WATCH:
        need(WATCH[str(path)]==row,"same physical input throughout verification")
    else:
        WATCH[str(path)] = row
    return raw

def emit_json(path, value):
    """Stream a complete canonical JSON, then independently read every byte."""
    path = absolute(path)
    encoder = json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False,ensure_ascii=True)
    digest = hashlib.sha256()
    count = 0
    with path.open("xb") as stream:
        for fragment in encoder.iterencode(value):
            raw = fragment.encode()
            stream.write(raw)
            count += len(raw)
            digest.update(raw)
        stream.write(b"\n")
        digest.update(b"\n")
        count += 1
        stream.flush()
        os.fsync(stream.fileno())
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        actual = hashlib.sha256()
        n = 0
        while True:
            raw = stream.read(262144)
            if not raw:
                break
            actual.update(raw)
            n += len(raw)
        after = os.fstat(stream.fileno())
    need(version(before)==version(after)==version(path.lstat()) and n==count
         and actual.digest()==digest.digest(),"complete output stream inverse")
    return {"path":str(path),"bytes":n,"sha256":actual.hexdigest(),
            "entity":version(after),"whole_output_readback_equal":True}

def module(raw, name, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw,str(path),"exec"),result.__dict__)
    return result

def cgroup():
    raw = Path("/proc/self/cgroup").read_bytes()
    groups = [line.split(b":",2)[2] for line in raw.splitlines() if line.startswith(b"0::")]
    need(len(groups)==1,"one actual unified cgroup")
    name = groups[0].decode()
    need(name.startswith("/") and ".." not in PurePosixPath(name).parts,"actual normalized cgroup path")
    root = Path("/sys/fs/cgroup")/name.lstrip("/")
    maximum = (root/"memory.max").read_text().strip()
    need(maximum=="2147483648","actual aggregate 2 GiB memory limit")
    row = {"path":name,"memory_max_bytes":2147483648,
           "proc_self_cgroup_utf8":raw.decode(),"memory_max_utf8":maximum}
    for name in ("memory.current","memory.peak","memory.events","memory.events.local"):
        path = root/name
        if path.is_file():
            row[name] = path.read_text()
    return row

def same_head(repo, head):
    need(re.fullmatch(r"[0-9a-f]{40}",head),"one immutable source head")
    result = subprocess.check_output(["git","--no-replace-objects","-C",str(repo),
                                      "rev-parse","HEAD"],timeout=10).decode().strip()
    need(result==head,"unchanged source checkout head")

def head_control(repo, head, path, raw):
    name = absolute(path).relative_to(repo).as_posix()
    result = subprocess.check_output(["git","--no-replace-objects","-C",str(repo),
                                      "cat-file","blob",head+":"+name],timeout=10)
    need(result==raw,"complete prerequisite controller at exact source head")

def closed_source(candidate, profile):
    for _, directory, count in GROUPS:
        found = set()
        for here, dirs, files in os.walk(candidate/directory,followlinks=False):
            need(not Path(here).is_symlink(),"no source directory symlink")
            for name in dirs:
                need(not (Path(here)/name).is_symlink(),"no child source directory symlink")
            for name in files:
                path = Path(here)/name
                need(not path.is_symlink(),"no source file symlink")
                found.add(path.relative_to(candidate).as_posix())
        wanted = {n for n in profile["files"] if n.startswith(directory+"/")}
        need(len(found)==count and found==wanted,"complete closed source group "+directory)

def bind_fresh(a, controls):
    """Consume the frozen successful reader and reobserve all its original files."""
    reader_raw = whole(a.reader_report,{"bytes":a.reader_report_bytes,
                                       "sha256":a.reader_report_sha256})
    reader = document(reader_raw)
    need(reader["schema"]=="heptatorch.fresh-production-source-origin.independent-result.v1"
         and reader["status"]=="PASS_INDEPENDENT_COMPLETE_FRESH_ORIGIN_AND113_ACTIVE_INPUTS"
         and reader["head"]==a.head,"fixed actual independent fresh-origin report")
    for key in ("SOURCE_executed","Core_gate_grant_issued","native_executed",
                "full_native_SSA_CFG_gate_executed","full_pytorch_rewrite_complete"):
        need(reader[key] is False,"prior origin grants no physical/native/SOURCE authority")
    for key in ("original32_admission","full_SOURCE_admission"):
        need(reader[key] is None,"no prior qualification inheritance")
    need(reader["complete112_members"]==112 and reader["complete113_active_members"]==113
         and reader["closed_source_members"]==110 and reader["external_calls"]==26550
         and reader["unit_function_instances"]==4513,"complete actual origin populations")
    need(reader["all112_inverse_relations_reverified"] is True
         and reader["all4470_ABIs_and_exact13_additions_reverified"] is True
         and reader["whole_candidate_profile_unchanged"] is True
         and reader["complete_profile_field_inverse"] is True
         and reader["all_original14_limits_unchanged"] is True
         and reader["all_physical_nine_field_readbacks_equal"] is True,
         "complete actual origin inverse and entity predicates")
    for key, count in (("original_scope_rejections",24),("origin_rejections",13),
                       ("production_metadata_rejections",19)):
        need(len(reader[key])==count and all(r["status"]=="REJECTED" for r in reader[key]),
             "all original successful-reader refusal controls")
    previous = reader["complete_observed_files"]
    need(len({r["path"] for r in previous})==len(previous),"unique prior whole-read paths")
    for row in previous:
        whole(Path(row["path"]),row)
        need(WATCH[row["path"]]["entity"]==row["entity"],"same prerequisite nine-field entity")
    observed_paths = {r["path"] for r in previous}
    reader_source = a.repo/"tools/current_runtime/current110_fresh_production_source_origin_v1/CHECK_FRESH_PRODUCTION_SOURCE_ORIGIN.v3.py"
    need(str(reader_source) in observed_paths,"actual complete reader records its own controller")
    reader_code = whole(reader_source,CONTROL_PINS["FRESH_READER.py"])
    need(reader_code==controls["FRESH_READER.py"],"same exact complete original v3 reader")
    head_control(a.repo,a.head,reader_source,reader_code)
    R = module(reader_code,"_unchanged_fresh_origin_reader",reader_source)
    profile_raw = whole(a.candidate_package/"PROFILE.json",PROFILE)
    profile = document(profile_raw)
    need(profile["source_origin_index"] is None and profile["runtime_qualified"] is False
         and profile["expected_native_sha256"] is None
         and profile["full_pytorch_rewrite_complete"] is False
         and profile["source_counts"]==COUNTS and profile["original14_limits"]==LIMITS,
         "original candidate unchanged and unqualified")
    binding_path = a.origin_root/"PRODUCTION_ORIGIN_BINDING.json"
    production_path = a.origin_root/"REPORT.json"
    need(str(binding_path) in observed_paths and str(production_path) in observed_paths,
         "fixed reader observed this exact origin and producer")
    binding_raw = whole(binding_path)
    binding = document(binding_raw)
    need(binding["schema"]=="heptatorch.current110.fresh-production-origin-binding.v1"
         and binding["head"]==a.head and binding["candidate_package"]==str(a.candidate_package)
         and binding["parent_package"]==str(a.parent_package),"exact current origin roles")
    need(binding["Core_gate_grant_issued"] is False
         and binding["full_SOURCE_admission"] is None
         and binding["original32_admission"] is None
         and binding["no_old_index_identity_reused"] is True
         and binding["original_candidate_profile_unchanged"] is True,
         "fresh binding cannot inherit historical grants")
    outputs = (("original_index","ORIGIN_SOURCE_INDEX.json"),
               ("source_index","SOURCE_INDEX.json"),
               ("derived_production_profile","DERIVED_PRODUCTION_PROFILE.json"),
               ("member_path_map","MEMBER_PATH_MAP.json"),
               ("complete_profile_inverse","COMPLETE_PROFILE_ORIGIN_INVERSE.json"),
               ("complete_origin_observations","COMPLETE_ORIGIN_OBSERVATIONS.json"),
               ("original_complete_scope_process","SCOPE_PROCESS.json"))
    values = {}
    for key, name in outputs:
        path = a.origin_root/name
        need(binding[key]["path"]==str(path) and str(path) in observed_paths,
             "exact original role and actual reader custody "+key)
        values[key] = whole(path,binding[key])
    need(values["original_index"]==values["source_index"]
         and pin(values["original_index"])==reader["origin_index"],"same two full fresh indexes")
    index = document(values["original_index"])
    observed = document(values["complete_origin_observations"])
    production = document(whole(production_path))
    metadata = R.inspect_production_metadata(production,observed,a.origin_root)
    metadata_refusals = R.negative_production_metadata_controls(production,observed,a.origin_root)
    need(len(metadata_refusals)==19,"all nineteen actual-origin metadata rejections repeated")
    need(production["status"]=="PASS_FRESH_110_SOURCE_ORIGIN_AND_COMPLETE113_ACTIVE_PROVENANCE"
         and production["head"]==a.head and production["run_id"]==binding["run_id"]
         and production["binding"]==dict(path=str(binding_path),**pin(binding_raw))
         and production["origin_index"]==binding["original_index"]
         and production["all113_active_inputs_unchanged"] is True,"exact complete successful producer")
    need(observed["head"]==a.head and observed["run_id"]==binding["run_id"]
         and observed["candidate_profile"]==PROFILE and observed["expected112"]==PACKAGE
         and observed["complete_active_logical_files"]==113,"complete bound source observations")
    current = {}
    complete = observed["complete112_members"]
    need(len(complete)==112 and len({r["logical_path"] for r in complete})==112,
         "entire original112 unique roles")
    expected_names = set(profile["files"])|{"PROFILE.json",profile["builder"]["path"]}
    need(len(expected_names)==112 and {r["logical_path"] for r in complete}==expected_names,
         "all112 current source/profile/production-builder roles")
    for row in complete:
        path = relative(a.candidate_package,row["logical_path"])
        need(row["path"]==str(path),"exact actual112 physical locator")
        raw = whole(path,row)
        need(WATCH[str(path)]=={k:v for k,v in row.items() if k!="logical_path"},
             "same actual112 nine-field readback")
        current[row["logical_path"]] = raw
    need(current["PROFILE.json"]==profile_raw
         and all(pin(current[n])==p for n,p in profile["files"].items()),
         "every original110 source against complete unchanged profile")
    inspector_path = relative(a.candidate_package,profile["stack_inspector"]["path"])
    inspector_raw = whole(inspector_path,profile["stack_inspector"])
    need(inspector_raw==current["source82/"+profile["stack_inspector"]["path"]]
         and WATCH[str(inspector_path)]==observed["active_stack_inspector"],
         "active113 entire inspector and physical identity")
    need(reader["active_stack_inspector"]==binding["active_stack_inspector"]==
         dict(path=str(inspector_path),**pin(inspector_raw)),"same active113 inspector in all reports")
    need(current[profile["builder"]["path"]]==controls["ACTIVE_BUILDER.py"]
         and current["source82/"+profile["builder"]["path"]]==controls["SOURCE_BUILDER.py"],
         "actual production and source82 complete builders")
    members = observed["source_members"]
    need(len(members)==110 and len({(r["group"],r["name"]) for r in members})==110,
         "complete110 group/name bijection")
    for group, directory, count in GROUPS:
        rows = [r for r in members if r["group"]==group]
        need(len(rows)==count,"entire source group")
        for row in rows:
            logical = directory+"/"+row["name"]
            need(row["logical_path"]==logical and logical in profile["files"],"original group locator")
            path = relative(a.candidate_package,logical)
            need(row["source"]==dict(path=str(path),**pin(current[logical]))
                 and row["entity"]==WATCH[str(path)]["entity"]
                 and row["git_blob_sha"]==git_id(current[logical]),"complete group byte/entity identity")
    producer_path = Path(index["created_by"]["path"])
    need(str(producer_path) in observed_paths,"original reader observed actual producer")
    producer_raw = whole(producer_path,CONTROL_PINS["FRESH_PRODUCER.py"])
    need(producer_raw==controls["FRESH_PRODUCER.py"],"entire exact producer")
    head_control(a.repo,a.head,producer_path,producer_raw)
    producer = dict(path=str(producer_path),**CONTROL_PINS["FRESH_PRODUCER.py"])
    expected_scope = index["composition_scope"]
    need(expected_scope["controller"]==R.SCOPE and expected_scope["lock"]==R.LOCK,
         "same fixed complete scope controller and lock")
    scope_path = a.origin_root/"strict-scope/REPORT.json"
    inverse_path = a.origin_root/"strict-scope/COMPLETE_SOURCE_INVERSES.json"
    need(expected_scope["report"]==dict(path=str(scope_path),**pin(whole(scope_path)))
         and expected_scope["complete_inverses"]==dict(path=str(inverse_path),**pin(whole(inverse_path))),
         "fixed complete runtime and112 inverse output roles")
    validator = lambda value:R.inspect_index(value,profile,members,binding["complete_origin_observations"],
        expected_scope["report"],expected_scope["complete_inverses"],a.head,binding["run_id"],producer,
        expected_scope,dict(path=str(a.candidate_package/profile["builder"]["path"]),
                            **{k:CONTROL_PINS["ACTIVE_BUILDER.py"][k] for k in ("bytes","sha256")}),
        dict(path=str(inspector_path),**pin(inspector_raw)))
    validator(index)
    index_refusals = R.negative_index_controls(index,validator)
    need(len(index_refusals)==13,"all thirteen fresh-index refusals repeated")
    derived = document(values["derived_production_profile"])
    want = copy.deepcopy(profile)
    want["source_origin_index"] = pin(values["original_index"])
    need(derived==want and canonical(derived)==values["derived_production_profile"]
         and pin(values["derived_production_profile"])==reader["derived_profile"],
         "only new source-origin field and exact derived profile")
    closed_source(a.candidate_package,profile)
    return current,profile,reader,{
        "fixed_actual_reader_report":{"path":str(a.reader_report),**pin(reader_raw)},
        "origin_binding":{"path":str(binding_path),**pin(binding_raw)},
        "fresh_origin_index":pin(values["original_index"]),
        "derived_profile":pin(values["derived_production_profile"]),
        "complete_prior_reader_files_reobserved":len(previous),
        "same_actual113_nine_field_entities":True,"production_metadata":metadata,
        "original_index_refusals_reexecuted":index_refusals,
        "original_metadata_refusals_reexecuted":metadata_refusals,
        "prior_full112_inverses_and24_refusals_bound_to_exact_actual_reader":True,
        "full_SOURCE_admission":None,"Core_gate_grant_issued":False}

def builder_relations(controls, B, control_root):
    rows = []
    before_token = OLD_OWNER["sha256"].encode()
    after_token = NEW_OWNER["sha256"].encode()
    for old, new in (("BASELINE_EXECUTED_BUILDER.py","ACTIVE_BUILDER.py"),
                     ("BASELINE_SOURCE_BUILDER.py","SOURCE_BUILDER.py")):
        a,b = controls[old],controls[new]
        need(a.count(before_token)==b.count(after_token)==1,"one complete Owner pin in each builder")
        offset = a.index(before_token)
        need(a[:offset]+after_token+a[offset+len(before_token):]==b
             and b[:offset]+before_token+b[offset+len(after_token):]==a,
             "whole forward and inverse; only exact Owner hash replacement")
        old_module = module(a,"_old_builder_"+old,control_root/old)
        current_module = module(b,"_current_builder_"+new,control_root/new)
        need(old_module.LIMITS==current_module.LIMITS==B.LIMITS==LIMITS
             and old_module.COMPILER==current_module.COMPILER==B.COMPILER
             and old_module.LINKER==current_module.LINKER
             and old_module.INSPECTOR==current_module.INSPECTOR==B.INSPECTOR,
             "all14 limits and each builder role's own native tool literals unchanged")
        rows.append({"before":{"name":old,**pin(a),"whole_utf8":a.decode()},
                     "after":{"name":new,**pin(b),"whole_utf8":b.decode()},
                     "offset":offset,"before_utf8":before_token.decode(),"after_utf8":after_token.decode(),
                     "complete_forward_and_inverse":True,"all_other_bytes_identical":True})
    return {"schema":"heptatorch.current64.complete-builder-two-inverses.v1",
            "relations":rows,"original14_limits":LIMITS,
            "all_parser_signature_partition_and_limit_code_bytes_unchanged":True,
            "scope":"Support byte pin changes only; original parsing still does not establish full native semantics."}

def declarations(B, raw):
    parsed = B.parse_source(raw,unit=True)
    rows = {}
    matches = list(B.HEADER.finditer(raw))
    for m in matches:
        name = m[1].decode()
        body = raw[m.start():m.end()] if m[5]==b"external()" else parsed["definitions"][name]
        need(name not in rows,"unique complete declaration")
        rows[name] = body
    need(set(rows)==set(parsed["signatures"]),"complete whole declaration inventory")
    return parsed,rows

def owner_relation(B, controls, actual_owner, providers):
    relation = document(controls["OWNER_FULL_RELATION.json"])
    need(relation["schema"]=="heptatorch.original-bulk-canonical-owner-complete-source-comparison.v1"
         and relation["source_only"] is True and relation["native_executed"] is False
         and relation["claims_no_semantic_equivalence_from_textual_comparison"] is True,
         "fixed complete Owner provenance with correct semantic boundary")
    before = relation["before"]["whole_utf8"].encode()
    after = relation["after"]["whole_utf8"].encode()
    need(pin(before)==OLD_OWNER and pin(after)==NEW_OWNER and after==actual_owner,
         "complete canonical Owner and actual current Owner")
    a,ad = declarations(B,before)
    b,bd = declarations(B,after)
    need(len(ad)==30 and len(bd)==35 and len(a["definitions"])==10
         and len(b["definitions"])==12 and a["exports"]==b["exports"]==["step","close"],
         "actual Owner30-to35 declarations and10-to12 definitions, unchanged exports")
    added = sorted(set(bd)-set(ad))
    changed = sorted(n for n in ad if ad[n]!=bd.get(n))
    need(set(ad)<=set(bd) and added==["dptr","object_address","owner_inspect_fast_query",
                                    "owner_inspect_journal_transfer","putw"]
         and changed==["step_impl"],"exact additions and sole existing Owner change")
    need(relation["added_complete_declarations"]==added
         and relation["changed_existing_complete_declarations"]==changed
         and relation["removed_declarations"]==[],"entire fixed Owner inventory matches actual bodies")
    expected_old = {r["name"]:r for r in relation["all_original_declarations"]}
    need(len(expected_old)==30 and set(expected_old)==set(ad),"all thirty original declarations")
    original_rows = []
    for name in ad:
        expected = expected_old[name]
        need(expected["before"]==pin(ad[name]) and expected["after"]==pin(bd[name])
             and expected["whole_unchanged"] is (ad[name]==bd[name]),"every original whole Owner declaration")
        need(a["signatures"][name]==b["signatures"][name],"every old Owner ABI and effect set retained")
        original_rows.append({"name":name,"before":pin(ad[name]),"after":pin(bd[name]),
                              "whole_unchanged":ad[name]==bd[name],
                              "ABI_effects":[[v.decode() for v in t] for t in b["signatures"][name]]})
    expected_new = {r["name"]:r for r in relation["added_declarations"]}
    need(len(expected_new)==5 and set(expected_new)==set(added),"all five complete new declarations")
    new_rows = []
    for name in added:
        row = expected_new[name]
        need(row["whole_utf8"].encode()==bd[name] and row["pin"]==pin(bd[name]),
             "each entire added declaration")
        if name in b["imports"]:
            need(name in providers and providers[name]["signature"]==b["imports"][name],
                 "new Owner import exactly matches real provider ABI/effects")
        new_rows.append({"name":name,"source":pin(bd[name]),"whole_utf8":bd[name].decode(),
                         "external":name in b["imports"]})
    reverse_parts = [before[:list(B.HEADER.finditer(before))[0].start()]]
    for name, body in ad.items():
        reverse_parts.append(body)
    need(b"".join(reverse_parts)==before,"complete original Owner declaration inverse")
    return {"schema":"heptatorch.current64.canonical-owner-complete-source-relation.v1",
            "actual_fixed_relation":pin(controls["OWNER_FULL_RELATION.json"]),
            "complete_original_relation":relation,"all_original_declarations":original_rows,
            "all_added_declarations":new_rows,"original_declarations":30,"current_declarations":35,
            "original_definitions":10,"current_definitions":12,"unchanged_old_declarations":29,
            "changed_old_declarations":["step_impl"],"no_old_ABI_or_effect_change":True,
            "new_external_provider_signatures_verified":3,"whole_actual_owner_equal":True,
            "complete_old_declaration_inverse":True,
            "Owner_semantic_union_admission":None,"Core_gate_grant_issued":False,
            "boundary":"This proves complete body/ABI/provider union and precise mutation scope. It does not prove behavioral equivalence of step_impl or the two added helpers."}

def signature_json(sig):
    return [[v.decode() for v in group] for group in sig]

def physical_union(B, runtime, units):
    aggregate = B.parse_source(runtime)
    providers = {}
    parsed_by_unit = {}
    for entry,raw,parsed in units:
        name = entry["name"]
        need(name not in parsed_by_unit,"one actual parsed unit")
        parsed_by_unit[name] = parsed
        for exported in parsed["exports"]:
            need(exported not in providers,"one actual provider per global export")
            providers[exported] = {"unit":name,"signature":parsed["signatures"][exported],
                                   "source":pin(parsed["definitions"][exported])}
    rows = []
    unit_rows = []
    imports = []
    core_counts = {}
    support_count = 0
    physical_calls = external_calls = blocks = instructions = 0
    aggregate_calls = sum(len(B.CALL.findall(body)) for body in aggregate["definitions"].values())
    for entry,raw,parsed in units:
        unit = entry["name"]
        is_support = unit in B.SUPPORT
        calls_here = external_here = 0
        for imported,sig in parsed["imports"].items():
            need(imported in providers and providers[imported]["unit"]!=unit
                 and providers[imported]["signature"]==sig,"complete actual import/provider ABI/effect match")
            imports.append({"unit":unit,"name":imported,"declared_ABI_effects":signature_json(sig),
                            "provider_unit":providers[imported]["unit"],
                            "provider_body":providers[imported]["source"]})
        for name,body in parsed["definitions"].items():
            if is_support:
                support_count += 1
            else:
                need(aggregate["definitions"].get(name)==body,"entire core body belongs to aggregate")
                core_counts[name] = core_counts.get(name,0)+1
            calls = []
            for line_no,line in enumerate(body.splitlines(keepends=True),1):
                if b" = call(" not in line:
                    continue
                found = B.CALL.findall(line)
                need(len(found)==1,"one exact target per physical call instruction")
                target = found[0].decode()
                need(target in parsed["signatures"],"declared actual callee")
                external = target in parsed["imports"]
                provider = providers[target]["unit"] if external else unit
                destination = parsed_by_unit[provider]
                need(target in destination["definitions"]
                     and destination["signatures"][target]==parsed["signatures"][target],
                     "whole actual callee and exact ABI/effects")
                calls.append({"line":line_no,"instruction_utf8":line.decode(),
                              "target":target,"external":external,"provider_unit":provider,
                              "provider_body":pin(destination["definitions"][target]),
                              "ABI_effects":signature_json(parsed["signatures"][target])})
            need([r["target"] for r in calls]==[x.decode() for x in B.CALL.findall(body)],
                 "every complete call occurrence in original source order")
            calls_here += len(calls)
            external_here += sum(r["external"] for r in calls)
            rows.append({"unit":unit,"function":name,"scope":"support" if is_support else "core",
                         "source":pin(body),"whole_utf8":body.decode(),
                         "ABI_effects":signature_json(parsed["signatures"][name]),
                         "exported":name in parsed["exports"],"calls":calls})
        unit_rows.append({"name":unit,"source":pin(raw),"functions":parsed["functions"],
                          "signatures":len(parsed["signatures"]),"blocks":parsed["blocks"],
                          "instructions":parsed["instructions"],"calls":calls_here,
                          "external_call_instructions":external_here})
        physical_calls += calls_here
        external_calls += external_here
        blocks += parsed["blocks"]
        instructions += parsed["instructions"]
    measured = dict(function_instances=len(rows),blocks=blocks,instructions=instructions,
                    calls=physical_calls,external_calls=external_calls)
    need(measured==PHYSICAL and aggregate_calls==51351,"complete original/current actual call and function populations")
    need(len(units)==64 and set(core_counts)==set(aggregate["definitions"])
         and len(core_counts)==4483 and all(n==1 for n in core_counts.values())
         and support_count==30,"bijective4483 core partition plus every30 support instance")
    need(next(r for r in unit_rows if r["name"]=="owners")["external_call_instructions"]==58,
         "all actual current Owner imported calls")
    return {
        "schema":"heptatorch.current64.complete-source-body-ABI-effect-call-union.v1",
        "runtime":pin(runtime),"aggregate_functions":4483,"aggregate_calls":aggregate_calls,
        "units":64,"physical":measured,"core_functions_each_once":4483,
        "support_function_instances":support_count,"full_function_bodies":rows,
        "all_unit_rows":unit_rows,"all_imports":imports,
        "all_global_providers":[{"name":n,"unit":r["unit"],"source":r["source"],
                                 "ABI_effects":signature_json(r["signature"])}
                                for n,r in sorted(providers.items())],
        "complete_all_source_bytes_and_all_calls_read":True,
        "typed_instruction_semantics_or_behavioral_equivalence_proven":False,
        "Owner_semantic_union_admission":None,"full_SOURCE_admission":None,
        "Core_gate_grant_issued":False},providers

def exercise_ssa_overflow(B, SG, runtime, units, checker, profile):
    parsed = B.parse_source(runtime)
    name = next(n for n,b in parsed["definitions"].items() if b.count(b" = ")<8)
    before = parsed["definitions"][name]
    lines = before.splitlines(keepends=True)
    at = next(i for i,line in enumerate(lines) if line.startswith(b"block "))+1
    prefix = b"heptatorch_capacity_refusal_"
    need(prefix not in before,"fresh negative-only SSA names")
    inserted = b"".join(prefix+str(i).encode()+b':u64 = const() {"value":0}\n'
                        for i in range(2049))
    inserted = b"".join(b"  "+line for line in inserted.splitlines(keepends=True))
    after = b"".join(lines[:at])+inserted+b"".join(lines[at:])
    need(runtime.count(before)==1,"one full original aggregate body for refusal")
    bad = runtime.replace(before,after,1)
    need(bad.replace(after,before,1)==runtime,"entire refusal inverse")
    result = SG.verify(B,bad,units,checker,profile)
    need(result["status"]=="FAIL_ORIGINAL_NATIVE_SSA_CAPACITY"
         and any(r["scope"]=="aggregate" and r["function"]==name and r["highest_slot"]>2047
                 for r in result["violations"]),"unchanged original full SSA entry rejects overflow")
    return {"name":"full_aggregate_SSA_overflow_with_all64_original_units",
            "before_function":{"name":name,**pin(before),"whole_utf8":before.decode()},
            "after_function":{**pin(after),"whole_utf8":after.decode()},
            "whole_original_runtime":pin(runtime),"whole_mutated_runtime":pin(bad),
            "complete_runtime_inverse":True,"source_candidate_modified":False,
            "original_guard_result":result,"rejected":True}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--head",required=True)
    p.add_argument("--candidate-package",type=Path,required=True)
    p.add_argument("--parent-package",type=Path,required=True)
    p.add_argument("--origin-root",type=Path,required=True)
    p.add_argument("--reader-report",type=Path,required=True)
    p.add_argument("--reader-report-bytes",type=int,required=True)
    p.add_argument("--reader-report-sha256",required=True)
    p.add_argument("--controls",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(180,180))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    def alarm(*unused):
        raise TimeoutError("current64 source component wall420")
    signal.signal(signal.SIGALRM,alarm)
    signal.alarm(420)
    start = time.monotonic_ns()
    for name in ("repo","candidate_package","parent_package","origin_root",
                 "reader_report","controls","output"):
        setattr(a,name,absolute(getattr(a,name)))
    need(all(a.output!=p and p not in a.output.parents for p in
             (a.repo,a.candidate_package,a.parent_package,a.origin_root)),
         "separate create-only component output, no original input writes")
    a.output.mkdir(parents=True,exist_ok=False)
    report = {"schema":"heptatorch.current64.original-source-predicates.result.v1",
              "status":"RUNNING","head":a.head,"SOURCE_executed":False,
              "native_executed":False,"compiler_executed":False,"Torch_executed":False,
              "Core_models_started":False,"Core_gate_grant_issued":False,
              "original32_admission":None,"full_SOURCE_admission":None,
              "Owner_semantic_union_admission":None,"fresh65_qualification":None,
              "machine64_qualification":None,"original3043_qualification":None,
              "full_pytorch_rewrite_complete":False,
              "component_limits":{"CPU_seconds":180,"wall_seconds":420,
                                  "address_space_bytes":2147483648,
                                  "aggregate_memory_max_bytes":2147483648},
              "original_SOURCE_total_limits_unchanged":{"inner_seconds":180,
                    "outer_seconds":420,"memory_max_bytes":2147483648},
              "original_six_observations_or_same_UID_user_bus_claimed":False}
    code = 1
    try:
        self_raw = whole(Path(__file__).absolute())
        report["controller"] = dict(path=str(Path(__file__).absolute()),**pin(self_raw),
                                    git_blob_sha=git_id(self_raw))
        same_head(a.repo,a.head)
        initial = cgroup()
        report["initial_cgroup"] = initial
        need(len(CONTROL_PINS)==13,"all exact original and inverse controls")
        controls = {n:whole(a.controls/n,row) for n,row in CONTROL_PINS.items()}
        actual,profile,reader,fresh = bind_fresh(a,controls)
        report["actual_fresh_origin_binding"] = fresh
        B = module(actual[profile["builder"]["path"]],"_current_original_builder",
                   a.candidate_package/profile["builder"]["path"])
        need(B.LIMITS==LIMITS,"all fourteen original limits")
        relation = builder_relations(controls,B,a.controls)
        report["builder_full_inverses"] = emit_json(a.output/"COMPLETE_BUILDER_INVERSES.json",relation)
        source = a.candidate_package/SOURCE_PREFIX
        manifest = document(actual[profile["source_manifest"]])
        bound_names = []
        def bind(path,digest):
            name = Path(path).relative_to(a.candidate_package).as_posix()
            need(name in actual and pin(actual[name])["sha256"]==digest,
                 "complete immutable actual source binding")
            bound_names.append(name)
            return actual[name]
        runtime,units,summary = B.check_sources(manifest,source,bind)
        need(pin(runtime)==RUNTIME and len(units)==64 and len(bound_names)==65
             and len(set(bound_names))==65 and {k:summary[k] for k in COUNTS}==COUNTS
             and summary["complete_core_bodies_matched"]==4483,"original complete source gate with current population")
        report["source_summary"] = summary
        union,providers = physical_union(B,runtime,units)
        current_rows = [dict(name=row["name"],**row["source"],functions=row["functions"],
                             signatures=row["signatures"],blocks=row["blocks"],
                             instructions=row["instructions"],
                             external_call_instructions=row["external_call_instructions"])
                        for row in union["all_unit_rows"]]
        need(current_rows==reader["all64_complete_unit_records"],"whole per-unit census equals actual origin reader")
        owner = next(raw for entry,raw,parsed in units if entry["name"]=="owners")
        owner_proof = owner_relation(B,controls,owner,providers)
        report["owner_complete_source_relation"] = emit_json(a.output/"COMPLETE_OWNER_SOURCE_RELATION.json",owner_proof)
        report["complete_source_body_union"] = emit_json(a.output/"COMPLETE_SOURCE_BODY_UNION.json",union)
        report["physical_counts"] = union["physical"]
        del union,providers,owner_proof,relation
        gc.collect()
        SG = module(controls["NATIVE_SSA_CAPACITY_GUARD.py"],"_original_SSA_guard",
                    a.controls/"NATIVE_SSA_CAPACITY_GUARD.py")
        DU = module(controls["SSA_DECLARATION_UNIQUENESS.py"],"_original_declarations",
                    a.controls/"SSA_DECLARATION_UNIQUENESS.py")
        CFG = module(controls["CFG_EQUIVALENCE.py"],"_original_CFG",
                     a.controls/"CFG_EQUIVALENCE.py")
        statuses = {}
        ssa = SG.verify(B,runtime,units,controls["SSA_CHECK.original.py"],controls["SSA_PROFILE.json"])
        need(ssa["aggregate_functions"]==4483 and ssa["unit_function_instances"]==4513
             and ssa["units"]==64 and len(ssa["rows"])==8996,"entire SSA guard population")
        report["original_SSA"] = emit_json(a.output/"ORIGINAL_SSA_RESULT.json",ssa)
        report["maximum_highest_SSA_slot"] = ssa["maximum_highest_slot"]
        statuses["SSA"] = ssa["status"]
        del ssa
        gc.collect()
        declarations_result = DU.scan(B,runtime,units)
        need(declarations_result["aggregate_functions"]==4483
             and declarations_result["unit_function_instances"]==4513
             and declarations_result["unit_count"]==64,"entire declaration guard population")
        report["original_declarations"] = emit_json(a.output/"ORIGINAL_DECLARATIONS_RESULT.json",declarations_result)
        statuses["declarations"] = declarations_result["status"]
        del declarations_result
        gc.collect()
        cfg = CFG.all_cfg(B,runtime,units)
        need(cfg["aggregate_functions"]==4483 and cfg["unit_function_instances"]==4513
             and cfg["units"]==64 and len(cfg["rows"])==8996,"entire original reachable CFG population")
        report["original_CFG"] = emit_json(a.output/"ORIGINAL_CFG_RESULT.json",cfg)
        statuses["CFG"] = cfg["status"]
        del cfg
        gc.collect()
        original_declaration_controls = DU.negative_controls()
        need(original_declaration_controls["negative_controls"]==5
             and original_declaration_controls["positive_controls"]==3,"all original declaration refusal controls")
        original_cfg_controls = CFG.negative_controls(document(controls["SPEC.original.json"]))
        need(original_cfg_controls["count"]==5
             and len(original_cfg_controls["independent_CFG_controls"])==2,
             "all five repair plus two independent CFG controls")
        report["original_negative_controls"] = emit_json(a.output/"ORIGINAL_REFUSAL_CONTROLS.json",
            {"declaration_controls":original_declaration_controls,"CFG_controls":original_cfg_controls,
             "original_CFG_repair":CFG.verify(document(controls["SPEC.original.json"]))})
        overflow = exercise_ssa_overflow(B,SG,runtime,units,controls["SSA_CHECK.original.py"],controls["SSA_PROFILE.json"])
        report["full_SSA_overflow_control"] = emit_json(a.output/"FULL_SSA_OVERFLOW_REFUSAL.json",overflow)
        del overflow
        gc.collect()
        report["actual_guard_statuses"] = statuses
        need(statuses=={"SSA":"PASS_ORIGINAL_NATIVE_SSA_CAPACITY",
                         "declarations":"PASS_COMPLETE_DECLARATION_UNIQUENESS",
                         "CFG":"PASS_ALL_NATIVE_CFG_REACHABILITY"},"every unchanged original guard passes on complete current source")
        for name,raw in actual.items():
            need(whole(relative(a.candidate_package,name),pin(raw))==raw,"final complete actual112 readback")
        for row in list(WATCH.values()):
            whole(Path(row["path"]),row)
        closed_source(a.candidate_package,profile)
        same_head(a.repo,a.head)
        final = cgroup()
        need(final["path"]==initial["path"],"same actual component cgroup")
        own = resource.getrusage(resource.RUSAGE_SELF)
        child = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = own.ru_utime+own.ru_stime+child.ru_utime+child.ru_stime
        need(cpu<=180 and time.monotonic_ns()-start<420000000000,"actual complete component CPU/wall bounds")
        report.update(status="PASS_CURRENT64_ORIGINAL_SSA_DECLARATIONS_CFG_AND_SOURCE_UNION",
                      all_original14_limits_unchanged=True,
                      all_original_guard_source_bytes_unchanged=True,
                      all113_active_input_entities_unchanged=True,
                      all4483_aggregate_and4513_physical_functions_checked=True,
                      total_CPU_seconds=cpu,maximum_RSS_KiB=own.ru_maxrss,
                      final_cgroup=final,component_only=True,
                      pending_before_full_SOURCE=["Complete current Owner behavioral/model union.",
                        "All original32/Core35/Query163/root12 verifier bindings and original refusals.",
                        "Original five Core populations, Query300 plus276 and exact final current comparisons.",
                        "Original same-UID user bus, permissions, nine-field controls and six memory observations.",
                        "One total180/420/2GiB SOURCE supervisor; exactly one actual parent physical gate grant, cancellation, dualEOF and reaping."])
        code = 0
    except BaseException as error:
        report.update(status="FAIL_CURRENT64_ORIGINAL_SOURCE_COMPONENT",
                      error={"type":type(error).__name__,"message":str(error),
                             "traceback":traceback.format_exc()})
    finally:
        report["elapsed_ns"] = time.monotonic_ns()-start
        report["complete_observed_inputs"] = list(WATCH.values())
        row = emit_json(a.output/"REPORT.json",report)
        signal.alarm(0)
        print(json.dumps({"status":report["status"],"report":{k:row[k] for k in ("bytes","sha256")},
                          "SOURCE_executed":False,"Core_gate_grant_issued":False,
                          "full_SOURCE_admission":None},sort_keys=True))
    return code

if __name__=="__main__":
    raise SystemExit(main())

# Exact original current64 component above; this function adds no resource allowance.
SOURCE_PARENT_UNIT="heptatorch-current4483-source-full-v1.service"
SOURCE_PARENT_COUNTS={"functions":4483,"blocks":44388,"instructions":210013,
 "external_calls":26550,"unit_count":64,"unit_function_instances":4513}
def run_in_source_parent(a,current_groups,after_rows,source_output,parent_cgroup,source_start_ns):
    """Execute all original gates in the already supervised SOURCE parent process."""
    need(type(source_start_ns)is int and 0<source_start_ns<=time.monotonic_ns(),
         "actual existing total SOURCE monotonic origin")
    need(type(parent_cgroup)is dict and SOURCE_PARENT_UNIT in parent_cgroup["path"]
         and parent_cgroup["memory_max"].strip()=="2147483648"
         and parent_cgroup["cpu_limits"]==[180,180]
         and parent_cgroup["address_space_limits"]==[2147483648,2147483648],
         "same original180/420/2GiB SOURCE identity, no fresh per-stage allowance")
    need(resource.getrlimit(resource.RLIMIT_CPU)==(180,180)
         and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648),
         "original actual SOURCE process limits retained")
    source_output=absolute(source_output)
    for name in ("repo","candidate_package","parent_package","origin_root","reader_report","controls","output"):
        setattr(a,name,absolute(getattr(a,name)))
    need(a.output==source_output/"physical-current64"
         and all(a.output!=p and p not in a.output.parents for p in
                 (a.repo,a.candidate_package,a.parent_package,a.origin_root)),
         "one separate create-only actual parent physical proof root")
    need(cgroup()["path"]==parent_cgroup["path"],"same observed parent aggregate cgroup")
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.current4483.same-parent-complete-physical-gate.v1",
                status="RUNNING",source_parent_pid=os.getpid(),source_start_ns=source_start_ns,
                original_total_resource=dict(inner_seconds=180,outer_seconds=420,memory_max_bytes=2147483648),
                per_stage_resource_reset=False,Core_gate_grant_issued=False,Core_models_started=False,
                native_executed=False,full_SOURCE_admission=None)
    try:
        same_head(a.repo,a.head)
        initial = cgroup()
        report["initial_cgroup"] = initial
        need(len(CONTROL_PINS)==13,"all exact original and inverse controls")
        controls = {n:whole(a.controls/n,row) for n,row in CONTROL_PINS.items()}
        actual,profile,reader,fresh = bind_fresh(a,controls)
        report["actual_fresh_origin_binding"] = fresh
        written_rows = []
        need(set(current_groups)==set(after_rows)=={g for g,d,n in GROUPS},
             "all three actual current SOURCE member groups")
        for group,directory,count in GROUPS:
            need(type(current_groups[group])is dict and type(after_rows[group])is dict
                 and len(current_groups[group])==count
                 and set(current_groups[group])==set(after_rows[group]),
                 "complete actual current group membership")
            for name in sorted(current_groups[group]):
                key=directory+"/"+name
                need(key in actual and current_groups[group][name]==actual[key],
                     "whole new written current member equals fresh origin input")
                row=after_rows[group][name]
                path=relative(source_output/"candidate"/directory,name)
                need(type(row)is dict and row.get("path")==str(path)
                     and {k:row[k]for k in("bytes","sha256")}==pin(actual[key]),
                     "one exact independently written SOURCE output")
                need(whole(path,row)==actual[key],"whole current output reread before physical predicates")
                written_rows.append(dict(group=group,name=name,path=str(path),
                    **pin(actual[key]),current_output_entity=dict(WATCH[str(path)]),
                    fresh_input_path=str(relative(a.candidate_package,key))))
        need(len(written_rows)==110 and len({r["path"]for r in written_rows})==110,
             "all110 independently written current entities, no physical identity inheritance")
        report["all110_current_written_to_fresh_input_bindings"] = written_rows
        B = module(actual[profile["builder"]["path"]],"_current_original_builder",
                   a.candidate_package/profile["builder"]["path"])
        need(B.LIMITS==LIMITS,"all fourteen original limits")
        relation = builder_relations(controls,B,a.controls)
        report["builder_full_inverses"] = emit_json(a.output/"COMPLETE_BUILDER_INVERSES.json",relation)
        source = a.candidate_package/SOURCE_PREFIX
        manifest = document(actual[profile["source_manifest"]])
        bound_names = []
        def bind(path,digest):
            name = Path(path).relative_to(a.candidate_package).as_posix()
            need(name in actual and pin(actual[name])["sha256"]==digest,
                 "complete immutable actual source binding")
            bound_names.append(name)
            return actual[name]
        runtime,units,summary = B.check_sources(manifest,source,bind)
        need(pin(runtime)==RUNTIME and len(units)==64 and len(bound_names)==65
             and len(set(bound_names))==65 and {k:summary[k] for k in COUNTS}==COUNTS
             and summary["complete_core_bodies_matched"]==4483,"original complete source gate with current population")
        report["source_summary"] = summary
        union,providers = physical_union(B,runtime,units)
        current_rows = [dict(name=row["name"],**row["source"],functions=row["functions"],
                             signatures=row["signatures"],blocks=row["blocks"],
                             instructions=row["instructions"],
                             external_call_instructions=row["external_call_instructions"])
                        for row in union["all_unit_rows"]]
        need(current_rows==reader["all64_complete_unit_records"],"whole per-unit census equals actual origin reader")
        owner = next(raw for entry,raw,parsed in units if entry["name"]=="owners")
        owner_proof = owner_relation(B,controls,owner,providers)
        report["owner_complete_source_relation"] = emit_json(a.output/"COMPLETE_OWNER_SOURCE_RELATION.json",owner_proof)
        report["complete_source_body_union"] = emit_json(a.output/"COMPLETE_SOURCE_BODY_UNION.json",union)
        report["physical_counts"] = union["physical"]
        del union,providers,owner_proof,relation
        gc.collect()
        SG = module(controls["NATIVE_SSA_CAPACITY_GUARD.py"],"_original_SSA_guard",
                    a.controls/"NATIVE_SSA_CAPACITY_GUARD.py")
        DU = module(controls["SSA_DECLARATION_UNIQUENESS.py"],"_original_declarations",
                    a.controls/"SSA_DECLARATION_UNIQUENESS.py")
        CFG = module(controls["CFG_EQUIVALENCE.py"],"_original_CFG",
                     a.controls/"CFG_EQUIVALENCE.py")
        statuses = {}
        ssa = SG.verify(B,runtime,units,controls["SSA_CHECK.original.py"],controls["SSA_PROFILE.json"])
        need(ssa["aggregate_functions"]==4483 and ssa["unit_function_instances"]==4513
             and ssa["units"]==64 and len(ssa["rows"])==8996,"entire SSA guard population")
        report["original_SSA"] = emit_json(a.output/"ORIGINAL_SSA_RESULT.json",ssa)
        report["maximum_highest_SSA_slot"] = ssa["maximum_highest_slot"]
        statuses["SSA"] = ssa["status"]
        # Retain for the original seven-field Core gate: ssa
        gc.collect()
        declarations_result = DU.scan(B,runtime,units)
        need(declarations_result["aggregate_functions"]==4483
             and declarations_result["unit_function_instances"]==4513
             and declarations_result["unit_count"]==64,"entire declaration guard population")
        report["original_declarations"] = emit_json(a.output/"ORIGINAL_DECLARATIONS_RESULT.json",declarations_result)
        statuses["declarations"] = declarations_result["status"]
        # Retain for the original seven-field Core gate: declarations_result
        gc.collect()
        cfg = CFG.all_cfg(B,runtime,units)
        need(cfg["aggregate_functions"]==4483 and cfg["unit_function_instances"]==4513
             and cfg["units"]==64 and len(cfg["rows"])==8996,"entire original reachable CFG population")
        report["original_CFG"] = emit_json(a.output/"ORIGINAL_CFG_RESULT.json",cfg)
        statuses["CFG"] = cfg["status"]
        # Retain for the original seven-field Core gate: cfg
        gc.collect()
        original_declaration_controls = DU.negative_controls()
        need(original_declaration_controls["negative_controls"]==5
             and original_declaration_controls["positive_controls"]==3,"all original declaration refusal controls")
        original_cfg_controls = CFG.negative_controls(document(controls["SPEC.original.json"]))
        need(original_cfg_controls["count"]==5
             and len(original_cfg_controls["independent_CFG_controls"])==2,
             "all five repair plus two independent CFG controls")
        report["original_negative_controls"] = emit_json(a.output/"ORIGINAL_REFUSAL_CONTROLS.json",
            {"declaration_controls":original_declaration_controls,"CFG_controls":original_cfg_controls,
             "original_CFG_repair":CFG.verify(document(controls["SPEC.original.json"]))})
        overflow = exercise_ssa_overflow(B,SG,runtime,units,controls["SSA_CHECK.original.py"],controls["SSA_PROFILE.json"])
        report["full_SSA_overflow_control"] = emit_json(a.output/"FULL_SSA_OVERFLOW_REFUSAL.json",overflow)
        del overflow
        gc.collect()
        report["actual_guard_statuses"] = statuses
        need(statuses=={"SSA":"PASS_ORIGINAL_NATIVE_SSA_CAPACITY",
                         "declarations":"PASS_COMPLETE_DECLARATION_UNIQUENESS",
                         "CFG":"PASS_ALL_NATIVE_CFG_REACHABILITY"},"every unchanged original guard passes on complete current source")
        need(initial["path"]==parent_cgroup["path"],"original actual parent cgroup unchanged")
        need(report["physical_counts"]==PHYSICAL and len(current_rows)==64,
             "complete actual4513 union and all64 original comparisons")
        for name,raw in actual.items():
            need(whole(relative(a.candidate_package,name),pin(raw))==raw,
                 "all actual original113 source/control input bodies unchanged")
        for row in written_rows:
            need(whole(row["path"],row)==current_groups[row["group"]][row["name"]],
                 "all110 newly written physical outputs unchanged")
        for row in list(WATCH.values()):
            whole(Path(row["path"]),row)
        closed_source(a.candidate_package,profile)
        same_head(a.repo,a.head)
        final=cgroup()
        need(final["path"]==initial["path"]==parent_cgroup["path"],
             "same actual SOURCE cgroup through every physical predicate")
        own=resource.getrusage(resource.RUSAGE_SELF);children=resource.getrusage(resource.RUSAGE_CHILDREN)
        actual_cpu=own.ru_utime+own.ru_stime+children.ru_utime+children.ru_stime
        need(actual_cpu<=180 and time.monotonic_ns()-source_start_ns<180000000000,
             "actual total original SOURCE CPU and inner wall budget, never reset here")
        counts=dict(SOURCE_PARENT_COUNTS)
        context=dict(counts=counts,summary=summary,units=units,unit_comparisons=current_rows,
                     ssa=ssa,declarations=declarations_result,cfg=cfg)
        shape=dict(counts=counts,original_limits=dict(LIMITS),all64_original14=True,
                   original_native_ssa_limit=2047,all_declared_names_unique=True,
                   all_CFGs_reachable=True,physical_source_not_projected=True,
                   summary=summary,unit_comparisons=current_rows,
                   complete_original_source_union=report["complete_source_body_union"],
                   complete_original_refusal_controls=report["original_negative_controls"],
                   complete_original_SSA_overflow_refusal=report["full_SSA_overflow_control"],
                   actual_fresh_origin_binding=fresh,
                   all110_independent_written_output_bindings=written_rows)
        report.update(status="PASS_ALL_ORIGINAL_CURRENT4483_PHYSICAL_GATES_IN_SOURCE_PARENT",
                      counts=counts,all_original14_limits_unchanged=True,
                      all_original_guard_sources_unchanged=True,
                      all4483_aggregate_and4513_physical_functions_checked=True,
                      actual_parent_cgroup=final,total_CPU_seconds=actual_cpu,
                      all113_fresh_inputs_and110_written_outputs_read=True,
                      all_seven_original_context_outputs_retained=True,
                      source_elapsed_ns=time.monotonic_ns()-source_start_ns,
                      complete_observed_inputs=list(WATCH.values()))
        report_row=emit_json(a.output/"REPORT.json",report)
        return shape,context,report_row
    except BaseException as error:
        report.update(status="FAIL_CURRENT4483_PHYSICAL_GATE_IN_SOURCE_PARENT",
                      error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
                      source_elapsed_ns=time.monotonic_ns()-source_start_ns,
                      complete_observed_inputs=list(WATCH.values()))
        emit_json(a.output/"REPORT.json",report)
        raise
