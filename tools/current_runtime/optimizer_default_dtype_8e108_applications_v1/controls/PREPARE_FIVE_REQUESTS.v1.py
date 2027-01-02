#!/usr/bin/env python3
"""Prepare five exact 8e108 application requests; no compiler, VM, native application or Torch execution."""
import argparse,ast,copy,hashlib,importlib.util,json,os,resource,signal,time,zlib
from pathlib import Path
BINDING_ROOT=Path("/home/qq/HeptaTorch-work/root-8e10881b-native-r70-v1")
BINDING=BINDING_ROOT/"native-binding-v1/NATIVE_IMAGE_BINDING.json"
MACHINE=BINDING_ROOT/"machine-controls-v1/result/REPORT.json"
TERMINAL=BINDING_ROOT/"machine-controls-v1/process-v1/TERMINAL.json"
BINDING_PIN=json.loads("{\"bytes\":263701,\"sha256\":\"c7be566262d1225c9c9bb3e48464a556d26071ec5e39ecda8acbf350b0b15d45\",\"git_blob_sha\":\"fbd88fb89c2bfc61601904ff04943067d6892805\"}")
MACHINE_PIN=json.loads("{\"bytes\":150553,\"sha256\":\"30dc5b3ff7b30f7ed31bf9150149e6e54eaf70f898dcedeabaf64c2d1dd3f3dd\",\"git_blob_sha\":\"978ab71cda6d6fb79572c6a4cac20ed61cab2910\"}")
TERMINAL_PIN=json.loads("{\"bytes\":882,\"sha256\":\"2f724eba7296aa34982fa64acfe2218067422da79a0a9f6a11aacfead6979544\",\"git_blob_sha\":\"c74490a5c7b1e819e2f49cfa7410d5d2d733fd9f\"}")
RUNTIME_SHA="8e10881b409ef7a50c774f07306ae9155a18155f7247f256bf25c05c151edc55"
PROFILE=(60558,"47f1feb493bff8173ee37ab35966d7fbff322002eadefd72ee4cd8864f2f4ad6")
IMAGE=(16474112,"007971b9f07c8d10a8b20d9fa29245abb7291cec395d5e4fa8762fa9afd357c1")
COUNTS=dict(functions=4738,blocks=45898,instructions=218087,units_planned=64)
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
CLIENT=Path("/home/qq/HeptaTorch-work/owner-defaultdtype-repair-on8ef-r71-v1/result-v1/client")
MANIFEST=Path("/home/qq/HeptaTorch-work/owner-defaultdtype-repair-on8ef-r71-v1/result-v1/CLIENT16_MANIFEST.json")
MANIFEST_PIN=json.loads("{\"bytes\":2064,\"sha256\":\"a8628f5ea58c74e06dae31768f0d447e27893da812800ea18ee8d36a09664666\",\"git_blob_sha\":\"78567238c4472ec7ddb7255d440a18becd20ce02\"}")
CONTROL_REPORT_PIN=json.loads("{\"bytes\":46349,\"sha256\":\"89c8cbb05a750f268340f4ce2300f85cd6fa48e1909ae91ed7a92443dfa0aa17\",\"git_blob_sha\":\"fcdd02d020bb4e7e4cbd8afe57b84db23a53fc1a\"}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"whole output readback")
def verify_relation(path,after):
 relation=json.loads(path.read_bytes());old=relation["complete_before"];new=relation["complete_after"]
 need(pin(old.encode())==relation["before"]and pin(new.encode())==relation["after"]and new.encode()==after,"whole relation endpoints")
 changed=old
 for edit in relation["edits"]:
  position=edit["position"];need(changed[position:position+len(edit["before"])]==edit["before"],"complete forward location")
  changed=changed[:position]+edit["after"]+changed[position+len(edit["before"]):]
 need(changed==new,"whole forward text equality")
 for edit in reversed(relation["edits"]):
  position=edit["position"];need(changed[position:position+len(edit["after"])]==edit["after"],"complete reverse location")
  changed=changed[:position]+edit["before"]+changed[position+len(edit["after"]):]
 need(changed==old,"whole reverse text equality")
 return dict(before=relation["before"],after=relation["after"],full_edits=len(relation["edits"]),forward=True,reverse=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--bundle",type=Path,required=True);a=ap.parse_args()
 need(a.root.is_absolute()and a.bundle.is_absolute(),"absolute isolated control root")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError("original15s preparation")));signal.setitimer(signal.ITIMER_REAL,15)
 started=time.monotonic();cpu=time.process_time();all_before={}
 helper=a.root/"default16/prepared/PROC_EXIT_NATIVE_HELPERS.v2.py";hb=helper.read_bytes()
 need(pin(hb)==dict(bytes=43508,sha256="1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13",git_blob_sha="3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73"),"whole unchanged original helper")
 sp=importlib.util.spec_from_file_location("_unchanged_native_control_helpers",helper);P=importlib.util.module_from_spec(sp);exec(compile(hb,str(helper),"exec"),P.__dict__)
 def bound(path,want=None):
  row=P.binding(path,(want["bytes"],want["sha256"])if want else None)
  if want and "git_blob_sha"in want:need(row["content"]==want,"all three content pins")
  if str(path)in all_before:need(all_before[str(path)]==row,"same complete input and physical identity")
  all_before[str(path)]=row;return row
 bound(Path(__file__).resolve());bound(helper);bound(a.root/"PREPARE_CONTROLS_REPORT.json",CONTROL_REPORT_PIN)
 control_report=json.loads((a.root/"PREPARE_CONTROLS_REPORT.json").read_bytes())
 need(control_report["status"]=="PASS_COMPLETE_FIVE_COHORT_CONTROLS_AST_AND_WHOLE_INVERSES"and control_report["complete_files"]==36 and control_report["unique_contents"]==27,"actual whole controls and AST gate")
 need(control_report["CPU_seconds"]<=10 and control_report["wall_seconds"]<=15 and control_report["configured_CPU"]==[10,10]and control_report["configured_AS"]==[268435456,268435456],"original control preparation bounds")
 bound(a.bundle,dict(bytes=585183,sha256="2f0d07c40d98acbba46e1e97743109390ad49ec2aae9784a99d0edfb547fb966",git_blob_sha="1a013c36596c64929e67acddae2ca77f4de24aab"))
 bundle=json.loads(a.bundle.read_bytes());need(len(bundle["cohorts"])==5 and len(bundle["files"])==36,"all fixed controls")
 for row in bundle["files"]:
  path=a.root/row["path"];bound(path,row["content"])
  if path.suffix==".py":compile(path.read_bytes(),str(path),"exec");ast.parse(path.read_bytes())
 bound(BINDING,BINDING_PIN);bound(MACHINE,MACHINE_PIN);bound(TERMINAL,TERMINAL_PIN)
 b=json.loads(BINDING.read_bytes());m=json.loads(MACHINE.read_bytes());t=json.loads(TERMINAL.read_bytes())
 need(b["schema"]=="heptatorch.exact8e10881b.native65-image-binding.v1"and b["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","actual new native65 binding")
 need(P.strict_equal(b["source_counts"],COUNTS)and b["source_units"]==64 and b["completed_native_processes"]==65 and len(b["whole64_objects"])==64 and b["objects_reused"]is False and b["native_application_execution_inherited"]is False,"all64/65 exact source population")
 need(P.strict_equal(b["original14_limits"],P.ORIGINAL14),"original14 binding caps")
 need((b["runtime"]["content"]["bytes"],b["runtime"]["content"]["sha256"])==(16473525,RUNTIME_SHA)and(b["profile"]["content"]["bytes"],b["profile"]["content"]["sha256"])==PROFILE,"whole exact source/profile")
 need((b["image"]["content"]["bytes"],b["image"]["content"]["sha256"])==IMAGE and b["image"]["path"]==str(BINDING_ROOT/"native65/cold/heptatorch"),"whole exact native image")
 need(m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["schema"]=="heptatorch.newrel8v2exact8e10881b.local-machine64.actual-original-blocks.v1"and m["error"]is None,"actual complete new MACHINE64")
 for name in("all110_files_fully_read","all113_package_versions_rechecked","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","all_inputs_unchanged","all_new_metadata_versions_unchanged","complete_actual_header_HIA_model_replayed","original65_process_records_fully_verified","other_four_original_computation_blocks_unchanged","whole_stack_longest_path_recomputed"):need(m[name]is True,"actual complete MACHINE obligation "+name)
 need(m["units_decoded"]==64 and m["imported_call_occurrences"]==28069 and m["expected_source_counts"]==dict(functions=4738,blocks=45898,instructions=218087,external_calls=28069,unit_count=64),"complete exact machine census")
 need({k:m["source_summary"][k]for k in COUNTS}==COUNTS and m["source_summary"]["complete_core_bodies_matched"]==4738 and m["source_summary"]["source_sha256"]==RUNTIME_SHA,"whole source census and body join")
 need(m["native"]==dict(path=b["image"]["path"],bytes=IMAGE[0],sha256=IMAGE[1]),"same source-bound machine image")
 need(m["original65"]=={k:b["original_build_report"]["content"][k]if k!="path"else b["original_build_report"]["path"]for k in("path","bytes","sha256")},"same actual65 build")
 need(P.strict_equal(m["original_limits"],P.ORIGINAL14)and P.strict_equal(m["original14_limits"],P.ORIGINAL14),"original14 machine caps")
 need(m["stack"]["required_stack_bytes"]==m["stack"]["maximum_path_bytes"]+m["stack"]["reserved_helper_and_startup_bytes"]and m["stack"]["reserved_helper_and_startup_bytes"]==4096 and m["stack"]["required_stack_bytes"]<=P.ORIGINAL14["stack_bytes"],"original complete stack bound")
 need(t["status"]=="PASS"and t["actual_resources_pass"]is True and t["exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False and t["total_child_CPU_seconds"]<=600 and t["elapsed_seconds"]<=600,"actual MACHINE process terminal")
 for item in b["checked_inputs"]:bound(Path(item["path"]),item["content"])
 for item in m["watched_inputs"].values():bound(Path(item["path"]),item)
 bound(Path(b["image"]["path"]),b["image"]["content"])
 proof=m["complete_machine_proof"];pb=bound(Path(proof["compressed"]["path"]),proof["compressed"])
 compressed=Path(pb["path"]).read_bytes();decoder=zlib.decompressobj();decoded=decoder.decompress(compressed)+decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(decoded)==proof["decoded"]["bytes"]and hashlib.sha256(decoded).hexdigest()==proof["decoded"]["sha256"],"complete compressed proof/EOF and decoded hash")
 del decoded,compressed
 header=m["complete_current_image_startup_stack"];bound(Path(header["path"]),header)
 for item in b["checked_inputs"]:
  current=bound(Path(item["path"]),item["content"]);need(list(current["physical"])==item["physical"],"actual native65 binding physical identity")
 bound(MANIFEST,MANIFEST_PIN);new_manifest=json.loads(MANIFEST.read_bytes())
 need(len(new_manifest)==16 and {p.relative_to(CLIENT/"heptatorch").as_posix()for p in(CLIENT/"heptatorch").rglob("*.py")}==set(new_manifest),"complete new optimizer client16")
 for name,want in new_manifest.items():bound(CLIENT/"heptatorch"/name,want)
 specs=[]
 for c in bundle["cohorts"]:
  folder=a.root/c["folder"];original=folder/"ORIGINAL_REQUEST.json";old_raw=original.read_bytes();need(pin(old_raw)==c["original_request"],"whole original request")
  old=json.loads(old_raw);need(old["limits"]==LIMITS,"original application resource contract")
  for item in old["control_inputs"]:bound(Path(item["path"]),item["content"])
  bound(Path(c["original_worker"]["path"]),c["original_worker"]["content"])
  new_worker=dict(path=str(a.root/c["new_worker"]["path"]),content=c["new_worker"]["content"])
  relation=verify_relation(a.root/c["identity_relation"],Path(new_worker["path"]).read_bytes())
  need(relation["before"]==c["original_worker"]["content"],"exact previous worker source")
  if c["key"]in("default","adagrad"):
   args=dict(zip(old["arguments"][::2],old["arguments"][1::2]));need(len(args)*2==len(old["arguments"]),"unique fixed CLI arguments")
   plan=json.loads(Path(args["--plan"]).read_bytes());reference=json.loads(Path(args["--reference"]).read_bytes());terminal=json.loads(Path(args["--reference-terminal"]).read_bytes())
   cases,stages=(16,144)if c["key"]=="default"else(17,153)
   expected="PASS_COMPLETE_FIXED_TORCH_DEFAULT_DTYPE16_144"if c["key"]=="default"else"PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153"
   need(reference["status"]==expected and reference["completed_cases"]==reference["passed_cases"]==cases and reference["completed_stages"]==stages,"complete exact frozen reference")
   need(reference["site_before"]==reference["site_after"]and reference["site_before"]["files"]==15400 and reference["site_before"]["bytes"]==794430212 and reference["site_before"]["whole_population"]is True and reference["input_bindings_before"]==reference["input_bindings_after"],"complete original reference input and site observations")
   need(terminal["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and terminal["worker_report"]==pin(Path(args["--reference"]).read_bytes())and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["child_reaped"]is True and terminal["cleanup_complete"]is True and terminal["protocol_pass"]is True and terminal["all_owned_process_identities_gone"]is True,"complete original reference terminal")
   need(terminal["completed_cases"]==terminal["passed_cases"]==cases and terminal["completed_stages"]==stages and terminal["actual_child_CPU_seconds"]<=90 and terminal["complete_final_readback_elapsed_seconds"]<=150,"original reference resources")
   need(len(plan["cases"])==len(reference["cases"])==cases and all(x==y["spec"]for x,y in zip(plan["cases"],reference["cases"])),"all original cases byte-defined semantics")
  else:
   manifest=json.loads(Path(old["client_manifest"]["path"]).read_bytes());client=Path(old["client"])
   need(len(manifest)==16 and set(manifest)=={p.relative_to(client/"heptatorch").as_posix()for p in(client/"heptatorch").rglob("*.py")},"complete unchanged seed client16")
   for name,want in manifest.items():bound(client/"heptatorch"/name,want)
   plan=json.loads(Path(old["plan"]["path"]).read_bytes());reference=json.loads(Path(old["reference"]["path"]).read_bytes())
   need(reference["completed_cases"]==reference["passed_cases"]==12 and reference["completed_stages"]==48 and len(plan["cases"])==len(reference["cases"])==12 and all(x==y["spec"]and len(y["stages"])==4 for x,y in zip(plan["cases"],reference["cases"])),"same original twelve seed cases and four stages")
  specs.append((c,folder,old_raw,old,new_worker,relation))
 need(all(P.binding(Path(path))==row for path,row in all_before.items()),"every source/native/control/client/reference input physically unchanged")
 outputs=[]
 for c,folder,old_raw,old,new_worker,relation in specs:
  key=c["key"];q=copy.deepcopy(old);q["kind"]="candidate-native";q["worker"]=new_worker
  mapping={c["original_worker"]["path"]:new_worker}
  for ctl in c["controls"]:
   newpath=folder/"prepared"/ctl["name"];mapping[ctl["original"]["path"]]=dict(path=str(newpath),content=ctl["original"]["content"])
  if key in("default","adagrad"):
   binding_path=folder/"machine-admission-v1/NATIVE_MACHINE_IMAGE_BINDING.json"
   qualified=dict(b);qualified.update(schema="heptatorch.optimizer-default-dtype.8e10881b.native65-machine-image-binding.v1"if key=="default"else"heptatorch.adagrad-f64.native65-image-binding.v1",
    source_original_binding_schema=b["schema"],source_original_binding=all_before[str(BINDING)],complete_machine64_actual_admission=True,machine64_source_and_image_bound=True,whole_machine_readback_claimed=True,
    machine64_actual_result_scope="Exact original native65/MACHINE artifacts joined read-only; this preparation runs no compiler, linker, HIA VM, Torch or native application.",
    machine64_complete_report=all_before[str(MACHINE)],machine64_terminal=all_before[str(TERMINAL)],machine64_proof=pb,machine64_proof_decoded=proof["decoded"],machine64_stack=m["stack"],machine64_units=64,machine64_imported_calls=28069,
    checked_inputs=list(all_before.values()),aggregate_cgroup_qualification=False,native_application_execution_inherited=False)
   binding_raw=enc(qualified);put(binding_path,binding_raw);binding_row=dict(path=str(binding_path),content=pin(binding_raw))
   oldargs=dict(zip(old["arguments"][::2],old["arguments"][1::2]));out=folder/"actual-native-v1/result"
   update={"--client":str(CLIENT),"--client-manifest":str(MANIFEST),"--image":b["image"]["path"],"--binding":str(binding_path),"--binding-sha256":pin(binding_raw)["sha256"],"--image-bytes":str(IMAGE[0]),"--image-sha256":IMAGE[1],"--output":str(out)}
   for name in("--scenarios","--comparator"):
    if name in oldargs:update[name]=mapping[oldargs[name]]["path"]
   q["arguments"]=[v for name,value in zip(old["arguments"][::2],old["arguments"][1::2])for v in(name,update.get(name,value))]
   for name in("--plan","--reference","--reference-terminal"):need(dict(zip(q["arguments"][::2],q["arguments"][1::2]))[name]==oldargs[name],"fixed ordinary observation input")
   mapping[oldargs["--client-manifest"]]=dict(path=str(MANIFEST),content=MANIFEST_PIN);mapping[oldargs["--binding"]]=binding_row
   q.update(source_runtime=b["runtime"]["content"],source_profile=b["profile"]["content"],actual_image=b["image"]["content"],actual_machine_report=all_before[str(MACHINE)]["content"],worker_report_path=str(out/"REPORT.json"))
  else:
   binding_row=dict(path=str(BINDING),content=BINDING_PIN);machine_row=dict(path=str(MACHINE),content=MACHINE_PIN)
   mapping[old["image_binding"]["path"]]=binding_row;mapping[old["machine"]["path"]]=machine_row
   q.update(image_binding=binding_row,machine=machine_row,image_binding_schema=b["schema"],checked_inputs_count=len(b["checked_inputs"]),expected_image=dict(bytes=IMAGE[0],sha256=IMAGE[1]),output=str(folder/"actual-native-v1/result"),worker_report_path=str(folder/"actual-native-v1/result/REPORT.json"),persistent_report=str(folder/"ACTUAL_REPORT.json"))
   need(all(q[n]==old[n]for n in("client","client_manifest","plan","reference","cohort","limits","expected_worker_status")),"seed reference/client/observation contract unchanged")
  q["control_inputs"]=[mapping.get(row["path"],row)for row in old["control_inputs"]]
  q["control_inputs"].append(dict(path=str(a.root/c["identity_relation"]),content=pin((a.root/c["identity_relation"]).read_bytes())))
  need(q["limits"]==old["limits"]and q["cohort"]==old["cohort"]and q["expected_worker_status"]==old["expected_worker_status"],"fixed cohort/oracle/resources")
  request_raw=enc(q);request_path=folder/"REQUEST.json";put(request_path,request_raw)
  changes=[dict(key=k,before_present=k in old,after_present=k in q,before=old.get(k),after=q.get(k))for k in sorted(old.keys()|q.keys())if(k in old)!=(k in q)or not P.strict_equal(old.get(k),q.get(k))]
  forward=copy.deepcopy(old)
  for change in changes:
   if change["after_present"]:forward[change["key"]]=change["after"]
   else:forward.pop(change["key"])
  need(P.strict_equal(forward,q),"whole request typed forward")
  for change in reversed(changes):
   if change["before_present"]:forward[change["key"]]=change["before"]
   else:forward.pop(change["key"])
  need(P.strict_equal(forward,old),"whole request typed reverse")
  relation_path=folder/"COMPLETE_REQUEST_RELATION.json"
  put(relation_path,enc(dict(schema="heptatorch.8e108.exact-cohort-request-whole-relation.v1",before=pin(old_raw),after=pin(request_raw),complete_before=old_raw.decode(),complete_after=request_raw.decode(),changes=changes,whole_forward_reverse=True,original_limits_unchanged=True,original_cohort_unchanged=True,numeric_observation_algorithm_unchanged=True,application_launched=False)))
  for row in q["control_inputs"]:need(pin(Path(row["path"]).read_bytes())==row["content"],"whole final request control")
  need(pin(Path(q["worker"]["path"]).read_bytes())==q["worker"]["content"],"whole final request worker")
  outer=next(folder/"prepared"/x["name"]for x in c["controls"]if x["name"].startswith("RUN_NATIVE_"))
  outputs.append(dict(key=key,cohort=q["cohort"],outer=dict(path=str(outer),content=pin(outer.read_bytes())),request=dict(path=str(request_path),content=pin(request_raw)),request_inverse=dict(path=str(relation_path),content=pin(relation_path.read_bytes())),process_directory=str(folder/"actual-native-v1/process"),worker_report_path=q["worker_report_path"],qualified_binding=binding_row,worker_relation=relation))
 need(all(P.binding(Path(path))==row for path,row in all_before.items()),"all full input content and physical identities unchanged after output")
 report=dict(schema="heptatorch.8e108.five-cohort-requests.actual-readonly-preparation.v1",status="PASS_COMPLETE_FIVE_REQUESTS_ORIGINAL_MACHINE_ADMISSION_AND_IDENTITIES",native_executed=False,Torch_executed=False,source_VM_executed=False,application_launch_count=0,original_limits=LIMITS,
  checked_inputs=list(all_before.values()),root_binding=all_before[str(BINDING)],machine_report=all_before[str(MACHINE)],machine_terminal=all_before[str(TERMINAL)],machine_proof=pb,source_counts=COUNTS,imported_calls=28069,outputs=outputs,
  all_original_MACHINE64_and_source_obligations_preserved=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original10/15 preparation resource bounds")
 put(a.root/"FINAL_PREPARE_REPORT.json",enc(report));signal.setitimer(signal.ITIMER_REAL,0)
 print(json.dumps({k:report[k]for k in("status","source_counts","imported_calls","CPU_seconds","wall_seconds","outputs")}),flush=True)
if __name__=="__main__":main()
