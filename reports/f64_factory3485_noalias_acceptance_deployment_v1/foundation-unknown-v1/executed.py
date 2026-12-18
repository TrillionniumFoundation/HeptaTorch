import base64,gzip,hashlib,json,os,stat,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert tuple(sys.version_info[:3])==(3,12,16)
P="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
assert sys.executable==P
python=Path(P);s=python.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and python.resolve()==python
raw=python.read_bytes();assert len(raw)==13363368 and hashlib.sha256(raw).hexdigest()=="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"
body=sys.stdin.buffer.read();request=json.loads(body)
assert request["commit"]=="84ac262e22259657c9bef6c42a6b3a71a21dff18"
root=Path("/tmp/heptatorch-noalias-original35-deployment-c10d-v1")
assert not root.exists() and not root.is_symlink() and root.parent.resolve()==root.parent
old=os.umask(0o022);root.mkdir();program=root/"program";program.mkdir()
pins={"foundation.py":(18829,"b17952c0a8f8809d16d6cc1d623b7a026013587fbc0f61c4530db2ed76ed9fed","4484c695b6a6cdf652d491528e9b7954d8ff9dc9"),
"foundation-manifest.json":(680860,"873fe0fe9bf60b8f471d314deacb9310a206e7945ec7f4e0706ca74379aafcd3","940269900a2070bafec56e32924a13519d605180")}
assert len(request["files"])==len(pins) and {r["name"]for r in request["files"]}==set(pins)
records=[]
for row in request["files"]:
 packed=base64.b64decode(row["gzip_base64"],validate=True)
 assert len(packed)==row["gzip_bytes"] and hashlib.sha256(packed).hexdigest()==row["gzip_sha256"]
 data=gzip.decompress(packed);wanted=pins[row["name"]]
 assert (len(data),hashlib.sha256(data).hexdigest(),hashlib.sha1(b"blob "+str(len(data)).encode()+bytes([0])+data).hexdigest())==wanted
 path=program/row["name"]
 with path.open("xb")as stream:stream.write(data)
 path.chmod(0o644);assert path.read_bytes()==data and path.lstat().st_nlink==1
 records.append(dict(path=str(path),bytes=wanted[0],sha256=wanted[1],git_blob_sha1=wanted[2],mode=stat.S_IMODE(path.stat().st_mode)))
with (root/"launch-request.json").open("xb")as stream:stream.write(body)
argv=[P,"-I","-S","-B",str(program/"foundation.py"),"--manifest",str(program/"foundation-manifest.json"),"--output",str(root/"foundation-v1")]
launch=dict(schema="heptatorch.noalias-original35.foundation-launch.v1",commit=request["commit"],files=records,original_umask=old,explicit_umask=0o022,
python=P,python_version=sys.version,argv=argv,compiler_executed=False,native_executed=False,Torch_executed=False)
with (root/"launch.json").open("x")as stream:stream.write(json.dumps(launch,sort_keys=True,indent=2)+"\n")
assert python.read_bytes()==raw and all(getattr(python.lstat(),k)==getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
print(json.dumps(launch,sort_keys=True),flush=True)
os.execv(P,argv)
