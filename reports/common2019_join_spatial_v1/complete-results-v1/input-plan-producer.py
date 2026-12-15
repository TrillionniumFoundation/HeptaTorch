import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-join-spatial-cas-archive-v1");OUT.mkdir(exist_ok=False)
(OUT/"prepare.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(OUT/"authority-input.json").write_bytes(payload);authorities=json.loads(payload)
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
def read(p,pin=None):
 b=Path(p).read_bytes();assert pin is None or sha(b)==pin,str(p);return b
for group in("join414","spatial344"):
 for phase in("native","saved"):
  a=authorities[group][phase];s=json.loads(a["status"]);streams=json.loads(a["streams"])
  assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
  for name in("stdout","stderr"):
   q=streams[name];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][name]["stored"]==s["log_bytes"][name]["seen"]
   assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
  assert streams["stderr"]["size"]==0
items={};root_plans=[];omitted={};groups={}
private=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
def add(p,role,expected=None):
 p=Path(p).absolute();name=str(p);row=inspect(p)
 if expected is not None:assert all(row[k]==expected[k]for k in("bytes","sha256","mode")),name
 if name in items:
  assert {k:items[name][k]for k in row}==row;items[name]["roles"].add(role)
 else:items[name]=dict(path=name,roles={role},**row)
 return row
def collect(root,role,excluded_prefix=None,optional=False):
 root=Path(root)
 if not root.exists():
  assert optional,str(root);root_plans.append(dict(path=str(root),role=role,observed_exists=False,historical_outcome_not_inferred=True));return
 assert root.is_dir()and not root.is_symlink()
 names=[];excluded=[]
 for p in sorted(root.rglob("*")):
  if p.is_dir():assert not p.is_symlink();continue
  if excluded_prefix is not None and p.is_relative_to(excluded_prefix):excluded.append(str(p));continue
  add(p,role);names.append(str(p))
 root_plans.append(dict(path=str(root),role=role,observed_exists=True,files=names,excluded_duplicate_files=excluded))
CONFIG={
 "join414":dict(cases=414,sessions=416,source_files=508,driver_sha="1d0acca3fe17b1d7e3c5ef12d6e59d5bac5664414fa7f91742afe8e2e98e6f06",stage_sha="9e19abd4a23525b01b6236db1b219479e041dbe2c23ff431d5dcca6a8433625f",saved_sha="11cc970c07621f9709d4dca3e67891fc50bc8ba863b1c7ffe382917b0a96017f"),
 "spatial344":dict(cases=344,sessions=347,source_files=514,driver_sha="436102899af1158e1d64040a289dc2f2f8da8d142a2504899020310d88ea6abe",stage_sha="6e7b18c1b91f5bc3dad2dc985972c8cdfb8eee2b29b8c19ced84451b55748c18",saved_sha="da20d1a0443929a78d912395233635c65fe1373dd3fbdd0a58ee103342a31d8c")}
for group,cfg in CONFIG.items():
 run=Path("/home/qian-qi/heptatorch-1b03-"+group+"-current2019-run-v1")
 src=Path("/home/qian-qi/heptatorch-1b03-"+group+"-current2019-src-v2")
 snap=Path("/home/qian-qi/heptatorch-1b03-"+group+"-installed-snapshot-v3")
 saved=Path("/data/heptatorch-1b03-join-spatial-saved-domain-v4")/group
 driver=json.loads(read(run/"driver-report.json",cfg["driver_sha"]))
 stage=json.loads(read(src/"derivation.json",cfg["stage_sha"]))
 supplement=json.loads(read(saved/"report.json",cfg["saved_sha"]))
 assert driver["status"]=="PASS_COMPLETE_ORIGINAL_"+group.upper()+"_COMMON2019"
 assert supplement["status"]=="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN"
 assert driver["source_before"]==driver["source_after"]and driver["gate"]==supplement["complete_original_physical_replay"]
 assert driver["original_cases"]==supplement["original_cases"]==cfg["cases"]
 assert driver["required_native_sessions"]==supplement["original_native_sessions"]==cfg["sessions"]
 for name in("all117_build_artifacts_and_all_source_ancestry_unchanged","all12567_installed_snapshot_files_unchanged","all17482_private_file_bytes_modes_physical_identities_unchanged"):assert driver[name]
 expected_snapshot=json.loads(read(snap/"snapshot-files.json"))
 assert len(expected_snapshot)==12567
 expected_private=json.loads(read(run/"private-inventory-before.json"))
 assert expected_private==json.loads(read(run/"private-inventory-after.json"))and len(expected_private)==17482
 excluded=src/"repository/build/pytorch-reference-installed"
 collect(run,group+"-complete-run")
 collect(src,group+"-complete-source-v2",excluded)
 collect(snap,group+"-snapshot-preparation-v3")
 actual_source={str(p.relative_to(src/"repository"))for p in (src/"repository").rglob("*")if p.is_file()and not p.is_relative_to(excluded)}
 assert len(stage["files"])==cfg["source_files"]and actual_source==set(stage["files"])
 for name,wanted in stage["files"].items():add(src/"repository"/name,group+"-exact-original-source",wanted)
 excluded_names={str(p.relative_to(excluded))for p in excluded.rglob("*")if p.is_file()}
 assert excluded_names==set(expected_snapshot)
 for name,expected in expected_snapshot.items():
  path=excluded/name;actual=inspect(path)
  assert all(actual[k]==expected[k]for k in("bytes","sha256","mode"))
  assert [actual["physical"][i]for i in(0,1,5,6)]==[expected[k]for k in("device","inode","mtime_ns","ctime_ns")]
  omitted[str(path)]=dict(reason="duplicate original installed-library snapshot; full official wheel and all original copy inventories retained",group=group,**actual)
 bound_path=saved/"original-replay-inputs.json"
 assert inspect(bound_path)["sha256"]==supplement["bound_original_inputs"]["sha256"]
 records=json.loads(read(bound_path));included=external=0
 for name,wanted in records.items():
  p=Path(name)
  assert p.is_absolute()and set(("bytes","sha256","mode"))<=set(wanted),name
  if p.is_relative_to(excluded):
   assert name in omitted and all(omitted[name][k]==wanted[k]for k in("bytes","sha256","mode"));external+=1
  elif p.is_relative_to(private):
   rel=str(p.relative_to(private));expected=expected_private[rel]
   actual=inspect(p);assert all(actual[k]==wanted[k]==expected[k]for k in("bytes","sha256","mode"))
   assert [actual["physical"][i]for i in(0,1,5,6)]==[expected[k]for k in("device","inode","mtime_ns","ctime_ns")]
   omitted[name]=dict(reason="separately supplied complete pinned private reference installation",**actual);external+=1
  else:add(p,group+"-complete-original-replay-input",wanted);included+=1
 assert included+external==len(records)
 groups[group]=dict(**cfg,driver=inspect(run/"driver-report.json"),saved=inspect(saved/"report.json"),
  original_replay_inputs=len(records),archived_original_replay_inputs=included,declared_external_duplicate_inputs=external,
  missing_inputs=[],gate=driver["gate"],saved_domain={k:supplement[k]for k in("owner_observations","tensor_rows","saved_rows","weak_rows","maximum_Tensor_byte_offset","maximum_Saved_byte_offset")})
 for version in("v1","v2"):
  previous=Path("/home/qian-qi/heptatorch-1b03-"+group+"-installed-snapshot-"+version)
  collect(previous,group+"-prior-snapshot-"+version,optional=True)
 previous=Path("/home/qian-qi/heptatorch-1b03-"+group+"-current2019-src-v1")
 previous_installed=previous/"repository/build/pytorch-reference-installed"
 collect(previous,group+"-failed-original-source-v1",previous_installed,optional=True)
 if previous_installed.exists():
  names={str(p.relative_to(previous_installed))for p in previous_installed.rglob("*")if p.is_file()}
  assert names==set(expected_snapshot)
  for name,expected in expected_snapshot.items():
   p=previous_installed/name;actual=inspect(p)
   assert all(actual[k]==expected[k]for k in("bytes","sha256","mode"))
   omitted[str(p)]=dict(reason="duplicate installed-library copy in retained failed source tree",**actual)
