import argparse,hashlib,json,pathlib,sys
ap=argparse.ArgumentParser()
for key in ("plan","oracle","actual","output"):ap.add_argument("--"+key,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False)
plan=json.loads(pathlib.Path(a.plan).read_bytes());ref=json.loads(pathlib.Path(a.oracle).read_bytes());actual=json.loads(pathlib.Path(a.actual).read_bytes())
ids=[c["id"]for c in plan["cases"]]
assert len(ids)==84 and len(set(ids))==84 and sum(c["kind"]=="ownership_probe"for c in plan["cases"])==4
assert [c["id"]for c in ref["cases"]]==ids and [c["id"]for c in actual["cases"]]==ids
def first_diff(x,y,path="$"):
 if type(x)is not type(y):return {"path":path,"expected":x,"actual":y}
 if isinstance(x,dict):
  if set(x)!=set(y):return {"path":path,"expected_keys":list(x),"actual_keys":list(y)}
  for key in x:
   d=first_diff(x[key],y[key],path+"."+key)
   if d is not None:return d
 elif isinstance(x,list):
  if len(x)!=len(y):return {"path":path,"expected_length":len(x),"actual_length":len(y)}
  for i,(u,v)in enumerate(zip(x,y)):
   d=first_diff(u,v,path+"["+str(i)+"]")
   if d is not None:return d
 elif x!=y:return {"path":path,"expected":x,"actual":y}
 return None
rows=[]
for c,r,v in zip(plan["cases"],ref["cases"],actual["cases"]):
 assert r["status"]=="PASS_OBSERVATION","fixed oracle observation incomplete"
 delta=first_diff(r.get("observation"),v.get("observation"))
 life=v["status"]=="PASS_OBSERVATION" and bool(v.get("ownership"))and bool(v.get("replays"))
 rows.append({"id":c["id"],"kind":c["kind"],"status":"PASS"if delta is None and life else"FAIL","exact_observation_equal":delta is None,"owner_and_wire_replay_pass":life,"first_difference":delta,"observation_error":v.get("error"),"cleanup_error":v.get("cleanup_error")})
out={"schema":"heptatorch.load-state-assign.exact-comparison.r46.v1","population":84,
 "assignment_population":80,"ownership_probe_population":4,"passed":sum(r["status"]=="PASS"for r in rows),
 "assignment_passed":sum(r["status"]=="PASS"and r["kind"]!="ownership_probe"for r in rows),
 "ownership_probe_passed":sum(r["status"]=="PASS"and r["kind"]=="ownership_probe"for r in rows),
 "cases":rows,"comparison":"complete structured observation with exact byte hex, metadata, identities, errors, key order and effects; no numeric tolerance",
 "status":"PASS"if all(r["status"]=="PASS"for r in rows)else"FAIL"}
b=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(b)
print(json.dumps({"status":out["status"],"passed":out["passed"],"population":84,"assignment_passed":out["assignment_passed"],"ownership_probe_passed":out["ownership_probe_passed"],"report":{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}},sort_keys=True))
sys.exit(0 if out["status"]=="PASS"else 1)
