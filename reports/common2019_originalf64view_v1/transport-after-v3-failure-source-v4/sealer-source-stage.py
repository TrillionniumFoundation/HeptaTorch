import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);d=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/control-v4");source=p["source"];ast.parse(source);old=source
for e in reversed(p["edits"]):
 assert old.count(e["after"])==e["count"];old=old.replace(e["after"],e["before"])
assert old==p["original"] and hashlib.sha256(old.encode()).hexdigest()=="32dbeb81093144c1677fc06e67b749a268434ed8b82a23618048bad958e9d293"
with(d/"seal_transport_v3.py").open("x")as f:f.write(source)
proof=dict(original_sha256=hashlib.sha256(old.encode()).hexdigest(),current_sha256=hashlib.sha256(source.encode()).hexdigest(),edits=p["edits"],whole_inverse_exact=True,prior4588Gitstreams_and292batchfiles_required=True,old_v3_failure_relabelled=False)
with(d/"sealer-source-inverse.json").open("x")as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_COMPLETE_F64_TRANSPORT_SEALER_V3_NOT_RUN","bytes":len(source.encode()),"sha256":proof["current_sha256"],"whole_inverse_exact":True},sort_keys=True))
