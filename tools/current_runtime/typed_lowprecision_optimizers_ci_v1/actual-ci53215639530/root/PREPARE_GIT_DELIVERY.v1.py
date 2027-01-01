#!/usr/bin/env python3
"""Preserve the exact CI originals and verify source, native and MACHINE joins."""
import base64,hashlib,json,pathlib,resource,signal,time,zlib
B=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/root-ci53215639530-original-v1")
R=B/"decoded-log-v1/originals";D=B/"git-delivery-v1"
PREFIX="tools/current_runtime/typed_lowprecision_optimizers_ci_v1/actual-ci53215639530/"
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
started,cpu=time.monotonic(),time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create")
 need(p.read_bytes()==b,"whole readback")
def decode(b):
 d=zlib.decompressobj();out=d.decompress(b)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete compressed EOF");return out
def small(p):return{k:p[k]for k in("bytes","sha256","git_blob_sha")if k in p}
D.mkdir(exist_ok=False);files=[];originals=[]
def add(p,target):
 raw=p.read_bytes();raw.decode("utf-8");files.append(dict(local=str(p),target=PREFIX+target,**pin(raw)));return raw
def carrier(p,target,compression=True):
 raw=p.read_bytes();packed=zlib.compress(raw,9)if compression else raw
 v=dict(schema="heptatorch_exact_original_lossless_carrier_v1",original_name=p.name,original=pin(raw),encoding="zlib+base64"if compression else"base64",packed=pin(packed),base64=base64.b64encode(packed).decode("ascii"))
 packed_again=base64.b64decode(v["base64"],validate=True);restored=decode(packed_again)if compression else packed_again
 need(restored==raw,"whole original carrier inverse")
 out=D/(target.replace("/","__"));put(out,enc(v));add(out,target)
for p in sorted(R.rglob("*")):
 if not p.is_file():continue
 name=str(p.relative_to(R));raw=p.read_bytes()
 try:raw.decode("utf-8");add(p,"originals/"+name);target="originals/"+name
 except UnicodeDecodeError:target="originals/"+name+".base64.json";carrier(p,target,False)
 originals.append(dict(original_relative_path=name,original=pin(raw),published_target=PREFIX+target))
need(len(originals)==62,"all62 original log files")
carrier(B/"JOB.log","JOB.log.zlib.base64.json")
for p in sorted((B/"complete-artifact-read-v1/artifact-extra/log-transport-process").iterdir()):
 if p.name=="stdout":carrier(p,"log-transport-process/stdout.zlib.base64.json")
 else:add(p,"log-transport-process/"+p.name)
for name in("READ_COMPLETE_CI.v1.py","ARTIFACT_DOWNLOAD_REPORT.json","COMPLETE_DELIVERY_PREPARER_INVERSE.json"):
 add(B/name,"root/"+name)
add(B/"complete-artifact-read-v1/REPORT.json","root/ROOT_COMPLETE_CUSTODY_REPORT.json")
for n in ("REPORT.json","COMPLETE_REVERSE_INDEX.json"):
 add(B/"decoded-log-v1"/n,"root/packed-reader/"+n)
for n in ("REQUEST.json","TERMINAL.json","stdout","stderr"):
 add(B/"packed-reader-process-v1"/n,"root/packed-reader-process/"+n)
