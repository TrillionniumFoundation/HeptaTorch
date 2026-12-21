#!/usr/bin/env python3
"""Standalone source-only gate; the later native invocation repeats its fresh interfaces."""
import argparse
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import check_source

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment();forbidden=[];env=None
    def audit(event,args):
        bad=(event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","ctypes.dlopen","ctypes.dlsym")
             or event.startswith("socket.")
             or event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")))
        if bad:
            forbidden.append(dict(event=event,arguments=repr(args)))
            raise RuntimeError("standalone SOURCE excludes "+event)
    sys.addaudithook(audit)
    out=a.output.absolute();C.need(not out.exists() and out.resolve()==out,"fresh standalone SOURCE output")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.cumsum-ad-f32.standalone-public-source-preflight.v1",
        status="FAIL",forbidden_attempts=forbidden,CPython_source_executed=True,
        native_executed=False,Torch_executed=False,FFI_calls=0,processes_started=0,
        later_fresh_same_invocation_source_replaced=False)
    try:
        env=C.load(a.repository,a.contract_sha256)
        compiled=[]
        for name in env["config"]["python_compile_population"]:
            path=env["G"].relative(env["producer"],name)
            compile(env["inputs"].bind(path),str(path),"exec",dont_inherit=True,optimize=0)
            compiled.append(name)
        report.update(source=C.SOURCE,contract=env["contract"],context=env["G"].context(),
            compiled=compiled,complete_local_sources=env["config"]["local_inputs"],
            complete_original_sources=env["config"]["original_inputs"])
        check_source.controls(env,report)
        C.need(not forbidden,"no forbidden standalone SOURCE operation")
        env["inputs"].finish();report["complete_inputs"]=dict(env["inputs"].rows)
        report["status"]="PASS_STANDALONE_COMPLETE_CUMSUM_AD_PUBLIC_SOURCE_ONLY"
    except BaseException as error:
        report["failure"]=C.error(error)
        if env is not None:report["complete_inputs"]=dict(env["inputs"].rows)
    if env is None:C.save(out/"report.json",report)
    else:C.bounded_save(env,out/"report.json",report)
    print(report["status"],flush=True)
    return int(report["status"]!="PASS_STANDALONE_COMPLETE_CUMSUM_AD_PUBLIC_SOURCE_ONLY")

if __name__=="__main__":raise SystemExit(main())
