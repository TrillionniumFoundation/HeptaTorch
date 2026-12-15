import ast,hashlib,json,sys
from pathlib import Path
out=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1/control-v2");out.mkdir(exist_ok=False)
payload=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,value):(out/name).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
for name,text in payload["files"].items():
 path=out/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(text.encode());path.chmod(0o644)
sources={}
for name in ("archive_complete_v2.py","publish_complete_v2.py","readback_complete_v2.py","archive_evidence.py","verify_archive.py"):
 raw=(out/name).read_bytes();ast.parse(raw,filename=str(out/name));compile(raw,str(out/name),"exec",dont_inherit=True,optimize=0)
 sources[name]=dict(bytes=len(raw),sha256=sha(raw),AST_valid=True)
assert sources["archive_evidence.py"]["sha256"]=="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
assert sources["verify_archive.py"]["sha256"]=="116ba858e9d463e43ff89b38426577ac717632e5efbb349d6cfdcc993240afd1"
proof={}
for label,current,prior in (("archive","archive_complete_v2.py","archive_complete_v1.py"),("publisher","publish_complete_v2.py","publish_complete_v1.py"),("remote","readback_complete_v2.py","readback_complete_v1.py")):
 raw=(out/current).read_bytes();inverse=raw.decode()
 for edit in reversed(payload["edits"][label]):
  assert inverse.count(edit["after"])==edit.get("count",1),(label,edit["after"][:60])
  inverse=inverse.replace(edit["after"],edit["before"])
 old=(out/"predecessor"/prior).read_bytes()
 assert inverse.encode()==old
 proof[label]=dict(whole_predecessor_source_inverse_exact=True,explicit_edits=len(payload["edits"][label]),predecessor_sha256=sha(old),derived_sha256=sha(raw))
save("explicit-source-inverses.json",payload["edits"])
report=dict(status="PASS_SOURCE_AST_AND_EXPLICIT_TRANSPORT_INVERSES",archive_executed=False,publish_executed=False,remote_readback_executed=False,native_executed=False,sources=sources,inverses=proof)
save("source-validation.json",report);print(json.dumps(report,sort_keys=True))
