#!/usr/bin/env python3
"""One full-source stage under the unchanged original process supervisor."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(path,value):
 with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
 path.chmod(0o644)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked isolated Python")
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("parent-source-root","parent-build-root","parent-source-package","parent-admission-package","basis","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);inputs={}
 def read(path,want=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"whole regular source mode")
  raw=path.read_bytes();need(identity(s)==identity(path.lstat())and len(raw)==s.st_size,"complete stable source read")
  row=dict(**pin(raw),physical=identity(s),mode=420);key=str(path.resolve())
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"whole source identity")
  if key in inputs:need(inputs[key]==row,"source unchanged")
  inputs[key]=row;return raw
 lock=json.loads(read(HERE/"stage-lock.json"))
 need({x.relative_to(HERE).as_posix()for x in HERE.rglob("*")if x.is_file()}=={x["path"]for x in lock["files"]}|{"stage-lock.json"}and not any(x.is_symlink()for x in HERE.rglob("*")),"complete closed source stage")
 for row in lock["files"]:read(HERE/row["path"],row)
 need(pin(read(HERE/"basis-process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire unchanged original supervisor")
 control=out/"control";control.mkdir();P=module(HERE/"basis-process.py","reshape113_original_process_supervisor")
 argv=[sys.executable,"-I","-S","-B",str(HERE/"source_stage.py")]
 for name in("parent-source-root","parent-build-root","parent-source-package","parent-admission-package","basis"):argv.extend(["--"+name,str(getattr(a,name.replace("-","_")).resolve(strict=True))])
 argv.extend(["--output",str(out/"source")]);save(control/"request.json",dict(argv=argv,timeout_seconds=1200,cwd=str(out),outer_timeout_seconds=3600))
 receipt=P.execute(argv,control,1200,cwd=out,mirror_stderr=False);save(control/"terminal.json",receipt)
 good=receipt.get("started")and receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and receipt.get("stderr_bytes")==0 and not any(receipt.get(k)for k in BAD)
 report=dict(schema="heptatorch.joint3838.incoming-counter.supervised-source.v1",status="PASS"if good else"FAIL",process=receipt,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,inputs=inputs)
 if good:
  source_raw=(out/"source/source-admission.json").read_bytes();source=json.loads(source_raw)
  need(source["status"]=="PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE"and source["functions"]==3838 and source["whole_component_projections"] and source["whole_parent_source_inverse"]and source["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"complete successful original source gate")
  report.update(source_report=pin(source_raw),source=source["source"],source_checks=source["source_checks"])
 for path,want in list(inputs.items()):read(Path(path),want)
 report["all_stage_inputs_rechecked"]=True;save(out/"report.json",report)
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","process")},sort_keys=True),flush=True)
 need(good,"full current source stage failed; original streams and terminal preserved")
if __name__=="__main__":main()
