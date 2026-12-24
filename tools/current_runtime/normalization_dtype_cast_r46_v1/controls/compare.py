import argparse,json,pathlib,hashlib
ap=argparse.ArgumentParser()
for k in("plan","reference","native","output"):ap.add_argument("--"+k,required=True)
a=ap.parse_args();P=json.loads(pathlib.Path(a.plan).read_bytes());R=json.loads(pathlib.Path(a.reference).read_bytes());N=json.loads(pathlib.Path(a.native).read_bytes())
assert[c["id"]for c in P["cases"]]==[r["id"]for r in R["cases"]]==[n["id"]for n in N["cases"]]
def isnan(w,bits):
 return (w&0x7f800000==0x7f800000 and w&0x7fffff!=0)if bits==32 else(w&0x7ff0000000000000==0x7ff0000000000000 and w&0xfffffffffffff!=0)
def diff(x,y,path="",bits=None):
 if type(x)!=type(y):return dict(path=path,reason="type",reference=x,native=y)
 if isinstance(x,dict):
  if set(x)!=set(y):return dict(path=path,reason="keys",reference=sorted(x),native=sorted(y))
  b=x.get("bits",bits)
  for k in x:
   d=diff(x[k],y[k],path+"."+k,b)
   if d:return d
 elif isinstance(x,list):
  if len(x)!=len(y):return dict(path=path,reason="length",reference=len(x),native=len(y))
  for i,(u,v)in enumerate(zip(x,y)):
   if path.endswith(".words")and bits in(32,64)and isnan(u,bits)and isnan(v,bits):continue
   d=diff(u,v,path+"["+str(i)+"]",bits)
   if d:return d
 elif x!=y:return dict(path=path,reason="value",reference=x,native=y)
 return None
rows=[]
for c,r,n in zip(P["cases"],R["cases"],N["cases"]):
 d=None
 if r["status"]!="PASS_OBSERVATION"or n["status"]!="PASS_OBSERVATION":d=dict(path="observer",reference=r["status"],native=n["status"],native_error=n.get("error"),cleanup=n.get("cleanup_error"),replay=n.get("replay_error"))
 d=d or diff(r.get("observation"),n.get("observation"),"observation")or diff(r.get("warnings"),n.get("warnings"),"warnings")
 if not(n.get("audit")is True and n.get("owner",{}).get("only_descriptor_pages_remain")is True and n.get("replay",{}).get("all_wire_bytes_equal")is True):d=d or dict(path="full-owner-and-fresh-replay",reason="required gate")
 rows.append(dict(id=c["id"],passed=d is None,first_difference=d))
out=dict(schema="heptatorch.normalization-dtype.fixed-comparison.r46.v1",cases=len(rows),passed=sum(r["passed"]for r in rows),policy=P["comparison_policy"],rows=rows,full_pytorch_rewrite_complete=False)
b=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();pathlib.Path(a.output).write_bytes(b);print(json.dumps({"cases":len(rows),"passed":out["passed"],"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}));raise SystemExit(0 if out["passed"]==len(rows)else 1)
