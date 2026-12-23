#!/usr/bin/env python3
"""Rebuild and execute the bounded F64 selection/partition scope."""
import argparse,concurrent.futures,json,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).absolute().parent
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
c=module(HERE/"build.py","partition_public_build")
def phase(output,name,argv,stdin=None,accepted=(0,),timeout=1200):
 d=output/"phases"/name;d.mkdir(parents=True,exist_ok=False);c.write(d/"request.json",c.encode({"argv":list(map(str,argv)),"stdin":c.pin(stdin)if stdin else None,"timeout_seconds":timeout,"automatic_retry":False}));started=time.monotonic()
 with(d/"stdout").open("xb")as so,(d/"stderr").open("xb")as se:p=subprocess.run(list(map(str,argv)),input=stdin,stdout=so,stderr=se,timeout=timeout,env={"PATH":""})
 r={"exit_code":p.returncode,"seconds":time.monotonic()-started,"stdout":c.pin(c.read(d/"stdout")),"stderr":c.pin(c.read(d/"stderr"))};c.write(d/"process.json",c.encode(r));c.require(p.returncode in accepted,name+" failed; original logs retained");return r
def main():
 c.require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"Python -I -S -B required")
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);ap.add_argument("--compiler",type=Path,required=True);ap.add_argument("--linker",type=Path,required=True);ap.add_argument("--parent",type=Path,required=True,help="Frozen paired_f64_entry_r43_v1 package");ap.add_argument("--torch-python",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 out=c.clean(a.output.absolute());parent=c.clean(a.parent.absolute());torchpython=c.clean(a.torch_python.absolute());c.require(not out.exists(),"absent output")
 idx=c.parse(c.read(HERE/"INPUTS.json",a.inputs_sha256));c.require(idx["schema"]=="heptatorch.f64-partition.source-entry-inputs.r43.v1"and c.membership(HERE)==sorted(["INPUTS.json"]+list(idx["files"])),"complete public package")
 for name,e in idx["files"].items():c.read(c.relative(HERE,name),e)
 source=c.parse(c.read(HERE/"SOURCE_INPUTS.json"));contract=c.parse(c.read(HERE/"CONTROL_INPUTS.json"));out.mkdir(mode=0o700,parents=True);c.write(out/"invocation.json",c.encode({"argv":sys.argv,"executable":sys.executable,"inputs":c.pin(c.read(HERE/"INPUTS.json"))}));report={"schema":"heptatorch.f64-partition.public-run.r43.v1","status":"RUNNING","full_runtime_qualified":False,"default_runtime_promoted":False};phases={}
 try:
  c.read(parent/"INPUTS.json",contract["paired_parent"]["inputs"]);c.read(parent/"build.py",contract["paired_parent"]["entry"])
  phases["restore-paired-source"]=phase(out,"restore-paired-source",[sys.executable,"-I","-S","-B",parent/"build.py","--repository",parent,"--output",out/"paired","--inputs-sha256",contract["paired_parent"]["inputs"]["sha256"],"--restore-only"])
  phases["cold43"]=phase(out,"cold43",[sys.executable,"-I","-S","-B",HERE/"build.py","--compiler",a.compiler.absolute(),"--linker",a.linker.absolute(),"--output",out/"build","--inputs-sha256",a.inputs_sha256])
  cold=c.parse(c.read(out/"build/REPORT.json"));c.require(cold["status"]=="PASS_SOURCE60_PINNED_TOOLS_COLD43"and cold["all42_objects_and_complete_products_byte_identical"],"exact current cold products")
  archive=module(HERE/"archive.py","partition_archive");inverse=module(HERE/"inverse.py","partition_inverse")
  controls=archive.restore(c,contract["controls"],out/"controls");frontend=archive.restore(c,contract["frontend"],out/"frontend");patches=archive.restore(c,contract["patches"],out/"patches")
  delta=c.parse(c.read(patches/"SOURCE_DELTA.json"));iv=inverse.verify(c,delta,patches,out/"paired/candidate",out/"build/candidate");c.write(out/"INVERSE.json",c.encode(iv))
  candidate=out/"build/candidate";image=out/"build/cold-qualification-v1/cold1/heptatorch";imagepin=c.pin(c.read(image,source["native"]["expected_products"]["heptatorch"]));im={"path":str(image),**imagepin}
  c.read(torchpython.resolve(strict=True));probe=subprocess.run([str(torchpython),"-I","-B","-c","import torch,pathlib,json;print(json.dumps({'path':str(pathlib.Path(torch.__file__).parent.parent),'version':torch.__version__,'git':torch.version.git_version}))"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,env={"PATH":""});c.write(out/"torch-probe.stdout",probe.stdout);c.write(out/"torch-probe.stderr",probe.stderr);c.require(probe.returncode==0,"actual Torch environment");torch=c.parse(probe.stdout);c.require((torch["version"],torch["git"])==("2.15.0+cpu","d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"),"fixed actual Torch")
  jobs=[]
  for name,program in[("selection234","run_selection.py"),("original-dag57","run.py")]:
   argv=[torchpython,"-I","-B",controls/"original"/program,"--binary",image,"--bindings-path",frontend,"--torch-path",torch["path"],"--output",out/name]
   if name=="selection234":argv+=["--selection-opcode","61134"]
   jobs.append((name,argv,None,(0,)if name=="selection234"else(0,1,2)))
  ownerplan=c.parse(c.read(controls/"owner16/PLAN.json"));protocolplan=c.parse(c.read(controls/"protocol16/PLAN.json"))
  for backend in("native","torch"):
   rq={"backend":backend,"output":str(out/("owner16-"+backend)),"cases":ownerplan,"client":str(frontend),"image":str(image),"image_sha256":imagepin["sha256"],"owner_path":str(controls/"helpers/owner_observer.py"),"replay_path":str(controls/"helpers/run.py")}
   jobs.append(("owner16-"+backend,[sys.executable if backend=="native"else torchpython,"-I","-B"]+(["-S"]if backend=="native"else[])+[controls/"owner16/worker.py"],c.encode(rq),(0,)))
  pq={"output":str(out/"protocol16"),"client":str(frontend),"image":im,"cases":protocolplan,"owner":{"path":str(controls/"helpers/owner_observer.py"),**c.pin(c.read(controls/"helpers/owner_observer.py"))},"replay":{"path":str(controls/"helpers/run.py"),**c.pin(c.read(controls/"helpers/run.py"))}}
  jobs.append(("protocol16",[sys.executable,"-I","-S","-B",controls/"protocol16/worker.py"],c.encode(pq),(0,)))
  for name,folder,program in[("layout16","layout16","native.py"),("boundary24","boundary24","boundary.py"),("domain-view16","domain-view","self_mul_controls.py"),("domain-leaf16","domain-leaf","self_mul_controls.py")]:
   argv=[sys.executable,"-I","-S","-B",controls/"regression"/folder/program,"--client",candidate/"client","--binary",image,"--expected-image-sha256",imagepin["sha256"],"--output",out/name]
   if name=="boundary24":argv+=["--inputs-sha256",c.pin(c.read(controls/"regression/boundary24/BOUNDARY_INPUTS.json"))["sha256"]]
   jobs.append((name,argv,None,(0,)))
  q52={"root":str(out/"original52"),"binary":str(image),"client":str(frontend),"native_python":sys.executable,"torch_python":str(torchpython),"observer":str(controls/"helpers/owner_client.py"),"controller":c.read(controls/"original52/controller.py").decode(),"worker":c.read(controls/"original52/worker.py").decode(),"plan":c.parse(c.read(controls/"original52/PLAN.json")),"input_directories":[str(frontend),str(image.parent)],"pins":{str(image):imagepin,str(controls/"helpers/owner_client.py"):c.pin(c.read(controls/"helpers/owner_client.py"))}}
  for name,e in contract["frontend"]["members"].items():q52["pins"][str(frontend/name)]={k:e[k]for k in("bytes","sha256")}
  jobs.append(("original52",[sys.executable,"-I","-S","-B",controls/"original52/controller.py"],c.encode(q52),(0,)))
  def execute(job):
   name,argv,stdin,accepted=job;return name,phase(out,name,argv,stdin,accepted)
  with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
   for name,result in pool.map(execute,jobs):phases[name]=result;print(json.dumps({"phase":name,"exit_code":result["exit_code"]}),flush=True)
  selection=c.parse(c.read(out/"selection234/result.json"));c.require(selection["passed"]==selection.get("observations",selection.get("cases"))==234 and selection["sessions"]==33 and not selection["failures"]and selection["source_unchanged"],"all original selection234")
  dag=c.parse(c.read(out/"original-dag57/result.json"));c.require(dag["passed"]==55 and dag.get("observations",dag.get("cases"))==57 and dag["sessions"]==12 and dag["source_unchanged"]and dag["failures"]==contract["original_dag_failures"],"original DAG55/57 and both unchanged failures preserved")
  owner_native=c.parse(c.read(out/"owner16-native/REPORT.json"));owner_torch=c.parse(c.read(out/"owner16-torch/REPORT.json"));frozen_torch=c.parse(c.read(controls/"owner16/TORCH_REFERENCE.json"))
  c.require(owner_torch["torch_version"]==frozen_torch["torch_version"]=="2.15.0+cpu"and owner_torch["torch_git"]==frozen_torch["torch_git"]==torch["git"],"same actual independent Torch")
  c.require([r["id"]for r in owner_native["cases"]]==[r["id"]for r in owner_torch["cases"]]==[r["id"]for r in frozen_torch["cases"]]==[r["id"]for r in ownerplan],"complete actual16 population")
  comparisons=[]
  for actual,reference,frozen in zip(owner_native["cases"],owner_torch["cases"],frozen_torch["cases"]):
   errors=[]
   for key in("source","outputs","creation_grad_enabled","backward","gradients"):
    if actual.get(key)!=reference.get(key)or reference.get(key)!=frozen.get(key):errors.append({"field":key,"native":actual.get(key),"torch":reference.get(key),"frozen_torch":frozen.get(key)})
   if actual.get("operation")!={"ok":True}or reference.get("operation")!={"ok":True}:errors.append({"operation_native":actual.get("operation"),"operation_torch":reference.get("operation")})
   life=actual.get("audit_before_release")is True and actual.get("audit_after_release")is True and actual.get("cleanup_errors")==[]and actual.get("ownership",{}).get("only_descriptor_pages_remain")is True
   replay=actual.get("wire_owner_replay",{}).get("equal")is True
   comparisons.append({"id":actual["id"],"numerical":not errors,"full8_tables_and84_words_release":life,"literal_wire_and_full_raw_replay":replay,"errors":errors})
  c.write(out/"OWNER16_COMPARISON.json",c.encode({"cases":16,"comparisons":comparisons,"actual_Torch_reexecuted":True}))
  c.require(len(comparisons)==16 and all(r["numerical"]and r["full8_tables_and84_words_release"]and r["literal_wire_and_full_raw_replay"]for r in comparisons),"all16 numeric, full owner, and replay")
  protocol=c.parse(c.read(out/"protocol16/REPORT.json"));c.require(protocol["status"]=="PASS_PROTOCOL16_FULL_OWNER_AND_REPLAY"and(protocol["cases"],protocol["passed"],protocol["life"],protocol["replay"],protocol["complete_owner_rollback"])==(16,16,16,16,16),"all16 native protocol full rollback and owner replay")
  regression={}
  for name,count in[("layout16",16),("boundary24",24),("domain-view16",16),("domain-leaf16",16)]:
   rr=c.parse(c.read(out/name/"report.json"));c.require(rr["cases"]==rr["passed"]==count and rr["failed"]==0 and rr["image"]==imagepin,"same-image complete original regression")
   if name=="boundary24":c.require(rr["lifetime_passed"]==rr["full_owner_and_wire_replay_passed"]==24,"boundary24 full owner/replay")
   else:c.require(rr["complete_population"]and all(x["lifetime"]["status"]=="PASS"and x["wire_replay"]is True for x in rr["results"]),"all original lifetime/replay")
   regression[name]={"cases":count,"passed":count,"life":count,"wire":count,"report":c.pin(c.read(out/name/"report.json"))}
  def failure_projection(row):
   result={k:row[k]for k in("id","status","native_status","torch_status","differences")}
   for key in("native_error","torch_error"):
    value=row[key];result[key]=None if value is None else{k:v for k,v in value.items()if k!="traceback"}
   return result
  original52=c.parse(c.read(out/"original52/REPORT.json"));failures=[failure_projection(r)for r in original52["comparisons"]if r["status"]!="PASS"]
  c.require((original52["cases"],original52["passed"],original52["failed"])==(52,45,7)and original52["all_inputs_bytes_and_nine_fields_unchanged"]and all(r["exit_code"]==0 for r in original52["processes"].values())and failures==contract["original52_failures_without_path_tracebacks"],"original52 remains45/52 with exact7 preserved semantic failures")
  c.require(c.membership(candidate)==sorted(source["members"])and c.membership(frontend)==sorted(contract["frontend"]["members"])and c.membership(controls)==sorted(contract["controls"]["members"])and c.membership(patches)==sorted(contract["patches"]["members"]),"all restored memberships unchanged")
  independent=c.parse(c.read(controls/"independent/broad-REPORT.json",contract["independent_broad_report"]))
  c.require(independent["status"]=="PASS_ALL192_AND_ORIGINAL2130_PLUS14"and independent["functions"]==3985 and independent["external_calls"]==32322 and{k:independent["products"]["image"][k]for k in("bytes","sha256")}==imagepin,"separate broad report binds exact image")
  c.stable()
  report.update(status="PASS_COLD43_SELECTION234_OWNER16_PROTOCOL16_REGRESSION72_WITH_ORIGINAL_FAILURES_PRESERVED",image=imagepin,source_files=60,functions=3985,units=42,native_build_processes=43,external_calls=32322,headroom=446,all42_native_objects_reproduced=True,full60_inverse=iv,actual_Torch_reexecuted=True,original_selection={"observations":234,"passed":234,"sessions":33},owner16={"cases":16,"numerical":16,"full_lifetime":16,"full_wire_raw_replay":16},protocol16={"cases":16,"passed":16,"full_rollback":16,"full_lifetime":16,"full_wire_raw_replay":16},regression72=regression,original_dag={"observations":57,"passed":55,"failed":2,"failures":dag["failures"]},original52={"cases":52,"passed":45,"failed":7,"failures":failures},source_client_modules=13,explicit_API_client_modules=14,all_input_bytes_and_nine_fields_unchanged=True,all14_resource_limits_unchanged=True,phases=phases,independent_broad_report=contract["independent_broad_report"],broad_reexecuted_by_this_entry=False,repository_default_client_replaced=False)
  result=c.write(out/"REPORT.json",c.encode(report));print(json.dumps({"status":report["status"],"report":result,"image":imagepin}),flush=True);return 0
 except BaseException as error:
  report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()},phases=phases);c.write(out/"REPORT.json",c.encode(report));raise
if __name__=="__main__":raise SystemExit(main())
