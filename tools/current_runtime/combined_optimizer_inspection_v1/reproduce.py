#!/usr/bin/env python3
"""Reproduce the composed whole source, paired native image and all three public component matrices."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
FULL='be923898cedf863bde4cc38f274598d09a1befc28dcf74cc7589061ca192ac19'
NATIVE='998fe0299ee6c817db12fac8ea9a889f733ca380345fd4b7717a74f5096a7a15'
PLAN='40a9ad199cff8577b2ecb9e21b3ccdc4195a84e9d493807374fc042ae9cf7f55'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('inputs','compiler','linker','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 lock=json.loads((HERE/'source-lock.json').read_text());package={}
 for item in lock['files']:
  p=HERE/item['path'];assert p.resolve().is_relative_to(HERE) and not p.is_symlink();b=p.read_bytes();assert pin(b)=={k:item[k] for k in ('bytes','sha256')};package[p]=pin(b)
 out=a.output.resolve();out.mkdir(exist_ok=False);inputs=a.inputs.resolve();frozen=HERE/'capacity/frozen-builder/tools/current_runtime';phases=[]
 def run(name,args):
  start=time.monotonic();p=subprocess.run([sys.executable,'-I','-S','-B',*map(str,args)],capture_output=True,timeout=1200,env={'PATH':''})
  (out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
  phases.append(dict(name=name,argv=list(map(str,args)),exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True));save(out/'phases.json',phases)
  print(json.dumps(dict(phase=name,exit_code=p.returncode,seconds=phases[-1]['elapsed_seconds'])),flush=True)
  if p.returncode:raise RuntimeError(name+' failed; complete streams retained')
 run('compose',[HERE/'compose.py','--parent',inputs/'parent.hepta','--scalar64',inputs/'scalar64.hepta','--f64',inputs/'f64.hepta','--inspection-package',HERE/'inspection-source','--checkers',HERE/'checkers','--output',out/'composed-source'])
 run('lifetime',[HERE/'fix_typed_view_lifetime.py','--source',out/'composed-source/aggregate.hepta','--checkers',HERE/'checkers','--output',out/'fixed-source'])
 run('projection',[HERE/'project.py','--source',out/'fixed-source/aggregate.hepta','--source-sha256',FULL,'--builder',frozen/'integrated_is_set_to1317_v1/build_portable.py','--output',out/'reachable-source'])
 run('partition',[HERE/'capacity/partition.py','--runtime',out/'reachable-source/aggregate.hepta','--rng',frozen/'integrated_is_set_to1317_v1/rng03.hepta','--owners',frozen/'integrated_is_set_to1317_v1/owners.hepta','--name','combined-opt64-f64-inspection-v4','--prefix','combinedv4','--output',out/'partition'])
 for name in ('native-first','native-second'):
  run(name,[frozen/'linker_image16_v1/portable.py','--manifest',out/'partition/manifest.json','--source-root',out/'partition','--compiler',a.compiler.resolve(),'--linker',a.linker.resolve(),'--output',out/name])
 first=out/'native-first';second=out/'native-second';j=json.loads((first/'build.json').read_text());k=json.loads((second/'build.json').read_text())
 assert j['status']==k['status']=='PASS_NATIVE_BUILD_ONLY' and j['native_sha256']==k['native_sha256']==NATIVE
 rows=[]
 for p in sorted(first.iterdir()):
  if p.suffix in ('.o','.hepta') or p.name in ('link.request.bin','manifest.json','heptatorch'):
   b=p.read_bytes();assert b==(second/p.name).read_bytes();rows.append(dict(path=p.name,**pin(b)))
 assert len(rows)==64;save(out/'paired.json',dict(status='PASS_ALL_64_WHOLE_PRODUCTS_IDENTICAL',products=rows,native_sha256=NATIVE))
 binary=first/'heptatorch';source=out/'reachable-source/aggregate.hepta'
 run('f32-frozen-replay',[HERE/'replay_frozen_scalar64.py','--binary',binary,'--source',source,'--session',inputs/'original-construction-session','--output',out/'f32-replay'])
 run('f64-construction',[HERE/'f64-construction/qualify.py','--binary',binary,'--source',source,'--plan',HERE/'f64-construction/plan.json','--plan-sha256',PLAN,'--output',out/'f64-construction'])
 run('public-inspection',[HERE/'check_public_interfaces.py','--binary',binary,'--source',source,'--reference',HERE/'reference/leaf-semantics-report.json','--basis',HERE/'consumer-basis','--output',out/'public-inspection'])
 assert all(pin(p.read_bytes())==value for p,value in package.items())
 report=dict(status='PASS_COMPLETE_PORTABLE_REPRODUCTION',phases=phases,all_package_inputs_unchanged=True,source=pin((out/'fixed-source/aggregate.hepta').read_bytes()),projected_source=pin(source.read_bytes()),native=pin(binary.read_bytes()),matrices=dict(f32_public_frames=9748,f64_configurations=256,f64_public_frames=9748,inspection_abi_cases=156,independent_leaf_graphs=16,independent_leaf_snapshots=56),original14_qualified=False,original35_qualified=False,storage_serialization_qualified=False,wide_binary64_optimizer_step_implemented=False,full_pytorch_rewrite_complete=False)
 save(out/'report.json',report);print(json.dumps({k:report[k] for k in ('status','native','matrices')}),flush=True)
if __name__=='__main__':main()
