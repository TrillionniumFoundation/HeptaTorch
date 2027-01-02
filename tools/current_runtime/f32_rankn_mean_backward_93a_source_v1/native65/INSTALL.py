import ast,hashlib,json,os,resource,signal,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
q=json.loads(sys.stdin.read());out=Path(q["root"]);assert not out.exists();old=Path(q["old_path"]).read_bytes();assert pin(old)==q["old_pin"]
rel=json.loads(q["files"][1]["raw"]);new=q["files"][0]["raw"].encode();assert old.decode()==rel["complete_before"] and new.decode()==rel["complete_after"]
f=old.decode()
for e in rel["edits"]:assert f.count(e["before"])==e["count"];f=f.replace(e["before"],e["after"])
assert f==new.decode()
for e in reversed(rel["edits"]):assert f.count(e["after"])==e["count"];f=f.replace(e["after"],e["before"])
assert f==old.decode();ast.parse(old);ast.parse(new);out.mkdir()
for row in q["files"]:
 b=row["raw"].encode();assert pin(b)==row["content"]
 with (out/row["name"]).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert (out/row["name"]).read_bytes()==b
r={"status":"PASS_NATIVE65_CONTROLS_SOURCE_ONLY","old":q["old_pin"],"files":[{"path":str(out/x["name"]),"content":x["content"]}for x in q["files"]],"full_inverse":True,"native_started":False}
(out/"REPORT.json").write_text(json.dumps(r,indent=2,sort_keys=True)+"\n");print(json.dumps(r))
