import hashlib,json,os,sys
from pathlib import Path,PurePosixPath
d=json.loads(sys.stdin.read());os.umask(0o022);r=Path(d["root"]);r.mkdir(parents=True,exist_ok=False);p=r/"package";p.mkdir()
idx=d["files"]["source-index.json"].encode();assert {"bytes":len(idx),"sha256":hashlib.sha256(idx).hexdigest()}==d["source_index"]
j=json.loads(idx);assert set(d["files"])==set(j["files"])|{"source-index.json"}
for name,text in d["files"].items():
 rel=PurePosixPath(name);assert not rel.is_absolute()and str(rel)==name and ".."not in rel.parts
 raw=text.encode()
 if name!="source-index.json":assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==j["files"][name]
 f=p/name;f.parent.mkdir(parents=True,exist_ok=True)
 with f.open("xb")as s:s.write(raw)
 f.chmod(0o644);assert f.read_bytes()==raw
print(json.dumps({"status":"PASS_COMPLETE_REPLAY_SOURCE_INSTALLATION","files":len(d["files"]),"root":str(r)},sort_keys=True),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(p/"replay.py"),"--output",str(r/"actual")])
