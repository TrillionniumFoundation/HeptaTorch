#!/usr/bin/env python3
"""Check complete observer inverses and both real CLIs without running native or Torch."""
import argparse,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 own={n:adapter.identity(HERE/n) for n in adapter.OWN}
 item=adapter.install();native=adapter.native();stage,resource_inverse=adapter.stage()
 lock=json.loads((HERE/"source-lock.json").read_bytes())
 expected={str(adapter.ROOT/k):v for k,v in lock["complete_original_sources"].items()}
 expected.update({str(adapter.ROOT/"tests/common2814_native_v1"/k):v for k,v in lock["complete_shared_sources"].items()})
 before={path:adapter.identity(path) for path in expected};adapter.need(before==expected,"all fixed original and new shared readers")
 helps=[]
 for name in ("run.py","gate_stage.py"):
  argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"];r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
  (a.output/(name+".stdout")).write_bytes(r.stdout);(a.output/(name+".stderr")).write_bytes(r.stderr)
  adapter.need(r.returncode==0 and not r.stderr and b"--saved-fix-parent-build-report" in r.stdout,"complete actual new bound CLI")
  helps.append(dict(argv=argv,exit_code=r.returncode,stdout=adapter.identity(a.output/(name+".stdout")),stderr=adapter.identity(a.output/(name+".stderr")),stdout_EOF=True,stderr_EOF=True))
 after={path:adapter.identity(path) for path in expected};adapter.need(before==after and own=={n:adapter.identity(HERE/n) for n in adapter.OWN},"every entire source unchanged")
 report=dict(schema="heptatorch.f64-saved105.private-seed-source-preflight.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  whole_v3_binding_inverse=item.whole_v3_binding_inverse,whole_v4_observer_inverse=item.whole_v4_observer_inverse,
  whole_original_resource_inverse=resource_inverse,all_original_sources=before,own_sources=own,actual_help=helps,
  original_Model_lifetime_Saved_numerical_and_Owner_predicates_unchanged=True,native_executed=False,Torch_executed=False,full_admission_executed=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10));print(json.dumps(dict(status=report["status"],sources=len(before),actual_help=len(helps))),flush=True)
if __name__=="__main__":main()
