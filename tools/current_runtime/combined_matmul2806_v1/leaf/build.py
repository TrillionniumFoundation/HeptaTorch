#!/usr/bin/env python3
"""Run complete original paired builder with reversible scope/pin substitutions."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = dict(bytes=14022,sha256="6dc72f823a9e29af2f203bb121e55c4203940671b8ffe5e649ec712ab268d305")
def need(v,m):
    if not v: raise ValueError(m)
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
    raw=p.read_bytes();b=p.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
    need(all(getattr(a,k)==getattr(b,k) for k in fields) and len(raw)==a.st_size,"stable whole source")
    return raw
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real -I -S -B")
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    parser.add_argument("--project",type=Path,required=True)
    args,remaining=parser.parse_known_args()
    actual_argv=list(sys.argv);actual_orig_argv=list(sys.orig_argv)
    before=read(HERE/"basis-paired-build2774.py")
    need(identity(before)==ORIGINAL,"whole original paired builder")
    proof=json.loads(read(HERE/"paired-build-inverse.json"))
    need(proof["basis"]["bytes"]==len(before) and proof["basis"]["sha256"]==identity(before)["sha256"],"fixed inverse basis")
    current=before.decode()
    for edit in proof["edits"]:
        need(current.count(edit["before"])==edit["count"] and edit["after"] not in current,"counted build edit")
        current=current.replace(edit["before"],edit["after"])
    recovered=current
    for edit in reversed(proof["edits"]):
        need(recovered.count(edit["after"])==edit["count"],"counted build inverse")
        recovered=recovered.replace(edit["after"],edit["before"])
    need(recovered.encode()==before,"whole original paired builder inverse")
    need(identity(current.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"whole derived builder")
    need(read(HERE/"paired-build-derived.py")==current.encode(),"complete derived source file")
    config=json.loads(read(HERE/"build-dependencies.json"))
    project=args.project.resolve(strict=True)
    for relative,pin in config["project_inputs"].items():
        need(identity(read(project/relative))==pin,"whole fixed portable dependency: "+relative)
    need("--parent" in remaining,"only provided exact parent is supported")
    namespace=dict(__name__="__main__",__file__=str(HERE/"build.py"),
        RETAIN_BUILD_PROJECT=project,CLONE_BUILD_ORIGINAL=HERE/"basis-paired-build2774.py",
        CLONE_BUILD_ORIGINAL_SHA=ORIGINAL["sha256"],
        CLONE_BUILD_DERIVATION=dict(**proof,actual_launcher_argv=actual_argv,
                                   actual_orig_argv=actual_orig_argv,
                                   actual_forwarded_argv=[str(HERE/"build.py"),*remaining],
                                   project=str(project),
                                   no_qualification_transferred=True))
    try:
        sys.argv=[str(HERE/"build.py"),*remaining]
        exec(compile(current,str(HERE/"paired-build-derived.py"),"exec"),namespace)
    finally:
        sys.argv=actual_argv
if __name__=="__main__":
    main()
