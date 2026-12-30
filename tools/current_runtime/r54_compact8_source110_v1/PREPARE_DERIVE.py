"""Derive the complete compact-eight producer from the actual complex producer."""
from pathlib import Path
import ast,hashlib,json
D=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 if p.exists():need(p.read_bytes()==b,'existing isolated derivative differs')
 else:
  with p.open('xb')as f:f.write(b)
old=(D/'original/PARENT_DERIVE.py').read_bytes()
need(pin(old)==dict(bytes=18572,sha256='4757c6ec735c95a307af940895e8d4e581646cef47d5b1ae6022671e6eabb968'),'whole original derive')
value=old.decode();steps=[]
def edit(a,b):
 global value
 need(a!=b and value.count(a)==1,'one complete derive edit: '+a[:100])
 at=value.index(a);prior=value;value=value[:at]+b+value[at+len(a):]
 steps.append(dict(offset=at,before=a,after=b,whole_before=pin(prior.encode()),whole_after=pin(value.encode())))
names=['owned_rankn_adam_geometry','rankn_views_geometry_valid','ranknf64suffix_geometry','tb220_grad_layout','tosgd_momentum_layout','typed_autograd217_gradient_structure','u1524_rankn_leaf_geometry_valid','u1555_rankn_descriptor_valid']
edit(' expected_functions={"rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"}',
     ' expected_functions={'+','.join(json.dumps(n)for n in names)+'}\n complex_functions={"rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"}')
edit('unit=prefix+"units/scan3920v1_08.hepta"','unit=prefix+"units/scan3920v1_00.hepta"')
edit('patch["schema"]=="r54.copy112-complex-logical-not.three-whole-functions.v1"','patch["schema"]=="r54.copy112-complex-compact8.eight-whole-functions.v1"')
edit('"exact three reviewed functions and three source files"','"exact eight reviewed functions and three source files"')
edit('prepared["schema"]=="r54.copy112-complex-logical-not.complete110.v1"','prepared["schema"]=="r54.copy112-complex-compact8.complete110.v1"')
edit('prepared["unchanged_functions"]==4467','prepared["unchanged_functions"]==4462')
edit(' need(len(patch["functions"]["rankn_logical_not_common_tensor"]["edits"])==2\n      and len(patch["functions"]["rankn_logical_not_fill"]["edits"])==1\n      and len(patch["functions"]["rankn_logical_not_value"]["edits"])==2,"exact reviewed five internal function edits")',
''' need(all(len(e["edits"])==1 for e in patch["functions"].values()),"exact eight complete metadata-block edits")
 need(patch["preserved_complex_functions"]==prepared["preserved_complex_functions"]
      and set(patch["preserved_complex_functions"])==complex_functions
      and patch["complex_three_patch"]==prepared["complex_three_patch"]=={"bytes":198305,"sha256":"6957e178c7540628a4dde74f02f963a1ff5d70495de410b1d19f71561ae79970"},"all three whole complex function preservation witnesses")''')
edit('parent["schema"]=="r54.copy112-autograd.complete110-materialization-proof.v1"','parent["schema"]=="r54.copy112-complex-logical-not.complete110-materialization-proof.v1"')
edit('parent["changed_members"]==6 and parent["unchanged_members"]==104','parent["changed_members"]==3 and parent["unchanged_members"]==107')
edit('"entire actual six-file copy-seven parent materialization"','"entire actual three-file complex-plus-copy parent materialization"')
edit('composition["schema"]=="r54.copy112-autograd.complete110-source-relation.v1"','composition["schema"]=="r54.copy112-complex-logical-not.complete110-source-relation.v1"')
edit('composition["all104_unchanged"]is True','composition["all107_unchanged"]is True')
edit('composition["unchanged_function_count"]==4463','composition["unchanged_function_count"]==4467')
edit('set(composition["actual_changed_functions"])==copy_functions',
'''set(composition["actual_changed_functions"])==complex_functions
      and composition["preserved_copy_functions"]==patch["preserved_copy_functions"]
      and ident(composition["patch"])==patch["complex_three_patch"]
      and parent["output_rows"]["PATCH_WITH_WHOLE_INVERSES.json"]==composition["patch"]''')
