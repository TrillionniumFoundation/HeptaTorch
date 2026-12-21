"""Freeze the component client and finite observations before native execution."""
import argparse, ast, hashlib, itertools, json, math, os, shutil, stat, struct
from pathlib import Path

REF={'bytes':288836,'sha256':'ba7cdc32a1abda99dbe705a7d28325a7a4b6214e24dd858e01c70cf9ea920ab5'}
BASE='ba96a5fd4e7b8b023f3e7ab59129e694a03f1d63a81798c369d6250f23ed07b8'
WIDTH={'complex64':8,'complex128':16,'float32':4,'float64':8,'int64':8,'bool':1}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 s=p.lstat();keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns');assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();assert all(getattr(s,k)==getattr(p.lstat(),k) for k in keys)
 return {**pin(b),'physical':{k:getattr(s,k) for k in keys}}
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:
  b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert f.write(b)==len(b)
def strides(shape):
 out=[];s=1
 for n in reversed(shape):out.append(s);s*=max(n,1)
 return list(reversed(out))
def raw_values(dtype,n):
 fmt='<ff' if dtype=='complex64' else '<dd'
 return b''.join(struct.pack(fmt,(i+1)/2,-(i+1)/4) for i in range(n)).hex()
def offsets(g):
 for at in itertools.product(*(range(n) for n in g['shape'])):
  yield g['offset']+sum(i*s for i,s in zip(at,g['strides']))*WIDTH[g['dtype']]
class Model:
 def __init__(self,spec):
  self.raw=bytearray.fromhex(spec['root']['raw']);self.version=0
  r=spec['root'];self.nodes={'root':{'shape':r['shape'],'strides':strides(r['shape']),'offset':0,'dtype':r['dtype']}}
 def action(self,s):
  op=s['op']
  if op=='component':
   g=self.nodes[s['parent']];w=WIDTH[g['dtype']]//2
   self.nodes[s['name']]={'shape':g['shape'][:],'strides':[2*x for x in g['strides']],'offset':g['offset']+s['lane']*w,'dtype':'float32' if w==4 else 'float64'}
  elif op=='view':
   g=self.nodes[s['parent']];q=dict(g)
   if s['kind']=='transpose':
    q['shape']=g['shape'][:];q['strides']=g['strides'][:];a,b=s['dims'];q['shape'][a],q['shape'][b]=q['shape'][b],q['shape'][a];q['strides'][a],q['strides'][b]=q['strides'][b],q['strides'][a]
   else:q.update(shape=s['shape'],strides=s['strides'],offset=s['offset']*WIDTH[g['dtype']])
   self.nodes[s['name']]=q
  elif op=='release':del self.nodes[s['name']]
  elif op in ('fill_real','fill_complex'):
   g=self.nodes[s['target']];b=bytes.fromhex(s['word']);assert len(b)==WIDTH[g['dtype']]
   for o in offsets(g):self.raw[o:o+len(b)]=b
   self.version+=1
  elif op in ('observe','late_true','false_noop','bad_component','rollback'):pass
  else:raise AssertionError(op)
 def snapshot(self):
  out={}
  for name,g in self.nodes.items():
   w=WIDTH[g['dtype']];raw=b''.join(self.raw[o:o+w] for o in offsets(g))
   out[name]={'dtype':g['dtype'],'shape':g['shape'],'strides':g['strides'],'numel':math.prod(g['shape']),'storage_offset_bytes':g['offset'],'storage_bytes':len(self.raw),'version':self.version,'requires_grad':False,'is_leaf':True,'values_le_hex':raw.hex()}
  return out
