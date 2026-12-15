#!/usr/bin/env python3
"""Preserve the complete original F64 no-AD execution and explicit typed-control successor evidence."""
import argparse,hashlib,json,lzma,os,shutil,stat,subprocess,sys,traceback,types
from pathlib import Path
TASK=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1")
RUN=TASK/"typed-controls-run-v3"
ORIGINAL=Path("/data/heptatorch-1b03-originalf64view-run-v3")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b")
SOURCE=Path("/home/qian-qi/heptatorch-1b03-f64-typed-controls-src-v3/tests/common2019_f64_typed_controls_v3")
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
ARCHIVER_SHA="5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
VERIFIER_SHA="116ba858e9d463e43ff89b38426577ac717632e5efbb349d6cfdcc993240afd1"
GATE_SOURCES={
 "contract.py":"615e3e7ebf8cdcca62f6062ce870125fa3c8c1e24efe8b96bdffb93048713ab8",
 "reference.py":"a27e5a9be73e39657de25a135e6fb0994c292f4d58b01cc052ca85d3f15865dc",
 "reference_reader.py":"e467916745cd0ba2c8ea4ca9bb02ae081b75005e919839d4c8096958264a3537",
 "run.py":"097d3f924da7a0f255dd2ce075423cd10fd4fab522817ea111712ce887fb81e8"}
DATA_ROOTS=[
 "/data/heptatorch-1b03-f64-official-numpy-prepare-v2",
 "/data/heptatorch-1b03-f64-reference-official-numpy-target-v2",
 "/data/heptatorch-1b03-f64-reference-official-numpy-target-v3",
 "/data/heptatorch-1b03-f64-reference-official-numpy-v1",
 "/data/heptatorch-1b03-f64-reference-prewarm-retry-v3",
 "/data/heptatorch-1b03-f64-typed-controls-run-v1",
 "/data/heptatorch-1b03-f64-typed-controls-src-v1",
 "/data/heptatorch-1b03-f64-typed-controls-stage-v1",
 "/data/heptatorch-1b03-f64-typed-refusal-diagnostic-v1",
 "/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2",
 "/data/heptatorch-1b03-f64-view-common2019-src-v1",
 "/data/heptatorch-1b03-f64-view-reference-prepare-v1",
 "/data/heptatorch-1b03-f64-view-setup-v1",
 "/data/heptatorch-1b03-f64-view-source-admission-v1",
 "/data/heptatorch-1b03-f64-view-source-admission-v2",
 "/data/heptatorch-1b03-f64-view-source-admission-v3",
 "/data/heptatorch-1b03-f64-view-source-audit2019-v1",
 "/data/heptatorch-1b03-f64-view-source-audit2191-v1",
 "/data/heptatorch-1b03-f64-view-src-v1",
 "/data/heptatorch-1b03-f64-view-support-provenance-search-v1",
 "/data/heptatorch-1b03-originalf64view-run-v1",
 "/data/heptatorch-1b03-originalf64view-run-v2",
 "/data/heptatorch-1b03-originalf64view-run-v3"
]
ROOT_TASK_DIRS=["control-v2","current-unknown-opcode-diagnostic-v1","typed-controls-recovery-v2","typed-controls-recovery-v3","typed-controls-run-v2","typed-controls-run-v3","typed-controls-stage-v2","typed-controls-stage-v3","typed-fault-injection-probe-v1","typed-fault-injection-probe-v2","typed-fault-injection-probe-v3","typed-rollback-conv-route-v1","typed-rollback-diagnostic-v1","typed-rollback-public-f32-source-v1","typed-rollback-source-v1","typed-rollback-source125-v1"]
ROOT_SOURCE_DIRS=["heptatorch-1b03-f64-typed-controls-src-v2","heptatorch-1b03-f64-typed-controls-src-v3"]
def need(v,m):
 if not v:raise ValueError(m)
def identity(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode),"ordinary complete evidence file")
 h=hashlib.sha256();size=0
 with p.open("rb")as f:
  while b:=f.read(1024*1024):h.update(b);size+=len(b)
 z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(z)and size==a.st_size,"stable complete evidence bytes")
 return dict(bytes=size,sha256=h.hexdigest())
