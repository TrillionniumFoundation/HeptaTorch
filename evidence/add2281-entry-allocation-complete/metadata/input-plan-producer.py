import fcntl,hashlib,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v2");OUT.mkdir(exist_ok=False)
(OUT/"prepare.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(OUT/"authority-input.json").write_bytes(payload);authority=json.loads(payload)
original_attempt=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v1/prepare.py").read_bytes()
assert original_attempt==authority["original_source"].encode()
inverse=sys.argv[1].encode()
for change in reversed(authority["changes"]):
 before,after=change["before"].encode(),change["after"].encode()
 assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
assert inverse==original_attempt
previous=json.loads(authority["previous_status"]);previous_streams=json.loads(authority["previous_streams"])
assert previous["state"]=="failed"and previous["exit_code"]==1 and previous["output_complete"]and previous["output_durable"]
for channel in("stdout","stderr"):
 r=previous_streams[channel]
 assert r["offset"]==0 and r["eof"]and r["size"]==r["next_offset"]==previous["log_bytes"][channel]["seen"]==previous["log_bytes"][channel]["stored"]
 assert bytes.fromhex(r["bytes_hex"])==r["text"].encode()
assert previous_streams["stdout"]["size"]==0 and previous_streams["stderr"]["size"]==91
(OUT/"prior-failed-attempt.json").write_text(json.dumps(dict(status=authority["previous_status"],streams=authority["previous_streams"]),sort_keys=True,indent=2)+"\n")
installation=json.loads(Path("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1/installation-before.json").read_bytes())
assert installation["prefix"]=="/data/heptatorch-1b03-original35/private-v2"
assert installation["installation_files"]==17482 and installation["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
RUN=Path("/data/heptatorch-1b03-add2281-entry-allocation-original92-v2")
PROBE=Path("/data/heptatorch-1b03-add2281-entry-allocation-probe-v1")
PRODUCER=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/producer")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1")
PACKAGE=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source/tests/typed_view_vjp_common_v1")
PRIVATE=Path("/data/heptatorch-1b03-original35/private-v2")
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.open("x").write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def inspect(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b)
 assert stamp(a)==stamp(p.lstat()),str(p)
 return dict(bytes=a.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),physical=stamp(a))
def pinned(p,pin):b=Path(p).read_bytes();assert sha(b)==pin,str(p);return b
def normalized(v):return json.loads(json.dumps(v,sort_keys=True,allow_nan=False))
s=json.loads(authority["status"]);streams=json.loads(authority["streams"])
assert s["job_id"]=="1a27b98ea39-10ced-1e911"and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for name in("stdout","stderr"):
 q=streams[name];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
report=json.loads(pinned(RUN/"report.json","ba77087fb635d47a20d977be2fd457d91f70ff2af5ea0dcd10dac4823c81efe2"))
assert report["status"]=="PASS_ORIGINAL92_REAL_ENTRY_ALLOCATION_AND_COMPLETE_RAW_REPLAY"
n=json.loads(pinned(RUN/"record/native.json","915cbfc0c8836b86c6090b6457d3af5290efdec7d0e6e72bb4cfd63161fe0725"))
q=json.loads(pinned(RUN/"record/replay.json","8ee8a68aa584a8bfa5c534050060a0b5d52aa54b5ec19b65459b4d89b68a3866"))
assert n["status"]=="PASS_NATIVE_REAL_ALLOCATION_AND_ORIGINAL_GATE"and q["status"]=="PASS_PURE_FULL_RAW_AND_OS_RESOURCE_REPLAY"
for k in("cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries","build","reference","original_sources","producer"):
 assert n[k]==q[k],k
assert n["cases"]==92 and n["real_allocation_refusals"]==n["identical_command_recoveries"]==128
lock=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/strict-oracle.lock");lfd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);ls=os.fstat(lfd)
assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and ls.st_size==0 and stat.S_IMODE(ls.st_mode)==0o644 and ls.st_dev==2067 and ls.st_ino==5111881
assert stamp(ls)==stamp(lock.lstat());fcntl.flock(lfd,fcntl.LOCK_SH)
opened=set();tracking=False
def hook(event,args):
 if tracking and event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):opened.add(os.path.abspath(os.fsdecode(args[0])))
