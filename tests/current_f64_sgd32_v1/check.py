#!/usr/bin/env python3
"""Whole-source and CLI preparation; does not execute native, Torch or cold admission."""
import argparse,ast,hashlib,importlib.util,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common,adapter
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--source-lock-sha256",required=True);p.add_argument("--original-index-sha256",required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 lock=common.source_admit(a)
 original,cp,cs=adapter.controller(lambda p:(_ for _ in ()).throw(RuntimeError("no cold call during source check")))
 pure,pp,ps=adapter.pure_driver(lambda *_:(_ for _ in ()).throw(RuntimeError("no replay during source check")))
 common.need(original.source_admit(a.original_index_sha256)==common.pin(common.read(common.ORIGINAL/"source-index.json")),"entire original all-and-only source admission")
 cases=json.loads(common.read(common.ORIGINAL/"repository/tests/typed_training_optimizer_application_v1/cases.json"))
 common.need(cases["steps"]==3 and len(cases["cases"])==32 and json.dumps(pure.population(),sort_keys=True)==json.dumps(cases["cases"],sort_keys=True),"complete original32 literal population")
 support=common.ORIGINAL/"repository/tests/f64_clone_input_matmul54_native_v1"
 for name in ("protocol","memory","lifetime","probe"):
  common.load(support/(name+".py"),"current32_source_"+name)
 own={str(p):common.identity(p) for p in (common.HERE/name for name in lock["own_python"])}
 for path in own:compile(common.read(path),path,"exec",dont_inherit=True,optimize=0)
 from replay import RecordedSession
 common.need("torch" not in sys.modules,"source preparation has not imported Torch")
 (a.output/"controller-effective.py").write_text(cs);(a.output/"pure-effective.py").write_text(ps)
 report=dict(status="PASS_COMPLETE_ORIGINAL32_SOURCE_AND_TWO_WHOLE_INVERSES",native_executed=False,Torch_executed=False,cold_admission_executed=False,original_population=32,original_steps=96,original_sources=lock["original_sources"],own_sources=own,controller_whole_inverse=cp,pure_driver_whole_inverse=pp,all_numeric_case_reference_and_Owner_bodies_unchanged=True)
 common.save(a.output/"report.json",report)
 print(json.dumps(dict(status=report["status"],files=len(lock["files"]),cases=32)),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
