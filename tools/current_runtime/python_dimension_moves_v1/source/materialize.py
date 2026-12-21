"""Exact three-file Python increment with whole-file and old-AST inverses."""
import ast,difflib,hashlib,json,os,shutil
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
B=D/'baseline/heptatorch';O=D/'candidate-v1/heptatorch';O.mkdir(parents=True,exist_ok=False)
changed=['_tensor.py','_functional.py','__init__.py'];new_names={'movedim','moveaxis','swapdims','swapaxes'}
rows=[]
for p in sorted(B.glob('*.py')):
 before=p.read_bytes();after=(D/'candidate-draft'/p.name).read_bytes() if p.name in changed else before
 old=ast.parse(before);new=ast.parse(after);reduced=ast.parse(after)
 if p.name=='_tensor.py':
  oc=next(x for x in old.body if isinstance(x,ast.ClassDef)and x.name=='Tensor')
  nc=next(x for x in reduced.body if isinstance(x,ast.ClassDef)and x.name=='Tensor')
  additions=[x for x in nc.body if isinstance(x,ast.FunctionDef)and x.name in new_names]
  assert len(additions)==4 and not any(isinstance(x,ast.FunctionDef)and x.name in new_names for x in oc.body)
  nc.body=[x for x in nc.body if x not in additions]
  methods=(D/'source/Tensor-methods.py').read_bytes()
  assert before.count(b'    def transpose(self, dim0, dim1):')==1
  assert after==before.replace(b'    def transpose(self, dim0, dim1):',methods+b'    def transpose(self, dim0, dim1):')
  inverse=after.replace(methods,b'',1)
 elif p.name=='_functional.py':
  additions=[x for x in reduced.body if isinstance(x,ast.FunctionDef)and x.name in new_names]
  assert len(additions)==4
  reduced.body=[x for x in reduced.body if x not in additions]
  assert after.startswith(before)
  inverse=after[:len(before)]
 elif p.name=='__init__.py':
  assert len(new.body)==len(old.body)+2
  assert isinstance(new.body[-2],ast.ImportFrom)and new.body[-2].module=='_functional'
  assert {n.name for n in new.body[-2].names}==new_names
  assert isinstance(new.body[-1],ast.AugAssign)and new.body[-1].target.id=='__all__'
  assert {n.value for n in new.body[-1].value.elts}==new_names
  reduced.body=reduced.body[:-2]
  assert after.startswith(before);inverse=after[:len(before)]
 else:inverse=after
 assert inverse==before and ast.dump(old,include_attributes=False)==ast.dump(reduced,include_attributes=False),p.name
 (O/p.name).write_bytes(after)
 rows.append({'name':p.name,'before':pin(before),'after':pin(after),'whole_file_inverse':True,'all_existing_AST_unchanged':True})
 if p.name in changed:
  q=D/'delta';q.mkdir(exist_ok=True)
  (q/(p.name+'.before')).write_bytes(before);(q/(p.name+'.after')).write_bytes(after)
  (q/(p.name+'.diff')).write_text(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile=p.name+'.before',tofile=p.name+'.after')))
assert len(rows)==11
(D/'delta/report.json').write_bytes(enc({'status':'PASS_THREE_FILE_FULL_INVERSE_ALL_OLD_AST_PRESERVED','basis_main':'35adcfbcf7b65ddb522ae93512068a38dbd9147c','files':rows,'new_methods':sorted(new_names),'new_native_source':False,'qualification':{'source33':False,'original35':False,'default_changed':False}}))
products=json.loads((D/'native-basis-restore.json').read_text())['products']
product_map={row['path'].split('/')[-1]:row for row in products}
for variant,root in [('baseline-v1',B),('candidate-v1',O)]:
 profile={'schema':'heptatorch.dimension-moves-profile.v1','variant':variant,'bindings':str(root),
 'modules':{p.name:pin(p.read_bytes())for p in sorted(root.glob('*.py'))},
 'plan':pin((D/'plans/frozen-plan.json').read_bytes()),'observer':pin((D/'source/observer.py').read_bytes()),
 'products':{key:{k:product_map[name][k]for k in ('path','bytes','sha256')}for key,name in [('image','heptatorch'),('runtime','runtime.hepta'),('build','build.json')]}}
 (D/(variant+'-profile.json')).write_bytes(enc(profile))
print(json.dumps({'status':'PASS_THIN_API_MATERIALIZATION','modules':len(rows),'changed':changed,'no_native_changes':True},sort_keys=True))
