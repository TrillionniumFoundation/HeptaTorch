import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);d=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/control-v4");d.mkdir(exist_ok=False)
new=p["files"]["publish_complete_v4.py"];old=new
for e in reversed(p["edits"]):
 assert old.count(e["after"])==e["count"];old=old.replace(e["after"],e["before"])
assert old==p["original"] and hashlib.sha256(old.encode()).hexdigest()=="2c1a79b5ae1ffbc7e5dadf60c40309417bbdff1b728c8756535e6b7b268a4e36"
for name,value in p["files"].items():
 if name.endswith(".py"):ast.parse(value,filename=name)
 with(d/name).open("x")as f:f.write(value)
proof=dict(whole_original_v3_inverse_exact=True,original_sha256=hashlib.sha256(old.encode()).hexdigest(),current_sha256=hashlib.sha256(new.encode()).hexdigest(),edits=p["edits"],only_missing_objects_intended=True,original_failed_v3_success_claimed=False)
with(d/"publisher-source-inverse.json").open("x")as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_F64_ONLY_MISSING_SUFFIX_RECOVERY_V4_NOT_RUN","files":{n:{"bytes":len(v.encode()),"sha256":hashlib.sha256(v.encode()).hexdigest()}for n,v in p["files"].items()},"whole_original_v3_inverse_exact":True},sort_keys=True))
