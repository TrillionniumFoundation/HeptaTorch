#!/usr/bin/env python3
"""Read the completed new Adam source113/native65 in full and prepare one fixed native28 request."""
import argparse,hashlib,importlib.util,json,os,resource,signal,stat,struct,time,traceback
from pathlib import Path,PurePosixPath
PROFILE_PIN=(118015,"e36b3a17e0f6aab92e1bf447cb21d31fc664f621c8777a9d40e6b276397160e0")
RUNTIME_PIN=(15866790,"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac")
BUILD_PIN=(107828,"289c2874033179cb0bcb877e6d9ad11660eb2aff3046b4f059faa301450f9d67")
IMAGE_PIN=(16773120,"0dae98c153087bda584ef2f70eced60164615309982a9d3d1103751d11f588eb")
NATIVE_REPORT_PIN=(220288,"dbe7a17bc31f5b5798a7537a969a423d8e9ea03c4715ed698bb23faf21b75362")
COUNTS=dict(functions=4540,blocks=44504,instructions=210332,units_planned=64)
COMPILER=(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
LINKER=(450560,"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322")
HELPER=(43486,"e1f1f379fb14ddd621a1d567c423c2a732fab794438dda058e2d79543232492f")
WORKER=(23137,"47f9a6e425bc8ec34d7cc8ce89a415ea73dcc2b4bbf6276742387434defe49d7")
SUPERVISOR=(5084,"5eae0b2c62020b3fe5c1812522ee886aeae19dd57f7796750eb28c50cad39433")
PIPE_SUPERVISOR=(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")
PLAN=(51797,"5d897b8749c615a52cc095d355aad648f004aa19a02363b4632782665fd5f96e")
REFERENCE=(2613812,"95882f070b24b3b6cd5631157ab184b22b4c6d8a752101b8f9bad93d7334fb5e")
CLIENT_MANIFEST=(2683,"1578c6bd60f64d9de6461779c5a9d4f1c18486755594034d5e8255010dd88cc0")
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(p.read_bytes()==b,"whole result readback")
def relative(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"exact normalized input member")
 out=root
 for part in p.parts:out/=part;need(not out.is_symlink(),"no source symlink")
 return out
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","cold","client","client-manifest","plan","reference","run-directory","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-rankn.prepare-native28.v1",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,whole_machine_readback=False,new_qualification=False,inputs=[])
 try:
  hp=Path(__file__).with_name("ORIGINAL_NATIVE_HELPERS.py");hb=hp.read_bytes();need((len(hb),pin(hb)["sha256"])==HELPER,"fixed original helper")
  sp=importlib.util.spec_from_file_location("adam_preparation_helpers",hp);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
  inputs={}
  def bind(path,want=None):
   need(path.is_absolute(),"absolute actual input");row=P.binding(path,want)
   need(str(path)not in inputs or inputs[str(path)]==row,"same role physical/content identity");inputs[str(path)]=row;return row
  prof=bind(a.package/"PROFILE.json",PROFILE_PIN);profile=json.loads((a.package/"PROFILE.json").read_bytes())
  need(P.strict_equal(profile["original14_limits"],P.ORIGINAL14)and P.strict_equal(profile["source_counts"],COUNTS),"all original14 source counts/caps")
  files=dict(profile["files"])
  for role in("builder","stack_inspector"):
   item=profile[role];want=dict(bytes=item["bytes"],sha256=item["sha256"])
   need(item["path"]not in files or files[item["path"]]==want,"single full source-role pin");files[item["path"]]=want
  need(len(files)==112 and {str(p.relative_to(a.package))for p in a.package.rglob("*")if p.is_file()}==set(files)|{"PROFILE.json"},"complete exact113 package")
  package_rows={}
  for rel,want in sorted(files.items()):package_rows[rel]=bind(relative(a.package,rel),(want["bytes"],want["sha256"]))
  need(profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"source no inherited qualification")
  manifest_path=relative(a.package,profile["source_manifest"]);mr=manifest_path.read_bytes();manifest=json.loads(mr)
  need(manifest["schema"]=="heptatorch.complete-runtime-source.v1"and len(manifest["units"])==64,"complete64 manifest")
  runtime_matches=[v for k,v in package_rows.items()if k.endswith("/runtime.hepta")and(v["content"]["bytes"],v["content"]["sha256"])==RUNTIME_PIN]
  need(len(runtime_matches)==1,"single complete exact Adam runtime");runtime=runtime_matches[0]
  need(manifest["runtime"]["sha256"]==RUNTIME_PIN[1]and all(manifest["runtime"][k]==COUNTS[k]for k in("functions","blocks","instructions")),"complete runtime manifest binding")
  build_path=a.cold/"build.json";br=build_path.read_bytes();build=json.loads(br);build_binding=bind(build_path,BUILD_PIN)
  native_outer_binding=bind(a.cold.parent/"REPORT.json",NATIVE_REPORT_PIN);native_outer=json.loads((a.cold.parent/"REPORT.json").read_bytes())
  need(native_outer["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and native_outer["exit_code"]==0 and native_outer["stdout_EOF"]is True and native_outer["stderr_EOF"]is True and native_outer["whole_inputs_after_equal"]is True,"exact completed new native65 original outer record")
  need(build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY","actual completed original native build")
  need(build["objects_reused"]is False and build["all_inputs_unchanged"]is True and build["link_exit"]==0,"fresh complete original build")
  need(P.strict_equal(build["limits"],P.ORIGINAL14)and all(type(build[k])is int and build[k]==v for k,v in COUNTS.items()),"original native counts and caps")
  need(build["source_sha256"]==RUNTIME_PIN[1]and build["manifest_sha256"]==pin(mr)["sha256"]and build["complete_core_bodies_matched"]==4540,"same complete source and all body matches")
  need(build["result_executable_executed"]is False and build["runtime_qualified"]is False and build["torch_executed"]is False and build["full_pytorch_rewrite_complete"]is False,"build-only scope")
  need(build["compiler_sha256"]==COMPILER[1]and build["linker_sha256"]==LINKER[1]and build["stack_inspector_sha256"]==profile["stack_inspector"]["sha256"],"exact original tools")
  bind(a.cold/"toolchain"/"stack-module-compiler",COMPILER);bind(a.cold/"toolchain"/"stack-linker-session",LINKER)
  need((a.cold/"manifest.json").read_bytes()==mr,"whole actual cold manifest");bind(a.cold/"manifest.json")
  bind(a.cold/"runtime.hepta",RUNTIME_PIN)
  names=[x["name"]for x in manifest["units"]];need(len(set(names))==64 and names[0]=="rng03"and names[-1]=="owners","complete original64 unit order")
  need(len(build["units"])==64 and [x["name"]for x in build["units"]]==names and len(build["processes"])==65 and [x["name"]for x in build["processes"]]==names+["link"],"all original65 process identities")
  objects=[];unit_records=[]
  for entry,unit,process in zip(manifest["units"],build["units"],build["processes"][:64]):
   name=entry["name"];src=bind(a.cold/(name+".hepta"));obj=bind(a.cold/(name+".o"));eb=bind(a.cold/(name+".stderr"))
   matches=[v for k,v in package_rows.items()if Path(k).name==Path(entry["path"]).name and v["content"]["sha256"]==entry["sha256"]]
   need(len(matches)==1 and src["content"]==matches[0]["content"]and unit["source_sha256"]==entry["sha256"],"whole actual compiler source equals one original manifest role")
   need(unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0 and obj["content"]["bytes"]==unit["object_bytes"]<=P.ORIGINAL14["object_bytes"]and obj["content"]["sha256"]==unit["object_sha256"],"whole actual object and original object cap")
   need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True and process["stderr_EOF"]is True and process["elapsed_seconds"]<=120,"actual original compiler successful terminal")
   need(process["input_bytes"]==src["content"]["bytes"]and process["input_sha256"]==src["content"]["sha256"]and process["stdout_bytes"]==obj["content"]["bytes"]and process["stdout_sha256"]==obj["content"]["sha256"]and process["stderr_bytes"]==eb["content"]["bytes"]==0 and process["stderr_sha256"]==eb["content"]["sha256"],"complete compiler input/output/EOF binding")
   raw=(a.cold/(name+".o")).read_bytes();need(raw[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",raw,16)==(1,62),"original x86_64 relocatable object");objects.append(raw);unit_records.append(dict(source=src,object=obj,process=process))
  request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);del objects
  req=bind(a.cold/"link.request.bin");need((a.cold/"link.request.bin").read_bytes()==request and len(request)<=P.ORIGINAL14["link_bytes"],"complete exact original64 linker request")
  image_path=a.cold/"heptatorch";image=bind(image_path,IMAGE_PIN);need((build["native_bytes"],build["native_sha256"])==IMAGE_PIN,"exact new image in actual build");ib=image_path.read_bytes();need(0<len(ib)<=P.ORIGINAL14["image_bytes"]and ib[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",ib,16)==(2,62),"complete original bounded executable")
  lp=build["processes"][-1];err=bind(a.cold/"link.stderr")
  need(lp["started"]is True and lp["exit_code"]==0 and lp["stdout_EOF"]is True and lp["stderr_EOF"]is True and lp["elapsed_seconds"]<=120,"actual original linker complete terminal")
  need(lp["input_bytes"]==len(request)and lp["input_sha256"]==pin(request)["sha256"]and lp["stdout_bytes"]==len(ib)and lp["stdout_sha256"]==pin(ib)["sha256"]and lp["stderr_bytes"]==err["content"]["bytes"]==0 and lp["stderr_sha256"]==err["content"]["sha256"],"whole actual linker streams")
  need(build["stack"]["maximum_path_bytes"]<=P.ORIGINAL14["stack_path_bytes"]and build["stack"]["maximum_path_bytes"]+P.ORIGINAL14["stack_reserve_bytes"]<=P.ORIGINAL14["stack_bytes"],"original whole64 stack budget")
  for path,want in build["inputs"].items():bind(Path(path),(want["bytes"],want["sha256"]))
  controls=[]
  for name,want in(("CHECK_NATIVE_ADAM28.py",WORKER),("RUN_NATIVE_ADAM28_ONCE.py",SUPERVISOR),("ORIGINAL_NATIVE_HELPERS.py",HELPER),("ORIGINAL_PIPE_SUPERVISOR.py",PIPE_SUPERVISOR)):
   controls.append(bind(Path(__file__).with_name(name),want))
  bind(a.plan,PLAN);bind(a.reference,REFERENCE);bind(a.client_manifest,CLIENT_MANIFEST);cm=json.loads(a.client_manifest.read_bytes())
  need(len(cm)==14 and {p.name for p in(a.client/"heptatorch").glob("*.py")}==set(cm),"whole candidate client14")
  for name,want in cm.items():r=bind(a.client/"heptatorch"/name,(want["bytes"],want["sha256"]));need(r["content"]==want,"complete candidate client")
  initial=list(inputs.values());final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"all original actual inputs stable through read-only preparation")
  binding=dict(schema="heptatorch.adam-rankn.native65-image-binding.v1",status="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING",runtime=runtime,profile=prof,source_counts=COUNTS,image=image,original14_limits=P.ORIGINAL14,source_units=64,completed_native_processes=65,objects_reused=False,original_build_report=build_binding,original_native_outer_report=native_outer_binding,whole64_objects=unit_records,checked_inputs=initial,native_application_execution_inherited=False,whole_machine_readback_claimed=False,aggregate_cgroup_qualification=False)
  bp=a.output/"NATIVE_IMAGE_BINDING.json";bb=enc(binding);put(bp,bb)
  need(a.run_directory.is_absolute()and not a.run_directory.exists(),"fresh uniquely owned execution directory")
  worker=Path(__file__).with_name("CHECK_NATIVE_ADAM28.py")
  q=dict(schema="heptatorch.adam-rankn.native28-request.v1",worker=dict(path=str(worker),content=pin(worker.read_bytes())),image_binding=dict(path=str(bp),content=pin(bb)),control_inputs=controls,cohort=dict(cases=28,stages_per_case=9,stages=252),limits=LIMITS,native_execution_requested=True,Torch_execution_requested=False,source_VM_execution_requested=False,worker_report_path=str(a.run_directory/"result"/"REPORT.json"),arguments=["--client",str(a.client),"--client-manifest",str(a.client_manifest),"--image",str(image_path),"--binding",str(bp),"--binding-sha256",pin(bb)["sha256"],"--plan",str(a.plan),"--reference",str(a.reference),"--output",str(a.run_directory/"result")])
  qr=enc(q);put(a.output/"REQUEST.json",qr);report.update(status="PASS_READONLY_NATIVE65_BINDING_AND_PREPARED_ADAM28_REQUEST",inputs=initial,image_binding=pin(bb),request=pin(qr),source_counts=COUNTS,units=64,native_process_records=65,image=image["content"])
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>10 or report["wall_seconds"]>15):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","request","image","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
