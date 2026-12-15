"""Copy the exact source census and stage complete frozen reference producers."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-samef64-current2019-src-v4")
DEST=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
BASE_SHA="a251e44cd21d9d2e549977f0b311ff6b5a332495e7ce2a843fc732a4857e3d54"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(p));return raw
def identity(p):
 raw=read(p);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(p).stat().st_mode))
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw,"complete staged bytes")
def dump(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
p=json.load(sys.stdin)
need(set(p)=={"schema","originals","package","self_source"} and p["schema"]=="heptatorch.half-shared-reference.source-request.v1","exact source request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated staging")
s=os.statvfs(DEST.parent);need(s.f_bavail*s.f_frsize>=10*(1<<30),"at least10GiB reserved")
need(not DEST.exists(),"fresh independent source root");DEST.mkdir();repo=DEST/"repository"
base_raw=read(BASE/"derivation.json",BASE_SHA);base=json.loads(base_raw)
need(base["source_files"]==len(base["files"])==508,"complete original base508 source census")
need({str(q.relative_to(BASE/"repository"))for q in(BASE/"repository").rglob("*")if q.is_file()}==set(base["files"]),"no unbound baseline files")
write(DEST/"stage.py",p["self_source"].encode());dump(DEST/"source-request.json",p)
for name,row in base["files"].items():
 path=BASE/"repository"/name;need(identity(path)==row,"full baseline source "+name)
 if name not in p["originals"]and name not in p["package"]:write(repo/name,read(path,row["sha256"]),row["mode"])
for name,row in p["originals"].items():
 need(row["git_ref"]=="3bc597535a2ae28accddfaa514e4490d0933196a","exact historical Git reference")
 raw=row["text"].encode()
 need(len(raw)==row["bytes"]and sha(raw)==row["sha256"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob"],"complete original Git bytes "+name)
 write(repo/name,raw,row["mode"])
for name,row in p["package"].items():
 raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole new wrapper source "+name)
 write(repo/name,raw,row["mode"])
for q in sorted(repo.rglob("*.py")):ast.parse(read(q),filename=str(q))
sys.path.insert(0,str(repo/"tests"))
counts={"typed_relu":776,"half_neg":371,"wide_neg":405,"half_mul":312,"half_addsub":1006,"half_div":1196}
case_pins={}
for family,count in counts.items():
 path=repo/"tests"/family/"run.py";spec=importlib.util.spec_from_file_location("prepared_original_"+family,path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(m.ROOT==repo and len(m.CASES)==count and callable(m.read_reference),"complete original reader and cases "+family)
 need(identity(path)["sha256"]==p["originals"][str(path.relative_to(repo))]["sha256"],"frozen original whole reader")
 case_pins[family]=dict(cases=count,case_sha256=m.CASE_SHA256,reader=identity(path),reference=identity(path.with_name("reference.py")))
need("torch"not in sys.modules,"staging imports no Torch")
for name,row in base["files"].items():need(identity(BASE/"repository"/name)==row,"baseline remains unchanged "+name)
need(read(BASE/"derivation.json")==base_raw,"baseline source report unchanged")
files={str(q.relative_to(repo)):identity(q)for q in sorted(repo.rglob("*"))if q.is_file()}
report=dict(schema="heptatorch.half-shared-reference.source-stage.v1",status="PREPARED_SIX_COMPLETE_ORIGINAL_REFERENCE_PRODUCERS_NOT_RUN",
 repository=str(repo),files=files,source_files=len(files),cases=case_pins,total_reference_observations=sum(counts.values()),
 original_source_git_ref="3bc597535a2ae28accddfaa514e4490d0933196a",
 original_files={name:{k:v for k,v in row.items()if k!="text"}for name,row in p["originals"].items()},
 original_reference_and_case_and_reader_functions_modified=False,original300_second_reference_budgets_unchanged=True,
 original800_source_admission_not_executed_or_relabelled=True,native_executed=False,Torch_executed=False,
 runtime_qualified=False,original35_native_cases_added=0,baseline_manifest=identity(BASE/"derivation.json"))
dump(DEST/"source-stage.json",report)
print(json.dumps(dict(status=report["status"],source_files=len(files),cases=case_pins,total_reference_observations=sum(counts.values()),source_stage=identity(DEST/"source-stage.json")),sort_keys=True),flush=True)
