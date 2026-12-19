#!/usr/bin/env python3
"""Verify the exact lexical repair and all 36 package members, then run its source gate."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def main():
    p=argparse.ArgumentParser();p.add_argument("--actual-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"unchanged assertion and interpreter isolation")
    package=HERE/"package"
    old_lock_raw=(HERE/"basis/source-lock-v1.json").read_bytes()
    need(sha(old_lock_raw)=="cfbdd15a3af217d4d07ceb62f74d6e53d3e579e93ee50f8698fefc1889c10055","whole original 36-member package lock")
    old_lock=json.loads(old_lock_raw)
    new_lock_raw=(package/"source-lock.json").read_bytes()
    need(sha(new_lock_raw)=="bf8d2fa94f54ab3ace76b6a0c3115537ef52baa8fb0d47dcae1ccb1820b48be5","whole corrected 36-member package lock")
    new_lock=json.loads(new_lock_raw)
    inverse=json.loads((HERE/"source-check-inverse.json").read_bytes())
    new=(package/"check_source.py").read_bytes()
    old=(HERE/"basis/check_source-v1.py").read_bytes()
    need(sha(new)==inverse["new_sha256"] and sha(old)==inverse["old_sha256"],"whole old/new source checker")
    restored=new
    for edit in reversed(inverse["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        need(restored.count(after)==edit["count"],"one exact source edit")
        restored=restored.replace(after,before,edit["count"])
    need(restored==old,"whole original failing checker restored")
    before={r["path"]:r for r in old_lock["files"]};after={r["path"]:r for r in new_lock["files"]}
    need(len(before)==len(after)==35 and set(before)==set(after),"complete original package population")
    unchanged=0
    for name,row in after.items():
        path=package/name;data=path.read_bytes()
        need(len(data)==row["bytes"] and sha(data)==row["sha256"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole corrected member "+name)
        prior=old if name=="check_source.py" else data
        pin=before[name]
        need(len(prior)==pin["bytes"] and sha(prior)==pin["sha256"] and row["mode"]==pin["mode"],"whole original member reconstructed "+name)
        if name!="check_source.py":
            need(row==pin,"every other content member unchanged")
            unchanged+=1
        if path.suffix==".py":ast.parse(data,filename=str(path))
    need(unchanged==34,"all 34 other content members")
    need({p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(after)|{"source-lock.json"},"all and only complete package files")
    argv=[sys.executable,"-I","-S","-B",str(package/"check_source.py"),"--actual-source",str(a.actual_source),"--output",str(a.output)]
    print(json.dumps(dict(status="PASS_COMPLETE_ONE_LEXICAL_REPAIR_AND_ALL36_SOURCE_SYNTAX_ONLY",old_source_retained=True,unchanged_other_content_files=34,Torch_executed=False,native_executed=False)),flush=True)
    os.execve(sys.executable,argv,dict(os.environ))
if __name__=="__main__":main()
