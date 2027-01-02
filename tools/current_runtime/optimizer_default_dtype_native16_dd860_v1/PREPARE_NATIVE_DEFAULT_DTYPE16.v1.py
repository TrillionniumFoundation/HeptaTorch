#!/usr/bin/env python3
"""Prepare one immutable dd860 default-dtype16 native request; no HIA, native or Torch execution."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,time,zlib
from pathlib import Path
CONTROLS=json.loads("{\"CHECK_NATIVE_DEFAULT_DTYPE16.v1.py\":{\"bytes\":30507,\"sha256\":\"8018154571383f31a0d354d0d85439bf5de0e2d60f223abfbe8fd6a489345bbb\",\"git_blob_sha\":\"efc26b07b1b1e0b11bf1175d948d7786aa263beb\"},\"RUN_NATIVE_DEFAULT_DTYPE16_ONCE.v1.py\":{\"bytes\":4555,\"sha256\":\"88d25e17304e10d64c79fe4b4077bfa5cb05247b24c4d4588a0c11a885bb3189\",\"git_blob_sha\":\"ee2ea8cd7c875d7abcdf7fc2d38b4ab60312608f\"},\"PROC_EXIT_NATIVE_HELPERS.v2.py\":{\"bytes\":43508,\"sha256\":\"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13\",\"git_blob_sha\":\"3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73\"},\"OPTIMIZER_DEFAULT_DTYPE_SCENARIO.py\":{\"bytes\":6587,\"sha256\":\"2d27ae7c8e796d27a50e7e338f0686587e60a411f614df931e38cb01b8c0ec63\",\"git_blob_sha\":\"f88ef9117ccf7b0af7a6ab5818fb7c7cce2df272\"},\"EXACT_DIFFERENCES.py\":{\"bytes\":561,\"sha256\":\"8629b236a7c57afe4636f60803eaccab88e6fb6156ca3652b62b996bfce141a1\",\"git_blob_sha\":\"b2bf43c761cea8c10504d3c7509dd36f6f618c01\"},\"WORKER_COMPLETE_RELATION.json\":{\"bytes\":114404,\"sha256\":\"e88a090263407e5da453a39b8f21c3dd14d7cb1b1cf8e492186ce9ee693bb34d\",\"git_blob_sha\":\"c3a95aaf0e388ee656c8df9249972596a5f0e451\"},\"OUTER_COMPLETE_RELATION.json\":{\"bytes\":11094,\"sha256\":\"b77f6046266b02b698a8fb8bb9675e94da9cc19ff5c98ef5b30677042c8cda7c\",\"git_blob_sha\":\"32287ac7546033be799d718f309ca1b75cbb3ac1\"},\"APPLICATION_REQUEST.before.json\":{\"bytes\":6447,\"sha256\":\"5cea8eaefd306f76b134020bea1462fcac2520c0f2f4bab830149bf24080010f\",\"git_blob_sha\":\"b7856a5571e7ce675b659abd9b56aed3aa81ff34\"},\"PROC_EXIT_PIPE_SUPERVISOR.v3.py\":{\"bytes\":15445,\"sha256\":\"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0\",\"git_blob_sha\":\"2669a64343eb0250bd0f12b32675a33fb62853d5\"}}")
INPUTS=json.loads("{\"PLAN.json\":{\"bytes\":30129,\"sha256\":\"16ba2618a5ae90403815699e25dc2c11a7b3413f99f3a1548a254510dca00609\",\"git_blob_sha\":\"364950712feab020264815e6e55ef613beae71d9\"},\"REFERENCE_REPORT.json\":{\"bytes\":888590,\"sha256\":\"29ae4893fe0f57cbceff0d3e5dfe2edad12421d1b82e614d2f93db6c4bb9a986\",\"git_blob_sha\":\"1fce8f192e38b2d0bdf4f48e35640ad9bdb474aa\"},\"REFERENCE_TERMINAL.json\":{\"bytes\":3021,\"sha256\":\"fb70dab1b5b33be792800d544e79fcf6be0215a154dc04866930d8c42c70f6f2\",\"git_blob_sha\":\"fd6c6de47f132a84aad87154c39b2d3bbf2b3d6e\"},\"CLIENT16_MANIFEST.json\":{\"bytes\":2064,\"sha256\":\"5b08ab1192dc45d680f57f8f7253a294c2214943523bc7c01c39b5826fd8595b\",\"git_blob_sha\":\"127f03f9dcc36ba0941ecd80dc823bd5ad1c2fe9\"}}")
BINDING_ROOT=Path("/home/qq/HeptaTorch-work/root-dd860ee8-native-r70-v1")
BINDING=BINDING_ROOT/"native-binding-v2/NATIVE_IMAGE_BINDING.json"
MACHINE=BINDING_ROOT/"machine-controls-v1/result/REPORT.json"
TERMINAL=BINDING_ROOT/"machine-controls-v1/process-v1/TERMINAL.json"
BINDING_PIN=json.loads("{\"bytes\":264510,\"sha256\":\"c3f38db197c71689571e0ebe6298bd32f3d9410b6c3cc7bed663854a24a60cc1\",\"git_blob_sha\":\"9470e0b8d79dcd87d07973a7dad73258e74896be\"}")
MACHINE_PIN=json.loads("{\"bytes\":152133,\"sha256\":\"df12b0d762bab3ab9787fb3b78a6cfa9085ffb0cb008f9f172213bf658617bd9\",\"git_blob_sha\":\"6b2d5230773b59ca72c6266a89169d68d0dc48e8\"}")
TERMINAL_PIN=json.loads("{\"bytes\":904,\"sha256\":\"713b3a699e4e3bf436b753839e12ec5f048706f71b09993866448da2da3ad03a\",\"git_blob_sha\":\"3a9cf07b629005703b45a8e48fd776c0ca359d7c\"}")
RUNTIME_SHA="dd860ee818459ce5bedd76b8717f5e209543d7f80580c6b32c47f15178c6a592"
PROFILE=(53702,"a1b8adbd2d2bfcdc92f9b2baa9a609c99cd3e4b2d3540196b8dce5e3c2aad616")
IMAGE=(16457728,"fdd357674e657012490ec2f760acb23a75dd96667824f57dbdcb4f11512fbbe6")
COUNTS=dict(functions=4729,blocks=45835,instructions=217867,units_planned=64)
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
CLIENT=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-on2817-r71-v1/complete113-v1/client")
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
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);a=ap.parse_args()
 need(a.root.is_absolute(),"absolute isolated root")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError("original15s preparation")));signal.setitimer(signal.ITIMER_REAL,15)
 started=time.monotonic();cpu=time.process_time();controls=a.root/"controls";inputs=a.root/"inputs";all_before={}
 helper=controls/"PROC_EXIT_NATIVE_HELPERS.v2.py";hb=helper.read_bytes();need(pin(hb)==CONTROLS[helper.name],"whole unchanged original helper")
 sp=importlib.util.spec_from_file_location("_unchanged_native_control_helpers",helper);P=importlib.util.module_from_spec(sp);exec(compile(hb,str(helper),"exec"),P.__dict__)
 def bound(path,want=None):
  row=P.binding(path,(want["bytes"],want["sha256"])if want else None)
  if want and "git_blob_sha"in want:need(row["content"]==want,"all three content pins")
  all_before[str(path)]=row;return row
 bound(Path(__file__).resolve())
 for name,want in CONTROLS.items():
  path=controls/name;bound(path,want)
  if name.endswith(".py"):compile(path.read_bytes(),str(path),"exec");ast.parse(path.read_bytes())
 for name,want in INPUTS.items():bound(inputs/name,want)
 relations=dict(worker=verify_relation(controls/"WORKER_COMPLETE_RELATION.json",(controls/"CHECK_NATIVE_DEFAULT_DTYPE16.v1.py").read_bytes()),outer=verify_relation(controls/"OUTER_COMPLETE_RELATION.json",(controls/"RUN_NATIVE_DEFAULT_DTYPE16_ONCE.v1.py").read_bytes()))
 worker_text=(controls/"CHECK_NATIVE_DEFAULT_DTYPE16.v1.py").read_text();tree=ast.parse(worker_text)
 comparator=(controls/"EXACT_DIFFERENCES.py").read_text()
 diff=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="differences")
 need(ast.get_source_segment(worker_text,diff)+"\n"==comparator,"frozen exact comparator whole function")
 bound(BINDING,BINDING_PIN);bound(MACHINE,MACHINE_PIN);bound(TERMINAL,TERMINAL_PIN)
 b=json.loads(BINDING.read_bytes());m=json.loads(MACHINE.read_bytes());t=json.loads(TERMINAL.read_bytes())
 need(b["schema"]=="heptatorch.exactdd860ee8.native65-image-binding.v1"and b["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","actual new native65 binding")
 need(P.strict_equal(b["source_counts"],COUNTS)and b["source_units"]==64 and b["completed_native_processes"]==65 and len(b["whole64_objects"])==64 and b["objects_reused"]is False and b["native_application_execution_inherited"]is False,"all64/65 exact source population")
 need(P.strict_equal(b["original14_limits"],P.ORIGINAL14),"original14 binding caps")
 need((b["runtime"]["content"]["bytes"],b["runtime"]["content"]["sha256"])==(16454860,RUNTIME_SHA)and(b["profile"]["content"]["bytes"],b["profile"]["content"]["sha256"])==PROFILE,"whole exact source/profile")
 need((b["image"]["content"]["bytes"],b["image"]["content"]["sha256"])==IMAGE and b["image"]["path"]==str(BINDING_ROOT/"native65/cold/heptatorch"),"whole exact native image")
 need(m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["schema"]=="heptatorch.newrel8v2exactdd860ee8.local-machine64.actual-original-blocks.v1"and m["error"]is None,"actual complete new MACHINE64")
 for name in("all110_files_fully_read","all113_package_versions_rechecked","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","all_inputs_unchanged","all_new_metadata_versions_unchanged","complete_actual_header_HIA_model_replayed","original65_process_records_fully_verified","other_four_original_computation_blocks_unchanged","whole_stack_longest_path_recomputed"):need(m[name]is True,"actual complete MACHINE obligation "+name)
 need(m["units_decoded"]==64 and m["imported_call_occurrences"]==28009 and m["expected_source_counts"]==dict(functions=4729,blocks=45835,instructions=217867,external_calls=28009,unit_count=64),"complete exact machine census")
 need({k:m["source_summary"][k]for k in COUNTS}==COUNTS and m["source_summary"]["complete_core_bodies_matched"]==4729 and m["source_summary"]["source_sha256"]==RUNTIME_SHA,"whole source census and body join")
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
 manifest=json.loads((inputs/"CLIENT16_MANIFEST.json").read_bytes())
 need(len(manifest)==16 and {p.relative_to(CLIENT/"heptatorch").as_posix()for p in(CLIENT/"heptatorch").rglob("*.py")}==set(manifest),"complete fixed client16 population")
 for name,want in manifest.items():bound(CLIENT/"heptatorch"/name,want)
 reference=json.loads((inputs/"REFERENCE_REPORT.json").read_bytes());terminal=json.loads((inputs/"REFERENCE_TERMINAL.json").read_bytes());plan=json.loads((inputs/"PLAN.json").read_bytes())
 need(reference["status"]=="PASS_COMPLETE_FIXED_TORCH_DEFAULT_DTYPE16_144"and reference["completed_cases"]==reference["passed_cases"]==16 and reference["completed_stages"]==144,"original16/144 reference")
 need(terminal["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"and terminal["worker_report"]==INPUTS["REFERENCE_REPORT.json"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["cleanup_complete"]is True and terminal["protocol_pass"]is True,"actual original reference terminal")
 need(len(plan["cases"])==16 and all(x==y["spec"]for x,y in zip(plan["cases"],reference["cases"])),"all complete reference cases unchanged")
 need(all(P.binding(Path(path))==row for path,row in all_before.items()),"every complete input and actual physical identity unchanged")
 binding_path=a.root/"machine-admission-v1/NATIVE_MACHINE_IMAGE_BINDING.json"
 qualified=dict(b)
 qualified.update(schema="heptatorch.optimizer-default-dtype.dd860ee8.native65-machine-image-binding.v1",source_original_binding_schema=b["schema"],source_original_binding=all_before[str(BINDING)],complete_machine64_actual_admission=True,machine64_source_and_image_bound=True,whole_machine_readback_claimed=True,machine64_actual_result_scope="Prior exact native65/MACHINE reports and whole bytes joined; this preparation executes no compiler, linker, VM or application",machine64_complete_report=all_before[str(MACHINE)],machine64_terminal=all_before[str(TERMINAL)],machine64_proof=pb,machine64_proof_decoded=proof["decoded"],machine64_stack=m["stack"],machine64_units=64,machine64_imported_calls=28009,checked_inputs=list(all_before.values()),aggregate_cgroup_qualification=False,native_application_execution_inherited=False)
 binding_raw=enc(qualified);put(binding_path,binding_raw)
 control_rows=[dict(path=str(controls/name),content=want)for name,want in CONTROLS.items()]+[dict(path=str(inputs/name),content=want)for name,want in INPUTS.items()]+[dict(path=str(binding_path),content=pin(binding_raw))]
 output=a.root/"actual-native16-v1/result"
 args=["--client",str(CLIENT),"--client-manifest",str(inputs/"CLIENT16_MANIFEST.json"),"--image",b["image"]["path"],"--binding",str(binding_path),"--binding-sha256",pin(binding_raw)["sha256"],"--image-bytes",str(IMAGE[0]),"--image-sha256",IMAGE[1],"--plan",str(inputs/"PLAN.json"),"--reference",str(inputs/"REFERENCE_REPORT.json"),"--reference-terminal",str(inputs/"REFERENCE_TERMINAL.json"),"--scenarios",str(controls/"OPTIMIZER_DEFAULT_DTYPE_SCENARIO.py"),"--comparator",str(controls/"EXACT_DIFFERENCES.py"),"--output",str(output)]
 q=dict(schema="heptatorch.optimizer-default-dtype.native16-request.v1",kind="baseline-native",worker=dict(path=str(controls/"CHECK_NATIVE_DEFAULT_DTYPE16.v1.py"),content=CONTROLS["CHECK_NATIVE_DEFAULT_DTYPE16.v1.py"]),control_inputs=control_rows,arguments=args,worker_report_path=str(output/"REPORT.json"),expected_worker_status="PASS_ACTUAL_NATIVE_DEFAULT_DTYPE16_ALL144_FIXED_TORCH_STAGES",limits=LIMITS,cohort=dict(cases=16,stages=144),source_runtime=b["runtime"]["content"],source_profile=b["profile"]["content"],actual_image=b["image"]["content"],actual_machine_report=all_before[str(MACHINE)]["content"],prior_application_qualification_inherited=False,Torch_execution_requested=False,damaged_Owner_tests=False,malformed_wire_tests=False)
 request_raw=enc(q);put(a.root/"APPLICATION_REQUEST.v1.json",request_raw)
 old_raw=(controls/"APPLICATION_REQUEST.before.json").read_bytes();old=json.loads(old_raw)
 changes=[dict(key=k,before_present=k in old,after_present=k in q,before=old.get(k),after=q.get(k))for k in sorted(old.keys()|q.keys())if(k in old)!=(k in q)or old.get(k)!=q.get(k)]
 forward=dict(old)
 for change in changes:
  if change["after_present"]:forward[change["key"]]=change["after"]
  else:forward.pop(change["key"])
 need(forward==q,"whole request forward")
 for change in reversed(changes):
  if change["before_present"]:forward[change["key"]]=change["before"]
  else:forward.pop(change["key"])
 need(forward==old,"whole request reverse")
 put(a.root/"COMPLETE_REQUEST_RELATION.json",enc(dict(before=pin(old_raw),after=pin(request_raw),complete_before=old_raw.decode(),complete_after=request_raw.decode(),changes=changes,complete_forward_and_reverse=True,unchanged_limits=old["limits"]==q["limits"])))
 report=dict(schema="heptatorch.optimizer-default-dtype.native16.prepare.v1",status="PASS_COMPLETE_CONTROLS_AND_SOURCE_MACHINE_INPUTS_ONLY",native_execution=False,Torch_execution=False,source_VM_execution=False,complete_text_relations=relations,checked_inputs=list(all_before.values()),request=dict(path=str(a.root/"APPLICATION_REQUEST.v1.json"),content=pin(request_raw)),qualified_binding=dict(path=str(binding_path),content=pin(binding_raw)),cohort=q["cohort"],original_resource_limits=LIMITS,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original control preparation bounds")
 put(a.root/"PREPARE_REPORT.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","native_execution","Torch_execution","request","qualified_binding","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
