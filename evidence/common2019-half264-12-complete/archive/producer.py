import os,sys,json,stat,hashlib,tarfile,io,lzma,traceback,ast,importlib.util
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
root=Path("/home/qian-qi/heptatorch-1b03-half264-12-archive-v1");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);raw=sys.stdin.buffer.read();(root/"controls-input.json").write_bytes(raw)
controls=json.loads(raw);controlroot=root/"controls";controlroot.mkdir()
for name,text in controls.items():
 p=controlroot/name;assert not Path(name).is_absolute()and".."not in Path(name).parts;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text)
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
report=dict(status="RUNNING",original_groups=2,original_cases=276,native_sessions=284,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
try:
 ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1");REPO=ROOT/"repository";REFERENCE=ROOT/"shared-reference"
 BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
 RUN264=Path("/home/qian-qi/heptatorch-1b03-half_logical264-current2019-run-v2")
 RUN12=Path("/home/qian-qi/heptatorch-1b03-half_transactions12-current2019-run-v3")
 SUP264=Path("/home/qian-qi/heptatorch-1b03-half264-offset-supplement-v2")
 SUP12=Path("/home/qian-qi/heptatorch-1b03-half12-offset-supplement-v2")
 SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6";IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
 BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
 bound=[]
 for group,d,s,driver_sha,supp_sha,cases,sessions,frames,checks,owners,packets,allocs,maps,budget,tensors,unique in(
  ("half_logical264",RUN264,SUP264,"800b6114668937e38c762d50bb5dfba51c59ce7a85041c02f568ccabf90c82ab","94757383fbaa39a2f99cda3332c2952df33ab09099b30e3ca0bd717f15b557e9",264,272,5484,23260,1964,52,6,0,1200,2526,1014),
  ("half_transactions12",RUN12,SUP12,"ff457b29ddc91c2b06c0b33faef1b5e2c13fc1307ba150553917819cf25aaf18","cbac422f357ac7893bb73880c2d30a6ae1baa43603ddd25a1b1e26a4bd429e91",12,12,180,666,72,0,0,12,600,72,42)):
  assert inspect(d/"driver-report.json")["sha256"]==driver_sha and inspect(s/"report.json")["sha256"]==supp_sha
  driver=json.loads((d/"driver-report.json").read_bytes());supplement=json.loads((s/"report.json").read_bytes());gate=driver["gate"]
  assert driver["status"]=="PASS_COMPLETE_ORIGINAL_"+group.upper()+"_COMMON2019"and not driver["failures"]
  assert tuple(gate[k]for k in("cases","native_sessions","frames","assertions","owner_snapshots","additional_packet_controls","additional_allocation_recoveries","mapping_snapshots"))==(cases,sessions,frames,checks,owners,packets,allocs,maps)
  assert gate["physical_replay"]and not gate["native_executed_by_qualifier"]and not gate["Torch_executed_by_qualifier"]and gate["reference_sha256"]=="891a2081ffe8df31eb016f51d9a57ffd1d7c588fb61173e2922f080aa33bfc33"
  assert driver["original_suite_timeout_seconds"]==driver["actual_suite_timeout_seconds"]==driver["executions"][group]["timeout_seconds"]==budget and driver["executions"][group]["elapsed_seconds"]<budget
  receipt=driver["executions"][group];assert receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"]
  assert json.loads((d/(group+"-execution")/"runner.json").read_bytes())==receipt
  for ch in("stdout","stderr"):
   b=(d/(group+"-execution")/("runner."+ch)).read_bytes();assert len(b)==receipt[ch+"_bytes"]and sha(b)==receipt[ch+"_sha256"]
  assert driver["all117_build_artifacts_and_all_original_ancestry_unchanged"]and driver["all375_reference_member_bytes_modes_and_physical_identities_unchanged"]and driver["full_original_shared_reference_reader_before_and_after"]
  assert driver["source_before"]==driver["source_after"]and driver["source_files"]==518 and driver["shared_reference_members"]==375
  assert driver["original_actual_Torch_reference_reused_unchanged"]and not driver["reference_executed_now"]and not driver["private_prefix_accessed"]and not driver["runtime_qualification_transferred"]
  assert not any(driver[k]for k in("invalid_opcode_inputs_modified","numerical_expectations_modified","original_Owner_predicates_modified","original_packet_controls_modified","historical_refusal12_rewritten","new_complete_Owner_verifier_claimed"))
  assert driver["source_sha256"]==SOURCE and driver["native_sha256"]==IMAGE and driver["build_sha256"]==BUILD_SHA and(driver["functions"],driver["units"])==(2019,37)
  expected_supp="PASS_COMPLETE_ORIGINAL_HALF"+("264"if cases==264 else"12")+"_REPLAY_AND_ADDITIONAL_FINITE_OFFSET_DOMAIN"
  assert supplement["status"]==expected_supp and supplement["original_qualification"]==gate and supplement["owner_observations"]==owners and supplement["unique_owner_files"]==unique
  assert supplement["Tensor_rows"]==tensors and supplement["Saved_rows"]==supplement["Weak_rows_observed_only"]==0 and supplement["max_offsets"]==dict(Tensor=0,Saved=0)
  assert all(supplement[k]for k in("all117_build_artifacts_and_all_ancestry_unchanged","all375_original_reference_members_bytes_modes_physical_identities_unchanged","all518_original_source_files_unchanged","full_original_shared_reference_reader_before_and_after","original_complete_physical_replay_reexecuted","all_original_owner_bytes_and_observation_order_consumed","original_gate_unchanged"))
  assert not any(supplement[k]for k in("Torch_executed","native_executed","new_complete_owner_verifier_claimed","other_domains_runtime_qualification_transferred"))
  assert (d/"build-before.json").read_bytes()==(d/"build-after.json").read_bytes()
  assert (s/"build-before.json").read_bytes()==(s/"build-after.json").read_bytes()
  bound.append(dict(group=group,driver=driver,supplement=supplement,driver_sha256=driver_sha,supplement_sha256=supp_sha))
 stage_raw=(ROOT/"derivation.json").read_bytes();assert sha(stage_raw)=="cd23bab6111cf3595c1609cd26bfbac03eacc5b5350ffe4b9e82ef5d5104ce6d";stage=json.loads(stage_raw)
 assert stage["source_files"]==len(stage["files"])==518
 original=(RUN264/"driver.py").read_bytes();assert sha(original)=="d6657ebb336f4ad016278ae0278a4742f5886bfe5df9ec1e31432d9e3f9542f2"
 names={"sha","read","pin","load","census","sources"};nodes=[n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)and n.name in names];assert{n.name for n in nodes}==names
 scope=dict(ast=ast,hashlib=hashlib,json=json,stat=stat,sys=sys,importlib=importlib,Path=Path,ROOT=ROOT,REPO=REPO,BUILD=BUILD,stage=stage,stage_raw=stage_raw,SOURCE_SHA=SOURCE)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<whole-original-half-source-and-reference-census>","exec"),scope)
 source_proof=scope["sources"]();assert all(x["driver"]["source_before"]==source_proof for x in bound)
 reference_raw=scope["read"](ROOT/"shared-reference-files.json",stage["shared_reference_files"]["sha256"]);reference_expected=json.loads(reference_raw);assert len(reference_expected)==375
 reference_actual=scope["census"](REFERENCE,reference_expected)
 for d in(RUN264,RUN12,SUP264,SUP12):
  assert reference_actual==json.loads((d/"reference-before-inventory.json").read_bytes())==json.loads((d/"reference-after-inventory.json").read_bytes())
  assert (d/"reference-before-inputs.json").read_bytes()==(d/"reference-after-inputs.json").read_bytes()
 profile=scope["load"](REPO/"tools/current_runtime/qualification.py","half_cohort_archive_complete_build")
 assert profile.SOURCE==SOURCE and profile.IMAGE==IMAGE
 _,fresh_binding=profile.complete_binding(BUILD,scope["read"],BUILD_SHA)
 assert all(fresh_binding==json.loads((d/"build-after.json").read_bytes())for d in(RUN264,RUN12,SUP264,SUP12))
 dump(controlroot/"fresh-full117-and-ancestry-binding.json",fresh_binding)
 dump(controlroot/"fresh-source-binding.json",source_proof);dump(controlroot/"fresh-reference-census.json",reference_actual)
 job_specs=[
 ("preparation","1a27b50ddf0-10ced-1e6db",0),
 ("first264-failure","1a27b5acf3a-10ced-1e743",1),
 ("first12-failure","1a27b5ae4c9-10ced-1e744",1),
 ("execution-source-v2","1a27b60fa9e-10ced-1e77f",0),
 ("native264","1a27b613cf4-10ced-1e782",0),
 ("original600-timeout","1a27b616dfb-10ced-1e786",1),
 ("execution-source-v3","1a27b807fe2-10ced-1e84e",0),
 ("native12","1a27b810149-10ced-1e856",0),
 ("supplement264-source-v1","1a27b910803-10ced-1e8d2",0),
 ("supplement12-source-v1","1a27baff4c9-10ced-1e97b",0),
 ("supplement264-failure","1a27bada007-10ced-1e969",1),
 ("supplement12-failure","1a27bb1bd24-10ced-1e989",1),
 ("supplement-source-repair","1a27bbd3db6-10ced-1e9ed",0),
 ("supplement264","1a27bbdd369-10ced-1e9f4",0),
 ("supplement12","1a27bbddd5f-10ced-1e9f5",0),
 ("archive-inventory","1a27bc502d3-10ced-1ea32",0)]
 authority_names=("child.json","exit.json","exit.witness.json","launch.json","owner-intent.json","request.json","started.json","stderr.log","stdout.log")
 jobs=[]
 for label,job,expected_exit in job_specs:
  original_dir=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job;dest=controlroot/"actual-H"/label;dest.mkdir(parents=True)
  copied={}
  for name in authority_names:
   b=scope["read"](original_dir/name);(dest/name).open("xb").write(b);assert(dest/name).read_bytes()==b;copied[name]=dict(bytes=len(b),sha256=sha(b))
  request=json.loads((dest/"request.json").read_bytes());exit_raw=(dest/"exit.json").read_bytes();ex=json.loads(exit_raw);witness=json.loads((dest/"exit.witness.json").read_bytes())
  assert request["job_id"]==ex["job_id"]==witness["job_id"]==job and request["launch_nonce"]==ex["launch_nonce"]==witness["launch_nonce"]
  assert witness["exit_sha256"]==sha(exit_raw)and ex["exit_code"]==expected_exit and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]
  for ch in("stdout","stderr"):
   n=copied[ch+".log"]["bytes"];assert ex["log_bytes"][ch]==dict(seen=n,stored=n)and ex["log_synced"][ch]and not ex["log_truncated"][ch]
  if label in("native264","native12","supplement264","supplement12"):
   ext=json.loads((controlroot/(label+"-external-status.json")).read_bytes())
   assert ext["job_id"]==job and ext["state"]=="succeeded"and ext["exit_code"]==0 and ext["output_complete"]and ext["output_durable"]and ext["terminal_publication_confirmed"]and ext["launch_nonce"]==ex["launch_nonce"]
   assert ext["log_bytes"]==ex["log_bytes"]and not ext["timed_out"]and not ex["timed_out"]
  jobs.append(dict(label=label,job_id=job,actual_exit_code=expected_exit,files=copied,original_failed_result_preserved=expected_exit!=0))
 dump(controlroot/"all16-durable-process-authorities.json",jobs)
 old_timeout=Path("/home/qian-qi/heptatorch-1b03-half_transactions12-current2019-run-v2/driver-report.json")
 assert inspect(old_timeout)["sha256"]=="48bcb45b47919268b737d468f87fc86fcae825c1c7c0856d0c1e27745df4544f"
 old=json.loads(old_timeout.read_bytes());assert old["status"]=="FAIL"and old["executions"]["half_transactions12"]["timeout_seconds"]==600 and old["executions"]["half_transactions12"]["exit_code"]==-9
 assert bound[1]["driver"]["executions"]["half_transactions12"]["timeout_seconds"]==600
 for group,expected in(("264","8ee9f8666ed1c1dcdc8e6487f7836d8e80543dce5ddb5fbf7d1ac77cb03389d6"),("12","48de1631e9cd3a0590ed95d7cd476ab4e9d2a0cf4c486eb3564aada7b662888e")):
  p=Path("/home/qian-qi/heptatorch-1b03-half"+group+"-offset-supplement-v1/report.json");assert inspect(p)["sha256"]==expected and json.loads(p.read_bytes())["status"]=="FAIL_RETAINED"
 names=[
 "heptatorch-1b03-half264-12-current2019-src-v1",
 "heptatorch-1b03-half_logical264-current2019-run-v1","heptatorch-1b03-half_logical264-current2019-run-v2",
 "heptatorch-1b03-half_transactions12-current2019-run-v1","heptatorch-1b03-half_transactions12-current2019-run-v2","heptatorch-1b03-half_transactions12-current2019-run-v3",
 "heptatorch-1b03-half264-12-execution-source-v1","heptatorch-1b03-half264-12-execution-source-v2","heptatorch-1b03-half12-execution-source-v3",
 "heptatorch-1b03-half264-finite-offset-source-v1","heptatorch-1b03-half264-finite-offset-source-v2",
 "heptatorch-1b03-half12-finite-offset-source-v1","heptatorch-1b03-half12-finite-offset-source-v2",
 "heptatorch-1b03-half264-12-finite-offset-repair-v2",
 "heptatorch-1b03-half264-offset-supplement-v1","heptatorch-1b03-half12-offset-supplement-v1",
 "heptatorch-1b03-half264-offset-supplement-v2","heptatorch-1b03-half12-offset-supplement-v2",
 "heptatorch-1b03-half264-12-archive-inventory-v1"]
 roots=[Path("/home/qian-qi")/n for n in names]+[BUILD]
 assert len(roots)==len(set(roots))==20 and not(REPO/"build/pytorch-reference-installed").exists()
 inventory=root/"selected-roots.json";initial=dict(roots=[],excluded_prefixes={},source_bound_files=518,shared_reference_members=375,shared_reference_kept_complete_once=True,duplicate_installed_snapshot_not_present_in_half_stage=True,all_source_build_inputs_including_official_wheel_retained=True)
 for d in roots:
  assert d.is_dir()and not d.is_symlink();chosen=[p for p in d.rglob("*")if p.is_file()]
  initial["roots"].append(dict(path=str(d),files=len(chosen),bytes=sum(p.stat().st_size for p in chosen)))
 dump(inventory,initial);assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>8*1024**3
 files=[]
 for prefix,d in[(p.name,p)for p in roots]+[("control-evidence",controlroot)]:
  for p in sorted(d.rglob("*")):
   if p.is_dir():assert not p.is_symlink();continue
   files.append(dict(archive_name=prefix+"/"+p.relative_to(d).as_posix(),path=str(p),**inspect(p)))
 assert len({r["archive_name"]for r in files})==len(files)
 for original in initial["roots"]:
  d=Path(original["path"]);rows=[r for r in files if Path(r["path"]).is_relative_to(d)]
  assert len(rows)==original["files"]and sum(r["bytes"]for r in rows)==original["bytes"]
 source_prefix=str(REPO)+"/";source_files={r["path"][len(source_prefix):]:r for r in files if r["path"].startswith(source_prefix)}
 assert set(stage["files"])<=set(source_files)
 for name,wanted in stage["files"].items():assert{k:source_files[name][k]for k in("bytes","sha256","mode")}==wanted,name
 assert len(stage["files"])==518 and len([r for r in files if Path(r["path"]).is_relative_to(REFERENCE)])==375
 native_rows=[r for r in files if Path(r["path"]).is_relative_to(BUILD)];assert len(native_rows)==119
 build_inputs={name:stage["files"][name]for name in stage["files"]if name.startswith("build/")}
 assert set(build_inputs)=={"build/pytorch-install.json","build/pytorch-reference-support-install.json","build/pytorch-reference-wheel.whl"}
 assert build_inputs["build/pytorch-reference-wheel.whl"]["bytes"]==209530490 and build_inputs["build/pytorch-reference-wheel.whl"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
 manifest=dict(schema="heptatorch.common2019.half264-12.complete-original-raw-source-archive.v1",source_commit="7461980d427b898bdcfb0d9322e96a2adc4617db",source_sha256=SOURCE,native_sha256=IMAGE,
 roots=[str(p)for p in roots],files=files,total_files=len(files),total_bytes=sum(r["bytes"]for r in files),original_groups=2,original_cases=276,native_sessions=284,frames=5664,assertions=23926,Owner_snapshots=2036,
 per_group=[dict(group=x["group"],gate=x["driver"]["gate"],driver_sha256=x["driver_sha256"],supplement_sha256=x["supplement_sha256"],original_suite_budget=x["driver"]["original_suite_timeout_seconds"],actual_whole_entry_elapsed=x["driver"]["executions"][x["group"]]["elapsed_seconds"],supplement=x["supplement"])for x in bound],
 complete_original_native_and_all_original_pure_predicates_pass=True,complete_additional_finite_offset_facts_pass=True,
 original_reference_reused_unchanged=True,reference_source_commit="ac2713b2333a71e4dd9796b38e3f648d76326714",reference_sha256="891a2081ffe8df31eb016f51d9a57ffd1d7c588fb61173e2922f080aa33bfc33",reference_members=375,reference_reexecuted=False,private_prefix_accessed=False,
 exact_original518_source_population_verified=True,additional_source_files_retained=sorted(set(source_files)-set(stage["files"])),original_bound_build_inputs_retained=build_inputs,
 original_source_binding_reexecuted=source_proof,current_full117_and_all_ancestor_binding_reexecuted_before_archive=True,
 actual_native_files_retained=119,original_current_build_bound_files=117,all16_durable_H_authorities_and_complete_streams_retained=True,
 old_original600_second_failure_retained=True,resource_change=dict(transaction12_CPU_percent=[100,200],transaction12_nice=[5,0],memory_bytes=2147483648,original_whole_entry600_unchanged=True,whole_native_and_pure_reexecuted=True),
 both_old_supplement_NameError_failures_retained=True,all_original_Owner_and_numerical_predicates_unchanged=True,
 additional_finite_domain_only=True,new_complete_Owner_verifier_claimed=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
 upstream=(controlroot/"upstream-signbit-archive.py").read_text()
 current=sys.argv[1];definitions=upstream[upstream.index("def sha(raw):"):upstream.index('report=dict(status="RUNNING"')]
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
