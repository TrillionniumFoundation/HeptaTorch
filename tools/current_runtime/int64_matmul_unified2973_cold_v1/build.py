#!/usr/bin/env python3
"""Cold-build the complete fixed2973 overlay without modifying the shared2962 tree."""
import argparse,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary immutable input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"complete unchanged input");return b
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"true isolated launcher")
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False);p.add_argument("--project",required=True,type=Path);p.add_argument("--source-producer",required=True,type=Path)
    a,remaining=p.parse_known_args();project=a.project.resolve(strict=True);compose=a.source_producer.resolve(strict=True)
    need(pin(read(compose))==dict(bytes=10085,sha256="a42a02bbf6206dd884da7571cc3826ffee8df6a3b2f6de7435764a1acbebd92f"),"complete frozen2973 composer")
    index=read(compose.parent/"source-index.json")
    need(pin(index)==dict(bytes=1098,sha256="0275c7314fe62fba98761e3892d455c5fe9c398505072b84cbce70e9a08780f1"),"whole eight-file composer index")
    idx=json.loads(index);need(set(idx["files"])|{"source-index.json"}=={x.name for x in compose.parent.iterdir()},"exact composer census")
    for n,w in idx["files"].items():need(pin(read(compose.parent/n))==w,"whole original composer input")
    deps=json.loads(read(HERE/"build-dependencies.json"))
    for n,w in deps["project_inputs"].items():need(pin(read(project/n))==w,"complete fixed portable project dependency")
    original=read(HERE/"basis-paired2856.py");proof=json.loads(read(HERE/"paired-build-inverse.json"));need(pin(original)==proof["basis"],"entire previous paired builder")
    current=original.decode()
    for e in proof["edits"]:
        need(current.count(e["before"])==e["count"] and e["after"] not in current,"exact builder edit");current=current.replace(e["before"],e["after"])
    reverse=current
    for e in reversed(proof["edits"]):
        need(reverse.count(e["after"])==e["count"],"exact build inverse count");reverse=reverse.replace(e["after"],e["before"])
    need(reverse.encode()==original and current.encode()==read(HERE/"paired-build-derived.py") and pin(current.encode())==proof["derived"],"whole original paired builder restored")
    predecessor=json.loads(read(HERE/"basis-2856-build-inverse.json"));ancestor=read(HERE/"basis-paired2806.py")
    need(pin(ancestor)=={k:predecessor["basis"][k] for k in ("bytes","sha256")},"whole original2806 builder")
    previous=ancestor.decode()
    for e in predecessor["edits"]:
        need(previous.count(e["before"])==e["count"],"all original2856 build derivation counts");previous=previous.replace(e["before"],e["after"])
    need(previous.encode()==original,"complete original2806 to2856 ancestry preserved")
    env=dict(__name__="__main__",__file__=str(HERE/"build.py"),RETAIN_BUILD_PROJECT=project,COMPOSE_PRODUCER=compose,
        CLONE_BUILD_ORIGINAL=HERE/"basis-paired2856.py",CLONE_BUILD_ORIGINAL_SHA=pin(original)["sha256"],
        CLONE_BUILD_DERIVATION=dict(**proof,actual_launcher_argv=list(sys.argv),actual_orig_argv=list(sys.orig_argv),
          actual_forwarded_argv=[str(HERE/"build.py"),*remaining],project=str(project),source_producer=str(compose),source_index=pin(index),no_qualification_transferred=True))
    argv=list(sys.argv)
    try:sys.argv=[str(HERE/"build.py"),*remaining];exec(compile(current,str(HERE/"paired-build-derived.py"),"exec"),env)
    finally:sys.argv=argv
if __name__=="__main__":main()
