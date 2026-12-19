#!/usr/bin/env python3
"""Supervise source admission, ordinary public reshape36 and strict raw comparison with original budgets."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
HERE=Path(__file__).resolve().parent
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated checked Python")
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("source-root","source-package","build-root","basis","reference-archive","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);inputs={};phases=[];report=dict(status="PENDING",phases=phases,original_phase_seconds=1200,original_outer_seconds=3600)
 def read(path,want=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"whole ordinary source0644")
  raw=path.read_bytes();need(len(raw)==s.st_size and ident(s)==ident(path.lstat()),"whole stable source")
  row=dict(**pin(raw),mode=420,physical=ident(s));key=str(path.resolve())
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"complete fixed input")
  if key in inputs:need(inputs[key]==row,"unchanged input")
  inputs[key]=row;return raw
 try:
  lock=json.loads(read(HERE/"stage-lock.json"));need(not any(p.is_symlink()for p in HERE.rglob("*"))and{p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"stage-lock.json"},"closed entire consumer source stage")
  for row in lock["files"]:read(HERE/row["path"],row)
  read(a.reference_archive,dict(bytes=1927496,sha256="46f754a0b39ff124d59bdef209f196c31afe90548cd532fca27751563f3db20b"))
  need(pin(read(HERE/"basis-process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole unchanged original process supervisor")
  P=module(HERE/"basis-process.py","public84_unchanged_original_supervisor")
  def phase(name,args):
   control=out/(name+"-control");control.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)]
   save(control/"request.json",dict(argv=argv,timeout_seconds=1200,cwd=str(out)))
   actual=P.execute(argv,control,1200,cwd=out,mirror_stderr=False);save(control/"terminal.json",actual);phases.append(dict(name=name,process=actual));save(out/("phases-through-"+name+".json"),phases)
   need(actual.get("started")and actual.get("exit_code")==0 and actual.get("stdout_EOF")and actual.get("stderr_EOF")and actual.get("stderr_bytes")==0 and not any(actual.get(k)for k in BAD),"complete successful original "+name+" process")
  binding_raw=read(HERE/"runtime-binding.json")
  arguments=[HERE/"native/run.py","--source-root",a.source_root,"--source-package",a.source_package,"--build-root",a.build_root,"--basis",a.basis,"--admission-package",HERE/"admission","--binding",HERE/"runtime-binding.json","--binding-sha256",pin(binding_raw)["sha256"]]
  phase("source",[*arguments,"--source-only","--output",out/"source-check"])
  source=json.loads((out/"source-check/report.json").read_bytes());need(source["status"]=="PASS_COMPLETE_SOURCE_AND_PAIRED_ADMISSION"and source["cases"]==36 and not source["native_executed"]and not source["Torch_executed"],"whole source admission result")
  phase("native",[*arguments,"--output",out/"native"])
  native_raw=(out/"native/report.json").read_bytes();native=json.loads(native_raw);need(native["cases"]==len(native["rows"])==36 and native["native_executed"]and not native["Torch_executed"],"complete actual36 native population")
  binding=json.loads(read(HERE/"runtime-binding.json"));image=binding["native"]
  phase("strict",[HERE/"comparison/compare.py","--package",HERE/"native","--actual",out/"native","--reference-archive",a.reference_archive,"--output",out/"strict","--report-bytes",str(len(native_raw)),"--report-sha256",pin(native_raw)["sha256"],"--image-bytes",str(image["bytes"]),"--image-sha256",image["sha256"]])
  strict_raw=(out/"strict/report.json").read_bytes();strict=json.loads(strict_raw)
  need(strict["status"]=="PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12"and strict["cases"]==strict["passed"]==36 and strict["failed"]==0 and strict["fixed_reference_snapshots"]==160 and strict["expected_snapshots"]==179 and strict["fields"]==2240 and strict["negative_atomic_fields"]==126 and strict["difference_count"]==0 and strict["exact_refusals"]==12 and len(strict["negative_controls"])==21 and not strict["forbidden_execution_events"],"complete unchanged24 positive/12 refusal/160 fixed14 snapshots and21 strict controls")
  report.update(status="PASS_RETAIN800_PUBLIC_RESHAPE36_STRICT14",source=binding["source"],native=image,cases=36,positive_cases=24,refusal_cases=12,snapshots=179,fixed_reference_snapshots=160,fields=2240,negative_atomic_fields=126,exact_refusals=12,differences=0,frames=native["frames"],native_report=pin(native_raw),strict_report=pin(strict_raw),source_report=pin((out/"source-check/report.json").read_bytes()),all_original_inputs_and_expectations_unchanged=True,reference_reexecuted=False,original_owner_tables_qualified=False,original35_qualified=False)
 except BaseException:
  report.update(status="FAIL_RETAIN800_PUBLIC_RESHAPE36_CHAIN",error=traceback.format_exc());raise
 finally:
  for path,want in list(inputs.items()):read(Path(path),want)
  report["inputs"]=inputs;report["all_stage_inputs_rechecked"]=True;save(out/"report.json",report)
  print(json.dumps({k:v for k,v in report.items()if k not in("inputs","phases")},sort_keys=True),flush=True)
if __name__=="__main__":main()
