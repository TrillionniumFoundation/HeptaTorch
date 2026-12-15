import json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
keys=("bytes","sha256","git_blob_sha1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
rows=[]
for pop in(44,42):
 a=(p/("scope-replay"+str(pop)+".json")).read_bytes();b=(p/("replay"+str(pop)+"/report.json")).read_bytes();old=json.loads(a);new=json.loads(b);oo=old.pop("original_records");nn=new.pop("original_records");assert old==new and set(oo)==set(nn)
 for name in oo:
  assert {k:v for k,v in oo[name].items()if k!="physical"}=={k:v for k,v in nn[name].items()if k!="physical"}
  assert len(oo[name]["physical"])==len(nn[name]["physical"])==7 and all(type(v)is int for v in oo[name]["physical"]+nn[name]["physical"])
 rows.append(dict(population=pop,complete_original_record_count=len(oo),all_bytes_and_predicates_equal_original=True,only_recorded_physical_metadata_differs=True,original_report=pin(a),root_report=pin(b),counts=new["counts"]))
r=dict(schema="heptatorch.root2077.complete86-original-replay-comparison.v1",status="PASS_ALL86_ORIGINAL_CASES",groups=rows,new_native_or_Torch_executed=False)
raw=(json.dumps(r,indent=2,sort_keys=True)+"\n").encode()
with(p/"root-replay-comparison.json").open("xb")as f:f.write(raw)
print(json.dumps(r,sort_keys=True))
