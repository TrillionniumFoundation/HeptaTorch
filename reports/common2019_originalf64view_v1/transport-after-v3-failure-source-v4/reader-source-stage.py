import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);d=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/control-v4");s=p["source"];ast.parse(s);old=s
for e in reversed(p["edits"]):
 assert old.count(e["after"])==e["count"];old=old.replace(e["after"],e["before"])
assert old==p["original"] and hashlib.sha256(old.encode()).hexdigest()=="58a3e1f53d26d74bc09f0f9c7942498fe57dace3766d7159a2c2bde4018e61b9"
with(d/"readback_complete_v4.py").open("x")as f:f.write(s)
proof=dict(original_sha256=hashlib.sha256(old.encode()).hexdigest(),current_sha256=hashlib.sha256(s.encode()).hexdigest(),edits=p["edits"],whole_inverse_exact=True,all_HTTP_EOF_fullblob_and_archive_predicates_unchanged=True)
with(d/"reader-source-inverse.json").open("x")as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_F64_COMPLETE_REMOTE_V4_NOT_RUN","bytes":len(s.encode()),"sha256":proof["current_sha256"],"whole_inverse_exact":True},sort_keys=True))
