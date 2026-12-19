import hashlib,json,os,sys
from pathlib import Path,PurePosixPath
d=json.loads(sys.stdin.read());r=Path(d["root"]);os.umask(0o022);r.mkdir(parents=True,exist_ok=False);p=r/"package";p.mkdir()
index_raw=d["files"]["source-index.json"].encode("utf-8")
assert {"bytes":len(index_raw),"sha256":hashlib.sha256(index_raw).hexdigest()}==d["source_index"]
index=json.loads(index_raw)
assert set(d["files"])==set(index["files"])|{"source-index.json"}
for name,value in d["files"].items():
 rel=PurePosixPath(name);assert not rel.is_absolute()and str(rel)==name and ".."not in rel.parts
 raw=value.encode("utf-8")
 if name!="source-index.json":assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==index["files"][name]
 dest=p/name;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb")as stream:stream.write(raw)
 dest.chmod(0o644);assert dest.read_bytes()==raw
print(json.dumps({"status":"PASS_COMPLETE_FROZEN_SOURCE_INSTALLATION","files":len(d["files"]),"source_index":d["source_index"],"root":str(r)},sort_keys=True),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(p/"native_controller.py"),"--config",str(p/"native-inputs-H-v1.json"),"--output",str(r/"actual")])
