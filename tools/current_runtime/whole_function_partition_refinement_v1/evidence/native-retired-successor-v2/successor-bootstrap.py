import hashlib,json,os,sys
from pathlib import Path,PurePosixPath
d=json.loads(sys.stdin.read());r=Path(d["root"]);os.umask(0o022)
fence=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28f696e76-774e-9457/launch.json")
before_fence=fence.stat();fence_raw=fence.read_bytes();after_fence=fence.stat()
identity=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_nlink,x.st_mtime_ns,x.st_ctime_ns)
assert identity(before_fence)==identity(after_fence)and before_fence.st_nlink==1 and not fence.is_symlink()
assert len(fence_raw)==820 and hashlib.sha256(fence_raw).hexdigest()=="8be055d928d4d583577db8e60e724533c70a1951232f3bc9caa24e2beefb41f2"
f=json.loads(fence_raw)
assert f["backend"]=="retired_unobserved"and f["original_request_must_not_be_replayed"]and f["historical_execution_outcome"]=="unknown"and f["current_process_quiescence_verified"]is False
assert f["job_id"]=="1a28f696e76-774e-9457"and f["request_digest"]=="21556f6f27eee12556a1c9baf8ea80341d7a93d318b9847660f4287b9c945da1"
previous=Path("/tmp/HeptaTorch-capacity-refinement3838-native-H-v1")
assert not previous.exists()and not previous.is_symlink()
r.mkdir(parents=True,exist_ok=False);p=r/"package";p.mkdir()
(r/"predecessor-fence.json").write_bytes(fence_raw)
(r/"predecessor-admission.json").write_text(json.dumps({"historical_execution_outcome":"unknown","current_process_quiescence_verified":False,"original_output_root_absent":True,"original_launch_fenced":True,"original_job_id":f["job_id"],"fence_sha256":hashlib.sha256(fence_raw).hexdigest()},indent=2,sort_keys=True)+"\n")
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
