#!/usr/bin/env python3
"""Rebuild complete 3335 repository source and run both original canonical build gates."""
import argparse,importlib.util,json,os,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("use Python -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("compiler","linker","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();os.umask(0o022);a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
 S=module(HERE/"compose.py","portable3335_complete_source");lock_raw,lock=S.check_inputs();policy_raw=S.read(HERE/"policy.json");policy=json.loads(policy_raw)
 P=module(ROOT/"tools/current_runtime/unified_profiles_r126_v1/process.py","portable3335_unchanged_process");stages=[]
 def phase(label,script,args,timeout):
  logs=a.output/"processes"/label;logs.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)];S.save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=timeout))
  t=P.execute(argv,logs,timeout,cwd=ROOT,mirror_stderr=True);S.save(logs/"terminal.json",t);stages.append(dict(phase=label,terminal=t))
  for ch in ("stdout","stderr"):S.need(S.pin(S.read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete actual process stream")
  S.need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual phase: "+label)
  print(json.dumps(dict(phase=label,exit_code=0)),flush=True)
 result=dict(schema="heptatorch.portable3335.full-source-and-canonical-build.r138.v1",status="FAIL",error=None,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 try:
  phase("complete-checkout-source",HERE/"compose.py",["--output",a.output/"composed"],3000)
  sraw=S.read(a.output/"composed/source-admission.json");sr=json.loads(sraw)
  S.need(sr["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and sr["source"]==policy["source"] and sr["source_from_complete_checkout_only"] and sr["all_original671_inputs_unchanged"],"complete actual source lineage")
  phase("both-canonical-cold-builds",ROOT/"tools/current_runtime/canonical3335_r137_v1/cold.py",["--partition",a.output/"composed/partition","--compiler",a.compiler.absolute(),"--linker",a.linker.absolute(),"--output",a.output/"paired"],1200)
  craw=S.read(a.output/"paired/report.json");cr=json.loads(craw)
  S.need(cr["status"]=="PASS_TWO_COLD_BUILDS_AND_ORIGINAL_CANONICAL_ADMISSION" and cr["both_original_admit_build_calls_passed"] and cr["complete_products_identical"] and cr["all_inputs_unchanged"],"both original canonical admission gates")
  S.need(cr["source"]==policy["source"] and cr["native"]==policy["native"] and cr["manifest"]==policy["manifest"],"complete fixed source and image")
  S.need(S.check_inputs()[0]==lock_raw and S.read(HERE/"policy.json")==policy_raw,"all complete source dependencies unchanged")
  result.update(status="PASS_COMPLETE_SOURCE_AND_ORIGINAL_CANONICAL_COLD_PAIR",source=cr["source"],native=cr["native"],manifest=cr["manifest"],functions=3335,units=29,source_admission=S.pin(sraw),canonical_pair=S.pin(craw),source_from_complete_checkout_only=True,all_inputs_unchanged=True,both_original_admit_build_calls_passed=True,complete_products_identical=True)
 except BaseException:result["error"]=traceback.format_exc()
 result["processes"]=stages;S.save(a.output/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","source","native","manifest","error")}),flush=True)
 raise SystemExit(int(result["status"]!="PASS_COMPLETE_SOURCE_AND_ORIGINAL_CANONICAL_COLD_PAIR"))
if __name__=="__main__":main()
