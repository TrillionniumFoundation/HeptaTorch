from pathlib import Path
import hashlib,json,os,stat,sys
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole new source readback")
def checked(b,row):
 need(pin(b)=={k:row[k]for k in("bytes","sha256")}and row["mode"]==420,"complete exact-mode source")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()==row["git_blob"],"whole committed Git blob")
payload_path=Path("/tmp/HeptaTorch-public3844-entry-H-v3-source-inputs.json");payload_stat=payload_path.lstat()
need(stat.S_ISREG(payload_stat.st_mode)and not payload_path.is_symlink()and payload_stat.st_nlink==1 and stat.S_IMODE(payload_stat.st_mode)==0o600,"ordinary complete transport file")
raw=payload_path.read_bytes();need(ident(payload_stat)==ident(payload_path.lstat()),"stable full transport input")
need(pin(raw)==dict(bytes=601522,sha256="6750986069b62010a0d64db275f96a74e7c78bb19a3398e4f8a677578b6f1d1b"),"complete543-file frozen input transport")
c=json.loads(raw);need(c["schema"]=="heptatorch.public3844.complete-entry-cold-transport.v1"and len(c["source_files"])==526 and len(c["inline_files"])==17,"complete543 source population")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated interpreter")
os.umask(0o022);R=Path(c["output_root"]);need(not R.exists()and not R.is_symlink(),"new independent complete entry output");R.mkdir();save(R/"source-inputs.json",raw);repo=R/"repository";repo.mkdir();copied=[];old={}
for row in c["source_files"]+c["inline_files"]:
 rel=Path(row["path"]);need(not rel.is_absolute()and rel.parts and".."not in rel.parts and"\\"not in row["path"],"closed source-relative path")
 target=repo/rel;need(not target.exists()and not target.is_symlink(),"new ordinary source")
 if "content"in row:b=row["content"].encode();before=None
 else:
  p=Path(row["source_path"]);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,"ordinary original complete source")
  b=p.read_bytes();need(ident(s)==ident(p.lstat()),"whole stable original source");before=ident(s)
  need(str(p)not in old or old[str(p)]==dict(row=row,physical=before),"same original source");old[str(p)]=dict(row=row,physical=before)
 checked(b,row);save(target,b);s=target.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420 and(not before or before[:2]!=ident(s)[:2]),"fresh distinct complete source")
 copied.append(dict(path=row["path"],bytes=row["bytes"],sha256=row["sha256"],git_blob=row["git_blob"],original_physical=before,fresh_physical=ident(s)))
need(len({r["path"]for r in copied})==543 and{p.relative_to(repo).as_posix()for p in repo.rglob("*")if p.is_file()}=={r["path"]for r in copied}and not any(p.is_symlink()for p in repo.rglob("*")),"entire closed543-file repository")
for name,item in old.items():
 p=Path(name);s=p.lstat();need(ident(s)==item["physical"],"original source identity unchanged");checked(p.read_bytes(),item["row"]);need(ident(p.lstat())==item["physical"],"complete original source reread")
save(R/"source-copy.json",dict(status="PASS_COMPLETE543_FRESH_COMMITTED_INPUTS",commit=c["commit"],files=copied,includes_frozen_bootstrap_and_historical_reference_archives=True,runtime_product_objects_reused=False))
argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/float_cumprod3844_v1/portable-retain800/build.py"),"--repository",str(repo),"--output",str(R/"actual")]
need(c["outer_timeout_seconds"]==30060 and c["stage_timeout_seconds"]==dict(parent3838=14400,saved3840=8400,current3844=7200),"unchanged stage budgets and explicit supervisor overhead")
save(R/"request-intent.json",dict(argv=argv,cwd=str(R),outer_timeout_seconds=30060,stage_timeout_seconds=c["stage_timeout_seconds"],original_inner_budgets_unchanged=True))
os.chdir(R);os.execv(sys.executable,argv)
