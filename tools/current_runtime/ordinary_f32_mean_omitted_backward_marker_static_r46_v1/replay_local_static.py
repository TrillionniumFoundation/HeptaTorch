#!/usr/bin/env python3
"""Replay the isolated repair, original counterexamples and recorded test evidence offline."""
import argparse,json,os,sys,types
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if sys.version_info<(3,12) or sys.flags.optimize:
        raise ValueError("CPython 3.12+ with assertions required")
    root=Path(__file__).absolute().parent;out=a.output.absolute()
    if out.exists() or any(x.is_symlink() for x in (out,*out.parents)) or out.is_relative_to(root):
        raise ValueError("fresh output outside the package required")
    out.mkdir(parents=True)
    def audit(ev,args):
        if ev.startswith(("socket.","subprocess.","os.exec","os.spawn")) or ev in("os.system","os.fork","os.forkpty"):
            raise ValueError("offline replay forbids "+ev)
        if ev=="open":
            name,mode,flags=args
            write=isinstance(mode,str) and any(c in mode for c in "wax+") or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
            if write and (not isinstance(name,(str,bytes,os.PathLike)) or not Path(os.fsdecode(name)).absolute().is_relative_to(out)):
                raise ValueError("writes confined to output")
        if ev in("os.mkdir","os.remove","os.rmdir","os.rename","os.chmod"):
            if not Path(os.fsdecode(args[0])).absolute().is_relative_to(out):
                raise ValueError("mutation outside output")
            if ev=="os.rename" and not Path(os.fsdecode(args[1])).absolute().is_relative_to(out):
                raise ValueError("rename outside output")
    sys.addaudithook(audit)
    module=types.ModuleType("portable_mean_marker")
    module.__file__=str(root/"marker.py")
    exec(compile((root/"marker.py").read_bytes(),module.__file__,"exec"),module.__dict__)
    result=module.verify_local(root)
    raw=module.enc(result)
    with (out/"REPORT.json").open("xb") as f:f.write(raw)
    print(json.dumps({"status":result["status"],"report":module.pin(raw),"compiler_executed":False,
                      "native_executed":False,"Torch_executed":False},sort_keys=True),flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
