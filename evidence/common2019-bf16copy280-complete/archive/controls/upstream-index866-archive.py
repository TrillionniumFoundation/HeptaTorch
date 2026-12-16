import os,sys,json,stat,hashlib,tarfile,io,lzma,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-index866-archive-v2");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(root/"controls-input.json").write_bytes(raw)
controls=json.loads(raw);controlroot=root/"controls";controlroot.mkdir()
for name,text in controls.items():
 p=controlroot/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text)
out=(root/"quiet.stdout").open("xb");err=(root/"quiet.stderr").open("xb");os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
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
report=dict(status="RUNNING",original_cases=866,native_sessions=869,full_pytorch_rewrite_complete=False)
try:
 inventory=root/"selected-roots.json"
 roots=[Path(p)for p in(
 "/home/qian-qi/heptatorch-1b03-index866-current2019-run-v1",
 "/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a27a855ae9-10ced-1dedc",
 "/home/qian-qi/heptatorch-1b03-index866-current2019-run-v3",
 "/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3",
 "/home/qian-qi/heptatorch-1b03-index866-installed-snapshot-v3",
 "/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1/index866",
 "/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native",
 "/home/qian-qi/heptatorch-1b03-index866-archive-inventory-v1",
 "/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1")]
 helper_names={"offsets.py","reader.py","prepare.py","prepare-inputs.json","preparation.json","index866-authority.json"}
 def selected(d,p):
  rel=p.relative_to(d).parts
  if d==roots[3]and rel[:3]==("repository","build","pytorch-reference-installed"):return False
  if d==roots[8]:return len(rel)==1 and rel[0]in helper_names
  return True
 d=roots[2]/"driver-report.json";s=roots[5]/"report.json"
 assert inspect(d)["sha256"]=="97badc2454760caf5db3e4e71a7542184dfd02d65412a314348d1c6a7af4d254"
 assert inspect(s)["sha256"]=="c2ed137bea825d919e351590faa63516c856cb7051875e81a36bda8e5382962b"
 driver=json.loads(d.read_bytes());saved=json.loads(s.read_bytes())
 assert driver["status"]=="PASS_COMPLETE_ORIGINAL_INDEX866_COMMON2019"
 assert saved["status"]=="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN"
 assert driver["original_cases"]==saved["original_cases"]==866 and driver["required_native_sessions"]==saved["original_native_sessions"]==869
 assert saved["complete_original_physical_replay"]==driver["gate"]and saved["owner_observations"]==5759 and saved["tensor_rows"]==8247 and saved["saved_rows"]==18 and saved["weak_rows"]==18
 authority=json.loads((roots[2]/"prepare-authority.json").read_bytes());retired=json.loads(authority["retired_unobserved_launch"])
 assert retired["state"]=="retired_unobserved"and retired["historical_execution_outcome"]=="unknown"and retired["original_request_must_not_be_replayed"]
 assert retired["future_original_launch_fenced"]and retired["retirement_publication_confirmed"]
 assert Path(retired["job_dir"])==roots[1]and inspect(roots[1]/"launch.json")["sha256"]==retired["fence_sha256"]
 assert not Path(authority["retired_unobserved_output_directory"]).exists()
 assert inspect(roots[8]/"offsets.py")["sha256"]==saved["helper"]["sha256"]=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
 assert inspect(roots[8]/"index866-authority.json")["sha256"]==saved["authority"]["sha256"]=="740ac3fb82d38b6417d4d270e048892773786e98a016943e8db4812f6e9e4bc0"
 assert (roots[8]/"reader.py").read_bytes()==(roots[5]/"reader.py").read_bytes()
 for name in("native-authority.json","saved-authority.json","inventory-authority.json"):
  proof=json.loads((controlroot/name).read_bytes())
  assert proof["state"]=="succeeded"and proof["exit_code"]==0 and proof["output_complete"]and proof["output_durable"]and proof["terminal_publication_confirmed"]
 initial=dict(roots=[],excluded_prefixes={"source-v3":"repository/build/pytorch-reference-installed"},
 exclusion_reason="Only12567 duplicate installed-library copies are omitted. All502 original bound inputs, including the209530490-byte official wheel and both installation reports, are retained. Original gate verifies all installed bytes and modes; complete snapshot inventories remain.",
 selected_shared_helper_files=sorted(helper_names),historically_unknown_v2_directory_absent_at_observation=True)
 for d in roots:
  chosen=[p for p in d.rglob("*")if p.is_file()and selected(d,p)]
  initial["roots"].append(dict(path=str(d),files=len(chosen),bytes=sum(p.stat().st_size for p in chosen),nonordinary=[]))
 dump(inventory,initial);assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>8*1024**3
 files=[]
 for prefix,d in[(p.name,p)for p in roots]+[("control-evidence",controlroot)]:
  assert not d.is_symlink()
  for p in sorted(d.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   if d!=controlroot and not selected(d,p):continue
   row=inspect(p);files.append(dict(archive_name=prefix+"/"+p.relative_to(d).as_posix(),path=str(p),**row))
 assert len({r["archive_name"]for r in files})==len(files)
 for original in initial["roots"]:
  rows=[r for r in files if Path(r["path"]).is_relative_to(Path(original["path"]))and selected(Path(original["path"]),Path(r["path"]))]
  # The shared helper root intentionally selects only its six direct files.
  assert len(rows)==original["files"]and sum(r["bytes"]for r in rows)==original["bytes"]and not original["nonordinary"]
 manifest=dict(schema="heptatorch.common2019.index866.complete-raw-source-archive.v2",
 source_commit="a82279042632e9a17fcccdab11249fb26d2c5db1",source_sha256=driver["source_sha256"],native_sha256=driver["native_sha256"],
 roots=[str(p)for p in roots],files=files,total_files=len(files),total_bytes=sum(r["bytes"]for r in files),
 original_cases=866,native_sessions=869,frames=17153,assertions=64271,Owner_snapshots=5759,mapping_snapshots=26,
 original_v1_failed_unknown_opcode_controls_retained=True,original_v2_unobserved_launch_fence_retained=True,
 original_v2_historical_execution_outcome="unknown",original_v2_request_not_reexecuted=True,
 complete_original866_native_and_pure_pass=True,complete_Tensor_and_Saved_role_offset_scan_pass=True,
 original_reference_300_second_budget_unchanged=True,original_eleven_installation_predicates_unchanged=True,
 selected_roots=initial,external_private_reference_files_not_duplicated=True,
 all17482_private_files_and_all12567_installed_snapshot_files_byte_verified_by_original_gate=True,
 full_pytorch_rewrite_complete=False)
 source_prefix=str(roots[3]/"repository")+"/"
 source_files={r["path"][len(source_prefix):]:r for r in files if r["path"].startswith(source_prefix)}
 stage_path=roots[3]/"derivation.json";stage_fact=inspect(stage_path)
 assert stage_fact["sha256"]=="f574f848caab0981bf2e47422b44e2698072038e031175c1da24e570a270e715"
 stage=json.loads(stage_path.read_bytes());assert stage["source_files"]==len(stage["files"])==502
 assert set(source_files)==set(stage["files"])
 for name,wanted in stage["files"].items():assert {k:source_files[name][k]for k in("bytes","sha256","mode")}==wanted,name
 census=json.loads((roots[7]/"report.json").read_bytes())
 assert census["status"]=="PASS_EXACT_ORIGINAL502_SOURCE_BINDING_AND_ARCHIVE_INVENTORY"
 assert census["original_source_files"]==stage["files"]and census["source_files"]==502 and census["nonbuild_files"]==499
 assert not census["retired_output_directory_exists"]and census["historical_unknown_not_reclassified"]
 assert set(census["bound_inputs_under_build"])=={"build/pytorch-install.json","build/pytorch-reference-support-install.json","build/pytorch-reference-wheel.whl"}
 excluded=roots[3]/"repository/build/pytorch-reference-installed"
 assert inspect(roots[4]/"report.json")["sha256"]=="6f882bf1beb4f1c1ac2d6460b9a5c0bc5b757bb961aa9e846924985c87e9a280"
 assert inspect(roots[4]/"snapshot-files.json")["sha256"]=="df1b28b2719449693137d67977619cd7b8f13fac8f250f6b12285cdac2c9d675"
 installed=json.loads((roots[4]/"snapshot-files.json").read_bytes())
 excluded_names={p.relative_to(excluded).as_posix()for p in excluded.rglob("*")if p.is_file()}
 assert len(installed)==len(excluded_names)==12567 and excluded_names==set(installed)
 for name,wanted in installed.items():
  p=excluded/name;s=p.lstat()
  assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
  assert s.st_size==wanted["bytes"]and stat.S_IMODE(s.st_mode)==wanted["mode"]
 manifest["exact_original502_source_population_verified"]=True
 manifest["original_bound_build_inputs_retained"]=census["bound_inputs_under_build"]
 manifest["source_stage_identity"]=stage_fact;manifest["duplicated_installed_snapshot_members_excluded"]=12567
 manifest["Saved_domain"]=dict(owner_observations=5759,tensor_rows=8247,saved_rows=18,weak_rows=18,maximum_Tensor_byte_offset=16,maximum_Saved_byte_offset=0)
 manifest["whole_original_saved_helper_and_reader_included"]=True
 manifest["prior_archive_launch_unknown_retained_and_future_original_execution_fenced"]=True
 upstream=(controlroot/"upstream-signbit-archive.py").read_text()
 current=Path(__file__).read_text()if "__file__"in globals()else sys.argv[1]
 definitions=upstream[upstream.index("def sha(raw):"):upstream.index('report=dict(status="RUNNING"')]
 suffix=upstream[upstream.index(' dump(root/"manifest.json",manifest);mr='):]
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
