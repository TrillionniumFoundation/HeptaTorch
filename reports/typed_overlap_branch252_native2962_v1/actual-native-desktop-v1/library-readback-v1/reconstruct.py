from pathlib import Path
import gzip,hashlib,importlib.util,json,os,stat,time
ROOT=Path("/dev/shm/heptatorch-branch252-transport-readback-c10d-v1")
PREFIX="reports/typed_overlap_branch252_native2962_v1/actual-native-desktop-v1/complete-originals-v1/"
REPO=ROOT/"repository"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stream_pin(f):
 h=hashlib.sha256();n=0
 while True:
  b=f.read(1<<20)
  if not b:return dict(bytes=n,sha256=h.hexdigest())
  n+=len(b);h.update(b)
def dump(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
rows=json.loads((ROOT/"expected-entries.json").read_bytes())
seen=[]
for i,row in enumerate(rows):
 r=json.loads((ROOT/"verified"/(str(i)+".json")).read_bytes())
 assert r["whole_remote_post_read_equal"] is True and r["commit"]=="8c88c4002825c2d88538444a1c48057ecfed5bf5"
 p=REPO/row["path"];b=p.read_bytes()
 assert pin(b)=={k:row[k] for k in ("bytes","sha256")}
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["sha"]
 assert p.is_file() and not p.is_symlink() and (p.stat().st_mode&0o777)==0o644
 seen.append(r)
assert len(seen)==165 and sum(r["bytes"] for r in seen)==53783415
assert set(p.relative_to(REPO).as_posix() for p in REPO.rglob("*") if p.is_file())=={r["path"] for r in rows}
idx=json.loads((REPO/PREFIX/"index.json").read_bytes())
output=ROOT/"reconstructed";output.mkdir(exist_ok=False)
def join(parts,path,want):
 n=0;h=hashlib.sha256()
 with path.open("xb") as out:
  for row in parts:
   assert row["offset"]==n
   data=(REPO/row["path"]).read_bytes();assert pin(data)=={k:row[k] for k in ("bytes","sha256")}
   out.write(data);h.update(data);n+=len(data)
 assert dict(bytes=n,sha256=h.hexdigest())==want
 path.chmod(0o600)
 return path
xz=join(idx["archive_parts"],output/"HeptaTorch_Branch252_Native2962_CompleteOriginals_v1.zip.xz",idx["original_xz"])
mg=join(idx["manifest_parts"],output/"complete-file-manifest.json.gz",idx["manifest_gzip"])
with gzip.open(mg,"rb") as f:manifest=f.read()
assert pin(manifest)==idx["original_manifest"]
(output/"complete-file-manifest.json").write_bytes(manifest)
rep=[]
for row in idx["reports"]:
 p=join(row["parts"],output/row["name"],row["gzip"])
 with gzip.open(p,"rb") as f:observed=stream_pin(f)
 assert observed==row["raw"];rep.append(dict(name=row["name"],compressed=row["gzip"],raw=observed))
helper=REPO/PREFIX/"publication-source/archive_admission.py"
hb=helper.read_bytes();assert pin(hb)==dict(bytes=5194,sha256="f9be79bc7dd546b531ddd6ef266bb27c65e40f06a63f00e5648070799e656e8b")
spec=importlib.util.spec_from_file_location("fixed_archive_admission",helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
zip_path=output/"HeptaTorch_Branch252_Native2962_CompleteOriginals_v1.zip"
with zip_path.open("xb+") as out:m.strict_xz_stream(xz.read_bytes(),out,idx["original_zip"])
zip_path.chmod(0o600)
with zip_path.open("rb") as f:whole=m.verify_zip_members(f,manifest,(13946,544,449843845))
assert whole["entries"]==14491
result=dict(status="PASS_COMPLETE_GIT_POSTREAD_AND_EXACT_RECONSTRUCTION",commit="8c88c4002825c2d88538444a1c48057ecfed5bf5",files=165,bytes=53783415,entries=seen,zip=idx["original_zip"],xz=idx["original_xz"],original_manifest=idx["original_manifest"],reports=rep,complete_zip=whole,native_or_Torch_reexecuted=False)
dump(ROOT/"complete-git-postread.json",result)
print(json.dumps({k:v for k,v in result.items() if k!="entries"},sort_keys=True))
