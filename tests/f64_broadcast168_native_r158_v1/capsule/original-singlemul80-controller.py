#!/usr/bin/env python3
"""Execute the frozen new80 admission, original resource gate and complete original raw replay."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink(),"ordinary complete input")
 raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def load(p,name):
 raw=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(p)==raw,"whole module unchanged");return m
def save(p,value):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def complete(receipt,argv):
 return (receipt["argv"]==argv and receipt["started"] is True and receipt["exit_code"]==0
  and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
  and receipt["stderr_bytes"]==0 and not receipt.get("forced_cleanup")
  and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup")
  and not receipt.get("terminated_process_groups") and not receipt.get("timed_out")
  and not receipt.get("execution_error"))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source/native/pure coordinator")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);a=p.parse_args()
 root=a.root.absolute();source=root/"probe";sys.path.insert(0,str(source))
 import binding
 C=binding.config();index=binding.source_spec();bound={str(path):binding.identity(path) for path in binding.source_paths()}
 process_path=binding.ROOT/"tests/current_runtime_process.py"
 need(pin(read(process_path))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original process implementation")
 P=load(process_path,"singlemul80_original_exact_PID_complete_stream_process")
 report=dict(schema="heptatorch.singlemul80.native-and-whole-replay.r157.v1",status="FAIL",error=None,
  source=C["source"],native=C["native"],cases=80,original277_helpers=277,
  original_process=pin(read(process_path)),source_manifest=pin(read(source/"source-index.json")),
  reference_root=C["reference_root"],reference_Torch_rerun=False,old_image_qualification_transferred=False,
  full_pytorch_rewrite_complete=False,processes={})
 def execute(name,argv,timeout):
  directory=root/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
  request=dict(argv=argv,cwd=str(root),timeout_seconds=timeout);save(directory/"request.json",request)
  receipt=P.execute(argv,directory,timeout,cwd=root,mirror_stderr=False)
  report["processes"][name]=receipt;save(directory/"receipt.json",receipt)
  need(complete(receipt,argv),"whole actual "+name+" process and all EOF/cleanup predicates")
  need(json.loads(read(directory/"runner.json"))==receipt,"entire original terminal receipt "+name)
  for stream in ("stdout","stderr"):
   need(pin(read(directory/("runner."+stream)))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"whole original "+stream+" "+name)
  need(read(directory/"runner.stderr")==b"","strict complete "+name+" stderr")
  return receipt
 try:
  execute("preflight",[sys.executable,"-I","-S","-B",str(source/"preflight.py"),"--output",str(root/"source-admission.json")],900)
  admission=json.loads(read(root/"source-admission.json"))
  need(admission["status"]=="PASS_ALL_ORIGINAL_OBSERVER_INVERSES_CURRENT_FIXED215_REFERENCE_AND_PAIRED3400_COLD"
   and admission["all_inputs_unchanged"] and not admission["native_executed"] and not admission["Torch_executed"],"complete original source/reference/cold admission")
  common=[]
  for key,value in C["arguments"].items():common+=["--"+key.replace("_","-"),value]
  common+=["--reference",C["reference_root"]]
  for mode,name in (("native","native80"),("replay","pure80")):
   argv=[sys.executable,"-I","-S","-B",str(source/"gate_stage.py"),"--mode",mode,*common,"--output",str(root/name)]
   if mode=="replay":argv+=["--evidence",str(root/"native80/execution")]
   execute(name,argv,4500)
  native=json.loads(read(root/"native80/execution/report.json"));pure=json.loads(read(root/"pure80/execution/report.json"))
  need(native["status"]=="PASS_80_F64_MULTIPLICATION_BOUNDED_GATE" and pure["status"]=="PASS_80_F64_MULTIPLICATION_BOUNDED_GATE_FULL_RAW_REPLAY"
   and native["results"]==pure["results"],"all unchanged original engine predicates replayed from complete raw endpoints")
  for name,value in (("native80",native),("pure80",pure)):
   need(value["source_sha256"]==C["source"]["sha256"] and value["native_sha256"]==C["native"]["sha256"]
    and value["cases"]==value["sessions"]==80 and value["failed_cases"]==0
    and value["actual_backward_calls"]==204 and value["genuine_Saved_errors"]==16
    and value["successful_backward_calls"]==188 and value["actual_mutations"]==24
    and value["reference_cases"]==80 and value["reference_events"]==240 and value["reference_backwards"]==204
    and value["all80_forward_and_declared_backward_lifecycle_equivalence_claimed"] and value["new_same_shape_single_grad_cases"]==80
    and value["legacy_single_grad_numeric_cases"]==value["unchanged_or_deferred_refusal_cases"]==0
    and value["source_reference_and_cold_inputs_unchanged"] and value["all_frames_and_Owner_bytes_preserved"],
    "entire actual numeric population and explicit original observations "+name)
   for i,row in enumerate(value["results"]):need(json.loads(read(root/name/"execution"/("result-%03d.json"%i)))==row,"every independent whole original case report")
  after={path:binding.identity(path) for path in bound};need(after==bound,"all complete original and new observer inputs unchanged")
  save(root/"inputs-before.json",bound);save(root/"inputs-after.json",after)
  report.update(status="PASS_ALL80_ACTUAL_MULTIPLICATION_AND_FULL_ORIGINAL_RAW_REPLAY",cases=80,events=240,backwards=204,genuine_saved_errors=16,successful_backward_calls=188,mutations=24,
   native_report=pin(read(root/"native80/execution/report.json")),pure_report=pin(read(root/"pure80/execution/report.json")),
   source_admission=pin(read(root/"source-admission.json")),frames=native["frames"],owner_reads=native["owner_reads"],
   mapping_reads=native["mapping_reads"],all_inputs_unchanged=True,inputs=bound,all160_individual_case_reports_reread=True,
   native_executed=True,Torch_executed_here=False,original84word_eight_table_Saved_lifetime_and_all_frame_predicates_preserved=True,
   genuine_refusal_cases_relabelled_as_numeric=False)
 except BaseException:
  report["error"]=traceback.format_exc()
 finally:
  save(root/"report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","cases","events","backwards","frames","owner_reads","error")}),flush=True)
 return int(report["status"]!="PASS_ALL80_ACTUAL_MULTIPLICATION_AND_FULL_ORIGINAL_RAW_REPLAY")
if __name__=="__main__":raise SystemExit(main())
