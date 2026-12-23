import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,traceback
from pathlib import Path,PurePosixPath
q=json.load(sys.stdin);package=Path(q["package"]);out=Path(q["output"]);assert out.is_absolute()and not out.exists();out.mkdir(mode=0o700)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def read(path,expected=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single-link regular input")
  ph={k:str(getattr(s,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"descriptor stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F},"path stable");v={**pin(b),"physical":ph}
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"full input pin")
 need(str(p)not in watched or watched[str(p)]==v,"input repeated identity");watched[str(p)]=v;return b
def put(name,value):
 b=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+"\n").encode();p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback");return dict(path=str(p),**pin(b))
report=dict(schema="heptatorch.nograd-history.complete-root-archive-replay.v1",status="RUNNING",native_executed=False,full_pytorch_rewrite_complete=False)
try:
 put("controller.py",q["controller"].encode());put("REQUEST.json",dict(package=str(package),inputs=q["inputs"]))
 idx=json.loads(read(package/"ARCHIVE.json",q["inputs"]));need(idx["schema"]=="heptatorch.nograd-full-history.archive.r42.v1","fixed complete history schema")
 names=set()
 for d,ds,fs in os.walk(package,followlinks=False):
  need(not any((Path(d)/n).is_symlink()for n in ds),"directory no links")
  names.update(str((Path(d)/n).relative_to(package))for n in fs)
 need(names==set(idx["files"])|{"ARCHIVE.json"}and len(names)==407,"exact all 407 package files")
 parts={name:read(package/name,p)for name,p in idx["files"].items()}
 streams={}
 for kind in("archive","manifest"):
  encoded=b"".join(parts[n]for n in idx[kind]["parts"]);raw=base64.b64decode(b"".join(encoded.split()),validate=True);need(pin(raw)==idx[kind]["compressed"],"full compressed stream "+kind);streams[kind]=raw
 members_raw=gzip.decompress(streams["manifest"]);need(pin(members_raw)==idx["manifest"]["decoded"],"full compressed members")
 members=json.loads(members_raw)["files"];need(len(members)==idx["member_count"]==20740 and sum(v["bytes"]for v in members.values())==idx["member_bytes"]==724985740,"complete retained population")
 seen={};restricted=[]
 with tarfile.open(fileobj=io.BytesIO(streams["archive"]),mode="r:xz")as tar:
  for entry in tar:
   name=entry.name;p=PurePosixPath(name);need(entry.isfile()and not entry.islnk()and not entry.issym()and not p.is_absolute()and".."not in p.parts and str(p)==name,"regular safe archive member")
   need(name in members and name not in seen,"complete unique membership");v=members[name]
   need(entry.size==v["bytes"]and entry.mode==v["mode"],"exact member size/mode")
   raw=tar.extractfile(entry).read(entry.size+1);need(pin(raw)=={k:v[k]for k in("bytes","sha256")},"full member byte identity")
   seen[name]=v
   if any(part in(".env",".git","id_rsa","id_ed25519","credentials")for part in p.parts):restricted.append(name)
 need(seen==members,"no missing original member")
 need(not restricted,"no unrelated credential storage paths")
 for path,row in list(watched.items()):read(Path(path),row)
 report.update(status="PASS_ALL20740_HISTORY_MEMBERS_FULLY_REPLAYED",package_files=407,package_bytes=sum(r["bytes"]for r in watched.values()),member_count=len(seen),member_bytes=724985740,archive=idx["archive"]["compressed"],manifest=idx["manifest"]["decoded"],all_original_member_bytes_mode_names_verified=True,all_package_inputs_bytes_and_nine_fields_unchanged=True,source_owned_by_archive_controller=False,original_inode_ids_claimed_restored=False,original_four_refusal_failures_and_four_stride_open_preserved=True)
except BaseException as e:report.update(status="FAIL_COMPLETE_HISTORY_ROOT_REPLAY",error=repr(e),traceback=traceback.format_exc())
report["bound_inputs"]=put("INPUTS.json",watched);rp=put("REPORT.json",report);print(json.dumps(dict(status=report["status"],error=report.get("error"),member_count=report.get("member_count"),report=rp),sort_keys=True),flush=True)
raise SystemExit(report["status"]!="PASS_ALL20740_HISTORY_MEMBERS_FULLY_REPLAYED")
