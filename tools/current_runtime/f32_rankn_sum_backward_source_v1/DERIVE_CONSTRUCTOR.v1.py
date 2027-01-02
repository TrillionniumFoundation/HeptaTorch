#!/usr/bin/env python3
"""Derive a new identity of the complete original 113/64 source constructor."""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
R=Path(__file__).resolve().parent
old=(D/'PREPARE_COMPLETE113.v3.py').read_text()
assert hashlib.sha256(old.encode()).hexdigest()=='4834650d60f1dcff5055f1d8be61b0fa89e2a974e0d876140876e6dec8a1dac5'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def literal(v):return repr(v)
edits=[];new=old
def edit(before,after):
 global new
 assert new.count(before)==1,(before,new.count(before))
 new=new.replace(before,after);edits.append({'before':before,'after':after})
identities={
 'PARENT_PROFILE':pin((D/'complete113-v3/package/PROFILE.json').read_bytes()),
 'PARENT_RUNTIME':pin((D/'complete113-v3/package/source82/tools/current_runtime/source/runtime.hepta').read_bytes()),
 'PARENT_ENTRY':pin((D/'complete113-v3/ENTRY.py').read_bytes()),
 'PATCH':pin((R/'generated-v1/COMPLETE_PATCH.json').read_bytes()),
 'ASSEMBLER':pin((R/'CHECK_AND_ASSEMBLE_BACKWARD.v2.py').read_bytes()),
 'ASSEMBLY_RELATION':pin((R/'pinned-static-v2/COMPLETE_ASSEMBLY_RELATION.json').read_bytes()),
 'EXPECTED_RUNTIME':{'bytes':16356930,'sha256':'e98548aedfe3927bd9b73bf2ae0345b318ada89ee1103a4cb5570f1c2f47ba3c'},
 'EXPECTED_COUNTS':{'functions':4706,'blocks':45602,'instructions':216571,'units_planned':64},
}
for key,value in identities.items():
 lines=[x for x in old.splitlines()if x.startswith(key+'=')];assert len(lines)==1
 edit(lines[0],key+'='+literal(value))
edit('"""Frozen ccbe -> rank5..64 inference sum; retain original full113/64 source gates."""',
     '"""Frozen a79 -> scoped rank5..64 sum backward; retain original full113/64 source gates."""')
edit("'git_blob_sha':'b7a9f54d5156da3083ecf5373ddb93de3b3554e4'","'git_blob_sha':'30cc4ab1398c24dc0c9ad01825910443ef5e41a4'")
edit("'heptatorch.f32-rankn-sum.complete113-source.v1'","'heptatorch.f32-rankn-sum-backward.complete113-source.v1'")
edit("manifest['name']='current4693-public-f32-rankn-sum-forward-v1'","manifest['name']='current4706-public-f32-rankn-sum-backward-v1'")
edit("need(len(touched)==2,'exact two source units')","need(len(touched)==3,'exact three source units')")
edit("'heptatorch.f32-rankn-inference-sum.source-derivation.v1'","'heptatorch.f32-rankn-sum-backward.source-derivation.v1'")
edit("'changed_original_functions':['command']","'changed_original_functions':['normalization_cast_maybe_direct_r46_v1','command']")
edit("need(len(unchanged)==108 and len(candidate['data'])==113,'exact five changes/all113')","need(len(unchanged)==107 and len(candidate['data'])==113,'exact six changes/all113')")
edit("'whole108 unchanged'","'whole107 unchanged'")
edit("'all five complete new members'","'all six complete new members'")
edit("'heptatorch.f32-rankn-sum.complete113-profile-inverses.v1'","'heptatorch.f32-rankn-sum-backward.complete113-profile-inverses.v1'")
edit('unchanged_files=108','unchanged_files=107')
back=new
for e in reversed(edits):
 assert back.count(e['after'])==1
 back=back.replace(e['after'],e['before'])
assert back==old
ast.parse(new)
old_ast=ast.parse(old);new_ast=ast.parse(new)
old_helpers={x.name:ast.get_source_segment(old,x)for x in old_ast.body if isinstance(x,ast.FunctionDef)and x.name!='main'}
new_helpers={x.name:ast.get_source_segment(new,x)for x in new_ast.body if isinstance(x,ast.FunctionDef)and x.name!='main'}
assert old_helpers==new_helpers
for filename,raw in [('PREPARE_BACKWARD_COMPLETE113.v1.py',new.encode()),('CONSTRUCTOR_FULL_RELATION.v1.json',(json.dumps({'schema':'heptatorch.rankn-sum-backward.constructor-whole-relation.v1','before':old,'after':new,'before_content':pin(old.encode()),'after_content':pin(new.encode()),'edits':edits,'unchanged_original_helpers':sorted(old_helpers),'original14_checks_and_whole113_reads_preserved':True,'original_budgets_preserved':True},sort_keys=True,indent=2)+'\n').encode())]:
 with (R/filename).open('xb')as f:assert f.write(raw)==len(raw)
 assert (R/filename).read_bytes()==raw
print(json.dumps({'constructor':pin(new.encode()),'edits':len(edits),'AST':'PASS'}))