sys.addaudithook(hook)
tracking=True
sys.path.insert(0,str(PRODUCER))
import build_binding,reference_binding,execution_support as X,gate
build=build_binding.bind_current(Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native/build.json"),Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native/heptatorch"))
reference=reference_binding.bind(REFERENCE);producer=X.producer_inventory();f=gate.framework(PACKAGE);original_sources=f.old.original_inventory()
tracking=False
for key,value in (("build",build),("reference",reference),("producer",producer),("original_sources",original_sources)):
 assert normalized(value)==normalized(n[key]),key
dump(OUT/"complete-original-binding-recheck.json",dict(build=build,reference=reference,producer=producer,original_sources=original_sources))
dump(OUT/"complete-open-observations.json",sorted(opened))
items={};roots=[];external={};attempts=[];system_external=[]
def add(p,role,expected=None):
 p=Path(p).absolute();name=str(p);row=inspect(p)
 if expected is not None:
  for k in("bytes","sha256","mode"):
   if k in expected:assert row[k]==expected[k],name
  if isinstance(expected.get("physical"),dict):
   st=p.lstat();assert all(getattr(st,k)==v for k,v in expected["physical"].items()),name
  if isinstance(expected.get("physical"),list):
   st=p.lstat();assert expected["physical"]==[st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink],name
  if "physical_metadata"in expected:
   st=p.lstat();assert expected["physical_metadata"]==[st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink],name
 if name in items:
  assert {k:items[name][k]for k in row}==row;items[name]["roles"].add(role)
 else:items[name]=dict(path=name,roles={role},**row)
 return row
def collect(p,role):
 p=Path(p);assert p.is_dir()and not p.is_symlink();names=[]
 for a in sorted(p.rglob("*")):
  if a.is_dir():assert not a.is_symlink();continue
  add(a,role);names.append(str(a))
 roots.append(dict(path=str(p),role=role,observed_exists=True,files=names,excluded_duplicate_files=[]))
collect(RUN,"complete-original92-native-resource-and-independent-replay")
collect(PROBE,"complete-original-probe-and-all-prior-controls")
collect("/data/heptatorch-1b03-add2281-entry-allocation-cas-plan-v1","retained-failed-original-private-prefix-selection-attempt")
collect(PRODUCER,"complete-unchanged-original33-producers")
collect(PACKAGE,"complete-original-gate-and-replay-package")
collect(REFERENCE,"complete-original-actual-reference92")
assert len(producer)==33 and {str(p.relative_to(PRODUCER))for p in PRODUCER.rglob("*")if p.is_file()}==set(producer)
for name,w in producer.items():add(PRODUCER/name,"original-producer-binding",w)
assert len(reference["files"])==24 and {str(p.relative_to(REFERENCE))for p in REFERENCE.rglob("*")if p.is_file()}==set(reference["files"])
for name,w in reference["physical_files"].items():add(REFERENCE/name,"original-reference-physical-binding",w)
for name,w in original_sources["files"].items():add(PACKAGE/"original"/name,"entire-original-source-body",w)
for name,w in n["files"].items():add(RUN/"record/raw"/name,"every-original92-complete-raw-file",w)
for name,w in n["os_control_files"].items():add(RUN/"record/os-controls"/name,"every-actual-OS-allocation-control-file",w)
assert len(n["os_control_files"])==128*4*4
add("/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/report.json","whole-previous-original92-baseline",dict(bytes=7011,sha256="63c33f2af40c9f6134b21d312f7a7722c61620994b6ea08b449fe367465cea6d"))
build_roots=set()
def build_walk(value):
 if isinstance(value,dict):
  if "all_inputs"in value:
   for name,w in value["all_inputs"].items():add(name,"complete-bound-original-build-input",w)
  for key,leaf in value.items():
   if key in("build_reports","outer_reports")and isinstance(leaf,dict):
    for name,w in leaf.items():
     directory=Path(name);p=directory/("build.json"if key=="build_reports"else"report.json")
     add(p,"complete-original-cold-build-report",w)
     if str(directory)not in build_roots:collect(directory,"complete-original-cold-build-directory");build_roots.add(str(directory))
   elif not key.startswith("/"):build_walk(leaf)
 elif isinstance(value,list):
  for x in value:build_walk(x)
build_walk(build)
private_before=json.loads((REFERENCE/"private-before.json").read_bytes());private_after=json.loads((REFERENCE/"private-after.json").read_bytes())
assert private_before==private_after and len(private_before)==17482
actual_private={str(p.relative_to(PRIVATE))for p in PRIVATE.rglob("*")if p.is_file()and not p.is_symlink()}
assert actual_private==set(private_before)
for name,w in private_before.items():
 p=PRIVATE/name;row=inspect(p);st=p.lstat()
 assert all(row[k]==w[k]for k in("bytes","sha256","mode"))
 assert w["physical"]==[st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]
 external[str(p)]=dict(reason="separately supplied original pinned private reference installation",**row)
