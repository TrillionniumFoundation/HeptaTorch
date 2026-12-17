from pathlib import Path,PurePosixPath
import json,hashlib,gzip,tarfile,zipfile,os,stat,shutil,time
R=Path(__file__).resolve().parent
Z=R/"HeptaTorch_InlineOrder2810_Cold_And120_216_Native_Originals_v1.zip"
def pin(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
assert shutil.disk_usage(R).free>=25*1024**3
expected=dict(bytes=34240050,sha256="29abf1c880816bc8960e371639e2b42eeef6c9caf429a7e0b321145db20ea4b6")
assert pin(Z)==expected
assert os.getxattr(Z,"user.library-file-id").decode()=="libfile_fde3_f-cd3934c100bc8191a057f7d7e7776e51_8da960a3c0b48191a74898256d846263"
assert os.getxattr(Z,"user.library-file-version").decode()=="0"
A=R/"verified-archive";A.mkdir(exist_ok=False)
members=[]
with zipfile.ZipFile(Z) as z:
 assert len(z.infolist())==3
 for m in z.infolist():
  assert Path(m.filename).name==m.filename
  dst=A/m.filename
  with z.open(m) as f,dst.open("xb") as g:shutil.copyfileobj(f,g,1048576)
  identity=pin(dst);assert identity["bytes"]==m.file_size
  members.append(dict(name=m.filename,**identity,whole_CRC_EOF=True))
meta=next(A.glob("*.verification.json"));v=json.loads(meta.read_text())
a=A/Path(v["archive"]["path"]).name;m=A/Path(v["manifest"]["path"]).name
assert pin(a)=={k:v["archive"][k]for k in ("bytes","sha256")}
assert pin(m)=={k:v["manifest"][k]for k in ("bytes","sha256")}
with gzip.open(m,"rt") as f:rows=[json.loads(line)for line in f]
assert len(rows)==v["entries"] and len({x["path"]for x in rows})==len(rows)
wanted={x["path"]:x for x in rows};out=R/"restored/tree";out.mkdir(parents=True,exist_ok=False)
seen=set();count=total=0
with tarfile.open(a,"r:gz") as tf:
 for member in tf:
  name=member.name;rel=PurePosixPath(name)
  assert not rel.is_absolute() and ".." not in rel.parts and name in wanted and name not in seen
  w=wanted[name];dst=out/rel;seen.add(name)
  assert member.mode==w["mode"]
  if member.isdir():
   assert w["type"]=="directory";dst.mkdir(exist_ok=True)
  else:
   assert member.isfile() and w["type"]=="file"
   stream=tf.extractfile(member);assert stream is not None
   with dst.open("xb") as f:shutil.copyfileobj(stream,f,1048576)
   assert pin(dst)=={k:w[k]for k in ("bytes","sha256")}
   assert member.size==w["bytes"];count+=1;total+=member.size
  os.chmod(dst,w["mode"]);assert stat.S_IMODE(dst.stat().st_mode)==w["mode"]
assert seen==set(wanted) and count==v["files"] and total==v["original_bytes"]
with gzip.open(a,"rb") as f:
 while f.read(1048576):pass
assert pin(a)=={k:v["archive"][k]for k in ("bytes","sha256")} and pin(Z)==expected
report=dict(status="PASS_OFFICIAL2810_DESKTOP_COMPLETE_ARCHIVE_RESTORATION_ONLY",zip=dict(path=str(Z),**expected),members=members,library_file_id="libfile_fde3_f-cd3934c100bc8191a057f7d7e7776e51_8da960a3c0b48191a74898256d846263",xattrs={x:os.getxattr(Z,x).decode()for x in os.listxattr(Z)},original_recorded_root=v["root"],restored_root=str(out),files=count,entries=len(seen),original_bytes=total,whole_SHA256_CRC_modes_GZIP_EOF_checked=True,new_native_executed=False,new_Torch_executed=False,previous_physical_identity_transferred=False,source=pin(Path(__file__)),time_ns=time.time_ns())
(R/"restoration-readback.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report))
