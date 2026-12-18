"""Keep complete original applications and attach the fully observed3368 cold image."""
import hashlib,json,stat
from pathlib import Path
ROOT=Path('/tmp/heptatorch-root-empty48-primary-v1/repository')
R=ROOT.parent/'recovery'
OLD=ROOT/'tests/training_rankn3271_original_applications_v1'
NEW=ROOT/'tests/training_joint3368_original_applications_v1'
SHARED=ROOT/'tests/training_joint3368_shared_v1'
SOURCE='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'
IMAGE='8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 if isinstance(b,str):b=b.encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing output differs '+str(p))
 else:
  with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
def dump(p,v):put(p,json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def apply(raw,edits,label):
 text=raw.decode()
 for e in edits:
  need(e['before']!=e['after'] and text.count(e['before'])==e['count'] and e['after'] not in text,label+' forward count');text=text.replace(e['before'],e['after'])
 inverse=text
 for e in reversed(edits):
  need(inverse.count(e['after'])==e['count'],label+' inverse count');inverse=inverse.replace(e['after'],e['before'])
 need(inverse.encode()==raw,label+' entire original inverse');return text.encode()
skip={'README.md','run32.py','run-f32.py','check_source.py','controllers-inverse.json','source-index.json'}
for p in sorted(OLD.rglob('*')):
 if p.is_file() and p.relative_to(OLD).as_posix() not in skip:put(NEW/p.relative_to(OLD),p.read_bytes())
old_index=json.loads((OLD/'source-index.json').read_bytes())
need(set(old_index['files'])|{'source-index.json'}=={p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()},'all and only original application source files')
for rel,w in old_index['files'].items():need(pin((OLD/rel).read_bytes())==w,'entire fixed original application '+rel)
observer=json.loads((SHARED/'observer-source-lock.json').read_bytes())
for name,w in observer['files'].items():
 raw=(SHARED/name).read_bytes();need(pin(raw)==w,'whole frozen completed3368 observer '+name);put(NEW/'cold3368'/name,raw)
put(NEW/'cold3368/observer-source-lock.json',(SHARED/'observer-source-lock.json').read_bytes())
new_admit=pin((NEW/'cold3368/admission.py').read_bytes())
need(new_admit==dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'),'whole completed cold reader')
proofs=[]
all_edits={}
for name in ('run32.py','run-f32.py','check_source.py'):
 raw=(OLD/name).read_bytes();text=raw.decode();edits=[]
 def change(a,b):
  nonlocal_dummy=None
  global text
  n=text.count(a);need(n>0 and b not in text,'explicit controller edit '+name+': '+a)
  edits.append(dict(before=a,after=b,count=n));text=text.replace(a,b)
 change('88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55',SOURCE)
 change('6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571',IMAGE)
 if name in ('run32.py','run-f32.py'):
  change("HERE/'cold/admission.py'","HERE/'cold3368/admission.py'")
  change("dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351')","dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8')")
  change('training_rankn3271','training_joint3368')
  change('TRAINING_RANKN3271','TRAINING_JOINT3368')
 else:
  change('actual3271_','actual3368_')
  change('actual built3271 source and image','actual built3368 source and image')
  change("cold=load('whole3271_cold_admission',HERE/'cold/admission.py');cold.validate_inverse()", "cold=load('whole3368_cold_admission',HERE/'cold3368/admission.py');cold.validate_inverse()")
  change('heptatorch.training-rankn3271.original-applications.source-proof.v1','heptatorch.training-joint3368.original-applications.source-proof.v1')
  anchor=" after={f.relative_to(HERE).as_posix():cold.pin(cold.read(f)) for f in HERE.rglob('*') if f.is_file()}\n"
  addition=""" upgrade=json.loads(cold.read(HERE/'upgrade3271-inverse.json'))
 for row in upgrade['files']:
  original=cold.read(HERE/row['basis_path']);current=cold.read(HERE/row['path'])
  cold.need(cold.pin(original)==row['basis'] and cold.pin(current)==row['derived'],'whole previous3271 and new3368 controller')
  inverse=current
  for edit in reversed(row['edits']):
   old,new=edit['before'].encode(),edit['after'].encode();cold.need(inverse.count(new)==edit['count'],'entire prior3271 inverse cardinality');inverse=inverse.replace(new,old)
  cold.need(inverse==original,'entire prior3271 application controller unchanged through inverse')
"""+anchor
  change(anchor,addition)
 current=apply(raw,edits,name);need(current==text.encode(),'independent ordered derivation')
 basis='basis-training3271-'+name;put(NEW/basis,raw);put(NEW/name,current)
 proofs.append(dict(path=name,basis_path=basis,basis=pin(raw),derived=pin(current),edits=edits,complete_original_inverse=True));all_edits[name]=edits
old_declaration=json.loads((OLD/'controllers-inverse.json').read_bytes());declaration=json.loads(json.dumps(old_declaration));declaration['schema']='heptatorch.training-joint3368.original-applications.controllers-inverse.v1'
for name,row in declaration['controllers'].items():
 row['edits']+=all_edits[name];row['derived']=pin((NEW/name).read_bytes())
 basis=(NEW/row['basis_path']).read_bytes();need(pin(basis)==row['basis'] and apply(basis,row['edits'],'complete application ancestry '+name)==(NEW/name).read_bytes(),'whole original controller ancestry')
dump(NEW/'controllers-inverse.json',declaration)
put(NEW/'basis-training3271-controllers-inverse.json',(OLD/'controllers-inverse.json').read_bytes())
put(NEW/'basis-training3271-source-index.json',(OLD/'source-index.json').read_bytes())
dump(NEW/'upgrade3271-inverse.json',dict(schema='heptatorch.training3368.original-applications.whole3271-inverses.v1',files=proofs,original_numeric_reference_population_protocol_Owner_and_process_predicates_unchanged=True,native_executed=False,numerical_qualification_transferred=False))
put(NEW/'README.md','# Original applications on the observed3368 runtime\n\nThe original32 F64 SGD cases and single three-step F32 application, all25 original source rows, complete fixed references, Owner protocol, frame denominators, lifetime checks and1200/900-second inner supervisor limits are unchanged. Complete3271 controllers are retained and inverted, along with every earlier controller edit.\n\nThe cold3368 reader is copied byte for byte from the completed independent observer. Each application invokes it before and after execution against the actual3368 source, ELF, two cold product trees, all63 original inputs and all original process records. No numerical qualification is transferred from any previous image.\n')
original=json.loads((NEW/'original-sources.json').read_bytes())
for row in original['files']:need(pin((NEW/row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')},'every original physical application row '+row['path'])
index=dict(old_index);index['schema']='heptatorch.training-joint3368.original-applications.source-index.v1';index['files']={p.relative_to(NEW).as_posix():pin(p.read_bytes()) for p in sorted(NEW.rglob('*')) if p.is_file() and p!=NEW/'source-index.json'}
dump(NEW/'source-index.json',index)
report=dict(status='PASS_COMPLETE3368_APPLICATION_PREPARATION',files=len(index['files'])+1,source_index=pin((NEW/'source-index.json').read_bytes()),source_sha256=SOURCE,native_sha256=IMAGE,whole3271_inverses=proofs,original_source_rows=len(original['files']),original_f64_cases=32,original_f32_application_count=1,original_f32_steps=3,original_inner_timeouts=[1200,900],native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
dump(R/'applications3368-preparation.json',report)
print(json.dumps({k:report[k] for k in ('status','files','source_index','original_source_rows','original_f64_cases','original_f32_application_count','native_executed')}))
