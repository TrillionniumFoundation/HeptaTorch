#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,importlib.util,json,re,shutil

ROOT=Path('/tmp/heptatorch-mse-same-parent-public-v2')
HERE=Path(__file__).resolve().parent
REF=Path('/tmp/HeptaTorch-root-recovery-v1/mse3608-reference-v1/package')
NAT=Path('/tmp/HeptaTorch-root-recovery-v1/mse3608-native-public192-v2/package')
PURE=Path('/tmp/HeptaTorch-root-recovery-v1/mse3608-pure-public192-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,'complete source write')
def edit(raw,changes):
 value=raw.decode();records=[]
 for before,after,count in changes:
  need(value.count(before)==count,'exact forward edit '+repr(before[:90]));value=value.replace(before,after);records.append(dict(before=before,after=after,count=count))
 result=value.encode();reverse=value
 for r in reversed(records):
  need(reverse.count(r['after'])==r['count'],'exact reverse edit '+repr(r['after'][:90]));reverse=reverse.replace(r['after'],r['before'])
 need(reverse.encode()==raw,'whole original inverse')
 return result,dict(original=pin(raw),derived=pin(result),changes=records,complete_original_file_inverse=True)

need(not ROOT.exists(),'new independent create-only root');ROOT.mkdir();out=ROOT/'source'
basis={}
for label,folder in [('reference',REF),('native',NAT),('pure',PURE)]:
 rows={p.name:p.read_bytes() for p in folder.iterdir()};basis[label]=rows
 for name,raw in rows.items():put(out/'basis'/label/name,raw)
need(pin(basis['reference']['source-index.json'])==dict(bytes=2732,sha256='51b02fa4e89b01a63e66244285ebaa0407e65996cb578ef8fdf00e9ca86634f9'),'exact original complete reference index')
need(pin(basis['native']['native-source-manifest.json'])==dict(bytes=3184,sha256='91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2'),'exact original complete native index')
need(pin(basis['pure']['compare.py'])==dict(bytes=14827,sha256='5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f'),'whole original comparator')
for label,index in [('reference','source-index.json'),('native','native-source-manifest.json')]:
 m=json.loads(basis[label][index]);need(set(basis[label])==set(m['files'])|{index},'entire original package')
 for name,want in m['files'].items():need(pin(basis[label][name])==want,'whole original input '+name)
records=[]
def derive(label,name,changes):
 raw,record=edit(basis[label][name],changes);put(out/label/name,raw)
 record.update(name=name,basis_file='basis-mse-'+name,original_path='basis/'+label+'/'+name,derived_path=label+'/'+name)
 records.append(record);return raw,record

for name,raw in basis['reference'].items():put(out/'reference'/('basis-mse-'+name),raw)
population=(HERE/'population.py').read_bytes();put(out/'reference/population.py',population)
scope={};exec(compile(population,'population.py','exec'),scope);plan=scope['make_cases']();cases=encoded(plan)
put(out/'reference/cases.json',cases);put(out/'native/cases.json',cases)
oldplan=json.loads(basis['reference']['cases.json']);need(plan['comparison_policy']==oldplan['comparison_policy'] and plan['public_tensor_fields']==oldplan['public_tensor_fields'],'all original field and bit policies')
put(out/'reference/observer.py',basis['reference']['observer.py'])

old_make='''    def make(source):
        raw=bytearray.fromhex(source["raw_hex"])
        if raw:t=torch.frombuffer(raw,dtype=torch.float32).clone().reshape(source["shape"]).clone()
        else:t=torch.empty(source["shape"],dtype=torch.float32)
        t.requires_grad_(source["requires"]);return t
'''
new_make='''    def make(source):
        if "storage_hex" in source:
            raw=bytearray.fromhex(source["storage_hex"])
            backing=torch.frombuffer(raw,dtype=torch.float32).clone() if raw else torch.empty((0,),dtype=torch.float32)
            t=backing.as_strided(source["shape"],source["strides"],source["storage_offset"]).detach()
            t.requires_grad_(source["requires"]);return t
        raw=bytearray.fromhex(source["raw_hex"])
        if raw:t=torch.frombuffer(raw,dtype=torch.float32).clone().reshape(source["shape"]).clone()
        else:t=torch.empty(source["shape"],dtype=torch.float32)
        t.requires_grad_(source["requires"]);return t
'''
driver_changes=[
 ('complete frozen public MSE forward/backward matrix','separate same-parent MSE forward/backward supplement',1),
 (old_make,new_make,1),
 ('        x=make(spec["input"]);target=make(spec["target"]);tensors={"input":x,"target":target}',
  '        need(spec["same_parent"] is True and spec["input"]==spec["target"],"declared one shared Tensor")\n        x=make(spec["input"]);target=x;tensors={"input":x,"target":target}\n        row["same_parent"]=x is target;need(row["same_parent"],"actual Tensor object is shared")',1),
 ('            row["cycles"].append(dict(index=cycle["index"],gradients=gradients))',
  '            shared_gradient=tensors["input"].grad is tensors["target"].grad\n            need(shared_gradient and tensors["input"].grad is not None,"actual shared leaf gradient object")\n            row["cycles"].append(dict(index=cycle["index"],gradients=gradients,same_gradient=shared_gradient))',1),
 ('        row["held_gradients"]={name:snap(t) for name,t in held.items()}',
  '        row["held_gradients"]={name:snap(t) for name,t in held.items()}\n        row["held_same_gradient"]=held["input"] is held["target"];need(row["held_same_gradient"],"held roles retain the same actual gradient")',1),
]
derive('reference','driver.py',driver_changes)
for name in ['collect.py','run.py']:
 raw=basis['reference'][name];changes=[]
 for old,new in [('mse-loss3608','mse-same-parent'),('==192','==63'),('==288','==126'),('==1680','==756')]:
  count=raw.decode().count(old)
  if count:changes.append((old,new,count))
 if name=='run.py':
  changes.append(('cases=192','cases=63',1))
  changes.append(('observed["snapshot_count"]==wanted["expected_snapshot_count"]',
    'observed["snapshot_count"]==wanted["expected_snapshot_count"] and observed["same_parent"] is True and observed["held_same_gradient"] is True and all(c["same_gradient"] is True for c in observed["cycles"])',1))
 derive('reference',name,changes)

for name,raw in basis['native'].items():put(out/'native'/('basis-mse-'+name),raw)
native_changes=[
 ('frozen public MSE forward/backward matrix','separate same-parent MSE supplement',1),
 ('HERE=Path(__file__).resolve().parent','HERE=Path(__file__).resolve().parent\nCANDIDATE_READY=False  # A full new production admission must be frozen before execution.',1),
 ("        x=make(spec['input']);target=make(spec['target']);tensors=dict(input=x,target=target)",
  "        need(spec['same_parent'] is True and spec['input']==spec['target'],'declared one shared public Tensor')\n        x=make(spec['input']);target=x;tensors=dict(input=x,target=target)\n        row['same_parent']=x==target;row['input_handles']=dict(input=x,target=target)\n        need(row['same_parent'],'actual identical public handle in both arguments')",1),
 ('            gradients={}', '            gradients={};gradient_handles={}',1),
 ("                g=grad(t);same=None if name not in previous or not g else g==previous[name]", "                g=grad(t);gradient_handles[name]=g;same=None if name not in previous or not g else g==previous[name]",1),
 ("            row['cycles'].append(dict(index=cycle['index'],gradients=gradients))",
  "            shared_gradient=gradient_handles['input']==gradient_handles['target'] and gradient_handles['input']>0\n            need(shared_gradient,'one actual public gradient for shared input')\n            row['cycles'].append(dict(index=cycle['index'],gradients=gradients,same_gradient=shared_gradient))",1),
 ("        row['held_gradients']={name:snap(t) for name,t in held.items()}",
  "        row['held_gradients']={name:snap(t) for name,t in held.items()}\n        row['held_same_gradient']=held['input']==held['target'];need(row['held_same_gradient'],'same retained public gradient handle')",1),
 ("p.add_argument('--cases-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()",
  "p.add_argument('--cases-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()\n    need(CANDIDATE_READY,'new MSE image and full production admission are pending; historical pins are not executable qualification')",1),
]
raw=basis['native']['native.py'].decode()
for old,new in [('==192','==63'),('==288','==126'),('==1680','==756'),('public192','same-parent63'),('cases=192','cases=63'),('cycles=288','cycles=126')]:
 count=raw.count(old)
 if count:native_changes.append((old,new,count))
derive('native','native.py',native_changes)

create_branch='''    def create(self,description,requires=None):
        if 'storage_hex' in description:
            shape=description['shape'];strides=description['strides'];rank=len(shape)
            storage=description['storage_elements'];offset=description['storage_offset'];raw=bytes.fromhex(description['storage_hex'])
            flag=int(description.get('requires',False) if requires is None else requires)
            need(description['dtype']==0 and rank==len(strides)<=4 and len(raw)==storage*4 and flag in (0,1),
                 'complete declared F32 strided public factory')
            need(all(type(x) is int and x>=0 for x in shape+strides+[offset,storage]),'nonnegative literal geometry')
            geometry=Q([0,rank,offset,storage,*shape,*strides])
            row=self.one((147,1,1,Payload(geometry),len(geometry),Payload(raw),len(raw),0))
            need(row['value']>0 and not row['payload'],'actual ordinary rank-N factory handle')
            token=row['value']
            changed=self.one((90,token,flag))
            need(changed['value']==token and not changed['payload'],'actual public requires_grad flag preserves handle')
            return token
'''
derive('native','public_wire.py',[("    def create(self,description,requires=None):\n",create_branch,1)])
run_changes=[('HERE=Path(__file__).resolve().parent','HERE=Path(__file__).resolve().parent\nCANDIDATE_READY=False',1),
 ("p.add_argument('--manifest-sha256',required=True);a=p.parse_args()", "p.add_argument('--manifest-sha256',required=True);a=p.parse_args()\n    need(CANDIDATE_READY,'new full MSE candidate admission remains pending')",1)]
raw=basis['native']['run_native.py'].decode()
for old,new in [('public192','same-parent63'),('==192','==63'),('==288','==126'),('==1680','==756'),('==6624','==2646')]:
 count=raw.count(old)
 if count:run_changes.append((old,new,count))
derive('native','run_native.py',run_changes)
put(out/'native/basis-resource.py',basis['native']['basis-resource.py'])

reference_records=[r for r in records if r['derived_path'].startswith('reference/')]
reference_proof=dict(schema='heptatorch.mse-same-parent.whole-reference-derivation.v1',derived_files=reference_records,
 original_index=pin(basis['reference']['source-index.json']),original_files=20,original_cases=192,
 supplemental_cases=63,supplemental_only=True,original192_files_unchanged=True,observer_unchanged=pin(basis['reference']['observer.py']))
put(out/'reference/derivation.json',encoded(reference_proof))
put(out/'reference/check_reference.py',(HERE/'check_reference.py').read_bytes())
ref_files={p.name:pin(p.read_bytes()) for p in (out/'reference').iterdir()}
ref_index=encoded(dict(schema='heptatorch.mse-same-parent.reference-source-index.v1',files=ref_files))
put(out/'reference/source-index.json',ref_index)

native_proof=dict(schema='heptatorch.mse-same-parent.native-observer-derivation.v1',derived_files=[r for r in records if r['derived_path'].startswith('native/')],
 candidate_ready=False,complete_old_native_manifest=pin(basis['native']['native-source-manifest.json']),same_parent_handle_is_not_duplicated=True,
 original_native_admission_quarantined_as_historical_basis=True,original_limits_preserved=True)
put(out/'native/derivation.json',encoded(native_proof))
nat_files={p.name:pin(p.read_bytes()) for p in (out/'native').iterdir()}
nat_index=encoded(dict(schema='heptatorch.mse-same-parent.native-source-index.v1',files=nat_files,candidate_ready=False,
 historical_source=json.loads(basis['native']['native-source-manifest.json'])['source'],historical_native=json.loads(basis['native']['native-source-manifest.json'])['native']))
put(out/'native/native-source-manifest.json',nat_index)

for name,raw in basis['pure'].items():put(out/'pure'/('basis-mse-'+name),raw)
compare_raw=basis['pure']['compare.py'].decode()
compare_changes=[('FIELDS=("dtype"','CANDIDATE_READY=False\nFIELDS=("dtype"',1),
 ('a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);inputs={}',
  'a=ap.parse_args();need(CANDIDATE_READY,"new full candidate admission remains pending");a.output.mkdir(parents=True,exist_ok=False);inputs={}',1),
 ('REF_MANIFEST={"bytes":2732,"sha256":"51b02fa4e89b01a63e66244285ebaa0407e65996cb578ef8fdf00e9ca86634f9"}',
  'REF_MANIFEST='+json.dumps(pin(ref_index),sort_keys=True,separators=(',',':')),1),
 ('NATIVE_MANIFEST={"bytes":3184,"sha256":"91ff71310ff559e24ba34d44d94136e1da76af451c7220eb8ddee90cab8737c2"}',
  'NATIVE_MANIFEST='+json.dumps(pin(nat_index),sort_keys=True,separators=(',',':')),1),
 ('        prefix=spec["name"]',
  '        prefix=spec["name"]\n        need(spec["same_parent"] is True and native["same_parent"] is True and ref["same_parent"] is True,"actual one-parent semantics")\n        need(native["input_handles"]["input"]==native["input_handles"]["target"]>0,"same public handle in the recorded traffic")\n        equal(prefix+".held_same_gradient",native["held_same_gradient"],ref["held_same_gradient"])',1),
 ('            equal(prefix+".cycle_index",n["index"],r["index"])',
  '            equal(prefix+".cycle_index",n["index"],r["index"])\n            equal(prefix+".cycles["+str(cycle)+"].same_gradient",n["same_gradient"],r["same_gradient"])',1),
]
for old,new in [('mse-loss3608','mse-same-parent'),('public192','same-parent63'),('PUBLIC192','SAME_PARENT63'),('==192','==63'),('==288','==126'),('==1680','==756'),('==6624','==2646'),('==20160','==9072'),('cases=192','cases=63'),('cycles=288','cycles=126'),('frames=6624','frames=2646')]:
 if old.startswith('=='):
  groups={m.group(0) for m in re.finditer(re.escape(old)+r'[^0-9]',compare_raw)}
  for before in sorted(groups):compare_changes.append((before,new+before[len(old):],compare_raw.count(before)))
 else:
  count=compare_raw.count(old)
  if count:compare_changes.append((old,new,count))
derive('pure','compare.py',compare_changes)
put(out/'pure/inverse.json',encoded(records[-1]))

put(out/'derivations.json',encoded(dict(schema='heptatorch.mse-same-parent.complete-source-derivations.v1',records=records,
 original_packages={k:{n:pin(raw) for n,raw in files.items()} for k,files in basis.items()},
 original_case_population_preserved=192,supplemental_cases=63,supplemental_cycles=126,snapshots=756,fields=9072,
 native_frames=2646,candidate_ready=False,native_executed=False,Torch_executed=False)))
put(out/'check_source.py',(HERE/'check_source.py').read_bytes())
put(out/'README.md',b'''# MSE same-parent supplement

This independent 63-case supplement uses one actual Tensor/public handle as both
MSE arguments. The complete original 192-case reference, public observer, wire,
resource controller and comparator are preserved under basis/. Nothing in that
matrix is overwritten. Five layouts cross four literal payload families and
three reductions; three empty cases complete the population. Every case retains
the graph on its first backward and frees it on its second. All 756 snapshots
retain the original twelve fields (9072 fields), exceptional-bit comparisons,
held-gradient observations, original worker timeout, custody and eleven checks.

The strided public constructor uses ordinary opcode147 then opcode90 to enable
requires_grad on the same handle. Input and target are the exact same handle.
The original public ownership list already deduplicates handles, so the shared
input and held gradient are each released once. The pure replay must reproduce
all 2646 complete request/response frames and both argument words.

The reference may run after complete source admission. Native and pure entrypoints
are deliberately not admitted: CANDIDATE_READY is false. Their old build predicates
and SOURCE/NATIVE literals are complete historical basis only. A later whole-file
derivation must bind Root's actual new production image and complete cold evidence;
no historical image or numerical qualification is inherited.
''')
files={str(p.relative_to(out)):pin(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file()}
for name in files:
 if name.endswith('.py'):ast.parse((out/name).read_bytes(),filename=name)
lock=encoded(dict(schema='heptatorch.mse-same-parent.complete-source-lock.v1',files=files,scope='source and independent reference preparation only'))
put(out/'source-lock.json',lock)
report=dict(status='PASS_PREPARED_COMPLETE_SAME_PARENT_SOURCE',source=str(out),files=len(files)+1,source_lock=pin(lock),
 cases=63,cycles=126,snapshots=756,fields=9072,frames=2646,whole_file_inverses=len(records),original_192_unchanged=True,
 native_executed=False,Torch_executed=False,candidate_ready=False)
put(ROOT/'preparation.json',encoded(report));print(json.dumps(report,sort_keys=True))
