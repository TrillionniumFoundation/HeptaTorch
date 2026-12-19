#!/usr/bin/env python3
"""Build retained800 joint3836 and execute every frozen public regression matrix."""
import argparse,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREP=dict(bytes=11004,sha256="1de37475baa6a670098b0d1d2c5bd346e674a1190fea7daf5efab46969e0cecc")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("run with python3 -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,default=HERE.parents[3]);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 if pin((HERE/"prepare.py").read_bytes())!=PREP:raise ValueError("complete unchanged preparation primitives")
 M=module(HERE/"prepare.py","joint3836_reproduction_primitives")
 repository=a.repository.resolve(strict=True);out=a.output.absolute();M.need(not out.exists()and not out.is_symlink(),"choose a fresh output")
 os.umask(0o022);inputs={}
 def read(path,want=None):
  raw=M.stable_read(path,want);name=str(path.resolve())
  if name in inputs:M.need(inputs[name]==pin(raw),"whole source input unchanged")
  inputs[name]=pin(raw);return raw
 config=json.loads(read(HERE/"regressions.json"))
 M.need(config["schema"]=="heptatorch.joint3836-retain800.portable-reproduction.v1"and config["preparation"]==PREP,"complete frozen reproduction contract")
 for name,want in (("prepare.py",PREP),("build.py",config["builder"]),("prepare_matrices.py",config["matrix_preparation"]),("matrix-inputs.json",config["matrix_inputs"])):read(HERE/name,want)
 read(Path(__file__))
 supervisor=repository/"tools/current_runtime/combined_scalar67_ad3836_v1/native-package-v2-retain800/basis-process.py"
 read(supervisor,config["supervisor"]);P=module(supervisor,"joint3836_reproduction_original_supervisor")
 M.need((config["original_phase_timeout_seconds"],config["build_timeout_seconds"],config["matrix_timeout_seconds"])==(1200,11000,15000),"unchanged original phase budgets")
 out.mkdir(parents=True,exist_ok=False);phases=[]
 def phase(name,args,timeout):
  C=out/(name+"-control");C.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  M.save(C/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=timeout))
  t=P.execute(argv,C,timeout,cwd=out,mirror_stderr=False);M.save(C/"terminal.json",t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
  M.need(t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0 and not any(t.get(k)for k in BAD),"complete original process succeeded: "+name)
 def copy_package(name,key):
  root=repository/M.relative(config[key+"_source_path"]);destination=out/name
  rows=config[key+"_sources"];M.need(len(rows)==len({r["path"]for r in rows})==9,"complete explicit nine-file adapter package")
  for row in rows:
   rel=M.relative(row["path"]);M.need(row["mode"]==0o644,"frozen source mode")
   M.write_new(destination/rel,read(root/rel,row),row["mode"])
  M.need({q.relative_to(destination).as_posix()for q in destination.rglob("*")if q.is_file()}=={r["path"]for r in rows},"complete fresh adapter source population")
  return destination
 try:
  matrix=copy_package("matrix-source","matrix");admission=copy_package("admission","admission")
  candidate=json.loads(M.stable_read(matrix/"candidate.json"))
  M.need(candidate["source"]==config["source"]and candidate["native"]==config["native"]and candidate["native_binding_pending"]is False,"all matrix source and image bindings")
  M.stable_read(admission/"admission.py",candidate["admission"])
  phase("fresh-paired-build",[HERE/"build.py","--repository",repository,"--output",out/"build"],config["build_timeout_seconds"])
  build_raw=M.stable_read(out/"build/report.json");build=json.loads(build_raw)
  M.need(build["status"]=="PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD"and build["source"]==config["source"]and build["native"]==config["native"]and build["projected"]==config["projected"],"actual complete source and paired image")
  M.need(build["all_original800_definitions_retained"]and build["paired_products"]==66 and build["compiler_linker_processes"]==64,"all original800 definitions and complete paired products")
  phase("complete-matrix-inputs",[HERE/"prepare_matrices.py","--repository",repository,"--output",out/"matrix-inputs"],config["original_phase_timeout_seconds"])
  prepared_raw=M.stable_read(out/"matrix-inputs/report.json");prepared=json.loads(prepared_raw)
  M.need(prepared["status"]=="PASS_ALL_COMPLETE_PORTABLE_MATRIX_INPUTS"and prepared["files"]==184 and prepared["all_inputs_unchanged"],"all original fixed source and reference inputs")
  cold=out/"build/inputs";fixed=out/"matrix-inputs";refs=fixed/"references"
  phase("all-five-frozen-matrices",[matrix/"run_all.py",
   "--legacy-package",fixed/"legacy","--f32-package",fixed/"f32","--legacy-root",cold/"step67",
   "--legacy-basis",cold/"build-basis","--parent",cold/"parent3811/source-v2/aggregate.hepta",
   "--admission",admission/"admission.py","--source-package",cold/"package",
   "--source-root",out/"build/source","--build-root",out/"build/native/build","--basis",cold/"build-basis",
   "--reference48",refs/"public48.json","--reference8",refs/"wide8.json",
   "--reference-beta27",refs/"beta27.json","--reference-f32",refs/"f32step16.json",
   "--output",out/"regressions"],config["matrix_timeout_seconds"])
  raw=M.stable_read(out/"regressions/report.json");result=json.loads(raw)
  M.need(result["status"]=="PASS_ALL_FIVE_COMPLETE_FROZEN_PUBLIC_MATRICES"and len(result["components"])==5 and len(result["phases"])==11,"all original eleven source/native/pure phases")
  M.need(result["source"]==config["source"]and result["native"]==config["native"]and result["Torch_resampled"]is False,"actual image and unchanged complete reference bindings")
  for path,want in list(inputs.items()):read(Path(path),want)
  report=dict(schema="heptatorch.joint3836-retain800.portable-reproduction-result.v1",status="PASS_FRESH_BUILD_AND_ALL_FIVE_FROZEN_MATRICES",source=config["source"],native=config["native"],projected=config["projected"],all_original800_definitions_retained=True,paired_products=66,compiler_linker_processes=64,complete_build_report=pin(build_raw),complete_input_report=pin(prepared_raw),complete_matrix_report=pin(raw),components=result["components"],phases=phases,inputs=inputs,all_inputs_unchanged=True,Torch_resampled=False,original14_qualification_inherited=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
  M.save(out/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k not in("phases","inputs")},sort_keys=True),flush=True)
 except BaseException:
  M.save(out/"failure.json",dict(status="FAIL_COMPLETE_PORTABLE_REPRODUCTION",phases=phases,error=traceback.format_exc()));raise
if __name__=="__main__":main()
