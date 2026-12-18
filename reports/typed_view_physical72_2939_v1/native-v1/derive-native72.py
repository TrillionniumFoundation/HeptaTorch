#!/usr/bin/env python3
"""Build a separate72-case fixture while preserving complete original Owner predicates."""
import ast,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'f16-empty348/native-fixture-v1'
OUT=HERE/'native72'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(not OUT.exists(),'new fixture root');(OUT/'fixture/references').mkdir(parents=True);(OUT/'fixture/source').mkdir();(OUT/'basis').mkdir()
 before=(BASE/'fixture/empty_views.py').read_text();text=before;edits=[]
 def change(old,new):
  nonlocal text
  need(text.count(old)==1,'one exact original replacement');at=text.index(old);text=text[:at]+new+text[at+len(old):];edits.append(dict(offset=at,before=old,after=new))
 a=text.index('"""');b=text.index('"""',a+3)+3;change(text[a:b],'"""Both complete36-case actual nonempty physical-division populations on one actual2939 image.\n\nThe original failed BF16 manual-layout diagnostic remains FAIL; this new native\npopulation compares its complete actual Torch observations, independently read back.\n"""')
 for name in ('special4_original.py','source/owner_client.py','source/protocol.py','source/owner_memory.py'):shutil.copyfile(BASE/'fixture'/name,OUT/'fixture'/name)
 for name,source in (('f16-physical36.json.gz',HERE/'report.json.gz'),('bf16-physical36.json.gz',HERE.parent/'div36/report.json.gz')):shutil.copyfile(source,OUT/'fixture/references'/name)
 inputs={}
 for p in sorted((OUT/'fixture').rglob('*')):
  if p.is_file():b=p.read_bytes();inputs[p.relative_to(OUT/'fixture').as_posix()]=(len(b),hashlib.sha256(b).hexdigest())
 a=text.index('INPUTS=');b=text.index('\ndef need',a);change(text[a:b],'INPUTS='+repr(inputs))
 a=text.index('def plan(scope):');b=text.index('\ndef native(',a);change(text[a:b],(HERE/'native-plan72.txt').read_text())
 change("case=dict(id=planned['id'],dtype=5)","case=dict(id=planned['id'],dtype=planned['dtype'])")
 a=text.index('  try:\n   layout=expected');b=text.index('   # BEGIN ORIGINAL COMPLETE CLEANUP',a);change(text[a:b],(HERE/'native-body72.txt').read_text())
 a=text.index("   result=dict(id=planned['id']");b=text.index('\n   results.append',a)
 change(text[a:b],"   result=dict(id=planned['id'],dtype=case['dtype'],population=planned['population'],original_reference_row=planned['original_row'],original_reference_status=planned['original_reference_status'],status='PASS_PHYSICAL_DIVISION_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE',reference=expected,gradients=observed,final_leaf=final_leaf,final_seed=final_seed,final_view=final_view,final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,frames=session.frames,actual_native_executed=True)")
 change("schema='heptatorch.f16-empty-view2939.fixed-reference-native.v1'","schema='heptatorch.typed-physical-division72-2939.fixed-reference-native.v1'")
 change('planned_backward_calls=2*planned_count','planned_backward_calls=planned_count')
 change("reference_populations={'228':sum(x['population']==228 for x in expected_plan),'120':sum(x['population']==120 for x in expected_plan)}","reference_populations={'5':sum(x['population']==5 for x in expected_plan),'6':sum(x['population']==6 for x in expected_plan)}")
 change("complete348_reference_population_passed=scope=='full348'and passed","complete72_reference_population_passed=scope=='full72'and passed")
 change("choices=('debug24','full348'),default='full348'","choices=('full72',),default='full72'")
 change("status='PASS_EMPTY_VIEW_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'","status='PASS_PHYSICAL_DIV72_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'")
 change('backward_calls=2*len(rows)','backward_calls=len(rows)')
 ast.parse(text);inverse=text
 for edit in reversed(edits):
  at=edit['offset'];need(inverse[at:at+len(edit['after'])]==edit['after'],'each exact inverse span');inverse=inverse[:at]+edit['before']+inverse[at+len(edit['after']):]
 need(inverse==before,'whole previous Half348 fixture byte inverse')
 (OUT/'fixture/physical72.py').write_text(text);(OUT/'basis/empty_views.py').write_text(before)
 wrapper_before=(BASE/'run_bound.py').read_text();wrapper=wrapper_before;wrapper_edits=[]
 for old,new in (("choices=('debug24','full348')","choices=('full72',)"),("child_timeout_seconds=1200 if a.population=='debug24'else 3600","child_timeout_seconds=3600"),("expected=24 if a.population=='debug24'else 348","expected=72"),('complete348_qualified','complete72_qualified'),("a.population=='full348'","a.population=='full72'")):
  count=wrapper.count(old);need(count>0,'complete original wrapper replacement');wrapper=wrapper.replace(old,new);wrapper_edits.append(dict(before=old,after=new,count=count))
 ast.parse(wrapper);inverse=wrapper
 for edit in reversed(wrapper_edits):need(inverse.count(edit['after'])==edit['count'],'whole wrapper inverse occurrence');inverse=inverse.replace(edit['after'],edit['before'])
 need(inverse==wrapper_before,'complete original wrapper inverse');(OUT/'run_bound.py').write_text(wrapper);(OUT/'basis/run_bound.py').write_text(wrapper_before)
 proof=dict(status='PASS_COMPLETE_PHYSICAL72_SOURCE_INVERSES_ONLY',fixture_before=pin(before.encode()),fixture_after=pin(text.encode()),fixture_edits=edits,wrapper_before=pin(wrapper_before.encode()),wrapper_after=pin(wrapper.encode()),wrapper_edits=wrapper_edits,native_executed=False,Torch_executed=False)
 (OUT/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items()if not k.endswith('edits')},sort_keys=True))
if __name__=='__main__':main()
