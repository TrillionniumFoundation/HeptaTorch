#!/usr/bin/env python3
"""Build one explicitly pinned new local HIA candidate using unchanged native tools."""
import argparse,hashlib,json,os,platform,re,resource,sys,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/"repository"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def bind(path,pin=None):
 raw=Path(path).read_bytes()
 if pin is not None and sha(raw)!=pin:raise ValueError("fixed input mismatch: "+str(path))
 return raw
def load_module(path,pin,name):
 raw=bind(path,pin);m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--source",type=Path,required=True);parser.add_argument("--sha256",required=True);parser.add_argument("--functions",type=int,required=True);parser.add_argument("--name",required=True);parser.add_argument("--output",type=Path,required=True)
 a=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert re.fullmatch("[0-9a-f]{64}",a.sha256) and re.fullmatch("[a-z][a-z0-9_]{1,40}",a.name)
 source=a.source.resolve(strict=True);source_raw=bind(source,a.sha256)
 frozen=json.loads((ROOT/"fixed-local-build-readers.json").read_bytes())
 for row in frozen["files"]:assert len(bind(REPO/row["path"],row["sha256"]))==row["bytes"]
 old=load_module(REPO/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","fixed_local_parser")
 parsed=old.parse_source(source_raw);assert parsed["functions"]==a.functions
 compiler=ROOT/"local-toolchain/bin/stack-module-compiler";linker=ROOT/"local-toolchain/bin/generator-session-linker32"
 assert len(bind(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"))==729088
 assert len(bind(linker,"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"))==450560
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 fs=os.statvfs(out);available=fs.f_bavail*fs.f_frsize
 assert available>=512*(1<<20),"local independent build profile needs 512MiB free"
 limits={"address_space_bytes":1536*(1<<20),"cpu_seconds_per_process":900,"individual_file_bytes":64*(1<<20),"minimum_available_bytes":512*(1<<20)}
 resource.setrlimit(resource.RLIMIT_AS,(limits["address_space_bytes"],limits["address_space_bytes"]))
 resource.setrlimit(resource.RLIMIT_CPU,(limits["cpu_seconds_per_process"],limits["cpu_seconds_per_process"]))
 resource.setrlimit(resource.RLIMIT_FSIZE,(limits["individual_file_bytes"],limits["individual_file_bytes"]))
 supervision=load_module(REPO/"tests/current_runtime_process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","fixed_local_process_supervision")
 metadata={"schema":"heptatorch.independent-local-candidate-build.v1","source":str(source),"source_sha256":a.sha256,"source_bytes":len(source_raw),"functions":a.functions,"profile":a.name,"platform":platform.platform(),"python":sys.version,"limits":limits,"initial_available_bytes":available,"fixed_inputs":frozen,"controller_sha256":sha(Path(__file__).read_bytes()),"actual_native_build":False,"Tensor_executed":False,"Torch_executed":False,"historical_H_rerun":False,"historical_acceptance_transferred":False}
 (out/"execution-profile.json").write_text(json.dumps(metadata,sort_keys=True,indent=2)+"\n")
 def run(label,script,args,timeout):
  d=out/label;d.mkdir()
  result=supervision.execute([sys.executable,"-I","-S","-B",str(script),*map(str,args)],d,timeout,cwd=REPO)
  assert result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"] and not result["forced_cleanup"] and not result["cleanup_errors"] and not result["running_descendants_after_cleanup"],"actual "+label+" failed"
  return result
 support=REPO/"tools/current_runtime/integrated_is_set_to1317_v1"
 partition=run("partition-process",support/"partition_portable.py",["--runtime",source,"--rng",support/"rng03.hepta","--owners",support/"owners.hepta","--name",a.name,"--prefix",a.name,"--output",out/"partition"],60)
 cold=run("cold-process",REPO/"tools/current_runtime/linker_input32_v1/portable.py",["--manifest",out/"partition/manifest.json","--source-root",out/"partition","--compiler",compiler,"--linker",linker,"--output",out/"native"],1800)
 report=json.loads((out/"native/build.json").read_bytes())
 assert report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["source_sha256"]==a.sha256 and report["functions"]==a.functions and report["all_inputs_unchanged"] and not report["objects_reused"] and not report["result_executable_executed"]
 image=bind(out/"native/heptatorch",report["native_sha256"]);assert len(image)==report["native_bytes"] and len(image)<=8*(1<<20)
 assert bind(source,a.sha256)==source_raw
 for row in frozen["files"]:assert len(bind(REPO/row["path"],row["sha256"]))==row["bytes"]
 metadata.update(actual_native_build=True,status="PASS_FRESH_LOCAL_NATIVE_BUILD_ONLY",native_sha256=sha(image),native_bytes=len(image),units=report["units_planned"],partition_process=partition,cold_process=cold,build_report_sha256=sha((out/"native/build.json").read_bytes()),all_fixed_inputs_unchanged=True)
 (out/"result.json").write_text(json.dumps(metadata,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:metadata[k] for k in ["status","source_sha256","functions","native_sha256","native_bytes","units","Tensor_executed","Torch_executed","historical_H_rerun"]},sort_keys=True))
if __name__=="__main__":main()

