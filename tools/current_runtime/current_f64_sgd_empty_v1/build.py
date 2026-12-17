#!/usr/bin/env python3
"""Invoke the complete original paired build with explicit reversible source-scope changes."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete fixed source")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
    return raw
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    launcher_origin=json.loads(read(HERE/"launcher-origin.json"))
    launcher_raw=read(HERE/"build.py")
    need(pin(launcher_raw)==launcher_origin["derived"],"whole current launcher")
    recovered=launcher_raw.decode()
    for e in reversed(launcher_origin["edits"]):
        need(recovered.count(e["after"])==e["count"],"whole launcher inverse cardinality")
        recovered=recovered.replace(e["after"],e["before"])
    launcher_basis=read(HERE/"basis-launcher3150.py")
    need(recovered.encode()==launcher_basis and pin(launcher_basis)=={k:launcher_origin["basis"][k] for k in ("bytes","sha256")},"complete original3150 launcher inverse")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated complete build")
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False);p.add_argument("--project",type=Path,required=True)
    a,remaining=p.parse_known_args();project=a.project.resolve(strict=True)
    proof=json.loads(read(HERE/"paired-build-inverse.json"))
    original=read(HERE/"basis-paired3150.py")
    need(pin(original)=={k:proof["basis"][k] for k in ("bytes","sha256")},"whole fixed original builder")
    current=original.decode()
    for e in proof["edits"]:
        need(current.count(e["before"])==e["count"] and e["after"] not in current,"counted build scope replacement")
        current=current.replace(e["before"],e["after"])
    inverse=current
    for e in reversed(proof["edits"]):
        need(inverse.count(e["after"])==e["count"],"counted original builder inverse")
        inverse=inverse.replace(e["after"],e["before"])
    need(inverse.encode()==original and current.encode()==read(HERE/"paired-build-derived.py"),"complete fixed builder inverse")
    need(pin(current.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"full successor builder")
    previous_raw=read(HERE/"basis3150-inverse.json")
    need(pin(previous_raw)==proof["previous_inverse"],"complete original3150 builder derivation")
    previous=json.loads(previous_raw);previous_basis=read(HERE/"basis-paired3147.py")
    need(pin(previous_basis)=={k:previous["basis"][k] for k in ("bytes","sha256")}
         and pin(previous_basis)==proof["previous_complete_original_builder"],"entire original3147 builder")
    previous_current=previous_basis.decode()
    for e in previous["edits"]:
        need(previous_current.count(e["before"])==e["count"] and e["after"] not in previous_current,
             "complete original3150 forward transform")
        previous_current=previous_current.replace(e["before"],e["after"])
    previous_inverse=previous_current
    for e in reversed(previous["edits"]):
        need(previous_inverse.count(e["after"])==e["count"],"complete prior3147 inverse count")
        previous_inverse=previous_inverse.replace(e["after"],e["before"])
    need(previous_inverse.encode()==previous_basis and previous_current.encode()==original,
         "entire original3147 and complete actual3150 builders recovered")
    newest_raw=read(HERE/"basis3147-inverse.json")
    need(pin(newest_raw)==proof["newest_inverse"],"complete original3147 builder derivation")
    newest=json.loads(newest_raw);newest_basis=read(HERE/"basis-paired3146.py")
    need(pin(newest_basis)=={k:newest["basis"][k] for k in ("bytes","sha256")}
         and pin(newest_basis)==proof["newest_complete_original_builder"],"entire original3146 builder")
    newest_current=newest_basis.decode()
    for e in newest["edits"]:
        need(newest_current.count(e["before"])==e["count"] and e["after"] not in newest_current,
             "complete original3147 forward transform")
        newest_current=newest_current.replace(e["before"],e["after"])
    newest_inverse=newest_current
    for e in reversed(newest["edits"]):
        need(newest_inverse.count(e["after"])==e["count"],"complete prior3146 inverse count")
        newest_inverse=newest_inverse.replace(e["after"],e["before"])
    need(newest_inverse.encode()==newest_basis and newest_current.encode()==previous_basis,
         "entire original3146 and complete actual3147 builders recovered")
    latest_raw=read(HERE/"basis3146-inverse.json")
    need(pin(latest_raw)==proof["latest_inverse"],"complete original3146 builder derivation")
    latest=json.loads(latest_raw);latest_basis=read(HERE/"basis-paired3143.py")
    need(pin(latest_basis)=={k:latest["basis"][k] for k in ("bytes","sha256")}
         and pin(latest_basis)==proof["latest_complete_original_builder"],"entire original3143 builder")
    latest_current=latest_basis.decode()
    for e in latest["edits"]:
        need(latest_current.count(e["before"])==e["count"] and e["after"] not in latest_current,
             "complete original3146 forward transform")
        latest_current=latest_current.replace(e["before"],e["after"])
    latest_inverse=latest_current
    for e in reversed(latest["edits"]):
        need(latest_inverse.count(e["after"])==e["count"],"complete prior3143 inverse count")
        latest_inverse=latest_inverse.replace(e["after"],e["before"])
    need(latest_inverse.encode()==latest_basis and latest_current.encode()==newest_basis,
         "entire original3143 and complete actual3146 builders recovered")
    middle_raw=read(HERE/"basis3143-inverse.json")
    need(pin(middle_raw)==proof["middle_inverse"],"complete original3143 builder derivation")
    middle=json.loads(middle_raw);middle_basis=read(HERE/"basis-paired3131.py")
    need(pin(middle_basis)=={k:middle["basis"][k] for k in ("bytes","sha256")}
         and pin(middle_basis)==proof["middle_complete_original_builder"],"entire original3131 builder")
    middle_current=middle_basis.decode()
    for e in middle["edits"]:
        need(middle_current.count(e["before"])==e["count"] and e["after"] not in middle_current,
             "complete original3143 forward transform")
        middle_current=middle_current.replace(e["before"],e["after"])
    middle_inverse=middle_current
    for e in reversed(middle["edits"]):
        need(middle_inverse.count(e["after"])==e["count"],"complete prior3131 inverse count")
        middle_inverse=middle_inverse.replace(e["after"],e["before"])
    need(middle_inverse.encode()==middle_basis and middle_current.encode()==latest_basis,
         "entire original3131 and complete actual3143 builders recovered")
    prior_raw=read(HERE/"basis3131-inverse.json")
    need(pin(prior_raw)==proof["prior_inverse"],"complete prior3125 builder derivation")
    prior=json.loads(prior_raw);prior_basis=read(HERE/"basis-paired3125.py")
    need(pin(prior_basis)=={k:prior["basis"][k] for k in ("bytes","sha256")}
         and pin(prior_basis)==proof["prior_complete_original_builder"],"entire original3125 builder")
    prior_current=prior_basis.decode()
    for e in prior["edits"]:
        need(prior_current.count(e["before"])==e["count"] and e["after"] not in prior_current,
             "complete original3131 forward transform")
        prior_current=prior_current.replace(e["before"],e["after"])
    prior_inverse=prior_current
    for e in reversed(prior["edits"]):
        need(prior_inverse.count(e["after"])==e["count"],"complete prior3125 inverse count")
        prior_inverse=prior_inverse.replace(e["after"],e["before"])
    need(prior_inverse.encode()==prior_basis and prior_current.encode()==middle_basis,
         "entire original3125 and complete actual3131 builders recovered")
    ancestor_raw=read(HERE/"basis3125-inverse.json")
    need(pin(ancestor_raw)==proof["ancestor_inverse"],"complete prior3125 builder derivation")
    ancestor=json.loads(ancestor_raw);ancestor_basis=read(HERE/"basis-paired2806.py")
    need(pin(ancestor_basis)=={k:ancestor["basis"][k] for k in ("bytes","sha256")}
         and pin(ancestor_basis)==proof["ancestor_complete_original_builder"],"entire original2806 builder")
    ancestor_current=ancestor_basis.decode()
    for e in ancestor["edits"]:
        need(ancestor_current.count(e["before"])==e["count"] and e["after"] not in ancestor_current,
             "complete original3125 forward transform")
        ancestor_current=ancestor_current.replace(e["before"],e["after"])
    ancestor_inverse=ancestor_current
    for e in reversed(ancestor["edits"]):
        need(ancestor_inverse.count(e["after"])==e["count"],"complete prior2806 inverse count")
        ancestor_inverse=ancestor_inverse.replace(e["after"],e["before"])
    need(ancestor_inverse.encode()==ancestor_basis and ancestor_current.encode()==prior_basis,
         "entire original2806 and complete actual3125 builders recovered")
    deps=json.loads(read(HERE/"build-dependencies.json"))
    for name,expected in deps["project_inputs"].items():
        need(pin(read(project/name))==expected,"fixed complete portable dependency "+name)
    argv=list(sys.argv);orig_argv=list(sys.orig_argv)
    need("--parent" in remaining,"explicit complete parent required")
    env=dict(__name__="__main__",__file__=str(HERE/"build.py"),RETAIN_BUILD_PROJECT=project,
        CLONE_BUILD_ORIGINAL=HERE/"basis-paired3150.py",CLONE_BUILD_ORIGINAL_SHA=pin(original)["sha256"],
        CLONE_BUILD_DERIVATION=dict(**proof,actual_launcher_argv=argv,actual_orig_argv=orig_argv,
        actual_forwarded_argv=[str(HERE/"build.py"),*remaining],project=str(project),
        no_qualification_transferred=True,complete_prior2806_builder_inverse=True,complete_prior3125_builder_inverse=True,complete_prior3131_builder_inverse=True,complete_prior3143_builder_inverse=True,complete_prior3146_builder_inverse=True,complete_prior3147_builder_inverse=True,complete_prior3150_builder_inverse=True))
    try:
        sys.argv=[str(HERE/"build.py"),*remaining]
        exec(compile(current,str(HERE/"paired-build-derived.py"),"exec"),env)
    finally:sys.argv=argv
if __name__=="__main__":main()
