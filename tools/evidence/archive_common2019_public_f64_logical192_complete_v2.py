#!/usr/bin/env python3
"""Archive the complete original public-F64 logical192 execution and retained preparation failure."""
import argparse,hashlib,json,lzma,os,shutil,stat,subprocess,sys,traceback,types
from pathlib import Path
TASK=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1")
CONTROL=TASK/"control-v2"
RUN=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-run-v2")
SOURCE=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-src-v2")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b")
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
ARCHIVER_SHA="6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598"
VERIFIER_SHA="116ba858e9d463e43ff89b38426577ac717632e5efbb349d6cfdcc993240afd1"
QUALIFICATION_JOB="1a27aaec409-10ced-1e0df"
DIRECTORIES=(
 "heptatorch-1b03-public192-current2019-prepare-v1",
 "heptatorch-1b03-public192-current2019-prepare-v2",
 "heptatorch-1b03-public192-current2019-run-v2",
 "heptatorch-1b03-public192-current2019-src-v1",
 "heptatorch-1b03-public192-current2019-src-v2",
 "heptatorch-1b03-public192-current2019-stage-v1",
 "heptatorch-1b03-public192-current2019-stage-v2",
 "heptatorch-1b03-public192-source-audit-v1",
)
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode),"ordinary complete archive input")
 h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b);size+=len(b)
 z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(z)and size==a.st_size,"stable complete archive input bytes")
 return dict(bytes=size,sha256=h.hexdigest())
