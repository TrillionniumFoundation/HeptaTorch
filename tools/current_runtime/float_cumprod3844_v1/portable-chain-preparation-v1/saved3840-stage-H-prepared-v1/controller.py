from pathlib import Path
import hashlib,json,os,stat,sys
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 if not isinstance(b,bytes):b=encode(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete new file readback")
def checked(b,row):
 need(pin(b)=={k:row[k]for k in("bytes","sha256")}and row["mode"]==420,"entire frozen source bytes and mode")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()==row["git_blob"],"whole frozen Git blob")
raw=sys.stdin.buffer.read()
need(pin(raw)==dict(bytes=129518,sha256="49d5a31782cda42c1aab458c19ac82662e108618a2237254d593182378e26739"),"whole saved3840-stage transport")
c=json.loads(raw);need(c["schema"]=="heptatorch.public3844.saved3840-stage-transport.v1"and len(c["source_files"])==78 and len(c["inline_files"])==8,"all86 sources")
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated interpreter")
R=Path(c["chain_root"]);repo=R/"repository";need(R.resolve(strict=True)==R and repo.resolve(strict=True)==repo,"existing fresh chain")
parent=R/"parent3838";need((parent/"admission/admission.json").is_file()and(parent/"report.json").is_file(),"complete admitted fresh3838 parent exists before saved launch")
parent_report=json.loads((parent/"report.json").read_bytes());need(parent_report["status"]=="PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION","actual full fresh3838 parent")
os.umask(0o022);control=R/"saved3840-source-transport";control.mkdir(exist_ok=False);save(control/"source-payload.json",raw);rows=[]
for row in c["source_files"]+c["inline_files"]:
 rel=Path(row["path"]);need(not rel.is_absolute()and".."not in rel.parts and"\\"not in row["path"],"closed source-relative path")
 p=repo/rel;need(not p.exists()and not p.is_symlink(),"new distinct source path")
 if "content"in row:b=row["content"].encode();original=None
 else:
  q=Path(row["source_path"]);s=q.lstat();need(stat.S_ISREG(s.st_mode)and not q.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,"ordinary complete source template")
  b=q.read_bytes();need(ident(s)==ident(q.lstat()),"stable complete source template");original=ident(s)
 checked(b,row);save(p,b);s=p.lstat();need(s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,"ordinary exact source copy")
 rows.append(dict(path=row["path"],bytes=row["bytes"],sha256=row["sha256"],git_blob=row["git_blob"],original_physical=original,fresh_physical=ident(s)))
need(len({r["path"]for r in rows})==86,"all86 distinct Git source copies")
save(control/"source-copy.json",dict(status="PASS_COMPLETE86_SAVED3840_STAGE_GIT_SOURCES",commit=c["commit"],files=rows,runtime_objects_copied=False))
basis=R/"parent3838/previous3837/parent/inputs/build-basis";canonical=R/"parent3838/previous3837/parent/canonical800.hepta"
argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/f32_saved_binary_retains3840_v1/portable-chain-preparation-v1/current-stage-v1/build.py"),"--repository",str(repo),"--parent-actual",str(parent),"--parent-admission",str(parent/"admission/admission.json"),"--parent-admission-package",parent_report["admission_package"],"--basis",str(basis),"--canonical",str(canonical),"--output",str(R/"saved3840")]
save(control/"request-intent.json",dict(argv=argv,outer_timeout_seconds=8460,original_phase_timeout_seconds=1200,original_guard_timeout_seconds=3600))
os.execv(sys.executable,argv)
