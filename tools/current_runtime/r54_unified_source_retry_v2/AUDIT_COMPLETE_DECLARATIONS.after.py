"""Inventory every whole-row declaration in all 27 installed controls."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-unified-source-retry-v2')
STAGE=ROOT/'stage'
q=json.loads(Path('/tmp/heptatorch-unified-alias-recovery-actual-v1/inputs/original_request.json').read_bytes())['request']
current_request=json.loads((ROOT/'REQUEST.ready.json').read_bytes())['request']
q=dict(q,stage=current_request['stage'],output_pins=current_request['output_pins'])
io=json.loads((STAGE/'IO_BINDINGS.json').read_bytes())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
allowed={};domains={}
def add(r,domain):
 p=r['path'];v=dict(path=p,**ident(r))
 assert p not in allowed or allowed[p]==v,(p,allowed.get(p),v)
 allowed[p]=v;domains.setdefault(p,set()).add(domain)
prefix=io['input_root']+'/logical'
aliases=[r for r in q['fixed_inputs']if r['path'].startswith(prefix)]
assert len(aliases)==1046 and sum(r['bytes']for r in aliases)==249582537
for r in aliases:
 add(r,'original_actual_alias');add(dict(r,path=r['path'][len(prefix):]),'original_logical_alias')
for n,p in q['output_pins'].items():add(dict(path=q['stage']+'/'+n,**p),'stage')
for r in io['current_inputs']:add(r,'current')
for k in ('read_aliases','directory_aliases'):add(io[k],'fixed_document')
mc=json.loads((STAGE/'MODEL_ENTITY_BINDING.json').read_bytes())
for k in ('origin_custody','copy_custody'):add(mc[k],'fixed_document')
occurrences=[];dynamic=[]
def collect(v,source,origin,key=()):
 if isinstance(v,dict):
  if {'path','bytes','sha256'}<=v.keys()and isinstance(v['path'],str)and type(v['bytes'])is int and isinstance(v['sha256'],str):
   r={k:v[k]for k in('path','bytes','sha256')};occurrences.append(dict(source=source,origin=origin,key=list(key),row=r))
  for k,x in v.items():collect(x,source,origin,key+(str(k),))
 elif isinstance(v,list):
  for i,x in enumerate(v):collect(x,source,origin,key+(i,))
class Unresolved(Exception):pass
def constant(node,env):
 if isinstance(node,ast.Constant):return node.value
 if isinstance(node,ast.Name):
  if node.id in env:return env[node.id]
  raise Unresolved(node.id)
 if isinstance(node,(ast.List,ast.Tuple,ast.Set)):
  values=[constant(x,env)for x in node.elts]
  return tuple(values)if isinstance(node,ast.Tuple)else set(values)if isinstance(node,ast.Set)else values
 if isinstance(node,ast.Dict):
  result={}
  for k,v in zip(node.keys,node.values):
   if k is None:result.update(constant(v,env))
   else:result[constant(k,env)]=constant(v,env)
  return result
 if isinstance(node,ast.BinOp):
  a,c=constant(node.left,env),constant(node.right,env)
  if isinstance(node.op,ast.Add):return a+c
  if isinstance(node.op,ast.Div)and isinstance(a,Path):return a/c
  raise Unresolved('binary operator')
 if isinstance(node,ast.Subscript):return constant(node.value,env)[constant(node.slice,env)]
 if isinstance(node,ast.Call):
  func=node.func
  if isinstance(func,ast.Name)and func.id=='dict':
   assert len(node.args)<=1
   result=dict(constant(node.args[0],env))if node.args else{}
   for k in node.keywords:
    if k.arg is None:result.update(constant(k.value,env))
    else:result[k.arg]=constant(k.value,env)
   return result
  if isinstance(func,ast.Attribute)and isinstance(func.value,ast.Name)and func.value.id=='json'and func.attr=='loads':
   assert len(node.args)==1 and not node.keywords
   return json.loads(constant(node.args[0],env))
  if isinstance(func,ast.Name)and func.id in ('Path','PurePosixPath','tuple','list','set','sorted'):
   assert len(node.args)==1 and not node.keywords
   v=constant(node.args[0],env)
   return {'Path':Path,'PurePosixPath':Path,'tuple':tuple,'list':list,'set':set,'sorted':sorted}[func.id](v)
  raise Unresolved('nonconstant call')
 if isinstance(node,(ast.GeneratorExp,ast.ListComp))and len(node.generators)==1:
  g=node.generators[0]
  if not isinstance(g.target,ast.Name)or g.ifs or g.is_async:raise Unresolved('complex comprehension')
  return[constant(node.elt,dict(env,**{g.target.id:v}))for v in constant(g.iter,env)]
 raise Unresolved(type(node).__name__)
def assign(target,value,env):
 if isinstance(target,ast.Name):env[target.id]=value;return
 if isinstance(target,(ast.Tuple,ast.List)):
  assert len(target.elts)==len(value)
  for t,v in zip(target.elts,value):assign(t,v,env)
  return
 raise Unresolved('assignment target')

for f in sorted(STAGE.iterdir()):
 b=f.read_bytes();assert pin(b)==q['output_pins'][f.name]
 if f.suffix=='.json':collect(json.loads(b),f.name,'complete_json')
 elif f.suffix=='.py':
  tree=ast.parse(b)
  for n in ast.walk(tree):
   if isinstance(n,ast.Dict):
    try:v=ast.literal_eval(n)
    except (ValueError,TypeError,SyntaxError):continue
    collect(v,f.name,'literal_dict_line_'+str(n.lineno))
  env={}
  for n in tree.body:
   if isinstance(n,(ast.Assign,ast.AnnAssign)):
    try:
     v=constant(n.value,env);collect(v,f.name,'static_assignment_line_'+str(n.lineno))
     for target in n.targets if isinstance(n,ast.Assign)else[n.target]:assign(target,v,env)
    except (ValueError,TypeError,SyntaxError,Unresolved,KeyError):
     dynamic.append(dict(source=f.name,line=n.lineno,source_text=ast.get_source_segment(b.decode(),n)))

unknown={};mismatch={};known=[]
for x in occurrences:
 r=x['row'];p=r['path']
 if p not in allowed:unknown.setdefault(p,[]).append(x)
 elif allowed[p]!=r:mismatch.setdefault(p,[]).append(x)
 else:known.append(x)
fixed={r['path']:r for r in q['fixed_inputs']}
result=dict(schema='r54.unified.source27.complete-resolved-input-declaration-audit.v2',scope='ALL27_JSON_ALL_PYTHON_LITERAL_DICTS_AND_RESOLVED_JSON_LOADS_DICT_PATH_DECLARATIONS_NO_MODEL_EXECUTION',original_source_inputs=1191,current_source_inputs=1192,original_installer_inputs=1833,original_aliases=1046,allowed_unique_paths=len(allowed),declaration_occurrences=len(occurrences),known_exact_occurrences=len(known),all_unknown={p:dict(occurrences=xs,exact_already_original_fixed_input=all(x['row']==fixed.get(p)for x in xs),identities=[dict(bytes=b,sha256=h)for b,h in sorted({(x['row']['bytes'],x['row']['sha256'])for x in xs})])for p,xs in sorted(unknown.items())},all_identity_mismatch=mismatch,top_level_nonliteral_assignments=dynamic,original_unknown_path_refusal_retained=True,H_executed=False,SOURCE_executed=False)
assert len(unknown)==2 and not mismatch and len(dynamic)==7
assert all(not x['exact_already_original_fixed_input']for x in result['all_unknown'].values())
assert set(unknown)=={json.loads((STAGE/'CONTROL_MANIFEST.json').read_bytes())['prior_ai_stage_manifest']['path'],q['parent']+'/r54-c8fd-supervised65-actual-v2/cold/heptatorch'}
missing=json.loads((STAGE/'CURRENT_INPUTS.json').read_bytes())['query_inputs']
assert allowed[missing['path']]==missing and missing in q['fixed_inputs']
result['exact_reader_closure_gap_resolved']=True
result['two_inert_provenance_native_paths_remain_undeclared']=True
out=ROOT/'COMPLETE_DECLARATION_AUDIT.after.json'
with out.open('xb')as f:f.write(enc(result))
print(json.dumps(dict(path=str(out),**pin(enc(result)),unknown=len(unknown),identity_mismatch=len(mismatch),dynamic_assignments=len(dynamic),unknown_paths=[dict(path=p,exact_already_original_fixed_input=v['exact_already_original_fixed_input'],identities=v['identities'],sources=sorted({x['source']for x in v['occurrences']}))for p,v in result['all_unknown'].items()])))
