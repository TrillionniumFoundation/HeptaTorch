#!/usr/bin/env python3
"""Rebuild and exercise the versioned scalar64 constructor from pinned inputs."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('parent','payload','compiler','linker','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);events=[]
 def phase(name,script,args):
  start=time.monotonic();result=subprocess.run([sys.executable,'-I','-S','-B',str(script),*map(str,args)],capture_output=True,timeout=1200)
  (a.output/(name+'.stdout')).write_bytes(result.stdout);(a.output/(name+'.stderr')).write_bytes(result.stderr)
  row=dict(name=name,exit_code=result.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(result.stdout),stderr=pin(result.stderr),stdout_EOF=True,stderr_EOF=True)
  events.append(row);(a.output/'phases.json').write_text(json.dumps(events,indent=2,sort_keys=True)+'\n')
  if result.returncode:raise RuntimeError(name+' failed; complete streams retained')
 source=a.output/'source';partition=a.output/'partition';support=HERE/'capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
 phase('derive',HERE/'derive.py',['--parent',a.parent,'--payload',a.payload,'--output',source])
 phase('source-check',HERE/'check_source.py',['--source',source])
 phase('partition',HERE/'capacity/partition.py',['--runtime',source/'aggregate.hepta','--rng',support/'rng03.hepta','--owners',support/'owners.hepta','--name','adam-scalar64-construction-v3','--prefix','scalar64v3','--output',partition])
 builder=HERE/'capacity/frozen-builder/tools/current_runtime/linker_image16_v1/portable.py'
 for name in ('native-first','native-second'):
  phase(name,builder,['--manifest',partition/'manifest.json','--source-root',partition,'--compiler',a.compiler,'--linker',a.linker,'--output',a.output/name])
 first=a.output/'native-first';second=a.output/'native-second';products=[]
 for p in sorted(first.iterdir()):
  if p.suffix in ('.o','.hepta','.bin') or p.name in ('heptatorch','manifest.json'):
   raw=p.read_bytes()
   if raw!=(second/p.name).read_bytes():raise ValueError('paired product differs: '+p.name)
   products.append(dict(path=p.name,**pin(raw)))
 (a.output/'paired.json').write_text(json.dumps(dict(status='PASS_PAIRED_NATIVE_PRODUCTS',products=products),indent=2,sort_keys=True)+'\n')
 phase('public-construction',HERE/'tests/qualify.py',['--binary',first/'heptatorch','--source',source/'aggregate.hepta','--plan',HERE/'tests/plan.json','--plan-sha256','40a9ad199cff8577b2ecb9e21b3ccdc4195a84e9d493807374fc042ae9cf7f55','--output',a.output/'public-construction'])
 print(json.dumps(dict(status='PASS_BINARY64_CONSTRUCTION_COMPONENT',source=pin((source/'aggregate.hepta').read_bytes()),native=pin((first/'heptatorch').read_bytes()),wide_optimizer_step_implemented=False,whole_pytorch_rewrite_complete=False)))
if __name__=='__main__':main()
