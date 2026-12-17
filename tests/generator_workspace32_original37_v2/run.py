#!/usr/bin/env python3
"""Supervise actual original37 native execution followed by independent raw replay."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as G
assert sys.path.pop(0)==str(HERE)

def main():
    G.flags();args=G.paths(G.arguments(argparse.ArgumentParser(description=__doc__)).parse_args())
    out=args.output;G.need(not out.exists(),"fresh complete original37 suite");out.mkdir(parents=True)
    report=dict(schema="heptatorch.generator131.original37.actual-native-and-pure-suite.v1",status="FAIL",error=None,
       stages=[],original131_qualified=False,original35_qualified=False,historical_full20_source_lineage_replayed=False,
       full_pytorch_rewrite_complete=False,new_control_cases_added=False,Torch_executed=False)
    inputs=None;code=1
    try:
        with G.bindings(args) as (C,F,S,modules,inputs,source,actual,old_group,metadata):
            process=S.module(args.support/"tests/current_runtime_process.py","original37_fixed_supervisor",inputs,C.SUPERVISOR)
            python=Path(sys.executable).resolve(strict=True);inputs.bind(python)
            common=[]
            for name in ("abi_repository","native_source","support","capsule","stage","copy_source","abi_suite","abi_authority"):
                common.extend(["--"+name.replace("_","-"),str(getattr(args,name))])
            common.extend(["--source-manifest-sha256",args.source_manifest_sha256])
            def execute(label,command):
                path=out/"processes"/label;path.mkdir(parents=True)
                command=list(map(str,command))
                request=dict(argv=command,cwd=str(HERE),timeout_seconds=10800,original_supervisor_sha256=C.SUPERVISOR)
                S.save(path/"request.json",request)
                receipt=process.execute(command,path,10800,cwd=HERE,mirror_stderr=False)
                report["stages"].append(dict(label=label,request=request,receipt=receipt,directory=str(path)))
                S.need(G.complete_process(C,S,path,inputs,command)==receipt,"actual original37 full terminal and EOF")
                sys.stdout.write((path/"runner.stdout").read_text())
            execute("native37",[python,"-I","-S","-B",HERE/"native37.py",*common,"--output",out/"native"])
            native_raw=inputs.bind(out/"native/report.json");native=json.loads(native_raw)
            S.need(native["status"]=="PASS_ALL_ORIGINAL37_CONTROLS_ON_EXACT2662" and native["cases"]==37,
                   "complete actual original37 native qualification")
            execute("independent-pure37",[python,"-I","-S","-B",HERE/"pure37.py",*common,"--records",out/"native","--output",out/"pure"])
            pure_raw=inputs.bind(out/"pure/report.json");pure=json.loads(pure_raw)
            S.need(pure["status"]=="PASS_ALL_ORIGINAL37_ASSERTIONS_AND_COMPLETE_OWNER_RAW_REPLAY"
                 and pure["cases"]==37 and pure["native_executed"] is False and pure["Torch_executed"] is False
                 and pure["native_report"]==S.pin(native_raw)
                 and native["shared_prerequisites"]==pure["shared_prerequisites"]==metadata,
                 "independent pure37 joins the entire same actual native report and prerequisites")
            _,again,shared=G.actual59(args,C,S,modules,inputs)
            S.need(again==old_group and shared==metadata["shared_actual59"]
                 and F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==source,
                 "complete original14 and same actual59 inputs unchanged after both original37 processes")
            report.update(status="PASS_ALL_ORIGINAL37_NATIVE_AND_INDEPENDENT_COMPLETE_REPLAY",cases=37,
               production_cases=6,qualification_abi_cases=31,persistent_services=6,persistent_frames=18,
               complete_Owner_endpoints=36,actual_native_processes=37,shared_prerequisites=metadata,
               native_report=S.pin(native_raw),pure_report=S.pin(pure_raw),native_executed=True,
               independent_full_owner_and_original_assertion_replay=True,
               full_original131_reader_invoked=False,complete_physical_archive_claimed=False)
            inputs.finish();code=0
    except BaseException:report["error"]=traceback.format_exc()
    finally:
        report["inputs"]=dict(inputs.rows) if inputs is not None else {}
        (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","original131_qualified","original35_qualified")},sort_keys=True))
    if report["error"]:print(report["error"],file=sys.stderr)
    return code

if __name__=="__main__":raise SystemExit(main())
