#!/usr/bin/env python3
"""Derive a distinct full216 observer with the original complete Owner checks."""
import argparse,ast,gzip,hashlib,importlib.util,json,shutil,textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def edit_source(before,operations):
 text=before;edits=[]
 def change(old,new):
  nonlocal text
  need(text.count(old)==1,'one complete exact replacement '+old[:80]);at=text.index(old);text=text[:at]+new+text[at+len(old):];edits.append(dict(offset=at,before=old,after=new))
 operations(change,lambda:text)
 ast.parse(text);inverse=text
 for edit in reversed(edits):
  at=edit['offset'];need(inverse[at:at+len(edit['after'])]==edit['after'],'entire reverse replacement span');inverse=inverse[:at]+edit['before']+inverse[at+len(edit['after']):]
 need(inverse==before,'entire original source inverse')
 return text,dict(before=pin(before.encode()),after=pin(text.encode()),edits=edits,entire_original_inverse=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),'new independent immutable source');out=a.output;out.mkdir(parents=True);fixture=out/'fixture';fixture.mkdir();(fixture/'source').mkdir();(fixture/'references').mkdir();(out/'basis').mkdir()
 reference=a.reference.read_bytes();need(pin(reference)==dict(bytes=355859,sha256='1c1c7ff6ccc2945c609fc17928bbefe7f72b8405b776603ac3732e70804a4af8'),'entire fixed216 compressed reference')
 need(pin(gzip.decompress(reference))==dict(bytes=13201322,sha256='2a61277f61790714f4b74003458e73057dd3d9ee8f6d9004de9fad5a80928132'),'complete original216 JSON and gzip CRC/EOF')
 (fixture/'references/viewbounds216.json.gz').write_bytes(reference)
 basis=HERE/'runtime108';original=(basis/'fixture/overlap108.py').read_text()
 need(pin(original.encode())==dict(bytes=26355,sha256='be6903b9add3b51620a49685ec17088ce237abdbc4427e441f85cfa248025424'),'complete actually executed original108 observer')
 for name in('special4_original.py','source/owner_client.py','source/owner_memory.py','source/protocol.py'):shutil.copyfile(basis/'fixture'/name,fixture/name)
 inputs={x.relative_to(fixture).as_posix():(len(x.read_bytes()),hashlib.sha256(x.read_bytes()).hexdigest())for x in sorted(fixture.rglob('*'))if x.is_file()}
 def observer_ops(change,current):
  change('Complete fixed-reference108 true-overlap leaf and clone lifecycle observations.','Complete fixed-reference216 different-rank, offset and empty overlapping leaf views.')
  s=current();start=s.index('INPUTS=');end=s.index('\ndef need',start);change(s[start:end],'INPUTS='+repr(inputs))
  s=current();start=s.index('def plan(scope):');end=s.index('\ndef native(',start);change(s[start:end],(HERE/'native216-plan.txt').read_text()+'\n')
  change('geo=raw_geometry(dtype,shape,strides,offset,capacity)',"view_spec=expected['view'];geo=raw_geometry(dtype,view_spec['shape'],view_spec['stride'],view_spec['storage_offset'],capacity)")
  change("need(tensor_alias==step['same_tensor_identity']and storage_alias==step['same_storage_identity'],'all actual held tensor and storage identities')","need(tensor_alias==step['same_tensor_identity']and storage_alias==step['same_storage_cdata_identity'],'all actual held tensor incarnations and StorageImpl identities including empty storages')")
  change("same_tensor_identity=tensor_alias,same_storage_identity=storage_alias))","same_tensor_identity=tensor_alias,same_storage_cdata_identity=storage_alias,original_reference_data_ptr_identity=step['same_storage_identity']))")
  change("expected['view'],dtype,'immutable direct-view alias'","expected['view_after'],dtype,'immutable direct-view alias'")
  change("status='PASS_OVERLAP108_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE'","status='PASS_OVERLAP_VIEWBOUNDS216_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE'")
  change("schema='heptatorch.typed-overlap108.fixed-reference-native.v1'","schema='heptatorch.typed-overlap-viewbounds216.fixed-reference-native.v1'")
  change("complete108_reference_population_passed=scope=='full108'and passed","complete216_reference_population_passed=scope=='full216'and passed")
  change("choices=('full108',),default='full108'","choices=('full216',),default='full216'")
  change("status='PASS_OVERLAP108_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'","status='PASS_OVERLAP_VIEWBOUNDS216_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'")
 text,proof=edit_source(original,observer_ops)
 need('full108'not in text and 'complete108_reference_population'not in text,'no inherited population verdict')
 (fixture/'viewbounds216.py').write_text(text);(out/'basis/overlap108.py').write_text(original)
 def nested(source,name):
  tree=ast.parse(source);native=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='native');nodes=[n for n in ast.walk(native)if isinstance(n,ast.FunctionDef)and n.name==name];need(len(nodes)==1,'one original nested function');node=nodes[0];lines=source.splitlines(keepends=True);return ast.dump(node,include_attributes=False),textwrap.dedent(''.join(lines[node.lineno-1:node.end_lineno]))
 unchanged={}
 for name in('tensor','owner','call','create'):
  before=nested(original,name);after=nested(text,name);need(before==after,'complete original Owner AST and source preserved');unchanged[name]=pin(after[1].encode())
 start='   # BEGIN ORIGINAL COMPLETE CLEANUP\n';end='   # END ORIGINAL COMPLETE CLEANUP'
 clean_before=original[original.index(start)+len(start):original.index(end)];clean_after=text[text.index(start)+len(start):text.index(end)];need(clean_before==clean_after,'entire eight-table original cleanup')
 proof.update(status='PASS_COMPLETE216_OBSERVER_SOURCE_INVERSE_ONLY',whole_original_owner_functions=unchanged,whole_original_cleanup=pin(clean_after.encode()),native_executed=False,Torch_executed=False,old108_numerical_gate_transferred=False)
 (out/'observer-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 wrapper=(basis/'run_bound.py').read_text();need(pin(wrapper.encode())==dict(bytes=4855,sha256='6f53b52c09b48189c8aad486fd85468567687cac1da310598c6658cf64589730'),'whole original108 bound wrapper')
 def wrapper_ops(change,current):
  change("choices=('full108',)","choices=('full216',)")
  change('expected=108','expected=216')
  change("report['planned_backward_calls']==324 and report['complete108_reference_population_passed']is True,'complete108 and all324 planned backwards'","report['planned_backward_calls']==648 and report['complete216_reference_population_passed']is True,'complete216 and all648 planned backwards'")
  change("complete108_qualified=a.population=='full108'","complete216_qualified=a.population=='full216'")
  change('complete108_qualified=False','complete216_qualified=False')
 bounded,wrapper_proof=edit_source(wrapper,wrapper_ops);(out/'run_bound.py').write_text(bounded);(out/'basis/run_bound108.py').write_text(wrapper)
 wrapper_proof.update(status='PASS_COMPLETE216_WRAPPER_SOURCE_INVERSE_ONLY',same_complete2954_binder=True,original_child_timeout_seconds=3600,original_free_floor_bytes=20*(1<<30),native_executed=False)
 (out/'wrapper-inverse.json').write_text(json.dumps(wrapper_proof,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status='PASS_COMPLETE216_SOURCE_DERIVATION_ONLY',fixture=pin(text.encode()),wrapper=pin(bounded.encode()),observer_edits=len(proof['edits']),wrapper_edits=len(wrapper_proof['edits']),native_executed=False)))
if __name__=='__main__':main()