edit('"complete actual copy-seven source relation and original populations"','"complete actual complex-plus-copy source relation and original populations"')
edit('need(pin(inputs[runtime])==patch["runtime"],"exact current aggregate baseline")','need(pin(inputs[runtime])==patch["runtime"] and pin(old_raw)==patch["actual_source_index"],"exact current aggregate and actual e1bc source index")')
edit('''  e=patch["files"][n];need(pin(inputs[n])==e["before"]and len(e["edits"])==3,"three complete function replacements in each physical source")
  modified[n]=apply_steps(inputs[n],e["edits"]);need(pin(modified[n])==e["after"],"complete changed source identity")''',
'''  e=patch["files"][n];need(pin(inputs[n])==e["before"]and len(e["edits"])==8,"eight complete function replacements in each physical source")
  need(patch["container_step_encoding"]=="function-reference-to-complete-function-endpoints"
       and [s["function"]for s in e["edits"]]==sorted(expected_functions),"all complete physical replacements in fixed order")
  expanded=[]
  for s in e["edits"]:
   need(set(s)=={"function","offset","whole_before","whole_after"},"exact full-function reference record")
   f=patch["functions"][s["function"]]
   expanded.append(dict(offset=s["offset"],whole_before=s["whole_before"],whole_after=s["whole_after"],before_utf8=f["before_utf8"],after_utf8=f["after_utf8"]))
  modified[n]=apply_steps(inputs[n],expanded);need(pin(modified[n])==e["after"],"complete changed source identity")''')
