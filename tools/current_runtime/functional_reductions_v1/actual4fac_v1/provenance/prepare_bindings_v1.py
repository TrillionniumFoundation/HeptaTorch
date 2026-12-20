from pathlib import Path
import ast,base64,hashlib,json,os,stat,sys
R=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/functional-reductions-v1')
W=Path('/tmp/HeptaTorch-functional-reductions-package-v1')
P=Path('/tmp/HeptaTorch-functional-reductions-publication-v1')
W.mkdir(exist_ok=True);P.mkdir(exist_ok=True)
payload=json.loads(sys.argv[1])
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 p.chmod(0o644)
def save(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2)+'\n').encode())
base={}
for name,v in payload.items():
 b=v['content'].encode();base[name]=b;write(W/'git-base'/name,b)
 save(W/'git-base'/(name+'.receipt.json'),{'ref':'9ef66f72e291093d1096821766123c243fb5073c','url':v['url'],**pin(b)})
old=json.loads((R/'base-bindings.json').read_bytes())
oldinit=next(x for x in old['complete_Git_source_responses'] if x['display_title']=='__init__.py')
oldraw=base64.b64decode(oldinit['content'])
assert pin(oldraw)['git_blob_sha1']=='f579dd7456af28bcaab13b154643964abfdb6f4e'
tested=R/'work-v3/bindings/python/heptatorch'
assert (tested/'__init__.py').read_bytes().startswith(oldraw)
fragment=(tested/'__init__.py').read_bytes()[len(oldraw):]
assert fragment==b'\nfrom ._functional import cumsum, cumprod, detach, mean, numel, sum\n__all__ += ["cumsum", "cumprod", "detach", "mean", "numel", "sum"]\n'
assert base['__init__.py'].startswith(oldraw)
assert pin(base['__init__.py'])['git_blob_sha1'].startswith('b058')
merged=base['__init__.py']+fragment
write(P/'bindings/heptatorch/__init__.py',merged)
for p in sorted(tested.glob('*.py')):
 if p.name!='__init__.py':write(P/'bindings/heptatorch'/p.name,p.read_bytes())
write(P/'bindings/heptatorch/_functional_ops.py',base['_functional_ops.py'])
write(P/'exports.fragment.py',fragment)
for p in sorted((W/'git-base').iterdir()):write(P/'source-basis'/p.name,p.read_bytes())
d=json.loads((R/'canonical-frontend-preparation-v1.json').read_bytes())
for name in ('_tensor.py','_functional.py'):
 b=(tested/name).read_text();row=d['binding_changes'][name] if 'binding_changes' in d else d['binding_derivations'][name] if 'binding_derivations' in d else d['bindings'][name]
 assert pin(b.encode())['sha256']==row['after']['sha256']
 for change in reversed(row['regions']):
  assert b.count(change['after'])==1,name
  b=b.replace(change['after'],change['before'])
 assert b.encode()==(R/'work/bindings/python/heptatorch'/name).read_bytes()
 if name=='_tensor.py':
  kd=json.loads((R/'keepdim-transport-delta.json').read_bytes());assert b.count(kd['new_body_segment'])==1
  b=b.replace(kd['new_body_segment'],kd['old_body_segment']);assert b.encode()==base[name]
def functions(b):
 t=ast.parse(b);return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
shape=('as_strided','flatten','permute','reshape','squeeze','t','transpose','unsqueeze')
before=functions(base['_functional.py']);after=functions((tested/'_functional.py').read_bytes())
assert all(before[k]==after[k] for k in before)
assert set(after)-set(before)=={'sum','mean','cumsum','cumprod','detach','numel'}
assert (P/'bindings/heptatorch/_functional_ops.py').read_bytes()==base['_functional_ops.py']
sys.path.insert(0,str(P/'bindings'))
import heptatorch as ht
required=list(shape)+['neg','relu','sqrt','exp','log','sigmoid','tanh','clone','matmul']+['sum','mean','cumsum','cumprod','detach','numel']
assert all(callable(getattr(ht,n,None)) and n in ht.__all__ for n in required)
assert len(ht.__all__)==len(set(ht.__all__))
changes=[]
for name in ('__init__.py','_functional.py','_tensor.py'):
 changes.append({'path':'bindings/python/heptatorch/'+name,'before':pin(base[name]),'after':pin((P/'bindings/heptatorch'/name).read_bytes())})
report={'schema':'heptatorch.functional-reductions.merged-bindings.v1','status':'SOURCE_MERGE_COMPLETE',
 'base_commit':'9ef66f72e291093d1096821766123c243fb5073c','base_initializer':pin(base['__init__.py']),
 'original_shape_initializer':pin(oldraw),'six_function_fragment':pin(fragment),
 'all_eight_shape_function_bodies_unchanged':True,'all_nine_basic_functions_byte_unchanged':True,
 'six_exports_append_inverse':merged[:-len(fragment)]==base['__init__.py'],
 'tensor_whole_inverse_to_main_base':True,'shape_and_basic_and_reduction_exports':required,
 'changes':changes,'native_executed':False,'torch_executed':False,'default_promoted':False,'source33_qualified':False}
save(P/'binding-merge.json',report);save(W/'binding-merge.json',report)
print(json.dumps(report,sort_keys=True))
