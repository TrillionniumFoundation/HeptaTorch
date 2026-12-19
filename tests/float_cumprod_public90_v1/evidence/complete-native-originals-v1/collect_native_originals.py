from pathlib import Path
import hashlib,io,json,lzma,os,stat,tarfile
ROOTS={"native3844":Path("/tmp/HeptaTorch-float-cumprod90-native3844-H-v1"),"parent3838":Path("/tmp/HeptaTorch-float-cumprod90-parent3838-native-H-v2"),"failed-parent-v1":Path("/tmp/HeptaTorch-float-cumprod90-parent3838-native-H-v1")}
O=Path("/tmp/HeptaTorch-cumprod90-all-native-originals-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary original")
 b=p.read_bytes();z=p.lstat();need(identity(a)==identity(z)and len(b)==a.st_size,"whole stable original")
 return b,identity(a)
def save(p,b):
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete archive readback")
a=read(ROOTS["native3844"]/"actual/report.json")[0];b=read(ROOTS["parent3838"]/"actual/report.json")[0]
need(pin(a)==dict(bytes=475725,sha256="7631ceb4263069faec7b629560a3c57f17c13e8c15826600a1eec2fffe3704b2")and pin(b)==dict(bytes=320733,sha256="481f349f9ba38f17910a29bdda3e515437142f3e819c6e64717838bf9dfce26d"),"both complete90 matrices")
x,y=json.loads(a),json.loads(b);need(x["status"]==y["status"]=="PASS"and x["snapshots"]==450 and x["frames"]==3184 and y["frames"]==2014 and x["total"]==y["total"]==90 and not x["failed_cases"]and not x["differences"],"all original positive and refusal cases")
ledger=[];records=[]
for label,root in ROOTS.items():
 need(root.is_dir()and not any(p.is_symlink()for p in root.rglob("*")),"complete ordinary root")
 for p in sorted(root.rglob("*")):
  if not p.is_file():continue
  raw,ident=read(p);row=dict(path=label+"/"+p.relative_to(root).as_posix(),source_path=str(p),mode=420,physical_identity=ident,**pin(raw));ledger.append(row);records.append((p,raw,row))
buffer=io.BytesIO()
with tarfile.open(fileobj=buffer,mode="w",format=tarfile.PAX_FORMAT)as archive:
 for p,raw,row in records:
  info=tarfile.TarInfo(row["path"]);info.size=len(raw);info.mode=420;info.mtime=0;info.uid=info.gid=0;archive.addfile(info,io.BytesIO(raw))
tar=buffer.getvalue();xz=lzma.compress(tar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
for p,raw,row in records:
 current,ident=read(p);need(current==raw and ident==row["physical_identity"],"all original bytes and physical identities rechecked")
os.umask(0o022);O.mkdir(exist_ok=False)
save(O/"originals.tar.xz",xz)
index=dict(schema="heptatorch.cumprod90.complete-native-originals.v1",archive=pin(xz),tar=pin(tar),files=ledger,original_files=len(ledger),original_bytes=sum(r["bytes"]for r in ledger),all_source_roots_complete=True,successful_cases=180,failed_original_producer_retained=True,new_native_executed=False,new_Torch_executed=False)
idx=(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();save(O/"index.json",idx)
print(json.dumps({k:index[k]for k in("archive","tar","original_files","original_bytes","all_source_roots_complete","new_native_executed","new_Torch_executed")}|dict(index=pin(idx)),sort_keys=True),flush=True)
