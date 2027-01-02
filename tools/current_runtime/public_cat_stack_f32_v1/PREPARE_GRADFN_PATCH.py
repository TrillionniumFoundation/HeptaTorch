#!/usr/bin/env python3
"""Exact additive Cat/Stack classification and independent client relationship."""
import argparse,ast,hashlib,json,re
from pathlib import Path
PARENT_RUNTIME={'bytes':16107085,'sha256':'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'}
PARENT_PROFILE={'bytes':38681,'sha256':'7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8'}
PARENT_CLIENT={'bytes':2683,'sha256':'6d1e2e8f548d706c49aef33b6c4c44564007d3786fa50fbdf05649a4017ef1cd'}
FUNCTION='capacity_graph_classification_shared_r46_v1'
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
UNIT='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
OLD_TAIL='  ret(_ident254,_ident255,_ident271)\nend\n'
NEW_TAIL='''  catstack_kind37:u64 = const() {"value":37}
  catstack_kind38:u64 = const() {"value":38}
  catstack_public50:u64 = const() {"value":50}
  catstack_public51:u64 = const() {"value":51}
  catstack_nonzero_rank:bool = compare.ge(gcl_rank,_ident11)
  catstack_f32_rank1_4:bool = bool.and(_ident159,catstack_nonzero_rank)
  catstack_is_cat:bool = compare.eq(gcl_kind,catstack_kind37)
  catstack_is_stack:bool = compare.eq(gcl_kind,catstack_kind38)
  catstack_cat_valid:bool = bool.and(catstack_f32_rank1_4,catstack_is_cat)
  catstack_stack_valid:bool = bool.and(catstack_f32_rank1_4,catstack_is_stack)
  catstack_class_cat:u64 = select(catstack_cat_valid,catstack_public50,_ident254)
  catstack_class:u64 = select(catstack_stack_valid,catstack_public51,catstack_class_cat)
  catstack_provenance_cat:u64 = select(catstack_cat_valid,gcl_kind,_ident255)
  catstack_provenance:u64 = select(catstack_stack_valid,gcl_kind,catstack_provenance_cat)
  rrelu_kind81:u64 = const() {"value":81}
  rrelu_public52:u64 = const() {"value":52}
  rrelu_is_kind:bool = compare.eq(gcl_kind,rrelu_kind81)
  rrelu_valid:bool = bool.and(_ident159,rrelu_is_kind)
  joined_class:u64 = select(rrelu_valid,rrelu_public52,catstack_class)
  joined_provenance:u64 = select(rrelu_valid,gcl_kind,catstack_provenance)
  ret(joined_class,joined_provenance,_ident271)
end
'''
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
def short(raw):return {k:pin(raw)[k]for k in('bytes','sha256')}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(x,m):
 if not x:raise AssertionError(m)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole output bytes');return pin(b)
