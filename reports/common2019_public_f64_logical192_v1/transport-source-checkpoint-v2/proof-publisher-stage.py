import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);root=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1/transport-control-v2");path=root/"publish_transport_v2.py"
ast.parse(p["source"],filename=str(path));inv=p["source"]
for e in reversed(p["edits"]):
 assert inv.count(e["after"])==e["count"];inv=inv.replace(e["after"],e["before"])
assert inv==p["original"]
with path.open("x")as f:f.write(p["source"])
proof={"original_sha256":hashlib.sha256(inv.encode()).hexdigest(),"current_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"edits":p["edits"],"whole_inverse_exact":True}
with(root/"proof-publisher-source-inverse.json").open("x")as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_PUBLIC192_V2_PROOF_PUBLISHER_NOT_RUN","bytes":path.stat().st_size,"sha256":proof["current_sha256"],"whole_inverse_exact":True},sort_keys=True))
