#!/usr/bin/env python3
"""Reject whole-function SSA faults and compile every physical unit before ancestor gates."""
import argparse,importlib.util,json,struct,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMPILER_PATH=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
def save(path,value):
 with path.open("x") as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def run(source,expected,output):
 spec=importlib.util.spec_from_file_location("incoming_cache1179_native_compiler_preflight_project",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec"),p.__dict__)
 p.need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12),
 "fixed isolated unoptimized CPython3.12")
 output.mkdir(parents=True,exist_ok=False);processes=[];watched=p.verify_inputs()
 try:
  source=source.resolve(strict=True);raw=p.read(source,expected);watched[source]=raw
  p.need(expected==p.source_sha256(),"entire final source contract")
  parsed=p.generic_parse(raw);sigs=p.signatures(parsed["definitions"],watched)
  census=[p.alpha().audit(body,sigs,True) for body in parsed["definitions"].values()]
  save(output/"global-ssa-census.json",census)
  original=p.module(HERE/"generic_preflight.py",p.sha(p.read(HERE/"generic_preflight.py")),"incoming_cache1179_original_generic_preflight")
  prior=original.run(source,expected,output/"original-parser-and-partition")
  unit_root=output/"original-parser-and-partition/source"
  def bind(path,pin=None):
   value=p.read(path,pin);p.need(path not in watched or watched[path]==value,"one complete preflight input identity")
   watched[path]=value;return value
  manifest=json.loads(bind(unit_root/"manifest.json"))
  runtime,units,summary=p.builder().check_sources(manifest,unit_root,bind)
  p.need(runtime==raw and len(units)==prior["units"] and len(units)>=3,"complete original declared physical unit partition")
  compiler=bind(COMPILER_PATH,p.COMPILER);exe=output/"stack-module-compiler"
  exe.write_bytes(compiler);exe.chmod(0o500)
  objects=output/"objects";objects.mkdir()
  for entry,unit,description in units:
   name=entry["name"];started=time.monotonic()
   child=subprocess.run([str(exe)],input=unit,capture_output=True,cwd=objects,env={"PATH":""},timeout=120)
   (objects/(name+".hepta")).write_bytes(unit);(objects/(name+".o")).write_bytes(child.stdout)
   (objects/(name+".stderr")).write_bytes(child.stderr)
   row=dict(name=name,input_sha256=p.sha(unit),input_bytes=len(unit),exit_code=child.returncode,
    seconds=time.monotonic()-started,timeout_seconds=120,timed_out=False,stdout_EOF=True,stderr_EOF=True,
    stdout_bytes=len(child.stdout),stdout_sha256=p.sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=p.sha(child.stderr))
   processes.append(row);save(objects/(name+".process.json"),row)
   p.need(child.returncode==0 and not child.stderr,"fixed native compiler accepts all complete physical units")
   p.need(len(child.stdout)>=64 and child.stdout[:6]==b"\x7fELF\x02\x01" and
    struct.unpack_from("<H",child.stdout,16)[0]==1 and struct.unpack_from("<H",child.stdout,18)[0]==62 and
    len(child.stdout)<=p.builder().LIMITS["object_bytes"],"entire original x86-64 relocatable object constraints")
  p.need(all(p.read(path)==value for path,value in watched.items()),"all source and compiler inputs unchanged")
  result=dict(status="PASS_FIXED1179_INCOMING_CACHE_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY",
   source_sha256=expected,functions=p.FUNCTIONS,blocks=parsed["blocks"],units=len(units),
   all_block_parameters_and_instruction_definitions_unique=True,original_parser_partition_report=prior,
   complete_generic_summary=summary,compiler_sha256=p.COMPILER,processes=processes,
   input_manifest={str(path):dict(bytes=len(value),sha256=p.sha(value)) for path,value in watched.items()},
   linker_executed=False,native_runtime_executed=False,objects_reused_by_cold_build=False,
   numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(output/"report.json",result)
  print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","units")},sort_keys=True),flush=True)
  return result
 except BaseException:
  save(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,native_runtime_executed=False));raise
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--source",type=Path,required=True)
 a.add_argument("--expected-source-sha256",required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 run(args.source,args.expected_source_sha256,args.output)
if __name__=="__main__":main()
