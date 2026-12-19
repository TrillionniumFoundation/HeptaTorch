#!/usr/bin/env python3
"""Execute the unchanged parent projection and partition gates on the new source."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
# All source, basis and output roots are explicit CLI arguments.
SOURCE={"bytes":12564779,"sha256":"1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
PROJECTION_LOCK=dict(bytes=2889,sha256="7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
def projection_inputs(root,canonical):
 lock_raw=(root/"source-lock.json").read_bytes();assert pin(lock_raw)==PROJECTION_LOCK
 lock=json.loads(lock_raw);rows=lock["files"];assert len(rows)==13
 expected={r["path"]for r in rows}|{"source-lock.json"}
 assert len(expected)==14 and not any(p.is_symlink()for p in root.rglob("*"))
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==expected
 records=[(root/r["path"],{k:r[k]for k in("bytes","sha256")})for r in rows]+[(root/"source-lock.json",PROJECTION_LOCK),(canonical,CANONICAL)]
 ledger={}
 for path,want in records:
  before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644
  raw=path.read_bytes();after=path.lstat()
  assert all(getattr(before,k)==getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
  assert len(raw)==before.st_size and pin(raw)==want
  ledger[str(path)]=want
 return ledger
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022);parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("source","base","output","projection-package","canonical-source"):parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args();out=a.output.absolute();out.mkdir(exist_ok=False)
 source=a.source.resolve(strict=True);assert pin(source.read_bytes())==SOURCE
 package=a.base.resolve(strict=True)/"package";frozen=package/"capacity/frozen-builder/tools/current_runtime"
 projection_root=a.projection_package.resolve(strict=True);canonical=a.canonical_source.resolve(strict=True)
 project=projection_root/"project.py";partition=package/"capacity/partition.py";builder=frozen/"integrated_is_set_to1317_v1/build_portable.py"
 rng=frozen/"integrated_is_set_to1317_v1/rng03.hepta";owners=frozen/"integrated_is_set_to1317_v1/owners.hepta"
 ledger={str(p):pin(p.read_bytes()) for p in (source,project,partition,builder,rng,owners)}
 ledger.update(projection_inputs(projection_root,canonical))
 phases=[]
 for name,args in (
 ("project",[project,"--source",source,"--source-sha256",SOURCE["sha256"],"--builder",builder,"--output",out/"reachable","--canonical-source",canonical,"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"]]),
 ("partition",[partition,"--runtime",out/"reachable/aggregate.hepta","--rng",rng,"--owners",owners,"--name","original35_joint3836_retain800_v1","--prefix","retain800v1","--output",out/"partition"])):
  phase=out/(name+"-control");phase.mkdir()
  argv=[sys.executable,"-I","-S","-B",*map(str,args)];save(phase/"request.json",dict(argv=argv,timeout_seconds=1200,env={"PATH":""}))
  before=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200,env={"PATH":""})
  for channel,data in (("stdout",p.stdout),("stderr",p.stderr)):
   (phase/(channel+".bin")).write_bytes(data);(phase/(channel+".bin")).chmod(0o644)
  terminal=dict(name=name,returncode=p.returncode,elapsed_seconds=time.monotonic()-before,timeout_seconds=1200,stdout=pin(p.stdout),stderr=pin(p.stderr),both_eof=True)
  save(phase/"terminal.json",terminal);phases.append(terminal);print(json.dumps(terminal),flush=True);assert p.returncode==0
 for path,want in ledger.items():assert pin(Path(path).read_bytes())==want
 manifest=json.loads((out/"partition/manifest.json").read_bytes())
 report=dict(schema="heptatorch.joint3836-retain800.actual-plan-preflight.v1",status="PASS_UNCHANGED_PROJECT_AND_PARTITION",source=SOURCE,projection_package=PROJECTION_LOCK,canonical=CANONICAL,projected_source=pin((out/"reachable/aggregate.hepta").read_bytes()),units=len(manifest["units"]),inputs=ledger,phases=phases,all_inputs_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 save(out/"report.json",report);print(json.dumps(report),flush=True)
if __name__=="__main__":main()
