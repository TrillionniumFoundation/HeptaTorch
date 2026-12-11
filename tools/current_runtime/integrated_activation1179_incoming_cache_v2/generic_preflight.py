#!/usr/bin/env python3
"""Run the frozen generic aggregate parser and physical partition before ancestor controls."""
import argparse,hashlib,importlib.util,json,os,re,stat,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
BUILD_SHA256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION_SHA256="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete source")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"complete stable physical input");return raw
def load(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def run(source,expected,output):
 source=Path(source).resolve(strict=True);output=Path(output)
 need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated unoptimized fixed CPython3.12")
 output.mkdir(parents=True,exist_ok=False);watched={};processes=[];started=time.monotonic()
 try:
  def bind(path,pin=None):
   path=Path(path).resolve(strict=True);raw=read(path,pin)
   need(path not in watched or watched[path]==raw,"one full input identity");watched[path]=raw;return raw
  raw=bind(source,expected)
  for path,pin in ((RUNTIME/"build.py",BUILD_SHA256),(RUNTIME/"partition.py",PARTITION_SHA256)):bind(path,pin)
  build=load(RUNTIME/"build.py",BUILD_SHA256,"prelu_abi_frozen_generic_build_preflight")
  need(build.LIMITS["parameters"]==16,"unchanged pinned original parameter limit")
  parsed=build.parse_source(raw);rows=[]
  for name,body in parsed["definitions"].items():
   for m in re.finditer(rb"(?m)^(fn|block) (\w+)\(([^)]*)\)",body):
    count=0 if not m[3] else len(m[3].split(b","))
    need(count<=build.LIMITS["parameters"],"every function and block respects original limit")
    rows.append(dict(function=name,kind=m[1].decode(),name=m[2].decode(),parameters=count))
  header=b"block prelu_parameter_limit_negative("+b",".join(("p"+str(i)+":u64").encode() for i in range(17))+b")\n"
  first=next(iter(parsed["definitions"].values()));needle=first[:first.index(b"\n")+1]
  damaged=raw.replace(needle,needle+header,1)
  try:build.parse_source(damaged)
  except ValueError as e:need("block exceeds parameter limit" in str(e),"actual original parser rejects 17-parameter negative control")
  else:raise ValueError("original parser limit unexpectedly weakened")
  argv=[sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(source),
    "--name","integrated-activation1179-incoming-cache","--prefix","activation1179incomingcache","--output",str(output/"source")]
  out=output/"partition.stdout";err=output/"partition.stderr";begin=time.monotonic()
  with out.open("xb") as stdout,err.open("xb") as stderr:
   child=subprocess.run(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=600,check=False)
  process=dict(argv=argv,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-begin,
    stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
    stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timeout_seconds=600,timed_out=False)
  processes.append(process);save(output/"partition.process.json",process);need(child.returncode==0,"complete frozen physical partition")
  manifest=json.loads(bind(output/"source/manifest.json"));runtime,units,summary=build.check_sources(manifest,output/"source",bind)
  partition=json.loads(bind(output/"source/partition.json"))
  need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["source_sha256"]==expected
    and partition["functions"]==parsed["functions"]==1179 and partition["compiler_executed"] is False
    and runtime==raw,"complete original unit admission after physical partition")
  for name,pin in partition["inputs"].items():bind(Path(name),pin)
  need(all(read(path)==data for path,data in watched.items()),"all original physical inputs unchanged")
  result=dict(status="PASS_FROZEN_AGGREGATE_PARSER_AND_PHYSICAL_PARTITION_ONLY",source_sha256=expected,
    functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],units=len(units),
    original_limits=build.LIMITS,maximum_parameters=max(x["parameters"] for x in rows),function_and_block_census=rows,
    original17_parameter_negative_control_rejected=True,partition_report_sha256=sha((output/"source/partition.json").read_bytes()),
    manifest_sha256=sha((output/"source/manifest.json").read_bytes()),original_generic_summary=summary,
    full_input_manifest={str(p):dict(bytes=len(b),sha256=sha(b)) for p,b in watched.items()},processes=processes,
    seconds=time.monotonic()-started,compiler_executed=False,native_execution_performed=False,
    numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(output/"report.json",result)
  print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","blocks","units","maximum_parameters","seconds")}),flush=True)
  return result
 except BaseException:
  save(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes));raise
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
 p.add_argument("--expected-source-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 run(a.source,a.expected_source_sha256,a.output)
if __name__=="__main__":main()