def load(path):return json.loads(Path(path).read_bytes())
def save(path,value):
 with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--qualification-sha256",required=True)
 args=parser.parse_args()
 process=TASK/"archive-process-v2";process.mkdir(exist_ok=False)
 report=dict(status="FAIL_COMPLETE_PUBLIC192_ARCHIVE",qualification="transport-only",native_executed=False,
             numeric_PASS_transferred=False,full_pytorch_rewrite_complete=False)
 exit_code=1
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"entire isolated assertion-enabled transport")
  need(identity(CONTROL/"archive_evidence.py")["sha256"]==ARCHIVER_SHA and identity(CONTROL/"verify_archive.py")["sha256"]==VERIFIER_SHA,"complete unchanged packer and every-byte physical archive reader")
  prior_status=load(CONTROL/"previous-archive-authority.sdk.json")
  prior_streams=load(CONTROL/"previous-archive-complete-streams.sdk.json")
  prior_launch=load(CONTROL/"previous-archive-launch.sdk.json")["job"]
  need(prior_status["job_id"]==prior_streams["job_id"]==prior_launch["id"]=="1a27ac58478-10ced-1e1e5"
       and prior_status["state"]=="cancelled" and prior_status["cancelled"] is True
       and prior_status["exit_code"]==-15 and not prior_status["timed_out"]
       and prior_status["output_complete"] and prior_status["output_durable"]
       and prior_status["terminal_publication_confirmed"] and prior_status["log_errors"]==dict(stdout=None,stderr=None),
       "exact controlled cancellation of prior quadratic archive, never relabelled successful")
  for channel in ("stdout","stderr"):
   row=prior_streams[channel]
   need(row["offset"]==row["next_offset"]==row["size"]==0 and row["eof"] and row["bytes_hex"]==""
        and prior_status["log_bytes"][channel]==dict(seen=0,stored=0)
        and prior_status["log_synced"][channel] and not prior_status["log_truncated"][channel],
        "all actual old zero-byte streams and both EOFs retained")
  need(identity(TASK/"control-v1/archive_public192_v1.py")["sha256"]=="14115e43089bcd007d0d07b6e706566fed347f1dd311109f7932b29c7e90d5c7",
       "entire previous archive source preserved unchanged")
  controls=load(TASK/"archive-optimization-v2/transport-selfcheck/report.json")
  need(controls["status"]=="PASS_ALL_ORIGINAL_TRANSPORT_ADMISSION_AND_BYTE_CONTROLS"
       and controls["controls"]==8 and controls["accepted"]==controls["rejected"]==4
       and not controls["HIA_native_executed"] and not controls["Torch_executed"],
       "all actual old/new transport byte and refusal controls")
  old_inputs=load(CONTROL/"previous-archive-inputs.json")
  def recheck_prior():
   found={}
   for relative in old_inputs["roots"]:
    p=TASK/relative
    for q in sorted(p.rglob("*"))if p.is_dir()else[p]:
     if q.is_file():found[str(q.relative_to(TASK))]=dict(identity(q),mode=stat.S_IMODE(q.stat().st_mode))
   need(found==old_inputs["files"],"all old archive source, state and partial bytes remain exact")
  recheck_prior()
  need(identity(RUN/"report.json")["sha256"]==args.qualification_sha256,"exact actually published original192 qualification")
  authority=load(CONTROL/"qualification-authority.sdk.json")
  streams=load(CONTROL/"qualification-complete-streams.sdk.json")
  launch=load(CONTROL/"qualification-launch.sdk.json")["job"]
  need(authority["job_id"]==streams["job_id"]==launch["id"]==QUALIFICATION_JOB and authority["state"]=="succeeded"
       and authority["exit_code"]==0 and authority["output_complete"] and authority["output_durable"]
       and authority["terminal_publication_confirmed"] and not authority["cancelled"] and not authority["timed_out"]
       and authority["log_errors"]==dict(stdout=None,stderr=None),"whole authoritative qualification completed successfully")
  expected_args=["-I","-S","-B",str(SOURCE/"tests/common2019_public_f64_logical192_v2/driver.py"),
   "--build-directory",str(BUILD/"native"),"--expected-build-sha256",BUILD_SHA,
   "--f64-view-reference","/data/heptatorch-1b03-originalf64view-run-v3/original/reference",
   "--f64-view-reference-execution","/data/heptatorch-1b03-originalf64view-run-v3/original/reference-execution",
   "--output",str(RUN)]
  need(launch["executable"]=="/usr/bin/python3.12" and launch["args"]==expected_args,"exact complete original192 actual process argv")
  for channel in ("stdout","stderr"):
   row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
   need(row["eof"] and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)
        ==authority["log_bytes"][channel]["seen"]==authority["log_bytes"][channel]["stored"]
        and not authority["log_truncated"][channel] and authority["log_synced"][channel],"every full actual qualification stream")
  need(streams["stderr"]["size"]==0,"successful qualification has no hidden error stream")
  terminal=json.loads(bytes.fromhex(streams["stdout"]["bytes_hex"]))
  qualified=load(RUN/"report.json")
  need(qualified["status"]==terminal["status"]=="PASS_COMPLETE_CURRENT2019_ORIGINAL_PUBLIC_F64_LOGICAL192","complete original group actually qualified")
  for key,expected in dict(tensor_cases=192,native_sessions=196,packet_controls=18,allocation_controls=2,
         native_boundary_controls=2,actual_original_Torch_observations=200,outside_native_scope_Torch_observations=6,
         retained_scope_refusals=1,explicit_original_view_successors=1,complete_current_native_artifacts=117).items():
   need(qualified[key]==expected,"entire original denominator: "+key)
  for key in ("native_executed","original192_numerical_predicates_unchanged","original196_session_population_unchanged",
     "original_inner900_outer1200_second_deadlines_unchanged","complete_current2019_and_recursive_source_ancestry_before_after",
     "complete_three_original_view_lifetime_companions_replayed","complete_original192_and196_physical_readback",
     "complete_producer_before_after_equal","all_inputs_unchanged","original_actual_Torch_reference_reused"):
   need(qualified[key] is True,"complete actual qualification obligation: "+key)
  need(qualified["Torch_executed"] is False and qualified["extra_f64_noAD1124_counted_as_this_original_group"] is False
       and qualified["full_pytorch_rewrite_complete"] is False and qualified["input_recheck_errors"]==[],
       "scope remains original192 with reused actual original reference and no borrowed1124 count")
  need((qualified["source_sha256"],qualified["native_sha256"],qualified["actual_build_sha256"])
       ==(SOURCE_SHA,IMAGE_SHA,BUILD_SHA),"exact selected current2019 subject")
  for name in ("tensor_cases","native_sessions","frames","assertions"):
   need(terminal[name]==qualified[name],"whole terminal/report equality: "+name)
  physical=load(RUN/"complete-original196-physical-readback.json")
  need(physical["cases"]==192 and physical["native_sessions"]==196 and physical["packet_controls"]==18
       and physical["allocation_controls"]==2 and physical["native_boundary_controls"]==2
       and physical["complete_original_reader_reapplied"] and physical["complete_raw_frames_reparsed"]
       and physical["full_owner_archives_rechecked"],"entire original196 physical readback")
  need(physical["frames"]==qualified["frames"] and physical["assertions"]==qualified["assertions"],"same complete physical denominators")
  need(load(RUN/"producer-before.json")==load(RUN/"producer-after.json"),"complete producer population unchanged")
  old=load(TASK.parent/DIRECTORIES[0]/"report.json")
  need(identity(TASK.parent/DIRECTORIES[0]/"report.json")==dict(bytes=2058,
       sha256="9d50aa676826698783fd33eabb027e13d90c5ed321d15e9959900f9cffcffc33")
       and old["status"]=="FAIL" and old["native192_executed"] is False
       and old["error"]=="actual complete reference argv and PID binding",
       "exact original preparation failure preserved and never counted as native")
  for name,pin in (("runtime.hepta",SOURCE_SHA),("heptatorch",IMAGE_SHA),("build.json",BUILD_SHA)):
   need(identity(BUILD/"native"/name)["sha256"]==pin,"exact complete current native input: "+name)
  inputs=qualified["inputs"]
  def recheck():
   for spelling,pin in inputs.items():
    p=Path(spelling)
    need(p.is_absolute() and (spelling.startswith(("/data/heptatorch-1b03-","/home/qian-qi/heptatorch-1b03-"))
         or spelling=="/usr/bin/python3.12"),"explicit original192 task input scope")
    need(identity(p)=={k:pin[k]for k in ("bytes","sha256")}
         and stat.S_IMODE(p.stat().st_mode)==pin["mode"],"every bound original192 qualified input remains exact")
  recheck();save(CONTROL/"complete-qualified-inputs.json",inputs)
  roots={"root":TASK.parent,"control":TASK,"build":BUILD.parent,"bound":Path("/")}
  names=["root/"+name for name in DIRECTORIES]+["control/control-v2","control/archive-optimization-v2","control/result-v1","build/"+BUILD.name]
  names+=["control/"+relative for relative in old_inputs["roots"]]
  selected=[roots[name.split("/",1)[0]]/name.split("/",1)[1]for name in names]
  for spelling in sorted(inputs):
   p=Path(spelling)
   if not any(p==s or p.is_relative_to(s)for s in selected):names.append("bound"+spelling)
  need(len(names)==len(set(names)),"unique whole input selections")
  count=payload=0
  for name in names:
   role,relative=name.split("/",1);p=roots[role]/relative
   need(p.exists()or p.is_symlink(),"all current and failed explicit inputs exist")
   for q in p.rglob("*")if p.is_dir()else[p]:
    if q.is_file()and not q.is_symlink():count+=1;payload+=q.stat().st_size
  free=shutil.disk_usage(TASK).free;minimum=3*payload+256*1024*1024
  need(free>=minimum,"complete tar compression and independent readback budget on actual output filesystem")
  save(process/"preflight.json",dict(source_roots={k:str(v)for k,v in roots.items()},includes=names,
    physical_file_count=count,physical_payload_bytes=payload,free_bytes=free,minimum_free_bytes=minimum,
    output_filesystem=str(TASK),qualification_identity=identity(RUN/"report.json")))
  packer=module(CONTROL/"archive_evidence.py","public192_complete_fixed_packer")
  manifest=packer.pack(TASK/"archive-v2",roots,names)
  need(manifest["missing_inputs"]==[],"every original, current and failed input retained")
  argv=[sys.executable,"-I","-S","-B",str(CONTROL/"verify_archive.py"),"--archive-directory",
    str(TASK/"archive-v2"),"--output",str(TASK/"archive-readback-v2.json")]
  save(process/"verify-request.json",dict(argv=argv))
  with(process/"verify.stdout").open("xb")as out,(process/"verify.stderr").open("xb")as err:
   child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
  save(process/"verify-receipt.json",dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,
    stdout=identity(process/"verify.stdout"),stderr=identity(process/"verify.stderr")))
  need(child.returncode==0,"whole tar and every physical source independently reread")
  archive=TASK/"archive-v2/native-evidence.tar";compressed=TASK/"complete-original-public192-source-build-reference-and-raw-v2.tar.xz"
  with archive.open("rb")as source,compressed.open("xb")as target:
   with lzma.LZMAFile(target,"w",preset=3)as packed:shutil.copyfileobj(source,packed,1048576)
  digest=hashlib.sha256();length=0
  with lzma.open(compressed,"rb")as stream:
   for block in iter(lambda:stream.read(1048576),b""):digest.update(block);length+=len(block)
  need(dict(bytes=length,sha256=digest.hexdigest())==identity(archive),"entire compressed archive decodes to exactly the verified tar")
  recheck();recheck_prior()
  need(identity(RUN/"report.json")["sha256"]==args.qualification_sha256,"same entire original qualification after archival")
  report.update(status="PASS_COMPLETE_ORIGINAL_PUBLIC192_ARCHIVE_READBACK",required_original35_group="public_f64_logical192",
    tensor_cases=192,native_sessions=196,packet_controls=18,allocation_controls=2,native_boundary_controls=2,
    frames=qualified["frames"],assertions=qualified["assertions"],source_sha256=SOURCE_SHA,native_sha256=IMAGE_SHA,
    actual_build_sha256=BUILD_SHA,all_selected_original_files_preserved=True,all_qualified_input_files_preserved=True,
    complete_qualified_input_count=len(inputs),all_prior_failures_preserved=True,qualification_identity=identity(RUN/"report.json"),
    uncompressed_archive=identity(archive),compressed_archive=identity(compressed),
    archive_manifest=identity(TASK/"archive-v2/manifest.json"),complete_readback=identity(TASK/"archive-readback-v2.json"),
    extra_f64_noAD1124_counted_as_this_original_group=False,original_actual_Torch_reference_reused=True,
    linear_overlap_index_whole_original_packer_inverse_exact=True,
    original8_transport_controls_reapplied=True,prior_quadratic_archive_cancelled_exit_code=-15,
    previous_archive_failure_or_cancellation_relabelled=False,all_previous_archive_partial_files_preserved=True,
    original_all196_reexecuted=True,full_project_status="HOLD")
  exit_code=0
 except BaseException as error:report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 finally:save(TASK/"archive-report-v2.json",report)
 print(json.dumps(report,sort_keys=True),flush=True)
 return exit_code
if __name__=="__main__":raise SystemExit(main())
