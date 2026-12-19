#!/usr/bin/env python3
"""Run all unchanged old matrices and the F32 step matrix on the admitted joint3836 build."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("legacy-package","f32-package","legacy-root","legacy-basis","parent","admission","source-package","source-root","build-root","basis","reference48","reference8","reference-beta27","reference-f32","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 config=json.loads((HERE/"candidate.json").read_bytes())
 assert config["native_binding_pending"] is False
 supervisor=a.legacy_package.resolve()/"basis-process.py"
 assert pin(supervisor.read_bytes())==config["supervisor"]
 spec=importlib.util.spec_from_file_location("scalar67legacy_original_process_supervisor",supervisor);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 refs={"public48":a.reference48.resolve(),"wide8":a.reference8.resolve(),"beta27":a.reference_beta27.resolve(),"f32step16":a.reference_f32.resolve()}
 for name,path in refs.items():assert pin(path.read_bytes())==config["references"][name]
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);phases=[];rows=[]
 shared=["--legacy-package",a.legacy_package.resolve(),"--f32-package",a.f32_package.resolve(),"--admission",a.admission.resolve(),"--source-package",a.source_package.resolve(),"--source-root",a.source_root.resolve(),"--build-root",a.build_root.resolve(),"--basis",a.basis.resolve()]
 def phase(name,args):
  folder=out/(name+"-control");folder.mkdir(exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  save(folder/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=1200))
  t=P.execute(argv,folder,1200,cwd=out);save(folder/"terminal.json",t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
  assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
  assert not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 try:
  phase("original-source-admission",[a.legacy_package/"check_source.py","--root",a.legacy_root,"--build-basis",a.legacy_basis,"--parent",a.parent,"--output",out/"original-source-admission.json"])
  original_source=json.loads((out/"original-source-admission.json").read_bytes())
  assert original_source["status"]=="PASS_COMPLETE_SOURCE_EXISTING_COLD_BUILD_AND_ORIGINAL_CONSUMER_INVERSES" and original_source["all_original_plans_observations_readers_comparisons_assertions_unchanged"]
  for name,expected in [
   ("public48",dict(cases=48,cycles=384,snapshots=9312,fields=111744,frames=37536)),
   ("wide8",dict(cases=8,cycles=64,snapshots=1552,fields=18624,frames=6252)),
   ("beta27",dict(cases=16,cycles=128,snapshots=3104,fields=37248,frames=12504)),
   ("f32step16",dict(cases=16,cycles=128,snapshots=3168,fields=38016,frames=12728))]:
   package=a.f32_package if name=="f32step16" else a.legacy_package/name
   native=out/(name+"-native");pure=out/(name+"-pure")
   phase(name+"-native",[HERE/"run_native.py","--matrix",name,*shared,"--output",native])
   n=json.loads((native/"report.json").read_bytes());assert n["source"]==config["source"] and n["native"]==config["native"]
   phase(name+"-pure",[package/"compare_component.py","--native",native,"--reference",refs[name],"--output",pure])
   result=json.loads((pure/"report.json").read_bytes())
   assert result["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS" and result["difference_count"]==0
   assert all(result[k]==v for k,v in expected.items())
   assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(result["negative_controls"])==(5 if name=="f32step16" else 3)
   rows.append(dict(component=name,**{k:result[k] for k in ("status","cases","cycles","snapshots","fields","frames","words","difference_count","negative_controls","audit")},complete_report=pin((pure/"report.json").read_bytes())))
  package=a.legacy_package/"boundary88";native=out/"boundary88-native";pure=out/"boundary88-pure"
  phase("boundary88-native",[HERE/"run_native.py","--matrix","boundary88",*shared,"--output",native])
  n=json.loads((native/"report.json").read_bytes());assert n["source"]==config["source"] and n["native"]==config["native"]
  phase("boundary88-pure",[HERE/"boundary_pure.py","--package",package,"--native",native,"--output",pure])
  result=json.loads((pure/"report.json").read_bytes())
  assert result["status"]=="PASS_ALL_COMPLETE_NATIVE_BOUNDARY_ASSERTIONS_REPLAYED" and (result["cases"],result["frames"],result["snapshots"])==(88,8976,3064)
  assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
  rows.append(dict(component="boundary88",**{k:result[k] for k in ("status","cases","frames","snapshots","audit")},complete_report=pin((pure/"report.json").read_bytes())))
  for name,path in refs.items():assert pin(path.read_bytes())==config["references"][name]
  report=dict(schema="heptatorch.joint3836.frozen-public-matrices.v1",status="PASS_ALL_FIVE_COMPLETE_FROZEN_PUBLIC_MATRICES",source=config["source"],native=config["native"],components=rows,phases=phases,complete_3836_source_and_existing_cold_image_admitted=True,all_66_actual_product_modes_equal=True,existing_build_recompiled=False,original_observers_readers_plans_and_numeric_policies_unchanged=True,references={n:dict(path=str(p),**config["references"][n]) for n,p in refs.items()},Torch_resampled=False,original14_qualification_inherited=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
  save(out/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k!="phases"},sort_keys=True),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_COMPLETE_FROZEN_MATRICES",failure=traceback.format_exc(),phases=phases,components=rows,existing_build_recompiled=False));raise
if __name__=="__main__":main()
