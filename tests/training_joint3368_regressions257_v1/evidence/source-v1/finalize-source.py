from pathlib import Path
import hashlib,json
ROOT=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
HERE=ROOT/'tests/training_joint3368_regressions257_v1'
OLD=ROOT/'tests/training_rankn3271_regressions257_v1'
SHARED=ROOT/'tests/training_joint3368_shared_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
for old,new in [('run.py','basis-controller3271.py'),('source_check.py','basis-source-check3271.py')]:
 b=(OLD/old).read_bytes();p=HERE/new
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
addition='''def validate_successor_inverses():
 proof=json.loads(read(HERE/"successor-inverses.json"))
 for key,basis,current in (("controller","basis-controller3271.py","run.py"),("source_check","basis-source-check3271.py","source_check.py")):
  before,after=read(HERE/basis),read(HERE/current);row=proof[key]
  need(pin(before)==row["original"] and pin(after)==row["derived"],"both whole qualified3271 consumer source identities")
  recovered=after
  for e in reversed(row["edits"]):
   a,b=e["before"].encode(),e["after"].encode()
   need(recovered.count(b)==e["count"],"whole qualified3271 consumer inverse edit count")
   recovered=recovered.replace(b,a)
  need(recovered==before,"entire qualified3271 consumer source recovered")
 return True
def source_inputs():
 validate_successor_inverses()
'''
path=HERE/'source_check.py';data=path.read_text();token='def source_inputs():\n'
proof=json.loads((HERE/'successor-inverses.json').read_bytes())
if addition not in data:
 assert data.count(token)==1;data=data.replace(token,addition);path.write_text(data)
 proof['source_check']['edits'].append(dict(before=token,after=addition,count=1));proof['source_check']['derived']=pin(data.encode());save(HERE/'successor-inverses.json',proof)
for key,basis,current in [('controller','basis-controller3271.py','run.py'),('source_check','basis-source-check3271.py','source_check.py')]:
 b=(HERE/basis).read_bytes();value=(HERE/current).read_bytes();row=proof[key];assert pin(b)==row['original'] and pin(value)==row['derived']
 for e in reversed(row['edits']):a,z=e['before'].encode(),e['after'].encode();assert value.count(z)==e['count'];value=value.replace(z,a)
 assert value==b
old=json.loads((OLD/'inputs-lock.json').read_bytes());shared=json.loads((SHARED/'observer-source-lock.json').read_bytes())
lock=dict(old);lock['schema']='heptatorch.training3368.original257.complete-consumer-sources.v1';lock['shared_admission_ref']='d42214ff7573d98effcb884e924c1e2d51e6d822'
lock['own_files']={p.name:pin(p.read_bytes()) for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='inputs-lock.json'}
lock['shared_files']={name:pin((SHARED/name).read_bytes()) for name in sorted([*shared['files'],'observer-source-lock.json'])}
for name,w in shared['files'].items():assert lock['shared_files'][name]==w
lock['source']=dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c');lock['candidate_functions']=3368;lock['original3271_consumer_ref']='21cfe23702a070eb8cb130f896d41495f276b194';lock['native_identity']=None;lock['actual_observed_3368_profile_required']=True
save(HERE/'inputs-lock.json',lock)
for p in HERE.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
print(json.dumps(dict(status='PASS_BOTH_COMPLETE_CONTROLLER_INVERSES_AND_SOURCE_LOCK',own_files=len(lock['own_files']),shared_files=len(lock['shared_files']),input_lock=pin((HERE/'inputs-lock.json').read_bytes())),sort_keys=True))
