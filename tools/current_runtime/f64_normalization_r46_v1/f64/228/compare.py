import argparse,json,struct,hashlib,pathlib
ap=argparse.ArgumentParser()
for key in ("reference","native","plan","output"):ap.add_argument("--"+key,required=True)
a=ap.parse_args();P=json.loads(pathlib.Path(a.plan).read_bytes());R=json.loads(pathlib.Path(a.reference).read_bytes());N=json.loads(pathlib.Path(a.native).read_bytes())
assert [r["id"]for r in R["cases"]]==[c["id"]for c in P["cases"]]==[r["id"]for r in N["cases"]]
def isnan(w):return w&0x7ff0000000000000==0x7ff0000000000000 and w&0x000fffffffffffff!=0
def compare(x,y,path=""):
 if type(x)!=type(y):return {"path":path,"reference":x,"native":y,"reason":"type"}
 if isinstance(x,dict):
  if set(x)!=set(y):return {"path":path,"reference_keys":sorted(x),"native_keys":sorted(y),"reason":"keys"}
  for k in x:
   d=compare(x[k],y[k],path+"."+k)
   if d:return d
 elif isinstance(x,list):
  if len(x)!=len(y):return {"path":path,"reference_length":len(x),"native_length":len(y),"reason":"length"}
  for i,(u,v)in enumerate(zip(x,y)):
   if path.endswith(".words")and isnan(u)and isnan(v):continue
   d=compare(u,v,path+"["+str(i)+"]")
   if d:return d
 elif x!=y:return {"path":path,"reference":x,"native":y,"reason":"value"}
 return None
rows=[]
for c,r,n in zip(P["cases"],R["cases"],N["cases"]):
 diff=compare(r["outcome"],n["outcome"])
 rw=[{k:w[k]for k in("category","message")}for w in r.get("warnings",[])]
 nw=[{k:w[k]for k in("category","message")}for w in n.get("warnings",[])]
 diff=diff or compare(rw,nw,"warnings")
 if r["status"]!="PASS_OBSERVATION"or n["status"]!="PASS_OBSERVATION":diff=diff or {"path":"observation","reference":r["status"],"native":n["status"]}
 if c["kind"]!="config" and not(n.get("audit")is True and n.get("ownership",{}).get("only_descriptor_pages_remain")is True and n.get("replay",{}).get("all_wire_bytes_equal")is True):diff=diff or {"path":"complete-owner-and-wire","reason":"missing qualification"}
 rows.append({"id":c["id"],"passed":diff is None,"first_difference":diff})
out={"schema":"heptatorch.f64-normalization-fixed228-comparison.r46.v1","cases":len(rows),"passed":sum(x["passed"]for x in rows),"policy":P["comparison_policy"],"rows":rows,"full_pytorch_rewrite_complete":False}
b=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();pathlib.Path(a.output).write_bytes(b)
print(json.dumps({"cases":len(rows),"passed":out["passed"],"report":{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}},sort_keys=True))
raise SystemExit(0 if out["passed"]==len(rows)else 1)
