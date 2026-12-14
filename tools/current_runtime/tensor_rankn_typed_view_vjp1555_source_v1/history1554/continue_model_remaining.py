#!/usr/bin/env python3
"""Continue only previously unexecuted VJP166 finite local model recipes 1..23."""
from pathlib import Path
import hashlib,json,sys,time,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import model_harness_v2 as h
from recipes import rows
def put(path,value):
 b=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 path.write_bytes(b)
 return h.pin(b)
def main():
 out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
 aggregate=(HERE/'source-v2/aggregate.hepta').read_bytes()
 owners=(HERE/'owners.hepta').read_bytes()
 h.need(h.pin(aggregate)['sha256']=='996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d','exact candidate')
 h.need(h.pin(owners)['sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e','exact original Owner')
 done=[]
 for row in rows()[1:]:
  started=time.monotonic()
  try:
   result=h.run_case(row,aggregate,owners)
  except BaseException as exc:
   failure=dict(index=row['index'],completed=done,error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc(),candidate=h.pin(aggregate),status='FAILED_LOCAL_MODEL_ONLY')
   p=put(out/'failure.json',failure)
   print(json.dumps(dict(failure=p,index=row['index'])),flush=True)
   raise
  p=put(out/('case-%02d.json'%row['index']),result)
  done.append(dict(index=row['index'],**p))
  print(json.dumps(dict(index=row['index'],seconds=time.monotonic()-started,status='PASS_LOCAL_WHOLE_HIA_MODEL_ONLY',**p)),flush=True)
 report=dict(status='PASS_LOCAL_FINITE_HIA_MODEL_ONLY',executed_indices=list(range(1,24)),cases=done,prior_case0_and_late_refusal_actual_git='ca40d00f9d0e90ee9fae47be39fe3b4e7e86ab38',candidate=h.pin(aggregate),original_Owner=h.pin(owners),new_Torch_reference_executed=False,native_compiler_executed=False,H_executed=False,complete_autograd_qualification=False)
 p=put(out/'report.json',report)
 print(json.dumps(dict(report=str(out/'report.json'),**p)),flush=True)
if __name__=='__main__':main()
