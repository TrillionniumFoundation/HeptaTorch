import os,sys,json,stat,hashlib,tarfile,io,lzma,traceback,ast,importlib.util
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
root=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-archive-v1");root.mkdir(exist_ok=False);os.umask(0o077)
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
report=dict(status="RUNNING",original_cases=280,native_sessions=280,full_pytorch_rewrite_complete=False)
try:
 inventory=root/"selected-roots.json"
 ROOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-src-v1");REPO=ROOT/"repository"
 RUN=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-run-v1")
 SNAPSHOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-installed-snapshot-v1")
 SUPPLEMENT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-offset-supplement-v2")
 BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
 ROLE=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1")
 ORIGIN=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3")
 roots=[RUN,ROOT,SNAPSHOT,SUPPLEMENT,BUILD,ROLE,ORIGIN]
 role_names={"historical800.hepta","source-role-contract.json","repository/tests/common2019_saved_domain_v1/offsets.py"}
 def selected(d,p):
  rel=p.relative_to(d)
  if d==ROOT and rel.parts[:3]==("repository","build","pytorch-reference-installed"):return False
  if d==ROLE:return rel.as_posix()in role_names
  if d==ORIGIN:return rel.as_posix()=="private-installation-manifest.json"
  return True
 driver_path=RUN/"driver-report.json";supplement_path=SUPPLEMENT/"report.json"
 assert inspect(driver_path)["sha256"]=="e62df7d5b3f785fc0f128747130c7ba88894f9dd1ae2d1b712e67f5b3b7b2bce"
 assert inspect(supplement_path)["sha256"]=="9601b25cfa82f03573ce835cd2f05d6ae4809a0841ee28c9de9e739b6c15ea92"
 driver=json.loads(driver_path.read_bytes());supplement=json.loads(supplement_path.read_bytes())
 assert driver["status"]=="PASS_COMPLETE_ORIGINAL_BF16COPY280_COMMON2019"and not driver["failures"]
 assert driver["original_cases"]==driver["required_native_sessions"]==driver["gate"]["cases"]==driver["gate"]["native_sessions"]==280
 assert (driver["gate"]["frames"],driver["gate"]["assertions"],driver["gate"]["owner_snapshots"],driver["gate"]["bitwise_elements"])==(6088,23096,1960,1312796)
 assert driver["executions"]["bf16copy280"]["timeout_seconds"]==1200 and driver["executions"]["bf16copy280"]["elapsed_seconds"]<1200
 assert driver["original_300_second_reference_budget_unchanged"]and driver["all17482_private_file_bytes_modes_physical_identities_unchanged"]and driver["all12567_installed_snapshot_files_unchanged"]
 assert driver["all117_build_artifacts_and_all_source_ancestry_unchanged"]and driver["source_before"]==driver["source_after"]
 assert supplement["status"]=="PASS_COMPLETE_ORIGINAL_BF16_REPLAY_AND_ADDITIONAL_FINITE_OFFSET_DOMAIN"
 assert supplement["original_qualification"]==driver["gate"]and supplement["owner_observations"]==1960 and supplement["unique_owner_files"]==1120
 assert supplement["Tensor_rows"]==3040 and supplement["Saved_rows"]==supplement["Weak_rows_observed_only"]==0
 assert supplement["max_offsets"]==dict(Tensor=8,Saved=0)and not supplement["new_complete_owner_verifier_claimed"]
 assert supplement["all117_build_artifacts_and_all_ancestry_unchanged"]and supplement["all507_original_source_files_unchanged"]
 assert inspect(SUPPLEMENT/"producer.py")["sha256"]=="e66c6af26ff9b7b6d2a7380882251bf75e8a76a2919297932b655de21daddd59"
 for label,job,output_bytes in(("native","1a27b0dad38-10ced-1e4c8",1087),("supplement","1a27b6a333e-10ced-1e7cf",295)):
  proof=json.loads((controlroot/(label+"-external-status.json")).read_bytes())
  assert proof["job_id"]==job and proof["state"]=="succeeded"and proof["exit_code"]==0 and proof["output_complete"]and proof["output_durable"]and proof["terminal_publication_confirmed"]and not proof["timed_out"]and not proof["cancelled"]
  a=controlroot/(label+"-authority")
  request=json.loads((a/"request.json").read_bytes());exit_raw=(a/"exit.json").read_bytes();exit_proof=json.loads(exit_raw);witness=json.loads((a/"exit.witness.json").read_bytes())
  assert request["job_id"]==exit_proof["job_id"]==witness["job_id"]==job and request["launch_nonce"]==exit_proof["launch_nonce"]==witness["launch_nonce"]==proof["launch_nonce"]
  assert witness["exit_sha256"]==sha(exit_raw)and exit_proof["exit_code"]==0 and exit_proof["output_complete"]and exit_proof["output_durable"]and not exit_proof["timed_out"]and not exit_proof["cancelled"]
  for channel,n in(("stdout",output_bytes),("stderr",0)):
   data=(a/(channel+".log")).read_bytes()
   assert len(data)==n and proof["log_bytes"][channel]==exit_proof["log_bytes"][channel]==dict(seen=n,stored=n)
   assert proof["log_synced"][channel]and exit_proof["log_synced"][channel]and not proof["log_truncated"][channel]and not exit_proof["log_truncated"][channel]
 assert inspect(ROLE/"repository/tests/common2019_saved_domain_v1/offsets.py")["sha256"]=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
 assert inspect(ROLE/"historical800.hepta")["sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
 assert inspect(ROLE/"source-role-contract.json")["sha256"]=="f1dba5b22cbb15b092588edc60d56d4904638618d2caa59d33a0f9e5c225a71a"
 assert inspect(ORIGIN/"private-installation-manifest.json")["sha256"]=="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
 stage_path=ROOT/"derivation.json";stage_fact=inspect(stage_path)
 assert stage_fact["sha256"]=="c32873f7876a0f0c163fab1caf438274a69d36bc5f8c3a6392b03edc664582b5"
 stage_raw=stage_path.read_bytes();stage=json.loads(stage_raw);assert stage["source_files"]==len(stage["files"])==507
 original_driver=(RUN/"driver.py").read_bytes();assert sha(original_driver)=="19f8024a056d7e4663aaf623f4ae8e4ae79911d743835ffca5a18812e1b8eef2"
 names={"sha","read","pin","load","sources"}
 nodes=[n for n in ast.parse(original_driver).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
 scope=dict(ast=ast,hashlib=hashlib,json=json,stat=stat,sys=sys,importlib=importlib,Path=Path,ROOT=ROOT,REPO=REPO,BUILD=BUILD,stage=stage,stage_raw=stage_raw)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<unchanged-original-bf16-source-binding-only>","exec"),scope)
 scope["profile"]=scope["load"](REPO/"tools/current_runtime/qualification.py","bf16_archive_current2019_profile")
 source_proof=scope["sources"]();assert source_proof==driver["source_before"]==driver["source_after"]
 initial=dict(roots=[],excluded_prefixes={"source":"repository/build/pytorch-reference-installed"},
 exclusion_reason="Only the12567 duplicate installed-library copies are omitted. All507 original bound source inputs, including the209530490-byte fixed official wheel and both installation reports, are retained. The complete original gate verified every installed byte and mode before and after; full snapshot inventories and installation provenance remain.",
 selected_source_role_files=sorted(role_names),selected_original_private_metadata=["private-installation-manifest.json"])
 for d in roots:
  assert d.is_dir()and not d.is_symlink()
  chosen=[p for p in d.rglob("*")if p.is_file()and selected(d,p)]
  initial["roots"].append(dict(path=str(d),files=len(chosen),bytes=sum(p.stat().st_size for p in chosen),nonordinary=[]))
 dump(inventory,initial);assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>8*1024**3
 files=[]
 for prefix,d in[(p.name,p)for p in roots]+[("control-evidence",controlroot)]:
  for p in sorted(d.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   if d!=controlroot and not selected(d,p):continue
   files.append(dict(archive_name=prefix+"/"+p.relative_to(d).as_posix(),path=str(p),**inspect(p)))
 assert len({r["archive_name"]for r in files})==len(files)
 for original in initial["roots"]:
  d=Path(original["path"]);rows=[r for r in files if Path(r["path"]).is_relative_to(d)and selected(d,Path(r["path"]))]
  assert len(rows)==original["files"]and sum(r["bytes"]for r in rows)==original["bytes"]
 source_prefix=str(REPO)+"/";source_files={r["path"][len(source_prefix):]:r for r in files if r["path"].startswith(source_prefix)}
 missing=set(stage["files"])-set(source_files);extras=set(source_files)-set(stage["files"])
 assert not missing,sorted(missing)
 for name,wanted in stage["files"].items():assert {k:source_files[name][k]for k in("bytes","sha256","mode")}==wanted,name
 bound_build_inputs={name:stage["files"][name]for name in stage["files"]if name.startswith("build/")}
 assert set(bound_build_inputs)=={"build/pytorch-install.json","build/pytorch-reference-support-install.json","build/pytorch-reference-wheel.whl"}
 assert bound_build_inputs["build/pytorch-reference-wheel.whl"]["bytes"]==209530490 and bound_build_inputs["build/pytorch-reference-wheel.whl"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
 assert inspect(SNAPSHOT/"report.json")["sha256"]=="d465361348805847d906e83b7f4a699a8cfe8a0c264731d5c89e4a561620ef79"
 assert inspect(SNAPSHOT/"snapshot-files.json")["sha256"]=="6833ea7290359c10c999b35c014112021c186c61925e32c27e93fe6d7b60be7b"
 installed=json.loads((SNAPSHOT/"snapshot-files.json").read_bytes());excluded=REPO/"build/pytorch-reference-installed"
 excluded_names={p.relative_to(excluded).as_posix()for p in excluded.rglob("*")if p.is_file()}
 assert len(installed)==len(excluded_names)==12567 and excluded_names==set(installed)
 for name,wanted in installed.items():
  p=excluded/name;s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
  assert s.st_size==wanted["bytes"]and stat.S_IMODE(s.st_mode)==wanted["mode"]
 native_rows=[r for r in files if Path(r["path"]).is_relative_to(BUILD)]
 assert len(native_rows)==119
 manifest=dict(schema="heptatorch.common2019.bf16copy280.complete-raw-source-archive.v1",
 source_commit="b8fd2ad98508dd19607480ec4042317fccbc7948",source_sha256=driver["source_sha256"],native_sha256=driver["native_sha256"],
 roots=[str(p)for p in roots],files=files,total_files=len(files),total_bytes=sum(r["bytes"]for r in files),
 original_cases=280,native_sessions=280,frames=6088,assertions=23096,Owner_snapshots=1960,bitwise_elements=1312796,
 complete_original280_native_and_all_original_pure_predicates_pass=True,complete_additional_finite_offset_facts_pass=True,
 original_reference_300_second_budget_unchanged=True,original_whole_entry_1200_second_budget_unchanged=True,
 original_eleven_installation_predicates_unchanged=True,selected_roots=initial,external_private_reference_files_not_duplicated=True,
 all17482_private_files_and_all12567_installed_snapshot_files_byte_verified_by_original_gate=True,
 exact_original507_source_population_verified=True,additional_source_files_retained=sorted(extras),original_bound_build_inputs_retained=bound_build_inputs,
 source_stage_identity=stage_fact,original_source_binding=source_proof,duplicated_installed_snapshot_members_excluded=12567,
 actual_native_files_retained=119,original_current_build_bound_files=117,complete_ancestor_binding_records_retained=True,
 additional_finite_domain=dict(owner_observations=1960,tensor_rows=3040,saved_rows=0,weak_rows=0,maximum_Tensor_byte_offset=8,maximum_Saved_byte_offset=0,
 new_complete_Owner_verifier_claimed=False,original_complete_physical_replay_reexecuted=True),
 full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
 upstream=(controlroot/"upstream-signbit-archive.py").read_text()
 current=sys.argv[1]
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
