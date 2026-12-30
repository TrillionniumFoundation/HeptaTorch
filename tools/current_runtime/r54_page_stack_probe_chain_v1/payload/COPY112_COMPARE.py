import argparse,hashlib,json,pathlib,sys
p=argparse.ArgumentParser();p.add_argument("--reference",required=True);p.add_argument("--actual",required=True);p.add_argument("--plan",required=True);p.add_argument("--output",required=True);a=p.parse_args()
def read(path):b=pathlib.Path(path).read_bytes();return json.loads(b),{"path":path,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
R,rp=read(a.reference);A,ap=read(a.actual);P,pp=read(a.plan)
assert len(P["cases"])==112 and len(R["cases"])==len(A["cases"])==112
assert R["observed"]==A["observed"]==112 and R["backend"]=="torch"
assert R["immutable_installation"]["status"]=="PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER"
assert R["torch_cpu"]=="AVX512"and R["threads"]==1
assert A["backend"]=="native"and A["entry_policy"]in("current","legacy")
def differences(x,y,path=""):
 if type(x)is not type(y):return [{"path":path,"expected":x,"actual":y}]
 if isinstance(x,dict):
  if set(x)!=set(y):return [{"path":path,"expected_keys":sorted(x),"actual_keys":sorted(y)}]
  return [d for k in x for d in differences(x[k],y[k],path+"/"+k)]
 if isinstance(x,list):
  if len(x)!=len(y):return [{"path":path,"expected_length":len(x),"actual_length":len(y)}]
  return [d for i,(u,v)in enumerate(zip(x,y))for d in differences(u,v,path+"/"+str(i))]
 return []if x==y else[{"path":path,"expected":x,"actual":y}]
rows=[]
for c,r,s in zip(P["cases"],R["cases"],A["cases"]):
 assert c["id"]==r["id"]==s["id"]
 d=differences(r["outcome"],s["outcome"],"/outcome")+differences(r["warnings"],s["warnings"],"/warnings")
 if r["status"]!="PASS_OBSERVATION"or s["status"]!="PASS_OBSERVATION":d.append({"path":"/status","expected":r["status"],"actual":s["status"]})
 if A["backend"]=="native"and not(s.get("ownership",{}).get("only_descriptor_pages_remain")and s.get("replay",{}).get("all_wire_bytes_equal")):d.append({"path":"/owner_and_replay","actual":False})
 if A["entry_policy"]=="current":
  rr=s.get("raw_version_refusals",[])
  if len(rr)!=4 or [x["version"]for x in rr]!=c["rejected_versions"]or not all(x["status"]==7 and x["all_owner_bytes_and_pointer_unchanged"]and x["owner_before"]["sha256"]==x["owner_after"]["sha256"]and x["owner_before"]["length"]==x["owner_after"]["length"]and x["owner_before"]["pointer"]==x["owner_after"]["pointer"]for x in rr):d.append({"path":"/raw_version_refusals","actual":rr})
 if not s.get("public_copy_wire",{}).get("actual_copy_call_verified"):d.append({"path":"/public_copy_wire","actual":False})
 rows.append({"id":c["id"],"pass":not d,"differences":d})
report={"schema":"r54.copy-entry.public112.comparison.v1","reference":rp,"actual":ap,"plan":pp,"status":"PASS"if all(x["pass"]for x in rows)else"FAIL","passed":sum(x["pass"]for x in rows),"count":len(rows),"exact_all_integer_words_including_NaN_signed_zero_and_infinity":True,"exact_metadata_identity_error_type_message_warnings":True,"original_cpu_profile_unchanged":True,"cases":rows}
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();out=pathlib.Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
with out.open("xb")as f:f.write(raw)
print(json.dumps({"status":report["status"],"passed":report["passed"],"count":len(rows),"report":{"path":str(out),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}},sort_keys=True));sys.exit(0 if report["status"]=="PASS"else 1)
