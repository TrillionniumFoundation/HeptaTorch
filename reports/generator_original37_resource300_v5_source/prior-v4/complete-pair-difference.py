import json,hashlib
from pathlib import Path
root=Path("/data/heptatorch-generator59-reordered300-r3-v1/execution-v1")
p=root/"complete-original-prior.json";a=json.loads(p.read_bytes())["pair"]
q=root/"native59/complete-pair-before.json";b=json.loads(q.read_bytes())
def diff(x,y,path):
 if type(x)!=type(y):return [{"path":path,"before":x,"after":y}]
 if isinstance(x,dict):
  rows=[]
  for k in sorted(set(x)|set(y)):
   if k not in x or k not in y:rows.append({"path":path+[k],"before":x.get(k),"after":y.get(k)})
   else:rows+=diff(x[k],y[k],path+[k])
  return rows
 if isinstance(x,list):
  if len(x)!=len(y):return [{"path":path,"before_length":len(x),"after_length":len(y)}]
  return [row for i,(v,w) in enumerate(zip(x,y)) for row in diff(v,w,path+[i])]
 return [] if x==y else [{"path":path,"before":x,"after":y}]
rows=diff(a,b,[])
for item in rows:
 for side in ("before","after"):
  v=item.get(side)
  if isinstance(v,dict) and {"bytes","sha256"}<=v.keys() and item["path"] and isinstance(item["path"][-1],str):
   path=Path(item["path"][-1])
   if path.is_absolute() and path.is_file():
    raw=path.read_bytes();st=path.stat();item[side+"_actual"]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"mode":st.st_mode&511,"nlink":st.st_nlink}
report=Path("/data/heptatorch-generator37-resource300-r3-v4/source-preflight-v1/report.json");raw=report.read_bytes();value=json.loads(raw)
print(json.dumps({"failed_report":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"status":value["status"],"error":value["error"],"inputs":len(value["inputs"])},"differences":rows},sort_keys=True))
