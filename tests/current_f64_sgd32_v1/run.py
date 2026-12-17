#!/usr/bin/env python3
"""Full unchanged original32 on observed3147, or complete original raw replay."""
import argparse,hashlib,json,sys,time,traceback,types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common,adapter
HERE=common.HERE
AUDIT=dict(process_attempts=0,Torch_imports=0)
def forbid(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("pure replay process attempt "+event)
 if event=="import" and args[0].split(".")[0]=="torch":
  AUDIT["Torch_imports"]+=1;raise RuntimeError("Torch forbidden")
def process_reference(output):
 P=common.load(common.ORIGINAL/"process.py","current32_unchanged_process_reference")
 output.mkdir()
 command=[sys.executable,"-I","-S","-B",str(HERE/"reference_stage.py"),"--output",str(output/"reference")]
 common.save(output/"request.json",dict(argv=command,cwd=str(common.ROOT),timeout_seconds=600))
 r=P.execute(command,output,600,cwd=common.ROOT)
 common.need(r["started"] and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and r["stderr_bytes"]==0 and not any(r.get(k) for k in ("error","execution_error","timed_out","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole original strict119 reader terminal")
 raw=common.read(output/"reference/report.json");common.need(common.pin(raw)==common.REFERENCE_REPORT,"whole unchanged119 report")
 return dict(original_report=json.loads(raw),process=r)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);common.arguments(p);p.add_argument("--mode",choices=("native","pure"),required=True);p.add_argument("--native-input",type=Path);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.current3147.original32.complete-gate.v1",status="FAIL_PRESERVED",mode=a.mode,native_executed=a.mode=="native",Torch_executed=False,old_qualification_transferred=False)
 start=time.monotonic()
 try:
  common.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"true isolated32 gate")
  if a.mode=="pure":sys.addaudithook(forbid)
  binding,actual,plan=common.shared(a)
  paths=common.paths(a,binding);before=common.census(paths)
  captures=common.capture(paths,a.output/"complete-source-capture")
  common.save(a.output/"complete-source-map.json",captures)
  if a.mode=="native":
   before_ref=process_reference(a.output/"reference-before")
   def full_pair(paired):
    common.need(Path(paired).resolve()==actual.binary.parent.parent.resolve(),"actual original paired build directory")
    return common.paired(a,binding,actual)
   controller,proof,derived=adapter.controller(full_pair)
   common.save(a.output/"whole-controller-inverse.json",proof)
   (a.output/"whole-controller-derived.py").write_text(derived)
   argv=[str(common.ORIGINAL/"run32.py"),"--paired",str(actual.binary.parent.parent),"--source-index-sha256",a.original_index_sha256,"--output",str(a.output/"controller")]
   saved=sys.argv;sys.argv=argv
   try:code=controller.main()
   finally:sys.argv=saved
   after_ref=process_reference(a.output/"reference-after")
   raw=common.read(a.output/"controller/native/report.json");q=json.loads(raw)
   records=common.inventory(a.output/"controller/native")
   common.save(a.output/"native-inventory.json",records)
   report.update(controller_report=json.loads(common.read(a.output/"controller/report.json")),original_native_report=common.pin(raw),native_inventory=common.identity(a.output/"native-inventory.json"),reference_before=before_ref,reference_after=after_ref,complete_original_controller_inverse=proof)
  else:
   common.need(a.native_input is not None,"complete original native gate required")
   root=a.native_input.resolve();original_report=json.loads(common.read(root/"report.json"))
   common.need(original_report["status"]=="PASS_ACTUAL_CURRENT3147_ALL32_NATIVE" and original_report["mode"]=="native" and original_report["native_executed"] is True,"actual complete32 native gate")
   native_root=root/"controller/native";inventory_raw=common.read(root/"native-inventory.json");recorded=json.loads(inventory_raw)
   common.need(common.pin(inventory_raw)==original_report["native_inventory"] and common.inventory(native_root)==recorded,"every original native artifact full bytes/modes")
   native_raw=common.read(native_root/"report.json");native_q=json.loads(native_raw)
   common.need(common.pin(native_raw)==original_report["original_native_report"],"complete original native numerical report")
   before_pair=common.paired(a,binding,actual);common.save(a.output/"complete-admission-before.json",before_pair)
   before_ref=common.reference_admit(a.output/"reference-before")
   import replay
   # Replay records sessions after each original case constructs them. Keep the
   # shared mutable list returned by install; don't synthesize a session/PID.
   session_groups=[]
   def install(modules,args):
    session_groups.append(replay.install(modules,native_root,args.output))
   driver,proof,derived=adapter.pure_driver(install)
   common.save(a.output/"whole-driver-inverse.json",proof);(a.output/"whole-driver-derived.py").write_text(derived)
   out=a.output/"replayed";out.mkdir()
   arguments=types.SimpleNamespace(build=actual.binary.parent,source_sha256=common.SOURCE,reference=common.ORIGINAL/"reference/fixed32.json",repo=common.ORIGINAL/"repository",output=out,indices=None)
   code=driver.native(arguments)
   common.need(len(session_groups)==1 and len(session_groups[0])==32 and all(s.finished and s.exit_code==0 for s in session_groups[0]),"all original32 captured native sessions fully consumed")
   raw=common.read(out/"report.json");q=json.loads(raw)
   compared=dict(q);common.need(compared["native_executed"] is False and compared["schema"]=="heptatorch.f64-sgd-application.complete-raw-replay.v1","truthful pure metadata")
   compared["native_executed"]=True;compared["schema"]="heptatorch.f64-sgd-application.native.v1"
   common.need(compared==native_q,"complete original native report equality except two declared execution metadata fields")
   frames=replay.compare_frames(native_root,out,32)
   negative=replay.negative_controls(native_root,actual.binary,a.output/"negative-controls")
   common.save(a.output/"negative-controls.json",negative)
   after_ref=common.reference_admit(a.output/"reference-after")
   after_pair=common.paired(a,binding,actual);common.save(a.output/"complete-admission-after.json",after_pair)
   common.need(before_pair==after_pair and common.inventory(native_root)==recorded and common.read(root/"native-inventory.json")==inventory_raw and common.read(native_root/"report.json")==native_raw,"complete native inputs and full paired qualification unchanged")
   common.need(AUDIT==dict(process_attempts=0,Torch_imports=0),"no pure child or Torch activity")
   report.update(original_native_gate=common.identity(root/"report.json"),original_native_report=common.pin(native_raw),native_inventory=common.pin(inventory_raw),pure_report=common.pin(raw),all_original_report_fields_equal=True,complete_frame_equality=frames,actual_raw_negative_controls=negative,reference_before=before_ref,reference_after=after_ref,whole_original_driver_inverse=proof,audit=AUDIT)
  common.need(code==0 and q["status"]=="PASS" and q["cases"]==q["full_population"]==len(q["rows"])==32 and q["selected_indices"]==list(range(32)) and not q["failed"],"entire original32 population")
  common.need(q["frames"]==4138 and q["complete_owner_endpoints"]==8276 and all(x["status"]=="PASS" and x["error"] is None and not x["differences"] and not x.get("finish_error") and not x.get("cleanup_errors") and len(x["steps"])==len(x["held"])==3 and x["native_exit_code"]==0 and x["phase"]=="release" and x["complete_owner_lifetime"]["counts"]==[0,1,0,0,0,1,0,0] for x in q["rows"]),"all original counts/numerical/held aliases/complete eight-table lifetime")
  after=common.census(paths);common.need(after==before,"every complete gate and actual producer source unchanged")
  report.update(status="PASS_ACTUAL_CURRENT3147_ALL32_NATIVE" if a.mode=="native" else "PASS_CURRENT3147_ALL32_COMPLETE_RAW_REPLAY",cases=32,backwards=96,SGD_updates=96,held_gradients=96,frames=q["frames"],complete_Owner_endpoints=q["complete_owner_endpoints"],binding_plan=plan,source_inputs=before,all_source_inputs_unchanged=True,source=dict(bytes=10297811,sha256=common.SOURCE),native=dict(bytes=11776000,sha256=common.IMAGE))
 except BaseException:report["error"]=traceback.format_exc()
 report["elapsed_seconds"]=time.monotonic()-start
 common.save(a.output/"report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","error","mode","cases","frames","complete_Owner_endpoints","elapsed_seconds")}),flush=True)
 return int(report["status"] not in ("PASS_ACTUAL_CURRENT3147_ALL32_NATIVE","PASS_CURRENT3147_ALL32_COMPLETE_RAW_REPLAY"))
if __name__=="__main__":raise SystemExit(main())
