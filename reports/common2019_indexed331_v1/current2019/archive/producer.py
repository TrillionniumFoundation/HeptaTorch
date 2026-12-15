import os,sys,json,stat,hashlib,tarfile,io,lzma,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-indexed331-archive-v1");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(root/"controls-input.json").write_bytes(raw)
controls=json.loads(raw);controlroot=root/"controls";controlroot.mkdir()
for name,text in controls.items():
 p=controlroot/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text)
(controlroot/"current-producer.py").write_text(sys.argv[1])
(controlroot/"complete-controls-input.json").write_bytes(raw)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def inspect(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b)
 t=p.lstat();assert stamp(s)==stamp(t),str(p)
 return dict(bytes=s.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=stamp(s))
report=dict(status="RUNNING",original_cases=331,native_sessions=334,full_pytorch_rewrite_complete=False)
try:
 inventory=root/"selected-roots.json"
 roots=[Path(p)for p in(
 "/home/qian-qi/heptatorch-1b03-indexed331-current2019-run-v1",
 "/home/qian-qi/heptatorch-1b03-indexed331-current2019-src-v2",
 "/home/qian-qi/heptatorch-1b03-indexed331-installed-snapshot-v1",
 "/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v2/indexed331",
 "/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native",
 "/home/qian-qi/heptatorch-1b03-indexed331-current2019-src-v1",
 "/home/qian-qi/heptatorch-1b03-indexed331-core-probe-v1",
 "/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1",
 "/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v2")]
 helper_names={"offsets.py","reader.py","prepare.py","derivation.json","report.json","indexed331-authority.json","indexed331-launch.py"}
 def selected(d,p):
  rel=p.relative_to(d).parts
  if d==roots[1]and rel[:3]==("repository","build","pytorch-reference-installed"):return False
  if d==roots[8]:return len(rel)==1 and rel[0]in helper_names
  return True
 d=roots[0]/"driver-report.json";s=roots[3]/"report.json"
 assert inspect(d)["sha256"]=="17a244758798285a5b4583229c8ace6f34dd214dc98fcfcaff0c884c72708ac8"
 assert inspect(s)["sha256"]=="e3e074ae336517e820a70f33cfab5efd97f7b43723ba78d0647111862942a099"
 driver=json.loads(d.read_bytes());saved=json.loads(s.read_bytes())
 assert driver["status"]=="PASS_COMPLETE_ORIGINAL_INDEXED331_COMMON2019"
 assert saved["status"]=="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN"
 assert driver["original_cases"]==saved["original_cases"]==331 and driver["required_native_sessions"]==saved["original_native_sessions"]==334
 assert saved["complete_original_physical_replay"]==driver["gate"]and saved["owner_observations"]==2918 and saved["tensor_rows"]==6735 and saved["saved_rows"]==425 and saved["weak_rows"]==0
 assert saved["maximum_Tensor_byte_offset"]==saved["maximum_Saved_byte_offset"]==4
 assert driver["source_before"]==driver["source_after"]
 for name in("all117_build_artifacts_and_all_source_ancestry_unchanged","all12567_installed_snapshot_files_unchanged","all17482_private_file_bytes_modes_physical_identities_unchanged"):
  assert driver[name]
 for name in("native","saved","source","snapshot"):
  state=json.loads((controlroot/(name+"-H-status.json")).read_bytes())
  streams=json.loads((controlroot/(name+"-H-streams.json")).read_bytes())
  assert state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
  for channel in("stdout","stderr"):
   row=streams[channel];assert row["offset"]==0 and row["eof"]and row["size"]==row["next_offset"]==state["log_bytes"][channel]["seen"]==state["log_bytes"][channel]["stored"]
   assert bytes.fromhex(row["bytes_hex"])==row["text"].encode()
  assert streams["stderr"]["size"]==0
 failed=json.loads((controlroot/"failed-source-preparation-v1/H-status.json").read_bytes())
 assert failed["state"]=="failed"and failed["exit_code"]==1 and failed["output_complete"]and failed["output_durable"]
 assert inspect(roots[8]/"offsets.py")["sha256"]==saved["helper"]["sha256"]=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
 assert inspect(roots[8]/"indexed331-authority.json")["sha256"]==saved["authority"]["sha256"]
 assert (roots[8]/"reader.py").read_bytes()==(roots[3]/"reader.py").read_bytes()
 assert inspect(roots[8]/"reader.py")["sha256"]=="ab1df2c165d0c57a05af718cb221fd6e66db86e92b8459bb84bb212cd1f5376b"
 initial=dict(roots=[],excluded_prefixes={"source-v2":"repository/build/pytorch-reference-installed"},
  exclusion_reason="Only12567 duplicate installed-library copies are omitted. All508 source inputs including the official wheel and both installation reports are retained; full copied-library inventories and original complete custody remain.",
  selected_shared_helper_files=sorted(helper_names),original_failed_source_preparation_directory_retained=True)
 for directory in roots:
  chosen=[p for p in directory.rglob("*")if p.is_file()and selected(directory,p)]
  initial["roots"].append(dict(path=str(directory),files=len(chosen),bytes=sum(p.stat().st_size for p in chosen)))
 dump(inventory,initial);assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>8*1024**3
 files=[]
 for prefix,directory in[(p.name,p)for p in roots]+[("control-evidence",controlroot)]:
  assert not directory.is_symlink()
  for p in sorted(directory.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   if directory!=controlroot and not selected(directory,p):continue
   row=inspect(p);files.append(dict(archive_name=prefix+"/"+p.relative_to(directory).as_posix(),path=str(p),**row))
 assert len({r["archive_name"]for r in files})==len(files)
 for original in initial["roots"]:
  directory=Path(original["path"])
  rows=[r for r in files if Path(r["path"]).is_relative_to(directory)and selected(directory,Path(r["path"]))]
  assert len(rows)==original["files"]and sum(r["bytes"]for r in rows)==original["bytes"]
 source_prefix=str(roots[1]/"repository")+"/"
 source_files={r["path"][len(source_prefix):]:r for r in files if r["path"].startswith(source_prefix)}
 stage_path=roots[1]/"derivation.json";stage_fact=inspect(stage_path)
 assert stage_fact["sha256"]=="7a4e0c2150473ff0fdb369e7453192c5c9178831f4d78b13681b09be0ceeb08d"
 stage=json.loads(stage_path.read_bytes());assert stage["source_files"]==len(stage["files"])==508
 assert set(source_files)==set(stage["files"])
 for name,wanted in stage["files"].items():assert {k:source_files[name][k]for k in("bytes","sha256","mode")}==wanted,name
 build_inputs={name:row for name,row in stage["files"].items()if name.startswith("build/")}
 assert set(build_inputs)=={"build/pytorch-install.json","build/pytorch-reference-support-install.json","build/pytorch-reference-wheel.whl"}
 excluded=roots[1]/"repository/build/pytorch-reference-installed"
 assert inspect(roots[2]/"report.json")["sha256"]=="15fca3cedc222ac5f0a57600bb53025e9890c95f5a3718facb91e8aa5370d050"
 assert inspect(roots[2]/"snapshot-files.json")["sha256"]=="c76bc4d795d2abf26270fc9dd45c74c5e96700c1efe009617e3479b07154427b"
 installed=json.loads((roots[2]/"snapshot-files.json").read_bytes())
 excluded_names={p.relative_to(excluded).as_posix()for p in excluded.rglob("*")if p.is_file()}
 assert len(installed)==len(excluded_names)==12567 and excluded_names==set(installed)
 for name,wanted in installed.items():
  p=excluded/name;actual=inspect(p);physical=actual["physical"]
  assert {k:actual[k]for k in("bytes","sha256","mode")}=={k:wanted[k]for k in("bytes","sha256","mode")}
  assert [physical[i]for i in(0,1,5,6)]==[wanted[k]for k in("device","inode","mtime_ns","ctime_ns")]
 manifest=dict(schema="heptatorch.common2019.indexed331.complete-raw-source-archive.v1",
 source_commit="8bb2b6f7f349557c7f436d510edec265761f6d6c",
 source_sha256=driver["source_sha256"],native_sha256=driver["native_sha256"],
 roots=[str(p)for p in roots],files=files,total_files=len(files),total_bytes=sum(r["bytes"]for r in files),
 original_cases=331,native_sessions=334,frames=9938,assertions=37094,Owner_snapshots=2918,mapping_snapshots=30,
 actual_autograd_cases=193,additional_protocol_controls=56,real_allocation_recoveries=3,
 original_failed_source_preparation_retained=True,complete_original331_native_and_pure_pass=True,
 complete_Tensor_and_Saved_role_offset_scan_pass=True,original_reference_300_second_budget_unchanged=True,
 original_eleven_installation_predicates_unchanged=True,original_native_coordinator_1800_second_budget_unchanged=True,
 selected_roots=initial,external_private_reference_files_not_duplicated=True,
 private_reference_domain="/data/heptatorch-1b03-f64-reference-official-numpy-v1/private",
 all17482_private_files_and_all12567_installed_snapshot_files_byte_verified_by_original_gate=True,
 excluded12567_snapshot_all_bytes_and_physical_identities_rechecked=True,
 exact_original508_source_population_verified=True,original_bound_build_inputs_retained=build_inputs,
 source_stage_identity=stage_fact,duplicated_installed_snapshot_members_excluded=12567,
 Saved_domain=dict(owner_observations=2918,tensor_rows=6735,saved_rows=425,weak_rows=0,maximum_Tensor_byte_offset=4,maximum_Saved_byte_offset=4),
 whole_original_saved_helper_and_reader_included=True,full_pytorch_rewrite_complete=False)
 upstream=(controlroot/"upstream-index866-archive.py").read_text()
 assert sha(upstream.encode())=="8c985c16291bf1f3ef6a3016634b17f19181de0eefe78333116b3ce57c39b7c2"
 current=sys.argv[1]
 definitions=upstream[upstream.index("def sha(raw):"):upstream.index('report=dict(status="RUNNING"')]
 suffix=upstream[upstream.index(' dump(root/"manifest.json",manifest);mr='):]
 assert definitions in current and current.endswith(suffix)
 manifest["complete_archive_writer_reader_and_post_census_suffix_unchanged_from_index866_v2"]=True
 dump(root/"manifest.json",manifest);mr='):]
 assert definitions in current and current.endswith(suffix)
 manifest["complete_archive_writer_reader_and_post_census_suffix_unchanged_from_signbit_v2"]=True
 dump(root/"manifest.json",manifest);mr=(root/"manifest.json").read_bytes()
 archive=root/"complete.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tar:
  ti=tarfile.TarInfo("manifest.json");ti.size=len(mr);ti.mode=0o400;ti.mtime=0;tar.addfile(ti,io.BytesIO(mr))
  for i,row in enumerate(files):
   p=Path(row["path"]);assert stamp(p.lstat())==row["physical"]
   ti=tarfile.TarInfo(row["archive_name"]);ti.size=row["bytes"];ti.mode=row["mode"];ti.mtime=0
   with p.open("rb")as f:tar.addfile(ti,f)
   assert stamp(p.lstat())==row["physical"]
   if i%500==0:dump(root/"progress.json",dict(stage="archive",completed=i,total=len(files)))
 seen=set();count=0;total=0;lookup={r["archive_name"]:r for r in files}
 with tarfile.open(archive,"r:xz")as tar:
  for m in tar:
   assert m.isfile()and m.name not in seen
   seen.add(m.name);stream=tar.extractfile(m);h=hashlib.sha256();n=0
   if m.name=="manifest.json":
    assert stream.read()==mr;continue
   row=lookup[m.name]
   while b:=stream.read(1<<20):h.update(b);n+=len(b)
   assert n==row["bytes"]==m.size and h.hexdigest()==row["sha256"]and m.mode==row["mode"],m.name
   count+=1;total+=n
 assert seen==set(lookup)|{"manifest.json"}and count==len(files)and total==manifest["total_bytes"]
 for row in files:
  assert inspect(Path(row["path"]))=={k:row[k]for k in("bytes","sha256","mode","physical")},row["path"]
 actual=inspect(archive);parts=[]
 with archive.open("rb")as f:
  while b:=f.read(64*1024*1024):
   p=root/("complete.tar.xz.part-%03d"%len(parts));p.open("xb").write(b)
   assert p.read_bytes()==b;parts.append(dict(path=str(p),bytes=len(b),sha256=sha(b)))
 joined=hashlib.sha256()
 for row in parts:
  with Path(row["path"]).open("rb")as f:
   while b:=f.read(1<<20):joined.update(b)
 assert joined.hexdigest()==actual["sha256"]
 report.update(status="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK",archive=dict(path=str(archive),**actual),
  manifest=dict(path=str(root/"manifest.json"),**inspect(root/"manifest.json")),parts=parts,member_count=len(seen),
  raw_files=count,raw_bytes=total,all_inputs_byte_mode_physical_unchanged=True,
  all_raw_member_bytes_sha256_mode_and_unique_census_rechecked=True,root_inventory=inspect(inventory),
  large_archive_github_publication_complete=False)
except BaseException as ex:
 report.update(status="FAIL",error=str(ex),traceback=traceback.format_exc());raise
finally:dump(root/"report.json",report)
print(json.dumps({k:report[k]for k in("status","member_count","raw_files","raw_bytes")}),flush=True)
