import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);d=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/control-v4");source=p["source"];ast.parse(source);old=source
for e in reversed(p["edits"]):
 assert old.count(e["after"])==e["count"];old=old.replace(e["after"],e["before"])
assert old==p["original"] and hashlib.sha256(old.encode()).hexdigest()=="c33927b3300d46a22c39f1cb285362bfdea9d0913ba7ae51f703a0a8f953c9dd"
with(d/"publish_transport_v5.py").open("x")as f:f.write(source)
proof=dict(original_sha256=hashlib.sha256(old.encode()).hexdigest(),current_sha256=hashlib.sha256(source.encode()).hexdigest(),edits=p["edits"],whole_inverse_exact=True,entire_V4_V3_V2_object_ancestry_explicit=True,failed_V3_complete_evidence_mandatory=True)
with(d/"proof-publisher-source-inverse.json").open("x")as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_COMPLETE_F64_PROOF_PUBLISHER_V5_NOT_RUN","bytes":len(source.encode()),"sha256":proof["current_sha256"],"whole_inverse_exact":True},sort_keys=True))
