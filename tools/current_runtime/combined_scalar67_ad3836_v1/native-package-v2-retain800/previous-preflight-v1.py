#!/usr/bin/env python3
"""Execute the unchanged parent projection and partition gates on the new source."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
# All source, basis and output roots are explicit CLI arguments.
SOURCE={"bytes":12564779,"sha256":"1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022);parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source","base","output"):parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args();out=a.output.absolute();out.mkdir(exist_ok=False)
 source=a.source.resolve(strict=True);assert pin(source.read_bytes())==SOURCE
 package=a.base.resolve(strict=True)/"package";frozen=package/"capacity/frozen-builder/tools/current_runtime"
 project=package/"project.py";partition=package/"capacity/partition.py";builder=frozen/"integrated_is_set_to1317_v1/build_portable.py"
 rng=frozen/"integrated_is_set_to1317_v1/rng03.hepta";owners=frozen/"integrated_is_set_to1317_v1/owners.hepta"
 ledger={str(p):pin(p.read_bytes()) for p in (source,project,partition,builder,rng,owners)}
 phases=[]
 for name,args in (
 ("project",[project,"--source",source,"--source-sha256",SOURCE["sha256"],"--builder",builder,"--output",out/"reachable"]),
 ("partition",[partition,"--runtime",out/"reachable/aggregate.hepta","--rng",rng,"--owners",owners,"--name","scalar67-leafview-ad3836","--prefix","joint3836v1","--output",out/"partition"])):
  phase=out/(name+"-control");phase.mkdir()
  argv=[sys.executable,"-I","-S","-B",*map(str,args)];save(phase/"request.json",dict(argv=argv,timeout_seconds=1200,env={"PATH":""}))
  before=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200,env={"PATH":""})
  for channel,data in (("stdout",p.stdout),("stderr",p.stderr)):
   (phase/(channel+".bin")).write_bytes(data);(phase/(channel+".bin")).chmod(0o644)
  terminal=dict(name=name,returncode=p.returncode,elapsed_seconds=time.monotonic()-before,timeout_seconds=1200,stdout=pin(p.stdout),stderr=pin(p.stderr),both_eof=True)
  save(phase/"terminal.json",terminal);phases.append(terminal);print(json.dumps(terminal),flush=True);assert p.returncode==0
 for path,want in ledger.items():assert pin(Path(path).read_bytes())==want
 manifest=json.loads((out/"partition/manifest.json").read_bytes())
 report=dict(schema="heptatorch.joint3836.actual-plan-preflight.v1",status="PASS_UNCHANGED_PROJECT_AND_PARTITION",source=SOURCE,projected_source=pin((out/"reachable/aggregate.hepta").read_bytes()),units=len(manifest["units"]),inputs=ledger,phases=phases,all_inputs_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 save(out/"report.json",report);print(json.dumps(report),flush=True)
if __name__=="__main__":main()
