#!/usr/bin/env python3
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--basis-root',type=Path,required=True);parser.add_argument('--basis-source',type=Path,required=True);parser.add_argument('--source',type=Path,required=True);parser.add_argument('--source-proof',type=Path,required=True);parser.add_argument('--parent',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);A=parser.parse_args()
B=A.basis_root/'package';F=B/'capacity/frozen-builder/tools/current_runtime';I=A.basis_root/'inputs';O=A.output;O.mkdir(parents=True,exist_ok=False)
S=A.source;SHA='8299b017cee0cb67efb698e876da99ef4e6e5a12b27e20f73186f188dee9944a'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(S.read_bytes())==dict(bytes=12496776,sha256=SHA)
locked=json.loads((R/'build-inputs-lock.json').read_bytes());before={}
def basis_path(name):
 if name=='source3786/aggregate.hepta':return A.basis_source
 assert name.startswith('restored-base/') and '..' not in Path(name).parts
 return A.basis_root/name[len('restored-base/'):]
for name,expected in locked['files'].items():
 p=basis_path(name);assert p.is_file() and not p.is_symlink();raw=p.read_bytes();assert pin(raw)=={k:expected[k] for k in ('bytes','sha256')} and (p.stat().st_mode & 511)==expected['mode'];before[p]=(raw,expected['mode'])
proof_raw=A.source_proof.read_bytes();assert pin(proof_raw)==dict(bytes=83478,sha256='c60815c182936c0d524f0a38d6c9b1449c2c589689edc39c36fa3d572e2dc486');proof=json.loads(proof_raw);assert proof['source']==pin(S.read_bytes()) and proof['whole_parent_inverse'] and proof['whole_inputs_rechecked']
assert proof['status']=='PASS_COMPLETE_SOURCE_AND_GENUINE_LEAF_VIEW_AD_DOMAIN' and proof['functions']==3822 and proof['unchanged_parent_functions']==3810 and proof['whole_previous_candidate_inverse']==dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf') and len(proof['negative_controls'])==8 and all(x['rejected'] for x in proof['negative_controls']) and proof['complete_original_image_admission']['status']=='PASS_WHOLE_LEAF_VIEW_SOURCE_AND_PAIRED_ADMISSION'
parent_raw=A.parent.read_bytes();assert pin(parent_raw)==proof['parent']==dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1');assert not A.parent.is_symlink() and (A.parent.stat().st_mode&511)==420;before[A.parent]=(parent_raw,420)
source_raw=S.read_bytes();before[S]=(source_raw,S.stat().st_mode&511);before[A.source_proof]=(proof_raw,A.source_proof.stat().st_mode&511)
for p in R.iterdir():
 assert p.is_file() and not p.is_symlink() and (p.stat().st_mode&511)==420;before[p]=(p.read_bytes(),420)
assert A.basis_source.read_bytes()==before[A.basis_source][0]
phases=[]
def run(name,args):
 t=time.monotonic();a=[sys.executable,'-I','-S','-B',*map(str,args)];p=subprocess.run(a,capture_output=True,timeout=1200,env={'PATH':''})
 (O/(name+'.stdout')).write_bytes(p.stdout);(O/(name+'.stderr')).write_bytes(p.stderr);phases.append(dict(name=name,args=a,returncode=p.returncode,seconds=time.monotonic()-t,stdout=pin(p.stdout),stderr=pin(p.stderr),both_eof=True));(O/'phases.json').write_text(json.dumps(phases,sort_keys=True,indent=2)+'\n');print(json.dumps(phases[-1]),flush=True);assert p.returncode==0,name
run('project',[B/'project.py','--source',S,'--source-sha256',SHA,'--builder',F/'integrated_is_set_to1317_v1/build_portable.py','--output',O/'reachable'])
run('partition',[B/'capacity/partition.py','--runtime',O/'reachable/aggregate.hepta','--rng',F/'integrated_is_set_to1317_v1/rng03.hepta','--owners',F/'integrated_is_set_to1317_v1/owners.hepta','--name','f64-leaf-view-ad3822-v2','--prefix','f64leafviewadv2','--output',O/'partition'])
assert len(json.loads((O/'partition/manifest.json').read_bytes())['units'])==31
for name in ('native-first','native-second'):run(name,[F/'linker_image16_v1/portable.py','--manifest',O/'partition/manifest.json','--source-root',O/'partition','--compiler',I/'toolchain/stack-module-compiler','--linker',I/'toolchain/stack-linker-session','--output',O/name])
rows=[]
for p in sorted((O/'native-first').iterdir()):
 if p.suffix in ('.o','.hepta') or p.name in ('link.request.bin','manifest.json','heptatorch'):
  raw=p.read_bytes();assert raw==(O/'native-second'/p.name).read_bytes();rows.append(dict(path=p.name,**pin(raw)))
manifest=json.loads((O/'partition/manifest.json').read_bytes());unit_count=len(manifest['units']);assert unit_count==31 and len(rows)==2*unit_count+4
capacity=json.loads((O/'partition/partition.json').read_bytes())['partition_capacity'];assert capacity['global_patch_capacity']==32768 and capacity['external_call_sites']<=32768 and capacity['all_original_unit_limits_preserved']
native=pin((O/'native-first/heptatorch').read_bytes());projected=pin((O/'reachable/aggregate.hepta').read_bytes())
for p,(raw,mode) in before.items():assert p.is_file() and not p.is_symlink() and p.read_bytes()==raw and (p.stat().st_mode&511)==mode
for name in ('native-first','native-second'):
 receipt=json.loads((O/name/'build.json').read_bytes());assert receipt['status']=='PASS_NATIVE_BUILD_ONLY' and receipt['link_exit']==0 and receipt['all_inputs_unchanged']
report=dict(status='PASS_COMPLETE_SOURCE_AND_PAIRED_BUILD',source=pin(S.read_bytes()),projected_source=projected,native=native,products=rows,all_products_byte_identical=True,unit_count=unit_count,product_count=len(rows),source_admission=pin(proof_raw),frozen_build_inputs=locked,external_call_sites=capacity['external_call_sites'],all_input_bytes_and_modes_rechecked=True,post_reset_numerically_qualified=False,full_pytorch_rewrite_complete=False)
(O/'paired.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='products'},sort_keys=True),flush=True)
