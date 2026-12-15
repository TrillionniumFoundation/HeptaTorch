import base64,hashlib,io,json,stat,tarfile
from pathlib import Path,PurePosixPath
B=Path(__file__).resolve().parent
E=json.loads((B/"expected.json").read_bytes())
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest())
def exact(raw,v):assert pin(raw)=={k:v[k]for k in pin(raw)}
def safe(name):
 p=PurePosixPath(name);assert str(p)==name and not p.is_absolute()and ".."not in p.parts and "."not in p.parts;return p
rows={}
for name in("raw44","raw42"):
 carrier=(B/(name+".tar.xz.base64")).read_bytes();exact(carrier,E[name]);compressed=base64.b64decode(carrier.strip(),validate=True)
 manifest_raw=(B/(name+"-manifest.json")).read_bytes();manifest=json.loads(manifest_raw);exact(compressed,manifest["archive"])
 root=B/name;assert not root.exists();root.mkdir();seen=set();total=0
 with tarfile.open(fileobj=io.BytesIO(compressed),mode="r:xz")as t:
  for member in t:
   p=safe(member.name);assert member.isreg()and member.name not in seen and member.name in manifest["members"]
   data=t.extractfile(member).read();v=manifest["members"][member.name];exact(data,v)
   assert member.size==len(data)and member.mode==v["mode"]and len(v["physical"])==7 and all(type(x)is int for x in v["physical"])
   assert stat.S_ISREG(v["physical"][3])and stat.S_IMODE(v["physical"][3])==member.mode and v["physical"][2]==len(data)and v["physical"][6]==1
   dst=root/p;dst.parent.mkdir(parents=True,exist_ok=True)
   with dst.open("xb")as f:f.write(data)
   dst.chmod(member.mode);assert dst.read_bytes()==data and dst.stat().st_nlink==1
   seen.add(member.name);total+=len(data)
 assert seen==set(manifest["members"])and len(seen)==manifest["files"]and total==manifest["bytes"]
 dirs={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_dir()};assert dirs==set(manifest["directories"])
 for rel,v in manifest["directories"].items():
  p=root/safe(rel);assert len(v["physical"])==7 and all(type(x)is int for x in v["physical"])and stat.S_ISDIR(v["physical"][3])
  assert stat.S_IMODE(v["physical"][3])==v["mode"];p.chmod(v["mode"])
 rows[name]=dict(carrier=pin(carrier),archive=pin(compressed),manifest=pin(manifest_raw),files=len(seen),bytes=total,directories=len(dirs),all_original_metadata_integer=True)
carrier=(B/"normalized44.tar.xz.base64").read_bytes();exact(carrier,E["normalized44"]);compressed=base64.b64decode(carrier.strip(),validate=True);exact(compressed,E["normalized_binary"])
root=B/"original26";assert not root.exists();root.mkdir();copied=[]
with tarfile.open(fileobj=io.BytesIO(compressed),mode="r:xz")as t:
 manifest_raw=t.extractfile("member-manifest.json").read();assert hashlib.sha256(manifest_raw).hexdigest()=="241806b9cef2a40451c2896ff96d44d170f4ce02b74ce6199340371a67f49614";manifest=json.loads(manifest_raw)
 for member in t.getmembers():
  safe(member.name);assert member.isreg()
  if member.name=="member-manifest.json":continue
  data=t.extractfile(member).read();v=manifest["members"][member.name];exact(data,v);assert member.mode==v["mode"]
  if member.name.startswith("original26/"):
   name=member.name.removeprefix("original26/");dst=root/safe(name);dst.parent.mkdir(parents=True,exist_ok=True)
   with dst.open("xb")as f:f.write(data)
   dst.chmod(member.mode);copied.append(name)
 assert len(manifest["members"])==1082
source=json.loads((root/"source-manifest.json").read_bytes());assert len(source["files"])==25 and set(copied)==set(source["files"])|{"source-manifest.json"}
for name,p in source["files"].items():exact((root/name).read_bytes(),p)
result=dict(schema="heptatorch.root2077.native-original-archives-restored.v1",status="PASS_COMPLETE44_42_ORIGINAL_ARCHIVES",archives=rows,original26_source_files=len(copied),normalized_original_bodies_verified=1082,historical_metadata_preserved_in_exact_original_manifests=True,restored_inodes_are_new=True,native_executed=False,Torch_executed=False)
raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
with(B/"root-restore-result.json").open("xb")as f:f.write(raw)
print(json.dumps(result,sort_keys=True))
