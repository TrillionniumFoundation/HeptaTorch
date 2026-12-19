#!/usr/bin/env python3
"""Run the frozen 48/8/beta27/88 matrices on an existing complete 3815 paired build."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("root","build-basis","parent","basis-source","reference48","reference8","reference-beta27","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 config=json.loads((HERE/"candidate.json").read_bytes())
 assert pin((HERE/"basis-process.py").read_bytes())==config["supervisor"]
 spec=importlib.util.spec_from_file_location("joint3815_original_process_supervisor",HERE/"basis-process.py");P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 refs={"public48":a.reference48.resolve(),"wide8":a.reference8.resolve(),"beta27":a.reference_beta27.resolve()}
 for name,path in refs.items():assert pin(path.read_bytes())==config["references"][name]
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);phases=[];rows=[]
 shared=["--root",a.root.resolve(),"--build-basis",a.build_basis.resolve(),"--parent",a.parent.resolve(),"--basis-source",a.basis_source.resolve()]
 def phase(name,args):
  folder=out/(name+"-control");folder.mkdir(exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  save(folder/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=1200))
  t=P.execute(argv,folder,1200,cwd=out);save(folder/"terminal.json",t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
  assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
  assert not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 try:
  for name,expected in [
   ("public48",dict(cases=48,cycles=384,snapshots=9312,fields=111744,frames=37536)),
   ("wide8",dict(cases=8,cycles=64,snapshots=1552,fields=18624,frames=6252)),
   ("beta27",dict(cases=16,cycles=128,snapshots=3104,fields=37248,frames=12504))]:
   package=HERE/name;native=out/(name+"-native");pure=out/(name+"-pure")
   phase(name+"-native",[package/"run_native.py",*shared,"--output",native])
   phase(name+"-pure",[package/"compare_component.py","--native",native,"--reference",refs[name],"--output",pure])
   result=json.loads((pure/"report.json").read_bytes())
   assert result["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS" and result["difference_count"]==0
   assert all(result[k]==v for k,v in expected.items())
   assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(result["negative_controls"])==3
   rows.append(dict(component=name,**{k:result[k] for k in ("status","cases","cycles","snapshots","fields","frames","words","difference_count","negative_controls","audit")},complete_report=pin((pure/"report.json").read_bytes())))
  package=HERE/"boundary88";native=out/"boundary88-native";pure=out/"boundary88-pure"
  phase("boundary88-native",[package/"run_native.py",*shared,"--output",native])
  phase("boundary88-pure",[package/"pure.py","--package",package,"--native",native,"--output",pure])
  result=json.loads((pure/"report.json").read_bytes())
  assert result["status"]=="PASS_ALL_COMPLETE_NATIVE_BOUNDARY_ASSERTIONS_REPLAYED" and (result["cases"],result["frames"],result["snapshots"])==(88,8976,3064)
  assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
  rows.append(dict(component="boundary88",**{k:result[k] for k in ("status","cases","frames","snapshots","audit")},complete_report=pin((pure/"report.json").read_bytes())))
  for name,path in refs.items():assert pin(path.read_bytes())==config["references"][name]
  report=dict(schema="heptatorch.joint3815.frozen-matrices.v1",status="PASS_ALL_COMPLETE_FROZEN_MATRICES",source=config["source"],native=config["native"],components=rows,phases=phases,original_public14_image_admission_preserved=True,all_66_actual_product_modes_equal=True,existing_build_recompiled=False,original_observers_readers_plans_and_numeric_policies_unchanged=True,references={n:dict(path=str(p),**config["references"][n]) for n,p in refs.items()},Torch_resampled=False,original14_qualification_inherited=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
  save(out/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k!="phases"},sort_keys=True),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_COMPLETE_FROZEN_MATRICES",failure=traceback.format_exc(),phases=phases,components=rows,existing_build_recompiled=False));raise
if __name__=="__main__":main()
