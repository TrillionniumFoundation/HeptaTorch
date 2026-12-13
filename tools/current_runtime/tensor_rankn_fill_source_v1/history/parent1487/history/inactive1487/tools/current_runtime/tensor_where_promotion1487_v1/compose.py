#!/usr/bin/env python3
"""Inactive complete text composer only. No HIA evaluation, native tool or Oracle."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
CONFIG=json.loads((HERE/"composition.json").read_bytes())
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw,row):
    need(type(raw)is bytes and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole exact bytes")
def functions(raw):
    matches=list(PATTERN.finditer(raw));out={m[1].decode():m[0]for m in matches}
    need(len(out)==len(matches)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique definitions")
    return out
def compose(parent,atoms):
    pin(parent,CONFIG["parent"])
    need(set(atoms)==set(CONFIG["atoms"]),"exact HIA atom set")
    for name,row in CONFIG["atoms"].items():pin(atoms[name],row)
    old=functions(parent);need(len(old)==1486,"exact original function count")
    candidate=parent
    for name in CONFIG["changed"]:
        before=atoms["before/"+name+".hepta"];after=atoms["after/"+name+".hepta"]
        need(old[name]==before and candidate.count(before)==1,"one whole old body")
        candidate=candidate.replace(before,after,1)
    tail=b"".join(atoms["added/"+name+".hepta"]for name in CONFIG["added"])
    candidate+=tail;pin(candidate,CONFIG["candidate"])
    new=functions(candidate)
    need(list(new)==list(old)+CONFIG["added"],"all original function order retained")
    need([name for name in old if old[name]!=new[name]]==[name for name in old if name in CONFIG["changed"]],"only specified complete bodies change")
    need(len(new)==1487,"exact new function count")
    need(recover(candidate,atoms)==parent,"full original1486 inverse")
    return candidate
def recover(candidate,atoms):
    pin(candidate,CONFIG["candidate"])
    need(set(atoms)==set(CONFIG["atoms"]),"exact inverse HIA atom set")
    for name,row in CONFIG["atoms"].items():pin(atoms[name],row)
    tail=b"".join(atoms["added/"+name+".hepta"]for name in CONFIG["added"])
    need(candidate.endswith(tail),"exact complete addition tail")
    restored=candidate[:-len(tail)]
    for name in reversed(CONFIG["changed"]):
        after=atoms["after/"+name+".hepta"];before=atoms["before/"+name+".hepta"]
        need(restored.count(after)==1,"one complete changed body inverse")
        restored=restored.replace(after,before,1)
    pin(restored,CONFIG["parent"])
    return restored
