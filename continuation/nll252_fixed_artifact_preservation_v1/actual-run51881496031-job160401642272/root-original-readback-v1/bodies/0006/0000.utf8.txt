import argparse,json,math,struct
from pathlib import Path
ap=argparse.ArgumentParser()
for k in ("plan","reference","actual","output"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();P=json.loads(Path(a.plan).read_bytes());R=json.loads(Path(a.reference).read_bytes());A=json.loads(Path(a.actual).read_bytes());tol=P["comparison_policy"];results=[];numeric=rawdiff=0
def compare(x,y,p,diffs):
 global numeric,rawdiff
 if type(x)!=type(y):diffs.append(dict(path=p,expected=x,actual=y));return
 if isinstance(x,dict):
  if set(x)!=set(y):diffs.append(dict(path=p+".keys",expected=sorted(x),actual=sorted(y)))
  for k in sorted(set(x)&set(y)):
   if k=="raw"and x.get("dtype")=="torch.float32"and y.get("dtype")=="torch.float32":
    xb=bytes.fromhex(x[k]);yb=bytes.fromhex(y[k])
    if len(xb)!=len(yb):diffs.append(dict(path=p+".raw.bytes",expected=len(xb),actual=len(yb)));continue
    assert len(xb)%4==0
    for i in range(0,len(xb),4):
     u,v=struct.unpack_from("<I",xb,i)[0],struct.unpack_from("<I",yb,i)[0];numeric+=1;rawdiff+=int(u!=v)
     if u==v:continue
     xf,yf=struct.unpack("<f",struct.pack("<I",u))[0],struct.unpack("<f",struct.pack("<I",v))[0]
     if math.isnan(xf)and math.isnan(yf):continue
     equal=math.isfinite(xf)and math.isfinite(yf)and not(xf==0.0 and yf==0.0)and abs(xf-yf)<=tol["atol"]+tol["rtol"]*abs(xf)
     if not equal:diffs.append(dict(path=p+".raw["+str(i//4)+"]",expected_word=u,actual_word=v,expected_number=repr(xf),actual_number=repr(yf)))
   else:compare(x[k],y[k],p+"."+k,diffs)
 elif isinstance(x,list):
  if len(x)!=len(y):diffs.append(dict(path=p+".length",expected=len(x),actual=len(y)))
  for i,(xx,yy)in enumerate(zip(x,y)):compare(xx,yy,p+"["+str(i)+"]",diffs)
 elif x!=y:diffs.append(dict(path=p,expected=x,actual=y))
assert [x["id"]for x in R["cases"]]==[x["id"]for x in A["cases"]]==[x["id"]for x in P["cases"]]
assert R["plan_sha256"]==A["plan_sha256"]
for r,b in zip(R["cases"],A["cases"]):
 diffs=[]
 if r["status"]!="CAPTURED"or b["status"]!="CAPTURED":diffs.append(dict(path="capture",expected=r["status"],actual=b["status"]))
 compare(r.get("semantic"),b.get("semantic"),"semantic",diffs)
 owner=bool(b.get("owner",{}).get("only_descriptor_pages_remain")and b.get("owner",{}).get("all_eight_tables_checked"))
 replay=bool(b.get("replay",{}).get("all_wire_bytes_equal"))
 if not owner:diffs.append(dict(path="owner",actual=b.get("owner")))
 if not replay:diffs.append(dict(path="replay",actual=b.get("replay")))
 results.append(dict(id=r["id"],status="PASS"if not diffs else"FAIL",owner_pass=owner,replay_pass=replay,differences=diffs))
report=dict(schema="heptatorch.nllloss-frozen-f32.comparison.r46.v1",status="PASS"if all(r["status"]=="PASS"for r in results)else"FAIL",cases=len(results),passed=sum(r["status"]=="PASS"for r in results),failed=sum(r["status"]=="FAIL"for r in results),owner_passed=sum(r["owner_pass"]for r in results),replay_passed=sum(r["replay_pass"]for r in results),f32_fields_compared=numeric,raw_word_differences=rawdiff,comparison_policy=tol,results=results)
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();Path(a.output).write_bytes(b);assert Path(a.output).read_bytes()==b;print(json.dumps({k:v for k,v in report.items()if k!="results"},sort_keys=True))
