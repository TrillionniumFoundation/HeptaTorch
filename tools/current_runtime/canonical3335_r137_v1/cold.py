#!/usr/bin/env python3
"""Execute two canonical-interface cold builds and the unchanged admit_build gate."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError("use isolated unoptimized Python")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("partition","compiler","linker","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();os.umask(0o022);a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
 S=module(HERE/"prepare.py","canonical3335_preparation");index_raw,index=S.check_package();policy=json.loads(S.read(HERE/"policy.json"))
 P=module(HERE/"process.py","canonical3335_unchanged_process")
 S.need(S.pin(S.read(HERE/"process.py"))==policy["supervisor"],"complete original process supervisor")
 inputs={str(HERE/n):w for n,w in index["files"].items()};inputs[str(HERE/"source-index.json")]=S.pin(index_raw)
 for n in ("compiler","linker"):
  path=getattr(a,n).absolute();S.need(S.pin(S.read(path))==policy[n],"complete fixed native tool");inputs[str(path)]=policy[n]
 phases=[];builds={}
 def phase(name,script,args):
  logs=a.output/"processes"/name;logs.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)]
  S.save(logs/"request.json",dict(argv=argv,cwd=str(a.output),timeout_seconds=2400))
  t=P.execute(argv,logs,2400,cwd=a.output,mirror_stderr=True);S.save(logs/"terminal.json",t);phases.append(dict(phase=name,terminal=t))
  for ch in ("stdout","stderr"):S.need(S.pin(S.read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete actual phase stream")
  S.need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual complete phase: "+name)
  print(json.dumps(dict(phase=name,status="PASS",seconds=t["elapsed_seconds"])),flush=True)
 def inventory(root):
  result={}
  for p in sorted(root.rglob("*")):
   S.need(not p.is_symlink(),"direct complete cold product")
   if p.is_file() and p.name!="build.json":result[p.relative_to(root).as_posix()]=dict(mode=stat.S_IMODE(p.stat().st_mode),**S.pin(S.read(p)))
  return result
 result=dict(schema="heptatorch.canonical3335.paired-build-original-admission.r137.v1",status="FAIL",error=None,actual_native_application_executed=False,full_pytorch_rewrite_complete=False)
 try:
  checkout=a.output/"checkout"
  phase("prepare",HERE/"prepare.py",["--partition",a.partition.absolute(),"--output",checkout])
  prepared=json.loads(S.read(checkout/"preparation.json"));S.need(prepared["status"]=="PASS_COMPLETE_SOURCE_ONLY" and prepared["entire_original_admit_build_function_unchanged"],"complete canonical preparation")
  Q=module(checkout/"tools/current_runtime/qualification.py","canonical3335_original_qualification")
  for label in ("native-first","native-second"):
   d=a.output/label
   phase(label,checkout/"tools/current_runtime/build.py",["--manifest",checkout/"tools/current_runtime/source/manifest.json","--source-root",checkout/"tools/current_runtime/source","--compiler",a.compiler.absolute(),"--linker",a.linker.absolute(),"--output",d])
   raw=S.read(d/"build.json");n=json.loads(raw);bound={}
   def bind(path,expected=None):
    p=Path(path).resolve();body=S.read(p);identity=S.pin(body)
    if expected is not None:S.need(identity["sha256"]==expected,"whole qualification expected identity")
    S.need(str(p) not in bound or bound[str(p)]==identity,"whole qualification input stable");bound[str(p)]=identity;return body
   actual=Q.admit_build(d,bind,S.pin(raw)["sha256"])
   S.need(actual==n and n["functions"]==3335 and n["units_planned"]==29 and n["native_sha256"]==policy["native"]["sha256"],"entire original canonical admission")
   S.need(n["manifest_sha256"]==prepared["manifest"]["sha256"] and S.pin(S.read(d/"heptatorch"))==policy["native"],"actual frozen manifest and native result")
   for path,want in bound.items():S.need(S.pin(S.read(path))==want,"all full qualification inputs unchanged")
   admitted=dict(schema="heptatorch.canonical3335.original-admit-build.r137.v1",status="PASS_ORIGINAL_ADMIT_BUILD",qualification=prepared["qualification"],original_qualification=prepared["original_qualification"],entire_original_admit_build_function_unchanged=True,actual_build=S.pin(raw),source=prepared["source"],native=S.pin(S.read(d/"heptatorch")),manifest=prepared["manifest"],bound_inputs=bound,all_inputs_unchanged=True,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
   ap=a.output/(label+"-admission.json");S.save(ap,admitted)
   products=inventory(d);required={"heptatorch","runtime.hepta","manifest.json","link.request.bin","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"}
   for unit in n["units"]:required.update(unit["name"]+suffix for suffix in (".hepta",".o",".stderr"))
   S.need(set(products)==required and len(products)==94,"complete exact canonical products")
   builds[label]=dict(native=S.pin(S.read(d/"heptatorch")),build=S.pin(raw),admission=S.pin(S.read(ap)),units=n["units_planned"],products=products)
  S.need(builds["native-first"]["products"]==builds["native-second"]["products"],"every cold product and mode is identical")
  for rel,want in prepared["staged_files"].items():
   p=checkout/rel;S.need(dict(mode=stat.S_IMODE(p.stat().st_mode),**S.pin(S.read(p)))==want,"complete staged checkout unchanged")
  for path,want in prepared["source_inputs"].items():S.need(S.pin(S.read(path))==want,"whole original partition input unchanged")
  for path,want in inputs.items():S.need(S.pin(S.read(path))==want,"complete tool and producer inputs unchanged")
  result.update(status="PASS_TWO_COLD_BUILDS_AND_ORIGINAL_CANONICAL_ADMISSION",source=prepared["source"],native=policy["native"],manifest=prepared["manifest"],preparation=S.pin(S.read(checkout/"preparation.json")),builds=builds,complete_products_identical=True,both_original_admit_build_calls_passed=True,all_inputs_unchanged=True,numerical_qualification_transferred=False)
 except BaseException:result["error"]=traceback.format_exc()
 result["processes"]=phases;S.save(a.output/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","source","native","manifest","error")}),flush=True)
 raise SystemExit(int(result["status"]!="PASS_TWO_COLD_BUILDS_AND_ORIGINAL_CANONICAL_ADMISSION"))
if __name__=="__main__":main()
