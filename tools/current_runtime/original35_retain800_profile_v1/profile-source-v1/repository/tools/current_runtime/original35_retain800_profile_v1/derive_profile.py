#!/usr/bin/env python3
"""Verify every complete predecessor of the retained800 original35 profile."""
import hashlib,json,stat,sys,types
from pathlib import Path
def need(value,message):
    if not value:raise ValueError("retained800 complete profile inverse: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def whole(before,after,proof,*,old=False):
    akey,bkey=("before","after")if old else("original","derived")
    need(pin(before)=={k:proof[akey][k]for k in("bytes","sha256")} and
         pin(after)=={k:proof[bkey][k]for k in("bytes","sha256")},"whole file inverse endpoints")
    value=before
    for row in proof["edits"]:
        a,b=row["before"].encode(),row["after"].encode();count=row.get("count",1)
        need(value.count(a)==count,"exact complete forward occurrence "+row.get("label",""))
        value=value.replace(a,b)
    need(value==after,"entire forward bytes")
    for row in reversed(proof["edits"]):
        a,b=row["before"].encode(),row["after"].encode();count=row.get("count",1)
        need(value.count(b)==count,"exact complete reverse occurrence "+row.get("label",""))
        value=value.replace(b,a)
    need(value==before,"every original file byte recovered")
def verify_all(here,bind,policy_raw):
    here=Path(here);policy=json.loads(policy_raw)
    need(policy["schema"]=="heptatorch.original35.retained800.full-cold-policy.v1"
         and policy["functions"]==3632 and policy["units"]==31 and policy["products_per_build"]==100,
         "one explicitly bound actual retained800 profile")
    for relative,row in policy["bridge_files"].items():
        p=here/relative;raw=bind(p,row["sha256"])
        need(pin(raw)==row and stat.S_IMODE(p.stat().st_mode)==0o644,"complete profile source bytes and modes")
    old=here/"basis-v1";oldpolicyraw=bind(old/"policy.json","ac205001773377f7be924d4c3155c69522430e2a67707ce4c2a7e257c210d50a")
    oldderive=load(old/"derive_profile.py",bind(old/"derive_profile.py","67fd83a58573cb797d87b13b63545c7826f45648acae080955f3dbf7d63dfc0a"),
                   "retained800_whole_original3700_source_derivation")
    oldderive.verify_all(old,bind,oldpolicyraw)
    oldpolicy=json.loads(oldpolicyraw)
    changed={"schema","paired","resource_root","source","native","functions","units","products_per_build",
             "builds","prefix","manifest","bridge_files","current_reader_files","dense"}
    need(set(policy)==set(oldpolicy) and all(policy[k]==oldpolicy[k]for k in oldpolicy if k not in changed),
         "all original policy fields outside the complete explicit target binding stay identical")
    need(all(policy["dense"][k]==oldpolicy["dense"][k]for k in
             ("builder_pins","dense_source_root","partition_basis","partition_proof","partition_source")),
         "all original dense source, inverse and producer identities preserved")
    v1profile=bind(old/"profile.py");v2profile=bind(here/"basis-v2-profile.py")
    v3profile=bind(here/"basis-v3-profile.py")
    v1capacity=bind(old/"capacity_bridge.py");v2capacity=bind(here/"basis-v2-capacity.py")
    v2proof=json.loads(bind(here/"basis-v2-inverses.json"))
    need(len(v2proof["files"])==2,"both complete original v2 source inverses")
    for row in v2proof["files"]:
        before,after=(v1capacity,v2capacity)if row["target"]=="capacity_bridge.py"else(v1profile,v2profile)
        whole(before,after,row,old=True)
    v3proof=json.loads(bind(here/"basis-v3-inverses.json"))
    need(len(v3proof["files"])==1,"single complete original v3 source inverse")
    whole(v2profile,v3profile,v3proof["files"][0],old=True)
    template=bind(here/"profile-template.py")
    whole(v3profile,template,json.loads(bind(here/"profile-template-inverse.json")))
    marker=b"RETAIN800_EXACT_POLICY_SHA256"
    need(template.count(marker)==1,"single whole policy binding marker")
    actual=template.replace(marker,pin(policy_raw)["sha256"].encode())
    target=here.parent/"successor_admission/profile.py"
    need(bind(target)==actual,"entire executing profile equals the whole derived template plus exact policy pin")
    whole(v2capacity,bind(here/"capacity_bridge.py"),json.loads(bind(here/"capacity-inverse.json")))
    proof=json.loads(bind(here/"original-reader-inverses.json"))
    whole(bind(old/"builder_bridge.py"),bind(here/"builder_bridge.py"),proof["original3700_bridge"])
    whole(bind(old/"basis-build.py"),bind(here/"staged-build.py"),proof["original_builder"])
    whole(bind(old/"basis-qualification.py"),bind(here/"derived-qualification.py"),proof["original_qualification"])
    need(len(proof["original3700_bridge"]["edits"])==6 and len(proof["original_builder"]["edits"])==4
         and len(proof["original_qualification"]["edits"])==5
         and proof["complete_original_generic_reader_unchanged"] is True,
         "all complete original bridge, source checker and qualification adaptations remain fixed")
    return dict(status="PASS_COMPLETE_PROFILE_SOURCE_INVERSES_ONLY",profile=pin(actual),
        basis=pin(v3profile),old_v1_source_derivation_executed=True,
        full_v1_to_v2_to_v3_to_retained_profile_inverse=True,
        full_original_capacity_and_builder_inverses=True,complete_original_policy=pin(oldpolicyraw),
        numerical_qualification_granted=False)
