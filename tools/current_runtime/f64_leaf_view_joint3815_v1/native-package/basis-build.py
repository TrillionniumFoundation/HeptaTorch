#!/usr/bin/env python3
import hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent;B=R/'restored-base/package';F=B/'capacity/frozen-builder/tools/current_runtime';I=R/'restored-base/inputs';O=R/'build-recovery-v1';O.mkdir(exist_ok=False)
S=R/'source3786/aggregate.hepta';SHA='6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(S.read_bytes())==dict(bytes=12243123,sha256=SHA)
phases=[]
def run(name,args):
 t=time.monotonic();a=[sys.executable,'-I','-S','-B',*map(str,args)];p=subprocess.run(a,capture_output=True,timeout=1200,env={'PATH':''})
 (O/(name+'.stdout')).write_bytes(p.stdout);(O/(name+'.stderr')).write_bytes(p.stderr);phases.append(dict(name=name,args=a,returncode=p.returncode,seconds=time.monotonic()-t,stdout=pin(p.stdout),stderr=pin(p.stderr),both_eof=True));(O/'phases.json').write_text(json.dumps(phases,sort_keys=True,indent=2)+'\n');print(json.dumps(phases[-1]),flush=True);assert p.returncode==0,name
run('project',[B/'project.py','--source',S,'--source-sha256',SHA,'--builder',F/'integrated_is_set_to1317_v1/build_portable.py','--output',O/'reachable'])
run('partition',[B/'capacity/partition.py','--runtime',O/'reachable/aggregate.hepta','--rng',F/'integrated_is_set_to1317_v1/rng03.hepta','--owners',F/'integrated_is_set_to1317_v1/owners.hepta','--name','scalar65-storage-wide-f64','--prefix','scalar65v1','--output',O/'partition'])
for name in ('native-first','native-second'):run(name,[F/'linker_image16_v1/portable.py','--manifest',O/'partition/manifest.json','--source-root',O/'partition','--compiler',I/'toolchain/stack-module-compiler','--linker',I/'toolchain/stack-linker-session','--output',O/name])
rows=[]
for p in sorted((O/'native-first').iterdir()):
 if p.suffix in ('.o','.hepta') or p.name in ('link.request.bin','manifest.json','heptatorch'):
  raw=p.read_bytes();assert raw==(O/'native-second'/p.name).read_bytes();rows.append(dict(path=p.name,**pin(raw)))
assert len(rows)==66
native=pin((O/'native-first/heptatorch').read_bytes());projected=pin((O/'reachable/aggregate.hepta').read_bytes())
assert native==dict(bytes=12996608,sha256='b795bfe99ec44a177824dddde1f26b9a8974e79d1c9c16c852bd35e546781bbf')
assert projected==dict(bytes=11127891,sha256='0329583049dda01ce51c3778cb8efd3bae4f070b6add88a62316b72471e252a7')
report=dict(status='PASS_EXACT_SOURCE_NATIVE_RECONSTRUCTION_AND_PAIRED_BUILD',source=pin(S.read_bytes()),projected_source=projected,native=native,products=rows,all_66_products_byte_identical=True,post_reset_numerically_qualified=False,full_pytorch_rewrite_complete=False)
(O/'paired.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='products'},sort_keys=True),flush=True)
