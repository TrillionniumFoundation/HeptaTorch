from pathlib import Path
import hashlib,io,json,lzma,os,stat,tarfile
R=Path("/tmp/HeptaTorch-native-python-tensor3844-H-v1")
O=Path("/tmp/HeptaTorch-native-python-tensor3844-originals-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary exact-mode original")
 b=p.read_bytes();need(identity(a)==identity(p.lstat())and len(b)==a.st_size,"complete stable original");return b,identity(a)
def save(p,b):
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole archive readback")
need(not any(p.is_symlink()for p in R.rglob("*")),"complete original root")
a=read(R/"actual/report.json")[0]
need(pin(a)==dict(bytes=5268,sha256="d38ef8dee66ca5f693d24a0319ea6cc8ccfc0de662069b3360f1522f94cf13fd"),"entire actual original21 Tensor observation")
j=json.loads(a);need(j["status"]=="PASS"and j["passed"]==j["total"]==len(j["cases"])==21 and all(r["status"]=="PASS"for r in j["cases"])and j["native"]==dict(bytes=13398016,sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f"),"whole original21 observation")
records=[]
for p in sorted(R.rglob("*")):
 if p.is_file():
  raw,ident=read(p);row=dict(path=p.relative_to(R).as_posix(),source_path=str(p),mode=420,physical_identity=ident,**pin(raw));records.append((p,raw,row))
buffer=io.BytesIO()
with tarfile.open(fileobj=buffer,mode="w",format=tarfile.PAX_FORMAT)as archive:
 for p,raw,row in records:
  info=tarfile.TarInfo(row["path"]);info.size=len(raw);info.mode=420;info.mtime=0;info.uid=info.gid=0;archive.addfile(info,io.BytesIO(raw))
tar=buffer.getvalue();packed=lzma.compress(tar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
for p,raw,row in records:
 now,ident=read(p);need(now==raw and ident==row["physical_identity"],"whole original bytes and identities rechecked")
index=dict(schema="heptatorch.native-python-tensor3844.complete-originals.v1",archive=pin(packed),tar=pin(tar),files=[r for _,_,r in records],original_files=len(records),original_bytes=sum(len(b)for _,b,_ in records),full_actual=pin(a),complete_root=True,native_executed=False,Torch_executed=False)
os.umask(0o022);O.mkdir(exist_ok=False);save(O/"originals.tar.xz",packed)
idx=(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();save(O/"index.json",idx)
print(json.dumps({k:v for k,v in index.items()if k!="files"}|dict(index=pin(idx)),sort_keys=True),flush=True)
