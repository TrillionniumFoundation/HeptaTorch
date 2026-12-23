"""Exact complete semantic comparison with independent actual PyTorch output."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common
def main():
 common.guard();p=argparse.ArgumentParser();p.add_argument("--reference",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 rb,rp=common.read(a.reference);cb,cp=common.read(a.candidate);rs=[json.loads(x)for x in rb.splitlines()];cs=[json.loads(x)for x in cb.splitlines()]
 common.need(len(rs)==len(cs)==16,"full fixed16 comparison");diff=[];fields=0;passed=[];groups={}
 def walk(x,y,path):
  nonlocal fields
  fields+=1
  if type(x)is not type(y):return [{"field":path,"reference":x,"candidate":y}]
  if isinstance(x,dict):
   if set(x)!=set(y):return [{"field":path,"reference":x,"candidate":y}]
   return sum((walk(x[k],y[k],path+"."+k)for k in sorted(x)),[])
  if isinstance(x,list):
   if len(x)!=len(y):return [{"field":path,"reference":x,"candidate":y}]
   return sum((walk(u,v,path+"["+str(i)+"]")for i,(u,v)in enumerate(zip(x,y))),[])
  return []if x==y else[{"field":path,"reference":x,"candidate":y}]
 for r,c in zip(rs,cs):
  common.need(r["case_id"]==c["case_id"],"exact fixed case order");d=walk(r["semantic"],c["semantic"],"semantic");key=r["case_id"].split("-")[1];g=groups.setdefault(key,{"cases":0,"passed":0});g["cases"]+=1
  if d:diff.append({"case_id":r["case_id"],"differences":d})
  else:passed.append(r["case_id"]);g["passed"]+=1
 a.output.mkdir(parents=True,exist_ok=False);common.put(a.output/"differences.json",common.js(diff))
 report={"schema":"heptatorch.complex-fill16.strict-comparison.r40.v1","status":"PASS"if not diff else"FAIL","cases":16,"passed":len(passed),"failed":len(diff),"compared_fields":fields,"groups":groups,"passed_cases":passed,
  "reference":rp,"candidate":cp,"float_tolerance":None,"expected_fields_dropped":False,"full_pytorch_rewrite_complete":False}
 common.put(a.output/"report.json",common.js(report));print(json.dumps(report),flush=True)
 if diff:sys.exit(2)
if __name__=="__main__":main()