for p in sorted(Path("/home/qian-qi").iterdir()):
 if p.name.startswith("heptatorch-1b03-")and "module"in p.name and p.is_dir():collect(p,"complete-original-module-admission-and-control-attempts")
collect("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native","all-current119-build-files")
collect("/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1","whole-original-opcode-observation")
collect("/data/heptatorch-1b03-join-spatial-saved-domain-v4","whole-saved-domain-producers-and-results")
add(OUT/"prepare.py","this-content-addressed-manifest-producer")
add(OUT/"authority-input.json","all-original-authoritative-job-records")
files=[]
for path,item in sorted(items.items()):
 item["roles"]=sorted(item["roles"]);files.append(item)
objects={}
for i,item in enumerate(files):
 digest=item["sha256"]
 if digest not in objects:objects[digest]=dict(sha256=digest,bytes=item["bytes"],source=item["path"],file_indices=[])
 assert objects[digest]["bytes"]==item["bytes"]
 objects[digest]["file_indices"].append(i)
assert len({p["path"]for p in files})==len(files)
raw_bytes=sum(p["bytes"]for p in files);unique_bytes=sum(x["bytes"]for x in objects.values())
reserve=8<<30;max_object=max(x["bytes"]for x in objects.values())
free=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize
required=reserve+2*unique_bytes+max_object+(64<<20)
assert free>=required,dict(free=free,required=required)
for item in files:assert inspect(Path(item["path"]))=={k:item[k]for k in("bytes","sha256","mode","physical")}
manifest=dict(schema="heptatorch.common2019.join-spatial.complete-content-addressed-archive.v1",
 status="PREPARED_COMPLETE_CONTENT_ADDRESSED_FILE_MAP_NOT_ARCHIVED",
 groups=groups,roots=root_plans,files=files,objects=objects,original_file_count=len(files),
 original_file_bytes=raw_bytes,unique_object_count=len(objects),unique_object_bytes=unique_bytes,
 exact_byte_deduplication_savings=raw_bytes-unique_bytes,
 declared_external_duplicate_inputs=omitted,
 omission_scope="Only separately inventoried duplicate installed-library files and separately supplied private-reference files. Every selected source/raw/build/producer file remains in the path manifest.",
 missing_inputs=[],all_original_gate_predicates_unchanged=True,native_executed=False,Torch_executed=False,
 old_failed_sources_and_prior_snapshot_attempts_retained=True,
 all_original_native_and_pure_results_bound=True,all_current119_build_files_archived=True,
 capacity=dict(reserve_bytes=reserve,free_before=free,required_peak_bytes=required,max_object_bytes=max_object),
 full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
dump(OUT/"manifest.json",manifest)
summary=dict(status="PASS_COMPLETE_CONTENT_ADDRESSED_INPUT_PLAN",manifest=inspect(OUT/"manifest.json"),
 original_files=len(files),original_bytes=raw_bytes,unique_objects=len(objects),unique_bytes=unique_bytes,
 exact_byte_deduplication_savings=raw_bytes-unique_bytes,declared_external_duplicate_input_files=len(omitted),
 missing_inputs=[],archive_written=False,native_executed=False,Torch_executed=False)
dump(OUT/"preparation-report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
