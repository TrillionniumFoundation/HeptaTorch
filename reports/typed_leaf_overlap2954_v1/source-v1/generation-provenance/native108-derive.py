#!/usr/bin/env python3
"""Derive the complete108 observer; a draft has no executable native identity."""
import argparse,ast,gzip,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=Path('/dev/shm/heptatorch-root-v26/f16-physical36/native72/fixture')
REFERENCE=Path('/dev/shm/heptatorch-root-v26/typed-overlap108-v2/report.json.gz')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--native-sha',default='0'*64);p.add_argument('--native-bytes',type=int,default=0);a=p.parse_args()
 need(not a.output.exists(),'one new immutable source derivation');out=a.output;out.mkdir(parents=True);(out/'source').mkdir();(out/'references').mkdir();(out/'basis').mkdir()
 for name in('special4_original.py','source/protocol.py','source/owner_client.py','source/owner_memory.py'):shutil.copyfile(BASE/name,out/name)
 shutil.copyfile(REFERENCE,out/'references/overlap108.json.gz')
 raw=gzip.decompress(REFERENCE.read_bytes());need(pin(raw)==dict(bytes=11622737,sha256='61a97f76489043ed4d365f4c8ee261f58fddc0ac3e56f04deb2ef29079bde4b0'),'whole actual reference')
 before=(BASE/'physical72.py').read_text();need(pin(before.encode())==dict(bytes=22049,sha256='71a0d0c99dc45853f5c70e5b2bac4cf9ec3590c3d9dad287258a3543543eaaa9'),'complete previous72 fixture')
 text=before;edits=[]
 def change(old,new):
  nonlocal text
  need(text.count(old)==1,'one exact replacement: '+old[:90]);at=text.index(old);text=text[:at]+new+text[at+len(old):];edits.append(dict(offset=at,before=old,after=new))
 start=text.index('"""');end=text.index('"""',start+3)+3;change(text[start:end],'"""Complete fixed-reference108 true-overlap leaf and clone lifecycle observations."""')
 inputs={}
 for path in sorted(out.rglob('*')):
  if path.is_file():b=path.read_bytes();inputs[path.relative_to(out).as_posix()]=(len(b),hashlib.sha256(b).hexdigest())
 start=text.index('INPUTS=');end=text.index('\ndef need',start);change(text[start:end],'INPUTS='+repr(inputs))
 change("NATIVE_SHA256='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'",'NATIVE_SHA256='+repr(a.native_sha))
 change("dict(bytes=11128832,sha256=NATIVE_SHA256),'one exact independently bound native2939 image'",'dict(bytes='+str(a.native_bytes)+",sha256=NATIVE_SHA256),'one exact independently bound overlap candidate image'")
 start=text.index('def plan(scope):');end=text.index('\ndef native(',start);change(text[start:end],(HERE/'plan.txt').read_text())
 start=text.index('  try:\n   layout=expected');end=text.index('   # BEGIN ORIGINAL COMPLETE CLEANUP',start);change(text[start:end],(HERE/'body.txt').read_text())
 start=text.index("   result=dict(id=planned['id']");end=text.index('\n   results.append',start)
 change(text[start:end],"   result=dict(id=planned['id'],dtype=case['dtype'],population=planned['population'],original_reference_row=planned['original_row'],original_reference_status=planned['original_reference_status'],status='PASS_OVERLAP108_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE',reference=expected,observations=observations,held_final=held_final,final_leaf=final_leaf,final_seeds=final_seeds,final_clones=final_clones,final_view=final_view,final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,frames=session.frames,actual_native_executed=True)")
 change("schema='heptatorch.typed-physical-division72-2939.fixed-reference-native.v1'","schema='heptatorch.typed-overlap108.fixed-reference-native.v1'")
 change('planned_backward_calls=planned_count','planned_backward_calls=3*planned_count')
 change("complete72_reference_population_passed=scope=='full72'and passed","complete108_reference_population_passed=scope=='full108'and passed")
 change("choices=('full72',),default='full72'","choices=('full108',),default='full108'")
 change("status='PASS_PHYSICAL_DIV72_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'","status='PASS_OVERLAP108_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'")
 change('backward_calls=len(rows)','backward_calls=3*len(rows)')
 ast.parse(text);inverse=text
 for edit in reversed(edits):
  at=edit['offset'];need(inverse[at:at+len(edit['after'])]==edit['after'],'each exact inverse span');inverse=inverse[:at]+edit['before']+inverse[at+len(edit['after']):]
 need(inverse==before,'whole previous72 source inverse')
 (out/'overlap108.py').write_text(text);(out/'basis/physical72.py').write_text(before)
 proof=dict(status='PASS_COMPLETE108_SOURCE_INVERSE_ONLY',before=pin(before.encode()),after=pin(text.encode()),edits=edits,candidate_native_bound=a.native_bytes>0,native_bytes=a.native_bytes,native_sha256=a.native_sha,native_executed=False,Torch_executed=False)
 (out/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items()if k!='edits'}))
if __name__=='__main__':main()