edit('"only runtime/unit08/manifest change"','"only runtime/unit00/manifest change"')
edit('"only three reviewed function definitions change"','"only eight reviewed function definitions change"')
edit('"complete physical three-function endpoints"','"complete physical eight-function endpoints"')
start=value.index(' need(patch["functions"]["rankn_logical_not_fill"]["before_utf8"].split(')
end=value.index(' before_external=',start)
edit(value[start:end],''' for n,e in patch["preserved_complex_functions"].items():
  body=e["whole_utf8"].encode()
  need(pin(body)==e["pin"]and body==before_parsed["definitions"][n]==after_parsed["definitions"][n],"every complete three-complex after body remains exact")
 import re
 for n,e in patch["functions"].items():
  a,b=e["before_utf8"],e["after_utf8"];change=e["edits"][0];at=change["offset"]
  old_block,new_block=change["before_utf8"],change["after_utf8"]
  need(a[:at]==b[:at]and a[at+len(old_block):]==b[at+len(new_block):],"complete original function prefix and suffix unchanged")
  lines=old_block.splitlines();need(len(lines)==208 and lines[:2]==['block g149(s_g149:mutbuf,node_g149:u64,p_g149:u64,rank_g149:u64)','  v150:u64 = const() {"value":0}'],"complete original metadata block shape")
  offsets=[];terms={"v150":set()};acc="v150"
  for i in range(51):
   c,add,call,union=lines[2+4*i:6+4*i]
   cm=re.fullmatch(r'  (v[0-9]+):u64 = const\\(\\) \\{"value":([0-9]+)\\}',c)
   am=re.fullmatch(r'  (v[0-9]+):u64 = int.add.wrap\\(p_g149,(v[0-9]+)\\)',add)
   rm=re.fullmatch(r'  (v[0-9]+):u64 = call\\(s_g149,(v[0-9]+)\\) \\{"function":"getw"\\}',call)
   um=re.fullmatch(r'  (v[0-9]+):u64 = bit.or\\((v[0-9]+),(v[0-9]+)\\)',union)
   need(cm is not None and am is not None and rm is not None and um is not None and am[2]==cm[1]and rm[2]==am[1],"all51 original ordered effectful getw operations")
   terms[rm[1]]={i};need(um[2]in terms and um[3]in terms,"complete original OR operands")
   terms[um[1]]=terms[um[2]]|terms[um[3]];acc=um[1];offsets.append(int(cm[2]))
  need(lines[-2:]==['  v355:bool = compare.eq('+acc+',v150)','  branch v355 g31(s_g149,node_g149,p_g149,rank_g149) bad()'],"original exact zero test and successor")
  included=sorted(terms[acc]);need(offsets==e["ordered_read_offsets"]and included==e["included_ordinals"]and [o for i,o in enumerate(offsets)if i not in included]==e["excluded_offsets"],"each function entire order and OR exclusion set")
  need(len(offsets)==51 and offsets[0]==24 and offsets[-1]==664 and 576 not in offsets and 600 not in offsets,"original51 population and gaps")
  gaps=[offsets[i+1]-offsets[i]for i in range(50)]+[8]
  need(all(g>0 and g%8==0 and g//8<16 for g in gaps),"complete nibble step representation")
  packs=[sum((g//8)<<(4*j)for j,g in enumerate(gaps[k:k+16]))for k in range(0,51,16)]
  mask=sum(1<<i for i in included)
  need(packs==e["packed_step_constants"]and mask==e["allow_mask"],"all packed step and field contribution constants recomputed")
  for i,v in enumerate(packs):need('  om_steps'+str(i)+':u64 = const() {"value":'+str(v)+'}'in new_block,"exact step constant in current body")
  need('  om_allow_mask:u64 = const() {"value":'+str(mask)+'}'in new_block and new_block.count('{"function":"getw"}')==1,"exact current mask and one loop read")
''')
edit('source_relation=dict(schema="r54.copy112-complex-logical-not.complete110-source-relation.v1"','source_relation=dict(schema="r54.copy112-complex-compact8.complete110-source-relation.v1"')
edit('unchanged_function_count=4467,actual_changed_functions=actual_changed,preserved_copy_functions=patch["preserved_copy_functions"],copy_seven_patch=patch["copy_seven_patch"]',
     'unchanged_function_count=4462,actual_changed_functions=actual_changed,preserved_copy_functions=patch["preserved_copy_functions"],copy_seven_patch=patch["copy_seven_patch"],preserved_complex_functions=patch["preserved_complex_functions"],complex_three_patch=patch["complex_three_patch"]')
for suffix in ['complete110-origin.v1','complete110-input.v1','complete110-member-relation.v1','complete-metadata-inverse.v1','complete-cold-continuation.unbound.v1']:
 edit('r54.copy112-complex-logical-not.'+suffix,'r54.copy112-complex-compact8.'+suffix)
edit('proof=dict(schema="r54.copy112-complex-logical-not.complete110-materialization-proof.v1"','proof=dict(schema="r54.copy112-complex-compact8.complete110-materialization-proof.v1"')
new=value.encode();ast.parse(new)
check=old
for s in steps:
 a,b=s['before'].encode(),s['after'].encode();at=s['offset'];need(check[at:at+len(a)]==a and pin(check)==s['whole_before'],'whole derive forward');check=check[:at]+b+check[at+len(a):];need(pin(check)==s['whole_after'],'whole derive after')
need(check==new,'entire derived source')
for s in reversed(steps):
 a,b=s['before'].encode(),s['after'].encode();at=s['offset'];need(check[at:at+len(b)]==b,'whole derive reverse');check=check[:at]+a+check[at+len(b):];need(pin(check)==s['whole_before'],'whole derive reverse pin')
need(check==old,'entire original derive recovered')
put(D/'COMPACT8_DERIVE.py',new)
put(D/'DERIVE_WHOLE_INVERSE.json',enc(dict(schema='r54.copy112-complex-compact8.derive-whole-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),edits=steps)))
print(json.dumps(dict(status='PASS_ENTIRE_DERIVE_FORWARD_REVERSE',edits=len(steps),before=pin(old),after=pin(new)),sort_keys=True))
