#!/usr/bin/env python3
"""Read completed 96c6d961 lowprecision source113/native65 in full; no execution or new qualification."""
import argparse,hashlib,importlib.util,json,os,resource,signal,stat,struct,time,traceback
from pathlib import Path,PurePosixPath
PROFILE_PIN=(137592,"0bb133c762607c5b2e12db1ca1fa29e88408c089d225f0f150230a10a0e3cd45")
RUNTIME_PIN=(15948477,"96c6d961ac8c1817d3a9738ea0d92b6b65fcc826dafab9e006eac627209451f5")
BUILD_PIN=(109478,"c7c7f1baa3840bbc7d3e4015b3c7bf12f5c187e36498804626941ad9c2c536a8")
IMAGE_PIN=(16515072,"a68e3f5f44b4ef79b5687a80696d194717410bc68f779c7d758e0be694140a2b")
NATIVE_REPORT_PIN=(227050,"11e2f068b93ccbaf1fb19dcf693a82dab815c3ab3ee68532c5a8e79a9dc837e0")
COUNTS=dict(functions=4580,blocks=44684,instructions=211154,units_planned=64)
COMPILER=(716800,"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d")
LINKER=(450560,"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322")
HELPER=(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13")
WORKER=(25019,"79b93e56df7440fd70b6868dbae41373988d6e12b8252cbdc8d2e2474beb9581")
SUPERVISOR=(4544,"07b8dbf52c6d8fec203ed2107fb76ef595b16f29a10e87f3a8def2092cd30f8f")
PIPE_SUPERVISOR=(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")
PLAN=(13069,"8e8d68bce985a8d16146be6e759f7c3b799d1410b4068080b3d276baf42c89dd")
REFERENCE=(637098,"0a066036b0dc9371252716c3d19b866fe280237acf72ff809d8e69e4b7c0d945")
CLIENT_MANIFEST=(2683,"2d55c0af581c88e16a962927f8269bd027e82a0dfd35e9ed9c8912bb2c9f6f97")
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
 for k in("package","cold","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-lowprecision.prepare-readonly-image.v2-half-opmath",status="FAIL",native_execution=False,Torch_execution=False,source_VM_execution=False,whole_machine_readback=False,new_qualification=False,inputs=[])
 try:
  hp=Path(__file__).with_name("PROC_EXIT_NATIVE_HELPERS.v2.py");hb=hp.read_bytes();need((len(hb),pin(hb)["sha256"])==HELPER,"fixed original helper")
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
  need(build["source_sha256"]==RUNTIME_PIN[1]and build["manifest_sha256"]==pin(mr)["sha256"]and build["complete_core_bodies_matched"]==4580,"same complete source and all body matches")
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
  initial=list(inputs.values());final=[P.binding(Path(x["path"]))for x in initial];need(final==initial,"all original actual inputs stable through read-only preparation")
  binding=dict(schema="heptatorch.adam-lowprecision.native65-image-binding.v1",status="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING",runtime=runtime,profile=prof,source_counts=COUNTS,image=image,original14_limits=P.ORIGINAL14,source_units=64,completed_native_processes=65,objects_reused=False,original_build_report=build_binding,original_native_outer_report=native_outer_binding,whole64_objects=unit_records,checked_inputs=initial,native_application_execution_inherited=False,whole_machine_readback_claimed=False,aggregate_cgroup_qualification=False)
  bp=a.output/"NATIVE_IMAGE_BINDING.json";bb=enc(binding);put(bp,bb)
  report.update(status="PASS_READONLY_COMPLETE113_NATIVE65_BINDING",inputs=initial,image_binding=pin(bb),source_counts=COUNTS,units=64,native_process_records=65,image=image["content"])
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>10 or report["wall_seconds"]>15):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","request","image","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