def comp(name,parent,lane):return dict(op='component',name=name,parent=parent,lane=lane)
def observe(label):return dict(op='observe',label=label)
def fill(dtype,target,value):return dict(op='fill_real',target=target,word=struct.pack('<f' if dtype=='complex64' else '<d',value).hex())
def add_case(rows,group,dtype,shape,steps,*,raw=None,reference=None,initial='normal'):
 spec={'id':f'c{len(rows):03d}','group':group,'root':{'dtype':dtype,'shape':shape,'raw':raw if raw is not None else raw_values(dtype,math.prod(shape))},'initial':initial,'steps':steps,'reference':reference}
 model=Model(spec)
 if initial=='same_frame':model.action(comp('component','root',1));model.action(dict(op='release',name='root'))
 for step in steps:
  model.action(step)
  if step['op']=='observe':step['expected']=model.snapshot()
 rows.append(spec);return spec

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('basis','reference','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 files=sorted(a.basis.glob('*.py'));assert len(files)==11
 input_paths=files+[a.reference,Path(__file__).resolve()];ledger={str(p.resolve()):identity(p) for p in input_paths};save(a.output/'inputs-before.json',ledger)
 before=(a.basis/'_tensor.py').read_bytes();assert pin(before)['sha256']==BASE
 addition='''    @property
    def real(self):
        """Return a native shared-storage real component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                return self
            return self._session._wrap(self._session.native.command(3, 60125, handle, 0))

    @property
    def imag(self):
        """Return a native shared-storage imaginary component view."""
        with self._session._gate:
            handle = self._session._handle(self)
            if self.dtype not in (complex64, complex128):
                raise RuntimeError("imag is only defined for complex tensors")
            return self._session._wrap(self._session.native.command(3, 60125, handle, 1))

'''.encode()
 anchor=b'    def fill_(self, value):\n';assert before.count(anchor)==1
 after=before.replace(anchor,addition+anchor);assert after.replace(addition,b'')==before
 ast.parse(after);old=ast.parse(before);new=ast.parse(after)
 oldclass=next(x for x in old.body if isinstance(x,ast.ClassDef) and x.name=='Tensor');newclass=next(x for x in new.body if isinstance(x,ast.ClassDef) and x.name=='Tensor')
 newclass.body=[x for x in newclass.body if not(isinstance(x,ast.FunctionDef) and x.name in ('real','imag'))]
 assert ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False)
 bind=a.output/'bindings/python/heptatorch';bind.mkdir(parents=True)
 for f in files:(bind/f.name).write_bytes(after if f.name=='_tensor.py' else f.read_bytes())
 d=a.output/'delta';d.mkdir();(d/'_tensor.before.py').write_bytes(before);(d/'_tensor.after.py').write_bytes(after);(d/'properties.py').write_bytes(addition)
 save(d/'report.json',{'before':pin(before),'after':pin(after),'complete_inverse':True,'other_AST_unchanged':True,'other_binding_files_unchanged':True,'changed_methods':['Tensor.real','Tensor.imag'],'late_requires_grad_true_supported':False})
 refraw=a.reference.read_bytes();assert pin(refraw)==REF;reference=json.loads(refraw)
 rows=[];refs=[]
 for r in reference['observations']:
  if not r['id'].startswith(('geometry_parent_release__','empty_geometry__')):continue
  ev={e['action']:e for e in r['events']};created=ev['created']['result'];root=created['root'];dtype=root['dtype'].removeprefix('torch.');lane=int(r['id'].endswith('__imag'))
  steps=[comp('component','root',lane),observe('created')]
  if r['id'].startswith('geometry_parent_release'):
   steps += [comp('sibling','root',1-lane),dict(op='release',name='root'),observe('parent_public_name_deleted'),fill(dtype,'component',1.5),observe('after_component_fill')]
  else:steps += [fill(dtype,'component',1.5),observe('after_empty_fill')]
  spec=add_case(rows,'fixed-torch-noAD-prefix',dtype,root['shape'],steps,raw=root['raw_hex'],reference={'case':r['id'],'report':REF,'stops_before_late_requires_grad':True})
  for step in steps:
   if step['op']!='observe':continue
   rr=ev[step['label']];assert rr['status']=='RETURNED'
   expected={}
   for name,q in rr['result'].items():
    expected[name]={k:q[k] for k in ('shape','strides','numel','storage_offset_bytes','storage_bytes','version','requires_grad','is_leaf')}
    expected[name].update(dtype=q['dtype'].removeprefix('torch.'),values_le_hex=q['raw_hex'])
   assert expected==step['expected'],(r['id'],step['label'],expected,step['expected'])
   refs.append({'case':spec['id'],'action':step['label'],'original_case':r['id']})
 for dtype in ('complex64','complex128'):
  for lane in (0,1):
   for layout in ('transpose','offset','overlap','empty'):
    shape=[2,3] if layout=='transpose' else [8]
    view=dict(op='view',name='source',parent='root',kind='transpose',dims=[0,1]) if layout=='transpose' else dict(op='view',name='source',parent='root',kind='as_strided',shape={'offset':[2,2],'overlap':[2,3],'empty':[2,0,3]}[layout],strides={'offset':[3,1],'overlap':[0,1],'empty':[3,3,1]}[layout],offset=1)
    steps=[view,comp('component','source',lane),comp('sibling','source',1-lane),observe('all_aliases'),dict(op='fill_complex',target='root',word=struct.pack('<ff' if dtype=='complex64' else '<dd',2.0,3.0).hex()),observe('root_write_visible'),dict(op='release',name='root'),dict(op='release',name='source'),observe('both_public_parents_released'),fill(dtype,'component',-3.25),observe('component_write_visible'),dict(op='false_noop',target='component'),observe('false_is_validated_noop')]
    add_case(rows,'complex-source-'+layout,dtype,shape,steps)
   steps=[comp('component','root',lane),comp('sibling','root',1-lane),dict(op='view',name='derived',parent='component',kind='transpose',dims=[0,1]),observe('derived_created'),dict(op='release',name='component'),dict(op='release',name='root'),fill(dtype,'derived',2.5),observe('derived_survives_parent_release')]
   add_case(rows,'derived-real-view',dtype,[2,3],steps)
   words=[0,1<<(31 if dtype=='complex64' else 63),0x7fc00123 if dtype=='complex64' else 0x7ff8000000000123,0x7f800000 if dtype=='complex64' else 0x7ff0000000000000]
   raw=b''.join(x.to_bytes(WIDTH[dtype]//2,'little') for x in words+list(reversed(words))).hex()
   add_case(rows,'raw-lane-bits',dtype,[4],[comp('component','root',lane),comp('sibling','root',1-lane),observe('raw_created'),fill(dtype,'component',-0.0),observe('signed_zero_write')],raw=raw)
   add_case(rows,'late-AD-explicit-rejection',dtype,[2,3],[comp('component','root',lane),observe('before_late_AD'),dict(op='late_true',target='component',status=5),observe('after_late_AD_rejection'),dict(op='false_noop',target='component'),observe('after_false')])
  add_case(rows,'count256',dtype,[16,16],[comp('component','root',1),observe('count256_created'),dict(op='release',name='root'),fill(dtype,'component',1.25),observe('count256_write')])
  add_case(rows,'count257-rejection',dtype,[257],[observe('before'),dict(op='bad_component',target='root',lane=0,reserved=0,status=5),observe('after')])
  add_case(rows,'same-frame-reference',dtype,[2,2],[observe('parent_released_in_same_frame'),fill(dtype,'component',1.5),observe('same_frame_write')],initial='same_frame')
  add_case(rows,'failed-frame-atomicity',dtype,[2,2],[comp('component','root',1),observe('before_rollback'),dict(op='rollback',target='component',root='root',word=struct.pack('<f' if dtype=='complex64' else '<d',8.5).hex(),status=7),observe('after_rollback'),fill(dtype,'component',2.0),observe('subsequent_write')])
 add_case(rows,'invalid-lane','complex64',[2],[observe('before'),dict(op='bad_component',target='root',lane=2,reserved=0,status=7),observe('after')])
 add_case(rows,'reserved-word','complex128',[2],[observe('before'),dict(op='bad_component',target='root',lane=0,reserved=1,status=7),observe('after')])
 for dtype,raw in [('float32',struct.pack('<2f',1,2).hex()),('float64',struct.pack('<2d',1,2).hex()),('int64',struct.pack('<2q',1,2).hex()),('bool',b'\0\1'.hex())]:
  add_case(rows,'noncomplex-rejection',dtype,[2],[observe('before'),dict(op='bad_component',target='root',lane=0,reserved=0,status=5),observe('after')],raw=raw)
 assert len(rows)==50,len(rows)
 matrix={'schema':'heptatorch.complex-components.finite50.v1','cases':rows,'population':50,'fixed_torch_prefixes':8,'fixed_torch_observations':refs,'analytic_expectation_cases':42,'source33_qualified':False,'complex_AD_supported':False,'component_late_requires_grad_true_supported':False,'oracle':REF}
 save(a.output/'matrix.json',matrix);(a.output/'torch24-report.json').write_bytes(refraw)
 save(a.output/'summary.json',{'cases':50,'matrix':pin((a.output/'matrix.json').read_bytes()),'client':pin(after),'reference':REF,'native_executed':False,'new_torch_executed':False})
 after_inputs={str(p.resolve()):identity(p) for p in input_paths};save(a.output/'inputs-after.json',after_inputs);assert ledger==after_inputs
 print(json.dumps(json.loads((a.output/'summary.json').read_bytes()),sort_keys=True))
if __name__=='__main__':main()