def load(p):return json.loads(Path(p).read_bytes())
def save(p,v):
 with Path(p).open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled evidence transport")
 process=TASK/"archive-process-v2";process.mkdir(exist_ok=False)
 control=TASK/"control-v2";report=dict(status="FAIL_F64_ARCHIVE_INCOMPLETE",qualification="transport-only",native_executed=False,numeric_PASS_transferred=False,full_pytorch_rewrite_complete=False);code=1
 try:
  need(identity(control/"archive_evidence.py")["sha256"]==ARCHIVER_SHA and identity(control/"verify_archive.py")["sha256"]==VERIFIER_SHA,"entire unchanged packer and physical archive verifier")
  authority=load(control/"typed-v3-authority.sdk.json");streams=load(control/"typed-v3-complete-streams.sdk.json")
  need(authority["job_id"]==streams["job_id"]=="1a27a237cfc-10ced-1d9a1" and authority["state"]=="succeeded" and authority["exit_code"]==0 and not authority["timed_out"] and not authority["cancelled"] and authority["output_complete"] and authority["output_durable"] and authority["terminal_publication_confirmed"] and authority["log_errors"]==dict(stdout=None,stderr=None),"actual authoritative completed successor process")
  for kind in ("stdout","stderr"):
   row=streams[kind];raw=bytes.fromhex(row["bytes_hex"])
   need(row["eof"] and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)==authority["log_bytes"][kind]["seen"]==authority["log_bytes"][kind]["stored"] and not authority["log_truncated"][kind] and authority["log_synced"][kind],"every complete actual H process stream")
  need(streams["stderr"]["size"]==0,"successful successor has no hidden stderr")
  summary=json.loads(bytes.fromhex(streams["stdout"]["bytes_hex"]))
  qualified=load(RUN/"report.json");physical=load(RUN/"complete1175-physical-replay.json")
  need(qualified["status"]=="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS" and summary["status"]==qualified["status"],"actual explicitly scoped complete F64 successor qualification")
  need(qualified["tensor_cases"]==1124 and qualified["physical_sessions"]==1175 and qualified["actual_Torch_acceptances"]==852 and qualified["actual_Torch_geometry_errors"]==272 and qualified["original_successful_sessions_reused"]==1174 and qualified["fresh_complete_successor_sessions"]==1 and qualified["new_reference_cases"]==2,"complete original population and exact reused/fresh split")
  need(qualified["original_protocol_controls"]==19 and qualified["unchanged_original_protocol_expectations"]==17 and qualified["explicit_typed_successor_dtypes"]==[5,6] and qualified["no_AD_only"] and qualified["rank_capacity"]==4,"exact two typed protocol successors and unchanged F64 scope")
  for name in ("native_executed","Torch_executed","original_failure_replayed","original1124_F64_inputs_unchanged","original1175_population_unchanged","complete_original1175_physical_replay","complete_current117_artifacts_and_ancestry_before_after_equal","complete_original_source_proof_before_after_equal","complete_private_before_after_equal","complete_producers_before_after_equal"):
   need(qualified[name] is True,"complete actual gate obligation: "+name)
  need(qualified["complete_private_files"]==17482 and not qualified["old_failure_relabelled"] and not qualified["whole_original1175_reexecuted"] and not qualified["original1124_reference_replaced"],"actual private census and original failure/reuse preserved")
  need((qualified["source_sha256"],qualified["native_sha256"],qualified["actual_build_sha256"])==(SOURCE_SHA,NATIVE_SHA,BUILD_SHA),"exact qualified current2019 subject")
  need(physical["status"]=="PASS_PHYSICAL_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS" and physical["native_sessions"]==1175 and physical["compatible_tensor_cases"]==1124 and physical["actual_Torch_acceptances"]==852 and physical["actual_Torch_geometry_errors"]==272 and physical["actual_allocation_refusals"]==physical["identical_request_recoveries"]==3 and physical["complete_raw_physical_replay"] and physical["all84_live_descriptor_words_checked"] and physical["all8_live_owner_table_inventories_checked"],"whole original physical reader result")
  for name in ("frames","checks","owner_reads","mapping_reads"):need(physical[name]==qualified[name],"entire physical/result denominator: "+name)
  for name in ("frames","checks","tensor_cases","physical_sessions"):need(summary[name]==qualified[name],"complete actual terminal summary: "+name)
  need(identity(ORIGINAL/"report.json")==dict(bytes=1381,sha256="2a4ad318d32c9efce108f23271d495151fc821f4409690f4311d1cbff7ff7ad4") and identity(ORIGINAL/"original/report.json")==dict(bytes=6736483,sha256="83f1c181c02821a1d1730712e10699021171e6b7c2a414375ad347c9fdee1749"),"complete unchanged original failed full1175 reports")
  old=load(ORIGINAL/"original/report.json")
  need(old["status"]=="FAIL" and old["failures"]==["packet-controls"] and len(old["results"])==1175 and sum(r["status"]=="PASS"for r in old["results"])==1174,"original refusal mismatch remains failed")
  enospc=Path("/data/heptatorch-1b03-f64-typed-controls-run-v1")
  need((enospc/"report.json").stat().st_size==(enospc/"retained-original-failed-session-replay.json").stat().st_size==0,"the real ENOSPC zero-byte reports remain unchanged")
  failure_authority=load(TASK/"typed-controls-recovery-v2/previous-v1-authority.sdk.json")
  need(failure_authority["job_id"]=="1a279df760d-10ced-1d80e" and failure_authority["exit_code"]==1 and failure_authority["state"]=="failed","failed typed v1 is not relabelled")
  earlier=load(TASK/"typed-controls-run-v2/report.json")
  need(earlier["status"]=="FAIL" and earlier["native_executed"] and earlier["Torch_executed"] and earlier["old_failure_relabelled"] is False,"earlier typed control actual error7 failure remains unchanged")
  need(identity(TASK/"typed-controls-run-v2/report.json")==dict(bytes=1278,sha256="77fcb47ee06dd5e7263c8e915138d6bbd2bfe1f97e8edaa2d9e7acbd2d819a9d"),"entire original typed-v2 failed report")
  relation=qualified["source_relation"]
  need(relation["original_invalid_opcode"]==125 and relation["current_invalid_opcode"]==65535 and relation["original_fault_injection_sites_remapped"]==2 and relation["all_original_protocol_expected_statuses_unchanged"] is True and relation["original_factory_fault_packet_complete_inverse"]["whole_body_inverse_exact"] is True,"whole two original fault injection inverses and unchanged error4/rollback predicates")
  for name,pin in GATE_SOURCES.items():need(identity(SOURCE/name)["sha256"]==pin,"complete frozen actual successor source: "+name)
  for name,pin in (("runtime.hepta",SOURCE_SHA),("heptatorch",NATIVE_SHA),("build.json",BUILD_SHA)):need(identity(BUILD/"native"/name)["sha256"]==pin,"complete selected native subject")
  for stem in ("complete-current2019","source-proof"):
   need(load(RUN/(stem+"-before.json"))==load(RUN/(stem+"-after.json")),"complete actual before/after build and source proof bytes")
  need(load(RUN/"private-before-reference.json")==load(RUN/"private-after-reference.json")==load(RUN/"private-after-all.json") and load(RUN/"producer-before.json")==load(RUN/"producer-after.json"),"complete actual private and producer observations")
  inputs=qualified["inputs"]
  def recheck():
   for spelling,pin in inputs.items():
    p=Path(spelling)
    need(p.is_absolute() and (spelling.startswith(("/data/heptatorch-1b03-","/home/qian-qi/heptatorch-1b03-"))or spelling=="/usr/bin/python3.12"),"explicit actual task input scope")
    need(identity(p)=={k:pin[k]for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==pin["mode"],"every bound qualified input remains exact")
  recheck();save(control/"complete-qualified-inputs.json",inputs)
  need({p.name for p in TASK.iterdir()}==set(ROOT_TASK_DIRS)|{process.name},"all and only every existing root evidence subtree included before packing")
  roots={"task":Path("/data"),"root-output":TASK,"root-source":TASK.parent,"selected-build":BUILD.parent,"bound":Path("/")}
  names=["task/"+Path(p).name for p in DATA_ROOTS]+["root-output/"+name for name in ROOT_TASK_DIRS]+["root-source/"+name for name in ROOT_SOURCE_DIRS]+["selected-build/"+BUILD.name]
  selected=[roots[n.split("/",1)[0]]/n.split("/",1)[1]for n in names]
  for spelling in sorted(inputs):
   p=Path(spelling)
   if not any(p==s or p.is_relative_to(s)for s in selected):names.append("bound"+spelling)
  file_count=payload=0
  for name in names:
   role,relative=name.split("/",1);p=roots[role]/relative
   need(p.exists()or p.is_symlink(),"every explicit current and failed evidence selection exists")
   for q in p.rglob("*")if p.is_dir()else[p]:
    if q.is_file()and not q.is_symlink():file_count+=1;payload+=q.stat().st_size
  free=shutil.disk_usage(TASK).free;minimum=3*payload+256*1024*1024
  need(free>=minimum,"complete tar, compression and full readback budget on actual root output filesystem")
  save(process/"preflight.json",dict(source_roots={k:str(v)for k,v in roots.items()},includes=names,physical_file_count=file_count,physical_payload_bytes=payload,free_bytes=free,minimum_free_bytes=minimum,output_filesystem=str(TASK)))
  packer=module(control/"archive_evidence.py","f64_complete_fixed_packer")
  manifest=packer.pack(TASK/"archive-v2",roots,names)
  need(manifest["missing_inputs"]==[],"all selected original, failed and successor evidence preserved")
  argv=[sys.executable,"-I","-S","-B",str(control/"verify_archive.py"),"--archive-directory",str(TASK/"archive-v2"),"--output",str(TASK/"archive-readback-v2.json")]
  save(process/"verify-request.json",dict(argv=argv))
  with(process/"verify.stdout").open("xb")as out,(process/"verify.stderr").open("xb")as err:
   child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
  save(process/"verify-receipt.json",dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout=identity(process/"verify.stdout"),stderr=identity(process/"verify.stderr")))
  need(child.returncode==0,"whole tar and all physical sources independently reread")
  archive=TASK/"archive-v2/native-evidence.tar";packed=TASK/"complete-originalf64view-sources-build-reference-and-raw-v2.tar.xz"
  with archive.open("rb")as source,packed.open("xb")as target:
   with lzma.LZMAFile(target,"w",preset=6)as compressed:shutil.copyfileobj(source,compressed,1024*1024)
  h=hashlib.sha256();count=0
  with lzma.open(packed,"rb")as f:
   while b:=f.read(1024*1024):h.update(b);count+=len(b)
  need(dict(bytes=count,sha256=h.hexdigest())==identity(archive),"every compressed archive byte decodes to the entire verified tar")
  recheck()
  report.update(status="PASS_COMPLETE_F64_NOAD_ARCHIVE_READBACK",actual_successor_qualification=qualified["status"],tensor_cases=1124,physical_sessions=1175,original_successful_sessions_reused=1174,fresh_complete_successor_sessions=1,new_reference_cases=2,actual_Torch_acceptances=852,actual_Torch_geometry_errors=272,actual_allocation_refusals=3,original_protocol_controls=19,unchanged_original_protocol_expectations=17,explicit_typed_successor_dtypes=[5,6],no_AD_only=True,rank_capacity=4,whole_original1175_reexecuted=False,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,actual_build_sha256=BUILD_SHA,frames=qualified["frames"],checks=qualified["checks"],uncompressed_archive=identity(archive),compressed_archive=identity(packed),archive_manifest=identity(TASK/"archive-v2/manifest.json"),complete_readback=identity(TASK/"archive-readback-v2.json"),all_selected_original_files_preserved=True,all_qualified_input_files_preserved=True,complete_qualified_input_count=len(inputs),all_prior_failures_preserved=True,all_original_data_paths_unchanged=True,full_project_status="HOLD")
  code=0
 except BaseException as error:report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 finally:save(TASK/"archive-report-v2.json",report)
 print(json.dumps(report,sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
