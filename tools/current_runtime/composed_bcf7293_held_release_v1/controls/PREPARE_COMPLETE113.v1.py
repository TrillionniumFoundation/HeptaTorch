#!/usr/bin/env python3
"""Construct bcf7293 complete113 with lawful held release and exact forwarding-body relocation."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import sys
import time
import types

PARENT_PROFILE = {"bytes":29401,"sha256":"9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d"}
PARENT_RUNTIME = {"bytes":16091283,"sha256":"bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b"}
EXPECTED_COUNTS = {"functions":4626,"blocks":44974,"instructions":212878,"units_planned":64}
FROZEN = {
 "RELOCATED_BODY.hepta": {"bytes":281,"sha256":"5c87618684224d3940a2493520e4a80d904726556412601e76965972fff38e73"},
 "ORIGINAL_ENTRY.py": {
  "bytes": 11421,
  "sha256": "8e13dc8f85ecb4ac11372c412f96e4715365729e13a461733af11b69dbf50ae8"
 },
 "COMPLETE_BODY_RELATION.json": {
  "bytes": 60628,
  "sha256": "c303a9dd1018b5bfb70cb1dcfe5ebd592d57789e09a9c647ab44ac173aecb312"
 },
 "BEFORE.hepta": {
  "bytes": 3006,
  "sha256": "95198b13d48b4eaaff2842bc42f54d5c1b8eb221011ec3edcc6c13251a3a23a4"
 },
 "AFTER.hepta": {
  "bytes": 4537,
  "sha256": "0bcbcfd0241f67e30685232bfd9326468bbfdb4c835ea6b3024edad31af1f407"
 }
}
RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT = "source82/tools/current_runtime/source/units/scan3920v1_04.hepta"
PROVIDER_UNIT = "source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"
NAME = "scanad3845_previous_tensor_row_release"
PROVIDER = "owned_rankn_adam_plain"
MANIFEST = "source82/tools/current_runtime/source/manifest.json"
MOVE_NAME = "halfscalar2975_record"
MOVE_TARGET = "source82/tools/current_runtime/source/units/scan3920v1_18.hepta"
MOVE_TARGET_PIN = {"bytes":569937,"sha256":"ddd4edfeb01d47cf4ac2faa0f54f611a6eccea1437fea913290f005f326fa83a"}

def need(x,m):
    if not x:
        raise ValueError(m)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def js(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def version(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(path,expected):
    path=Path(os.path.abspath(path))
    need(all(not x.is_symlink() for x in (path,*path.parents)),"symlink input")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_size==expected["bytes"],"regular fixed input "+str(path))
        parts=[];n=0
        while n<=expected["bytes"]:
            q=os.read(fd,min(65536,expected["bytes"]-n+1))
            if not q: break
            parts.append(q);n+=len(q)
        raw=b"".join(parts);after=os.fstat(fd)
        need(version(before)==version(after)==version(path.lstat()),"input physical version changed")
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"input content changed "+str(path))
        return raw,version(after)
    finally:
        os.close(fd)

def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    observed,v=read(path,pin(raw))
    need(observed==raw,"complete output readback")
    return {**pin(raw),"physical":v}

def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m

def replace_once(raw,before,after):
    need(raw.count(before)==1,"single whole-function source prerequisite")
    out=raw.replace(before,after)
    need(out.count(after)==1 and out.replace(after,before)==raw,"whole-function inverse")
    return out

def replace_exports(raw,name,add):
    matches=list(re.finditer(rb"^exports\(([^\n]+)\)\n",raw,re.M))
    need(len(matches)==1,"one complete export declaration")
    match=matches[0];names=match[1].decode("ascii").split(",")
    need(len(names)==len(set(names)) and ((name not in names) if add else names.count(name)==1),
         "exact original export membership")
    new=names+[name] if add else [n for n in names if n!=name]
    before=match[0];after=("exports("+",".join(new)+")\n").encode()
    result=replace_once(raw,before,after)
    return result,{"before_utf8":before.decode(),"after_utf8":after.decode()}

def original_check_with_full_unit_census(E,c):
    B=c["builder"];original=B.parse_source
    source_base=Path(c["profile"]["source_manifest"]).parent
    units=E.parse(c["data"][c["profile"]["source_manifest"]])["units"]
    by_pin={};unit_names={}
    for item in units:
        name=(source_base/item["path"]).as_posix();raw=c["data"][name];p=pin(raw)
        key=(p["bytes"],p["sha256"])
        need(key not in by_pin,"unique complete physical source text")
        by_pin[key]=name;unit_names[name]=item["name"]
    observed={};calls=0
    def record(raw,unit=False):
        nonlocal calls
        parsed=original(raw,unit=unit)
        if unit:
            calls+=1;p=pin(raw);key=(p["bytes"],p["sha256"])
            need(key in by_pin and raw==c["data"][by_pin[key]],"entire observed unit bytes")
            name=by_pin[key];need(name not in observed,"one original parse per physical unit")
            observed[name]={"content":p,"manifest_name":unit_names[name],"declarations":len(parsed["signatures"]),
                "definitions":len(parsed["definitions"]),"externals":len(parsed["imports"]),
                "blocks":parsed["blocks"],"instructions":parsed["instructions"],
                "exports":list(parsed["exports"]),"imports":sorted(parsed["imports"]),
                "definition_names":sorted(parsed["definitions"]),
                "signatures":copy.deepcopy(parsed["signatures"]),
                "all_callees":sorted(set().union(*parsed["calls"].values())),
                "relocated_body_callers":sorted(n for n,cs in parsed["calls"].items() if MOVE_NAME in cs)}
        return parsed
    B.parse_source=record
    try:
        checked=E.check(c)
    finally:
        B.parse_source=original
    need(B.parse_source is original and calls==64 and len(observed)==len(units)==64,
         "all64 original parser calls preserved and original parser restored")
    providers={};definition_signatures={}
    for name,row in observed.items():
        need(row["declarations"]==row["definitions"]+row["externals"]
             and row["declarations"]<=B.LIMITS["functions"],"total declarations within original256")
        if row["manifest_name"] in B.SUPPORT:
            need(row["content"]["sha256"]==B.SUPPORT[row["manifest_name"]],
                 "entire unchanged original support source including private definitions")
        else:
            for fn in row["definition_names"]:
                need(fn not in definition_signatures,"unique complete core function definition")
                definition_signatures[fn]=row["signatures"][fn]
        for fn in row["exports"]:
            need(fn not in providers and fn in row["definition_names"],"unique original exported provider")
            providers[fn]=name
    edges={}
    for name,row in observed.items():
        targets=set()
        for fn in row["imports"]:
            need(fn in providers and providers[fn]!=name,"whole explicit import provider")
            target=providers[fn]
            need(row["signatures"][fn]==observed[target]["signatures"][fn],"full import/export ABI")
            targets.add(target)
        edges[name]=sorted(targets)
    need(set(definition_signatures)<=set(providers)
         and len(definition_signatures)==EXPECTED_COUNTS["functions"],
         "all complete core definitions exported, original support-private scope separate")
    return checked,{"units":observed,"providers":providers,"DAG":edges,
                    "definition_signatures":definition_signatures,"original_unit_parse_calls":calls}

def public_census(c):
    return {"units":{name:{k:v for k,v in row.items() if k!="signatures"}
                     for name,row in sorted(c["units"].items())},
            "providers":dict(sorted(c["providers"].items())),"DAG":dict(sorted(c["DAG"].items())),
            "original_unit_parse_calls":c["original_unit_parse_calls"]}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("package","frozen","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    started=time.monotonic();cpu0=time.process_time()
    out=Path(os.path.abspath(a.output));parent=Path(os.path.abspath(a.package))
    need(not out.exists() and parent!=out and parent not in out.parents and out not in parent.parents,"fresh separate output")
    out.mkdir(parents=True)
    report={"schema":"heptatorch.composed-bcf7293-held-release.complete113-source.v2","status":"FAIL",
            "limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"address_space_bytes":268435456,"nice":19},
            "native_executed":False,"model_executed":False,"Torch_executed":False,
            "runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    controls={};control_versions={}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10))
        resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        import signal
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original15wall")))
        signal.alarm(15)
        need(os.getpriority(os.PRIO_PROCESS,0)>=19,"original nice19 required from bounded launcher")
        for n,p in FROZEN.items():
            controls[n],control_versions[n]=read(a.frozen/n,p)
        entry_raw=controls["ORIGINAL_ENTRY.py"]
        E=module(entry_raw,a.frozen/"ORIGINAL_ENTRY.py","_rmsprop_held_release_parent_entry")
        need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact original entry/profile")
        c=E.load(parent)
        report["parent_source_check"],old_census=original_check_with_full_unit_census(E,c)
        need(len(c["data"])==113 and pin(c["data"][RUNTIME])==PARENT_RUNTIME,"complete fixed parent113")
        relation=E.parse(controls["COMPLETE_BODY_RELATION.json"])
        need(relation["schema"]=="heptatorch.rmsprop.legal-held-plain-release-full-body-inverse.v1"
             and relation["full_forward_and_inverse_equal"] is True
             and relation["old_success_paths_unchanged"] is True
             and relation["new_HIA_function_count"]==0,"fixed exact body relation")
        before=controls["BEFORE.hepta"];after=controls["AFTER.hepta"]
        need(relation["whole_before_utf8"].encode()==before
             and relation["whole_after_utf8"].encode()==after,"both whole frozen body copies")
        for side,body in (("before",before),("after",after)):
            need(pin(body)=={k:relation[side][k] for k in ("bytes","sha256")},"complete function body pin")
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0]
             and before.startswith(("fn "+NAME+"(").encode()),"original public ABI unchanged")
        old_branch=b"  branch v30 yes() bad(r44_hv_s)\n"
        new_branch=b"  branch v30 yes() rms_plain_held(r44_hv_s,r44_hv_node,r44_hv_p)\n"
        suffix_at=after.find(b"block rms_plain_held(")
        need(suffix_at>0 and after.endswith(b"end\n") and before.endswith(b"end\n"),"two-block appended fallback")
        appended=after[suffix_at:-4]
        need(appended.count(b"\nblock ")==1 and appended.count(b" = ")==22
             and before.count(old_branch)==1 and after.count(new_branch)==1,
             "exact two-block/22-op source extension")
        need(before.replace(old_branch,new_branch)[:-4]+appended+b"end\n"==after
             and after[:suffix_at].replace(new_branch,old_branch)+b"end\n"==before,
             "all original instructions and successful edges remain byte exact")
        runtime=replace_once(c["data"][RUNTIME],before,after)
        need(len(runtime)==16092814,"fixed complete candidate aggregate extent")
        unit_base=replace_once(c["data"][UNIT],before,after)
        moved=controls["RELOCATED_BODY.hepta"];old_target=c["data"][MOVE_TARGET]
        need(pin(old_target)==MOVE_TARGET_PIN and moved.startswith(("fn "+MOVE_NAME+"(").encode()),
             "fixed complete forwarding body and exact receiving unit")
        need(unit_base.count(moved)==1 and ("{\"function\":\""+MOVE_NAME+"\"}").encode() not in unit_base,
             "forwarder complete once and no local callers in original unit04")
        need(old_census["units"][UNIT]["declarations"]==256
             and old_census["units"][MOVE_TARGET]["declarations"]==256,"both original256 declaration populations")
        callers=[(n,f) for n,r in old_census["units"].items() for f in r["relocated_body_callers"]]
        need(callers==[(MOVE_TARGET,"f64inplacead_previous_binary")],"entire64 single original caller")
        need(old_census["units"][UNIT]["signatures"][MOVE_NAME]
             ==old_census["units"][MOVE_TARGET]["signatures"][MOVE_NAME],"whole original forwarder ABI")
        need("f64inplacead_record" in old_census["units"][MOVE_TARGET]["signatures"],
             "receiving unit already declares complete forward target")
        imported=re.findall(rb"^fn halfscalar2975_record\([^\n]+ external\(\)\n",old_target,re.M)
        need(len(imported)==1 and old_target.count(imported[0])==1,"one exact original forwarder external")
        unit_base=unit_base.replace(moved,b"",1)
        unit_base,source_exports=replace_exports(unit_base,MOVE_NAME,False)
        moved_target=old_target.replace(imported[0],b"",1)+moved
        moved_target,target_exports=replace_exports(moved_target,MOVE_NAME,True)
        need(moved_target.count(moved)==1 and moved_target.endswith(moved),
             "entire unchanged forwarding body at receiving unit EOF")
        provider_body=relation["fixed_complete_validation_bodies"][PROVIDER]["whole_utf8"].encode()
        need(provider_body in c["data"][PROVIDER_UNIT] and provider_body in c["data"][RUNTIME],
             "existing provider complete body in aggregate and physical unit")
        need(pin(c["data"][PROVIDER_UNIT])=={"bytes":175993,"sha256":"578c22b19b7dab3c444f02e74427b350e3fb00b5aefce2869e667dcd443bafbe"},
             "whole exact bcf7293 provider unit; historical relation entity not inherited")
        validation_units={"mixed_original_tensor_row_release":"source82/tools/current_runtime/source/units/scan3920v1_04.hepta","owned_rankn_adam_basic":"source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","owned_rankn_adam_counts":"source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","owned_rankn_adam_geometry":"source82/tools/current_runtime/source/units/scan3920v1_00.hepta","owned_rankn_adam_plain":"source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta","ranknf64suffix_held":"source82/tools/current_runtime/source/units/scan3920v1_02.hepta","scanad3845_previous_tensor_row_release":"source82/tools/current_runtime/source/units/scan3920v1_04.hepta","stridedchain2414_incoming_valid":"source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"}
        need(set(validation_units)==set(relation["fixed_complete_validation_bodies"]),
             "all original eight complete validation bodies")
        validation_on_parent={}
        for validation_name,validation_unit in validation_units.items():
            original_validation=relation["fixed_complete_validation_bodies"][validation_name]
            validation_body=original_validation["whole_utf8"].encode()
            need(c["data"][RUNTIME].count(validation_body)==1
                 and c["data"][validation_unit].count(validation_body)==1
                 and old_census["providers"][validation_name]==validation_unit,
                 "entire original validation body and actual new physical provider")
            validation_on_parent[validation_name]={"body":pin(validation_body),
                 "current_provider_unit":validation_unit,"current_unit_pin":pin(c["data"][validation_unit]),
                 "whole_original_body_equal":True}
        need(pin(c["data"][UNIT])=={k:relation["physical_unit"]["scan3920v1_04.hepta"][k]
             for k in ("bytes","sha256")},"whole exact parent target unit")
        provider_header=provider_body.split(b"\n",1)[0]
        need(provider_header.count(b" entry(")==1,"exact complete provider ABI header")
        external=provider_header.split(b" entry(",1)[0]+b" external()\n"
        need(not re.search(rb"^fn owned_rankn_adam_plain\(",unit_base,re.M),
             "provider has no prior target-unit declaration")
        first_definition=re.search(rb"^fn [^\n]+ entry\([^\n]*\)\n",unit_base,re.M)
        need(first_definition is not None,"existing complete unit definitions")
        declaration_at=first_definition.start()
        insertion=external
        unit=unit_base[:declaration_at]+insertion+unit_base[declaration_at:]
        need(unit.count(insertion)==1 and unit.replace(insertion,b"")==unit_base,
             "unique complete external declaration inverse")
        definition_headers=lambda raw:re.findall(rb"^fn [^\n]+ entry\([^\n]*\)\n",raw,re.M)
        need(definition_headers(unit)==[h for h in definition_headers(c["data"][UNIT]) if h!=moved.split(b"\n",1)[0]+b"\n"]
             and definition_headers(moved_target)==definition_headers(old_target)+definition_headers(moved),
             "exact complete ABI-preserving definition relocation")
        need(re.findall(rb"^exports\([^\n]+",unit,re.M)==[source_exports["after_utf8"].rstrip("\n").encode()]
             and re.findall(rb"^exports\([^\n]+",moved_target,re.M)==[target_exports["after_utf8"].rstrip("\n").encode()],
             "exact source and receiving export lists")
        old_externals=re.findall(rb"^fn [^\n]+ external\(\)\n",c["data"][UNIT],re.M)
        new_externals=re.findall(rb"^fn [^\n]+ external\(\)\n",unit,re.M)
        need(new_externals==old_externals+[external],"exactly one existing-provider external ABI added")
        source_reversed=unit.replace(insertion,b"").replace(after,before)
        source_reversed=replace_once(source_reversed,source_exports["after_utf8"].encode(),source_exports["before_utf8"].encode())
        move_at=c["data"][UNIT].find(moved)
        source_reversed=source_reversed[:move_at]+moved+source_reversed[move_at:]
        target_reversed=moved_target[:-len(moved)]
        target_reversed=replace_once(target_reversed,target_exports["after_utf8"].encode(),target_exports["before_utf8"].encode())
        external_at=old_target.find(imported[0])
        target_reversed=target_reversed[:external_at]+imported[0]+target_reversed[external_at:]
        need(runtime.replace(after,before)==c["data"][RUNTIME]
             and source_reversed==c["data"][UNIT] and target_reversed==old_target,
             "full aggregate and both physical units exact inverse")
        need(definition_headers(runtime)==definition_headers(c["data"][RUNTIME]),
             "all4626 complete aggregate ABI headers unchanged")

        counts={"functions":len(re.findall(rb"^fn ",runtime,re.M)),
                "blocks":len(re.findall(rb"^block ",runtime,re.M)),
                "instructions":runtime.count(b" = "),"units_planned":64}
        need(counts==EXPECTED_COUNTS,"complete new counts")
        manifest=E.parse(c["data"][MANIFEST])
        manifest["name"]="current4626-composed-bcf7293-lawful-held-release-v1"
        manifest["runtime"].update({k:counts[k] for k in ("functions","blocks","instructions")})
        manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
        unit_changes={"units/scan3920v1_04.hepta":unit,"units/scan3920v1_18.hepta":moved_target}
        matched=set()
        for item in manifest["units"]:
            if item["path"] in unit_changes:
                need(item["path"] not in matched,"unique changed unit mapping")
                item["sha256"]=pin(unit_changes[item["path"]])["sha256"];matched.add(item["path"])
        need(matched==set(unit_changes) and "expected_native_sha256" not in manifest,"both exact original unit mappings")
        profile=copy.deepcopy(c["profile"])
        profile["name"]=manifest["name"]
        profile["source_counts"]=counts
        profile["source_derivation"]={
            "schema":"heptatorch.composed-bcf7293-lawful-held-plain-release-source.v2",
            "parent_profile":PARENT_PROFILE,"parent_runtime":PARENT_RUNTIME,
            "parent_source_derivation":c["profile"]["source_derivation"],
            "complete_function_relation":pin(controls["COMPLETE_BODY_RELATION.json"]),
            "generator":pin(Path(__file__).read_bytes()),
            "changed_original_functions":[NAME],"new_functions":[],
            "added_external":{"unit":UNIT,"provider_unit":PROVIDER_UNIT,
                              "whole_declaration_utf8":external.decode(),
                              "complete_provider":pin(provider_body)},
            "original14_limits_unchanged":True,"all_other4625_functions_unchanged":True,
            "full_model_validation":"PENDING_NEW_COMPOSED_CANDIDATE_ORIGINAL_LIFECYCLE",
            "historical_session36796":"UNKNOWN_NOT_REPLAYED",
            "new_native_executed":False,"whole_Owner_qualification":False,
            "native_qualification_inherited":False,"original_success_paths_preserved":True,
            "new_scope":relation["new_scope"],
            "exact_forwarder_relocation":{"name":MOVE_NAME,"body":pin(moved),"from":UNIT,"to":MOVE_TARGET,
                 "original_and_new_declarations_each":256,"all_original_function_ABIs_preserved":True}
        }
        replacement={RUNTIME:runtime,UNIT:unit,MOVE_TARGET:moved_target,MANIFEST:js(manifest)}
        for name,raw in replacement.items(): profile["files"][name]=pin(raw)
        replacement["PROFILE.json"]=js(profile)
        target=out/"package"
        copied={}
        for name,raw in sorted(c["data"].items()):
            copied[name]=put(target/name,replacement.get(name,raw))
        need(len(copied)==113,"complete new physical113")
        old_line=("EXPECTED_PROFILE = "+json.dumps(PARENT_PROFILE,separators=(",",":"))+"\n").encode()
        new_pin=pin(replacement["PROFILE.json"])
        new_line=("EXPECTED_PROFILE = "+json.dumps(new_pin,separators=(",",":"))+"\n").encode()
        new_entry=replace_once(entry_raw,old_line,new_line)
        entry_output=put(out/"ENTRY.py",new_entry)
        N=module(new_entry,out/"ENTRY.py","_rmsprop_held_release_candidate_entry")
        nc=N.load(target)
        report["candidate_source_check"],new_census=original_check_with_full_unit_census(N,nc)
        need(old_census["definition_signatures"]==new_census["definition_signatures"],
             "all4626 global full typed ABI signatures identical")
        need(old_census["DAG"]==new_census["DAG"],"complete64 dependency graph unchanged")
        need({n:p for n,p in old_census["providers"].items() if n!=MOVE_NAME}
             =={n:p for n,p in new_census["providers"].items() if n!=MOVE_NAME}
             and old_census["providers"][MOVE_NAME]==UNIT and new_census["providers"][MOVE_NAME]==MOVE_TARGET,
             "one complete provider relocation and every other provider unchanged")
        need(new_census["units"][UNIT]["declarations"]==256
             and new_census["units"][MOVE_TARGET]["declarations"]==256,"both actual256 declarations not only definitions")
        need(nc["profile"]["original14_limits"]==c["profile"]["original14_limits"],"all14 caps exact")
        unchanged=[n for n in c["data"] if n not in replacement]
        need(len(unchanged)==108 and all(nc["data"][n]==c["data"][n] for n in unchanged),"other108 complete files unchanged")
        need(all(nc["data"][n]==raw for n,raw in replacement.items()),"all5 propagated exact outputs")
        E.recheck(c);N.recheck(nc)
        for n,p in FROZEN.items():
            raw,v=read(a.frozen/n,p)
            need(raw==controls[n] and v==control_versions[n],"control final physical read")
        full_relation={
            "schema":"heptatorch.composed-bcf7293-held-release.complete113-inverses.v2",
            "functions":relation,"existing_validation_on_new_parent":validation_on_parent,
            "historical_validation_proof_physical_identity_inherited":False,
            "unit_before":c["data"][UNIT].decode(),"unit_after":unit.decode(),
            "relocated_unit_before":old_target.decode(),"relocated_unit_after":moved_target.decode(),
            "complete_forwarder_relocation":{"name":MOVE_NAME,"whole_body_utf8":moved.decode(),
                "old_external_utf8":imported[0].decode(),"source_byte_offset":move_at,"target_external_offset":external_at,
                "source_exports":source_exports,"target_exports":target_exports,"all64_original_callers":callers,
                "whole_before_census":public_census(old_census),"whole_after_census":public_census(new_census),
                "all_global_typed_ABIs_equal":True,"all64_DAG_equal":True,"both_units_total_declarations":256},
            "runtime_before":PARENT_RUNTIME,"runtime_after":pin(runtime),
            "runtime_inverse":{"replace_whole_after_with_before":NAME,"observed_whole_bytes_equal":True},
            "unit_external_inverse":{"remove_exact_utf8":insertion.decode(),"byte_offset":declaration_at,
                                     "provider_unit":PROVIDER_UNIT,"provider_body":provider_body.decode()},
            "manifest_before":c["data"][MANIFEST].decode(),"manifest_after":replacement[MANIFEST].decode(),
            "profile_before":c["data"]["PROFILE.json"].decode(),"profile_after":replacement["PROFILE.json"].decode(),
            "entry_before":entry_raw.decode(),"entry_after":new_entry.decode(),
            "all_original4626_ABI_headers_unchanged":True,"all_other4625_functions_unchanged":True,
            "original_body_changes":1,"new_complete_bodies":0,"unchanged_package_members":unchanged,
            "original_success_paths_preserved":True,"full_model_validation":"PENDING_NEW_COMPOSED_CANDIDATE_LEGAL_LIFECYCLE",
            "historical_session36796":"UNKNOWN_NOT_REPLAYED",
            "new_model_PASS_claimed":False,"new_native_started":False,
            "new_profile":new_pin,"original14_limits":profile["original14_limits"]
        }
        relation_output=put(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",js(full_relation))
        cpu=time.process_time()-cpu0;wall=time.monotonic()-started
        need(cpu<=10 and wall<=15,"original source preparation CPU/wall bound")
        report.update(status="PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY",
            runtime=pin(runtime),unit=pin(unit),profile=new_pin,source_counts=counts,
            output_entry=entry_output,complete_relation=relation_output,
            parent_input_versions=c["versions"],candidate_input_versions=nc["versions"],
            all113_original_and_candidate_final_reads=True,unchanged_files=108,
            original_and_new_unit04_total_declarations=256,original_and_new_unit18_total_declarations=256,
            complete64_DAG_unchanged=True,relocated_unit=pin(moved_target),
            control_versions=control_versions,observed_CPU_seconds=cpu,observed_wall_seconds=wall,
            original14_limits=profile["original14_limits"],all_qualified_runtime_counts_unchanged=True)
        signal.alarm(0)
    except BaseException as ex:
        report.update(error_type=type(ex).__name__,error=str(ex),
            observed_CPU_seconds=time.process_time()-cpu0,observed_wall_seconds=time.monotonic()-started)
        raise
    finally:
        put(out/"REPORT.json",js(report))
        print(json.dumps({"status":report["status"],"output":str(out),"report":pin(js(report))},sort_keys=True))

if __name__=="__main__":
    main()