def replace(b,old,new):
 need(b.count(old)==1,'exact single replacement');a=b.replace(old,new);need(a.count(new)==1 and a.replace(new,old)==b,'full inverse');return a
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','client','client-manifest','entry','output'):a.add_argument('--'+n,type=Path,required=True)
 q=a.parse_args();out=q.output;out.mkdir(parents=True,exist_ok=False)
 raw=(q.package/RUNTIME).read_bytes();profile=(q.package/'PROFILE.json').read_bytes();unit=(q.package/UNIT).read_bytes();manifest=q.client_manifest.read_bytes()
 need(short(raw)==PARENT_RUNTIME and short(profile)==PARENT_PROFILE and short(manifest)==PARENT_CLIENT,'all fixed original parents')
 m=re.search(rb'^fn '+FUNCTION.encode()+rb'\([^\n]*\n.*?^end\n',raw,re.M|re.S);need(m is not None,'complete original body')
 before=m[0];after=replace(before,OLD_TAIL.encode(),NEW_TAIL.encode());new_runtime=replace(raw,before,after);new_unit=replace(unit,before,after)
 need(before.splitlines()[0]==after.splitlines()[0]and after.startswith(before[:-len(OLD_TAIL)]),'same ABI and all original ordered operations')
 need(before.count(b' = ')+20==after.count(b' = '),'exact20 total scalar assignments')
 need(re.findall(rb'"function":"([^"]+)"',before)==re.findall(rb'"function":"([^"]+)"',after),'same complete call order')
 need(re.findall(rb'^block [^\n]+',before,re.M)==re.findall(rb'^block [^\n]+',after,re.M),'same complete CFG labels/parameters')
 required=[b'_ident11:u64 = const() {"value":1}',b'_ident14:u64 = const() {"value":4}',b'_ident23:bool = compare.eq(gcl_dtype,_ident10)',b'_ident44:bool = compare.le(gcl_rank,_ident14)',b'_ident159:bool = bool.and(_ident23,_ident44)']
 need(all(before.count(x)==1 for x in required),'full original value prerequisites')
 entry=q.entry.read_bytes();need(b'EXPECTED_PROFILE = '+json.dumps(PARENT_PROFILE,separators=(',',':')).encode()+b'\n'in entry,'exact parent ENTRY binding')
 relation={'schema':'heptatorch.public-cat-stack-rrelu.gradfn-additive-source.v1','parent_runtime':PARENT_RUNTIME,'parent_profile':PARENT_PROFILE,'function':FUNCTION,'unit':UNIT,'before':{**pin(before),'source':before.decode()},'after':{**pin(after),'source':after.decode()},'old_tail':OLD_TAIL,'new_tail':NEW_TAIL,'runtime_before':pin(raw),'runtime_after':pin(new_runtime),'unit_before':pin(unit),'unit_after':pin(new_unit),'changed_functions':1,'new_functions':0,'new_assignments':20,'ABI_and_original_operation_order_unchanged':True,'all_calls_and_CFG_unchanged':True,'new_operations':['const','compare.ge','compare.eq','bool.and','select'],'new_trapping_operations':[],'effect_scope':'all old operations execute first in their original order; appended operations are total scalar operations','public_classes':{'50':{'name':'CatBackward0','raw_kind':37,'rank_range':[1,4]},'51':{'name':'StackBackward0','raw_kind':38,'rank_range':[1,4]},'52':{'name':'RreluWithNoiseBackward0','raw_kind':81,'rank_range':[0,4]}},'admission_dtype':0,'other_input_results':'exact old class/provenance/flags','flags':'exact old _ident271 for every input','grad_fn_next_functions_extended':False,'native_executed':False,'model_executed':False,'runtime_qualification_inherited':False}
 for n,b in [('CLASSIFIER.before.hepta',before),('CLASSIFIER.after.hepta',after),('COMPLETE_FUNCTION_RELATION.json',enc(relation)),('ORIGINAL_ENTRY.py',entry),('ORIGINAL_PROFILE.json',profile)]:put(out/'frozen'/n,b)
 contexts=[]
 for fm in re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]+\)\n.*?^end\n',raw,re.M|re.S):
  if b'"function":"'+FUNCTION.encode()+b'"'in fm[0]:contexts.append({'name':fm[1].decode(),**pin(fm[0]),'source':fm[0].decode()})
 need({x['name']for x in contexts}=={'publicinspect_typed_body_v1','native_f32_owned_graph_query_r46_v1'},'complete two callers')
 put(out/'frozen'/'COMPLETE_UNCHANGED_CALLERS.json',enc({'runtime':PARENT_RUNTIME,'callers':contexts,'qualification':False}))
 cm=json.loads(manifest);need(len(cm)==14 and set(cm)=={p.name for p in q.client.glob('*.py')},'exact complete client14')
 old={n:(q.client/n).read_bytes()for n in cm};need(all(short(b)=={k:cm[n][k]for k in('bytes','sha256')}for n,b in old.items()),'whole original client content')
 tensor=old['_tensor.py'];marker=b'_GRAD_NODE_TYPES = {\n';addition=b'class CatBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\nclass StackBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\n'
 after_tensor=replace(tensor,marker,addition+marker);map_before=b'    49: AccumulateGrad,\n';map_after=map_before+b'    50: CatBackward0,\n    51: StackBackward0,\n';after_tensor=replace(after_tensor,map_before,map_after)
 need(after_tensor.replace(map_after,map_before).replace(addition+marker,marker)==tensor,'complete client inverse')
 old_tree=ast.parse(tensor);new_tree=ast.parse(after_tensor)
 def top(t):return{(type(n).__name__,n.name):ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
 old_top=top(old_tree);new_top=top(new_tree);need(all(new_top[k]==v for k,v in old_top.items()),'every old complete function/class AST unchanged')
 need(set(new_top)-set(old_top)=={('ClassDef','CatBackward0'),('ClassDef','StackBackward0')},'only two new classes')
 updated={**old,'_tensor.py':after_tensor};new_manifest={}
 for n,b in sorted(updated.items()):ast.parse(b);put(out/'client'/'heptatorch'/n,b);new_manifest[n]=short(b)
 put(out/'CLIENT14_MANIFEST.json',enc(new_manifest))
 put(out/'COMPLETE_CLIENT_RELATION.json',enc({'schema':'heptatorch.public-cat-stack.gradfn-client.v2','parent_manifest':pin(manifest),'parent_manifest_raw':manifest.decode(),'new_manifest_raw':enc(new_manifest).decode(),'old_tensor':tensor.decode(),'new_tensor':after_tensor.decode(),'edits':[{'before':marker.decode(),'after':(addition+marker).decode()},{'before':map_before.decode(),'after':map_after.decode()}],'all_existing_function_class_AST_unchanged':True,'unchanged_modules':sorted(set(cm)-{'_tensor.py'}),'new_classes':['CatBackward0','StackBackward0'],'next_functions_extended':False,'native_executed':False}))
 report={'schema':'heptatorch.public-cat-stack-rrelu.gradfn-preparation.v2','status':'PASS_EXACT_SOURCE_RELATION_AND_CLIENT_AST_ONLY','runtime':pin(new_runtime),'unit':pin(new_unit),'classifier':pin(after),'client_manifest':pin(enc(new_manifest)),'source_counts':{'functions':4634,'blocks':45030,'instructions':213090,'units_planned':64},'full113_original64_gate_executed':False,'native_executed':False,'Torch_executed':False,'source_VM_executed':False}
 put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
