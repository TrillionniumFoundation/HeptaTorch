import ast,hashlib,json,sys
from pathlib import Path
p=json.load(sys.stdin);root=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1/transport-control-v2");root.mkdir(exist_ok=False)
def sha(raw):return hashlib.sha256(raw).hexdigest()
files={}
for name,text in p["files"].items():
 ast.parse(text,filename=str(root/name));raw=text.encode();(root/name).write_bytes(raw)
 files[name]={"bytes":len(raw),"sha256":sha(raw)}
proof={}
for label,name in (("publisher","publish_public192_v2.py"),("reader","readback_public192_v2.py")):
 inv=p["files"][name]
 for e in reversed(p["edits"][label]):
  assert inv.count(e["after"])==e["count"];inv=inv.replace(e["after"],e["before"])
 assert inv==p["originals"][label]
 proof[label]={"original_sha256":sha(inv.encode()),"current_sha256":files[name]["sha256"],"edits":p["edits"][label],"whole_inverse_exact":True}
(root/"publisher-reader-source-inverses.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PREPARED_ORIGINAL192_ARCHIVE_V2_TRANSPORT_NOT_RUN","files":files,"whole_inverses_exact":True,"native_executed":False},sort_keys=True))
