#!/usr/bin/env python3
"""Versioned read-only public Tensor inspection; preserve all HTORCH03 routes."""
import hashlib,json,re,stat
from pathlib import Path
PARENT={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
COUNT=3710
REPLACED=("entry","frame_valid")
ADDED=("publicinspect_entry_v1","publicinspect_frame_v1","publicinspect_legacy_entry","publicinspect_legacy_frame_valid","publicinspect_lookup_v1","publicinspect_scalar_dispatch_v1","publicinspect_typed_body_v1","publicinspect_typed_dispatch_v1","publicinspect_ua_entry_v1","publicinspect_view_v1")
ORIGINAL=("entry","frame_valid","publicmetadata3604_lookup","publicmetadata3604_view","scalar_previous_typed_command","typed_command","ua2019_entry","view_previous_typed_command")
IDENTITY=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
MAGIC=b"HTINSP01"
MAGIC_U64=int.from_bytes(MAGIC,"little")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(obj):return (json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete source file")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in IDENTITY),"stable full file identity")
    return raw
def package(root):
    root=Path(root).resolve(strict=True);lockraw=read(root/"source-lock.json");lock=json.loads(lockraw)
    need(lock["schema"]=="heptatorch.public-tensor-inspection.source-lock.v1","source lock schema")
    expected={**lock["files"],"source-lock.json":pin(lockraw)}
    paths=list(root.rglob("*"))
    need(len(expected)==10 and all(not p.is_symlink() for p in paths) and
         {p.relative_to(root).as_posix() for p in paths if p.is_file()}==set(expected),"closed ten-file source package")
    captured={}
    for name,wanted in expected.items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical source member")
        raw=read(root/rel);need(pin(raw)==wanted and stat.S_IMODE((root/rel).stat().st_mode)==0o644,"whole source bytes and mode0644")
        captured[name]=raw
    return captured
def functions(raw):
    rows=list(re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
    result={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(result),"unique complete function definitions")
    return result
def targets(inputs):
    original={n:b.encode() for n,b in json.loads(inputs["original-functions.json"]).items()}
    changed={n:b.encode() for n,b in json.loads(inputs["changed-functions.json"]).items()}
    added={n:b.encode() for n,b in json.loads(inputs["added-functions.json"]).items()}
    inverses=json.loads(inputs["whole-function-inverses.json"]);contract=json.loads(inputs["entry-contract.json"])
    need(tuple(sorted(original))==ORIGINAL and tuple(sorted(changed))==REPLACED and
         tuple(sorted(added))==ADDED and len(inverses)==10,"complete original/replaced/private function sets")
    need(contract["parent"]==PARENT and contract["functions"]==COUNT and contract["new_request_magic"]==MAGIC.decode() and
         contract["new_header_version"]==1 and contract["legacy_request_magic"]=="HTORCH03" and
         contract["legacy_opcode96_query2"]=="unchanged original terror7" and
         contract["new_request_bytes"]==96 and contract["new_command_count"]==1 and
         contract["new_opcode"]==96 and contract["new_query"]==2 and
         contract["payload_words"]==["dtype","element_size","incarnation","is_leaf","is_view"],
         "separate versioned inspection and legacy ABI contracts")
    records=[]
    for row in inverses:
        name=row["name"];before=original[row["source"]];after=added[name]
        need(pin(before)==row["original"] and pin(after)==row["derived"],"whole alias body identities")
        f=before
        for edit in row["edits"]:
            a,b=edit["before"].encode(),edit["after"].encode()
            need(f.count(a)==1,"unique complete forward edit");f=f.replace(a,b,1)
        need(f==after,"complete private-body forward")
        r=after
        for edit in reversed(row["edits"]):
            a,b=edit["before"].encode(),edit["after"].encode()
            need(r.count(b)==1,"unique complete reverse edit");r=r.replace(b,a,1)
        need(r==before,"complete private-body inverse")
        records.append({"name":name,"source":row["source"],"before":pin(before),"after":pin(after),
                        "edits":len(row["edits"]),"complete_forward":True,"complete_inverse":True})
    for name in REPLACED:
        need(pin(changed[name])==contract["replacement_pins"][name],"complete frozen two-selector wrappers")
    for source,alias in (("entry","publicinspect_legacy_entry"),("frame_valid","publicinspect_legacy_frame_valid")):
        need(added[alias].replace(("fn "+alias+"(").encode(),("fn "+source+"(").encode(),1)==original[source],
             "legacy entry/frame full body preserved under exact declaration rename")
    return original,changed,added,contract,records
def project(candidate,parent,inputs):
    original,changed,added,contract,records=targets(inputs)
    need(pin(parent)==PARENT,"complete actual7313 source identity")
    old=functions(parent);new=functions(candidate)
    need(len(old)==3700 and len(new)==COUNT and set(new)==set(old)|set(ADDED) and not set(old)&set(ADDED),
         "complete unchanged parent namespace plus ten private functions")
    need({n for n in old if old[n]!=new[n]}==set(REPLACED),"only entry and frame_valid changed")
    for name,body in original.items():need(old[name]==body,"complete actual original body "+name)
    for name,body in {**changed,**added}.items():need(new[name]==body,"complete exact successor body "+name)
    for name,wanted in contract["complete_unchanged_context"].items():
        need(pin(old[name])==wanted and new[name]==old[name],"whole original context remains unchanged: "+name)
    tail=b"".join(added[n] for n in ADDED)
    need(candidate.endswith(tail),"exact complete private function suffix")
    reverse=candidate[:-len(tail)]
    for name in reversed(REPLACED):
        need(reverse.count(changed[name])==1,"unique entire inverse target")
        reverse=reverse.replace(changed[name],original[name],1)
    need(reverse==parent,"whole original source inverse")
    forward=parent
    for name in REPLACED:
        need(forward.count(original[name])==1,"unique complete original target")
        forward=forward.replace(original[name],changed[name],1)
    need(forward+tail==candidate,"whole source forward reproduction")
    old_calls=sum(len(re.findall(rb'"function"\s*:\s*"\w+"',b)) for b in old.values())
    new_calls=sum(len(re.findall(rb'"function"\s*:\s*"\w+"',b)) for b in new.values())
    need(str(MAGIC_U64).encode() not in parent and MAGIC not in parent,"new explicit request namespace absent from all3700 old functions")
    need(new_calls-old_calls==143,"exact complete source call-site delta")
    return {"parent":PARENT,"source":pin(candidate),"functions":COUNT,"changed_functions":list(REPLACED),
        "unchanged_parent_functions":3698,"added_functions":list(ADDED),"whole_function_inverses":records,
        "whole_parent_inverse":True,"whole_forward_reproduction":True,"original_call_sites":old_calls,
        "candidate_call_sites":new_calls,"call_site_delta":143,"legacy_HTORCH03_dispatch_preserved":True,
        "legacy_opcode96_full_bodies_unchanged":True,"new_request_magic":MAGIC.decode(),
        "new_request_only_single_metadata_command":True,"Owner_capture_executed":False}
def apply(parent,inputs):
    original,changed,added,_,_=targets(inputs);candidate=parent
    for name in REPLACED:
        need(candidate.count(original[name])==1,"unique complete original entry body")
        candidate=candidate.replace(original[name],changed[name],1)
    candidate+=b"".join(added[n] for n in ADDED)
    return candidate,project(candidate,parent,inputs)