for name in sorted(opened):
 p=Path(name)
 if p.is_relative_to(PRIVATE):
  assert name in external,name;continue
 if not p.exists():
  attempts.append(dict(path=name,status="OBSERVED_OPEN_ATTEMPT_PATH_ABSENT_AFTER_PURE_BINDING"));continue
 if not p.is_file():
  attempts.append(dict(path=name,status="OBSERVED_NON_REGULAR_OPEN_PATH"));continue
 if name.startswith(("/data/heptatorch-1b03-","/home/qian-qi/heptatorch-1b03-")):
  add(p,"actual-opened-application-source-or-artifact-in-original-binding")
 else:
  actual=p.resolve(strict=True)
  if actual.is_relative_to(PRIVATE):assert str(actual)in external
  else:external[str(actual)]=dict(reason="separately supplied Python interpreter or system input",observed_open_path=name,**inspect(actual));system_external.append(name)
for p in sorted(OUT.iterdir()):
 if p.is_file():add(p,"current-complete-input-plan-producer-and-authority")
files=[]
for path,w in sorted(items.items()):w["roles"]=sorted(w["roles"]);files.append(w)
objects={}
for i,w in enumerate(files):
 key=w["sha256"];obj=objects.setdefault(key,dict(sha256=key,bytes=w["bytes"],source=w["path"],file_indices=[]))
 assert obj["bytes"]==w["bytes"];obj["file_indices"].append(i)
raw_bytes=sum(w["bytes"]for w in files);unique_bytes=sum(w["bytes"]for w in objects.values())
reserve=8<<30;required=reserve+2*unique_bytes+max(w["bytes"]for w in objects.values())+(64<<20)
free=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize;assert free>=required,dict(free=free,required=required)
for w in files:assert inspect(w["path"])=={k:w[k]for k in("bytes","sha256","mode","physical")}
for name,w in external.items():assert inspect(name)=={k:w[k]for k in("bytes","sha256","mode","physical")}
manifest=dict(schema="heptatorch.add2281.entry-allocation.complete-content-addressed-archive.v1",
 status="PREPARED_COMPLETE_CONTENT_ADDRESSED_FILE_MAP_NOT_ARCHIVED",roots=roots,files=files,objects=objects,
 original_file_count=len(files),original_file_bytes=raw_bytes,unique_object_count=len(objects),unique_object_bytes=unique_bytes,
 exact_byte_deduplication_savings=raw_bytes-unique_bytes,declared_external_inputs=external,
 external_private_installation_files=17482,external_system_open_paths=system_external,
 observed_attempted_open_paths_not_regular_or_absent=attempts,
 omission_scope="Complete selected application source, build directories, all captured raw and OS controls are embedded. Full original private reference and explicitly listed Python/system dependencies remain externally supplied.",
 missing_inputs=[],all_original_gate_predicates_unchanged=True,native_executed=False,Torch_executed=False,
 complete_original_binding_reexecuted_without_native=True,all_current129_build_files_archived=True,
 all_original_native_and_pure_results_bound=True,old_probe_source_and_results_retained=True,
 qualification=dict(cases=92,frames=6796,owner_observations=22568,fields=164152,real_allocation_refusals=128,identical_command_recoveries=128,deep_internal_growth_qualified=False),
 capacity=dict(reserve_bytes=reserve,free_before=free,required_peak_bytes=required),
 full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
dump(OUT/"manifest.json",manifest)
summary=dict(status="PASS_COMPLETE_CONTENT_ADDRESSED_INPUT_PLAN",manifest=inspect(OUT/"manifest.json"),
 original_files=len(files),original_bytes=raw_bytes,unique_objects=len(objects),unique_bytes=unique_bytes,
 exact_byte_deduplication_savings=raw_bytes-unique_bytes,declared_external_input_files=len(external),
 missing_inputs=[],archive_written=False,native_executed=False,Torch_executed=False,complete_original_bindings_rechecked=True)
dump(OUT/"preparation-report.json",summary)
assert stamp(ls)==stamp(os.fstat(lfd))==stamp(lock.lstat())
fcntl.flock(lfd,fcntl.LOCK_UN);os.close(lfd)
print(json.dumps(summary,sort_keys=True),flush=True)