add(pathlib.Path(__file__),"root/PREPARE_GIT_DELIVERY.v1.py")
final=json.loads((R/"final/REPORT.json").read_bytes());machine=json.loads((R/"machine-controls/result/REPORT.json").read_bytes())
need(final["status"]=="PASS_NEW_COMPLETE64_PLUS_LINK_AND_ORIGINAL_MACHINE64_WITH_ACTUAL_CGROUPS","actual final status")
need(final["head"]=="7e9ceb556c510292bf9642ba01c0898311c63543"and final["run_id"]=="53215639530"and final["attempt"]==1,"exact actual identity")
need(final["compiled_objects"]==final["decoded_objects"]==64 and final["linked_images"]==1 and final["actual_all65_terminal_EOF_verified"]is True,"whole original64+1")
need(final["source"]==dict(bytes=16107085,sha256="e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"),"exact typed source")
joins={"native_stage":"native/CI_STAGE_REPORT.json","machine_stage":"machine/CI_STAGE_REPORT.json","original_native_report":"native/result/REPORT.json","original_machine_report":"machine-controls/result/REPORT.json","build":"native/result/cold/build.json"}
for field,name in joins.items():need(pin((R/name).read_bytes())==final[field],"complete final join "+field)
packed=(R/"machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib").read_bytes();proofraw=decode(packed)
need(pin(packed)==small(final["complete_machine_proof"]["compressed"])and pin(proofraw)==final["complete_machine_proof"]["decoded"],"complete MACHINE proof")
proof=json.loads(proofraw)
need(len(proof["units"])==64 and len(proof["original_processes"])==65 and proof["all64_call_matrices_recomputed"]and proof["all64_machine_frames_decoded"],"full64 proof population")
need(machine["imported_call_occurrences"]==27263 and machine["image_headroom_bytes"]==110592 and machine["stack"]["required_stack_bytes"]==471696,"exact original import/stack/image joins")
stage_results={}
for stage in("native","machine"):
 s=json.loads((R/(stage+"/CI_STAGE_REPORT.json")).read_bytes())
 need(s["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and s["aggregate_MemoryMax_verified"]and s["exit_code"]==0,"actual aggregate stage")
 need(s["original14_limits"]==final["original14_limits"],"unchanged14 limits")
 for suffix in("before","after"):
  cg=s["actual_cgroup_"+suffix];v=cg["raw_values"]
  need(v["memory.max"]=="4294967296\n"and v["cpu.max"]=="max 100000\n"and cg["root"].endswith(s["unit"]+".service"),"actual service memory/CPU policy")
  need(cg["events"]["oom"]==cg["events"]["oom_kill"]==0,"actual noOOM")
 peak=int(s["actual_cgroup_after"]["raw_values"]["memory.peak"]);need(peak<=4294967296 and s["elapsed_seconds"]<=600,"actual bounded stage")
 stage_results[stage]=dict(status=s["status"],CPU_seconds=s["actual_CPU_seconds"],wall_seconds=s["elapsed_seconds"],aggregate_memory_max_bytes=4294967296,observed_peak_bytes=peak,CPU_quota="unlimited",raw_report=pin((R/(stage+"/CI_STAGE_REPORT.json")).read_bytes()))
result=dict(schema="heptatorch_root_ci53215639530_complete_actual_joins_v1",status="PASS_ORIGINAL_CI_SOURCE_NATIVE64_LINK_MACHINE64_AND_ACTUAL_CGROUP_JOINS",workflow_conclusion="success",failed_workflow_step=None,head=final["head"],run_id=final["run_id"],source=final["source"],source_counts=final["source_counts"],image=small(final["image"]),stages=stage_results,complete_proof=dict(compressed=pin(packed),decoded=pin(proofraw),units=64,processes=65),imported_calls=27263,required_stack_bytes=471696,all_original_JSON_bytes_unchanged=True,full768_member_artifact_read=True,original_log_files=62,native_executed=False,native_application_qualified=False,default_release_changed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
put(D/"ROOT_ACTUAL_JOINS.json",enc(result));add(D/"ROOT_ACTUAL_JOINS.json","root/ROOT_ACTUAL_JOINS.json")
manifest=dict(schema="heptatorch_ci53215639530_exact_original_git_delivery_v1",status="PREPARED_ALL_ORIGINAL_BYTES_AND_LOSSLESS_CARRIERS",prefix=PREFIX,files=files,file_count=len(files),payload_bytes=sum(x["bytes"]for x in files),originals=originals,actual=result,whole_artifact=dict(artifact_id="18431559501",bytes=71925339,sha256="e128cfb0d7e469721c53a7f8015536ddcf3dccf4a5e8fb5fa089b5672c9cb80f",members=768,expanded_bytes=284679708,persisted_private_archive=True,Git_contains_all_binary_members=False),history=dict(preceding_CI53202693692_failure_preserved=True,new_workflow_success_observed=True,original_packed_reader_CLI_passed=True,native_replayed=False))
put(D/"DELIVERY_MANIFEST.json",enc(manifest))
print(json.dumps({"status":result["status"],"files":len(files),"payload_bytes":manifest["payload_bytes"],"CPU_seconds":result["CPU_seconds"],"wall_seconds":result["wall_seconds"]},sort_keys=True))
