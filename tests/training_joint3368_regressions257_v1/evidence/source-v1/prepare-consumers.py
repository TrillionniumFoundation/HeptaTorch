from pathlib import Path
import hashlib,json,shutil,stat
BASE257=Path('/tmp/HeptaTorch-training-rankn3271-regressions257-primary-v1/repository')
BASE56=Path('/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1/repository')
ROOT=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
OLD257='tests/training_rankn3271_regressions257_v1'
NEW257='tests/training_joint3368_regressions257_v1'
OLD56='tests/current_training_rankn3271_strided_v1'
NEW56='tests/current_training_joint3368_strided_v1'
REF='21cfe23702a070eb8cb130f896d41495f276b194'
SOURCE=dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
 if want:assert pin(raw)==want,(str(p),pin(raw),want)
 return raw
def put(rel,b,mode=0o644):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert read(p)==b
 else:p.write_bytes(b);p.chmod(mode)
 return pin(b)
def save(rel,x):return put(rel,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def derive(raw,edits,label):
 text=raw.decode()
 for a,b,n in edits:assert text.count(a)==n,(label,a,text.count(a),n);text=text.replace(a,b)
 recovered=text
 for a,b,n in reversed(edits):assert recovered.count(b)==n,(label,b,recovered.count(b),n);recovered=recovered.replace(b,a)
 assert recovered.encode()==raw
 compile(text,label,'exec',dont_inherit=True,optimize=0)
 return text.encode(),dict(label=label,original=pin(raw),derived=pin(text.encode()),edits=[dict(before=a,after=b,count=n) for a,b,n in edits],whole_original_inverse=True)
lock56=json.loads(read(BASE56/OLD56/'source-lock.json'))
restored={}
for name,want in lock56['frozen_sources'].items():
 p=BASE56/name;raw=read(p,want);put(name,raw,p.stat().st_mode&0o7777);restored[name]=pin(raw)
for name in lock56['own_sources']:
 p=BASE56/OLD56/name;raw=read(p);put(str(Path(OLD56)/name),raw,p.stat().st_mode&0o7777);restored[str(Path(OLD56)/name)]=pin(raw)
lock257=json.loads(read(BASE257/OLD257/'inputs-lock.json'))
for name,want in lock257['own_files'].items():
 p=BASE257/OLD257/name;raw=read(p,want);put(str(Path(OLD257)/name),raw,p.stat().st_mode&0o7777);restored[str(Path(OLD257)/name)]=pin(raw)
put(str(Path(OLD257)/'inputs-lock.json'),read(BASE257/OLD257/'inputs-lock.json'))
for name in ('basis-controller.py','basis-run.py','fixture-lock.json','observer-preservation.json','basis-request.json'):
 put(str(Path(NEW257)/name),read(BASE257/OLD257/name))
run,run_inverse=derive(read(BASE257/OLD257/'run.py',lock257['own_files']['run.py']),[("q['functions']==3271","q['functions']==3368",1),('heptatorch.training-rankn3271.original257.complete-native.v1','heptatorch.training-joint3368.original257.complete-native.v1',1)],'whole original3271 controller to3368')
put(str(Path(NEW257)/'run.py'),run)
controller=json.loads(read(BASE257/OLD257/'controller-inverse.json'))
for edit in controller['edits']:edit['after']=edit['after'].replace("q['functions']==3271","q['functions']==3368").replace('heptatorch.training-rankn3271.original257.complete-native.v1','heptatorch.training-joint3368.original257.complete-native.v1')
controller['schema']='heptatorch.training-joint3368.original257.controller-inverse.v1';controller['derived']=pin(run)
recovered=run.decode()
for e in reversed(controller['edits']):assert recovered.count(e['after'])==e['count'];recovered=recovered.replace(e['after'],e['before'])
assert recovered.encode()==read(BASE257/OLD257/'basis-controller.py')
controller['whole_original3271_successor_inverse']=run_inverse
save(str(Path(NEW257)/'controller-inverse.json'),controller)
old_check=read(BASE257/OLD257/'source_check.py',lock257['own_files']['source_check.py'])
check_edits=[('tests/training_rankn3271_native_v1','tests/training_joint3368_shared_v1',1),('/tmp/HeptaTorch-training-rankn3271-paired-H-v1/build','/tmp/HeptaTorch-training-joint3368-paired-H-v1/build',1),('training3271_complete_original','training3368_complete_original',2),('heptatorch.training3271.original257.','heptatorch.training3368.original257.',2),('SHARED/"source-lock.json"','SHARED/"observer-source-lock.json"',1),('actual3271 paired-build root','actual3368 paired-build root',1),('HeptaTorch-training-rankn3271-original257-','HeptaTorch-training-joint3368-original257-',1)]
check,check_inverse=derive(old_check,check_edits,'whole original257 source/physical reference checker with new complete admission')
put(str(Path(NEW257)/'source_check.py'),check)
config=json.loads(read(BASE257/OLD257/'native-config-template.json'))
config['root']='/tmp/HeptaTorch-training-joint3368-original257-native-v1';config['paired']='/tmp/HeptaTorch-training-joint3368-paired-H-v1/build'
save(str(Path(NEW257)/'native-config-template.json'),config)
save(str(Path(NEW257)/'successor-inverses.json'),dict(schema='heptatorch.training-joint3368.original257.whole-consumer-inverses.v1',original_ref=REF,original_namespace=OLD257,successor_namespace=NEW257,controller=run_inverse,source_check=check_inverse,unchanged_generic_runner=pin(read(BASE257/OLD257/'basis-run.py')),unchanged_fixture_lock=pin(read(BASE257/OLD257/'fixture-lock.json')),no_original_case_or_observer_changes=True,new_actual_profile_required=True))
put(str(Path(NEW257)/'README.md'),b'# Original257 on the actual3368 combined image\n\nThis successor keeps the complete original92 numeric,153 boundary and12 nonfinite cases, original fixtures/reference and the unmodified9435-byte generic controller. Its outer controller is reversibly derived from the qualified3271 consumer and recovers the complete3318-byte original controller. Whole source and physical reference checks retain every original predicate.\n\nThe new complete3368 admission must validate its own observed profile and both actual cold builds before and after execution. Prior image results do not transfer. The original23000-second outer,21600-second controller,7200-second per-group limits and2GiB initial disk reserve remain. The profile fields are unset until the new actual observer succeeds.\n')
binding_raw=read(BASE56/OLD56/'binding.py',dict(bytes=2131,sha256='23738c99eb1d426830b7f933ccacc0f216e45deebb9c8dbdf986cf309f92f39b'))
binding_edits=[('entire3271 paired admission','entire3368 paired admission',1),('tests/training_rankn3271_shared_v1','tests/training_joint3368_shared_v1',1),('strided56_unchanged_complete3271_binding','strided56_unchanged_complete3368_binding',1),('# The complete root3271 cold admission is delegated through _shared.','# The complete root3368 cold admission is delegated through _shared.',1),('heptatorch.training-rankn3271.strided56.native-source-lock.v1','heptatorch.training-joint3368.strided56.native-source-lock.v1',1),('bytes=10787059','bytes=11037028',1),('same exact3271 combined candidate','same exact3368 combined candidate',1)]
binding,binding_inverse=derive(binding_raw,binding_edits,'whole qualified3271 strided56 consumer binding to3368')
put(str(Path(NEW56)/'binding.py'),binding)
numeric={}
for name in ('adapter.py','reader.py','run.py','gate_stage.py','read_reference.py','check.py','derivations.json'):
 raw=read(BASE56/OLD56/name);numeric[name]=put(str(Path(NEW56)/name),raw)
save(str(Path(NEW56)/'binding-derivation.json'),dict(schema='heptatorch.training-joint3368.strided56.whole-consumer-binding-inverse.v1',original_ref=REF,original_namespace=OLD56,successor_namespace=NEW56,original=dict(path=str(Path(OLD56)/'binding.py'),**pin(binding_raw)),successor=dict(path=str(Path(NEW56)/'binding.py'),**pin(binding)),edits=binding_inverse['edits'],whole_source_inverse=True,numerical_modules_unchanged=numeric,population_sha256=lock56['reference_cases_sha256'],reference_path='/tmp/HeptaTorch-current3151-strided56-reference-v2/reference',reference_root='/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository',shared_admission='tests/training_joint3368_shared_v1',new_actual_candidate_gate_required=True))
put(str(Path(NEW56)/'README.md'),b'# Complete original strided56 on the actual3368 image\n\nThe original56 cases,392 events,168 backward calls,168 SGD calls,56 gradient-clear calls,32 expected Saved errors and complete84-word/eight-table Model remain unchanged. Seven numerical consumer files are byte-identical to3271. Only the complete shared admission handoff is reversibly changed.\n\nThe actual existing reference remains at its original H path; it is not recollected. The new complete3368 cold profile is required before any native execution. Full native and independent raw replay must both pass on this actual image. The original source/Owner/reference, lifetime and resource guards remain. No qualification from3151,3168 or3271 transfers.\n')
print(json.dumps(dict(status='PASS_DRAFT_WHOLE_CONSUMER_INVERSES_SHARED_LOCK_NOT_YET_FROZEN',restored_original_sources=len(restored),new257=str(ROOT/NEW257),new56=str(ROOT/NEW56),numeric_files_unchanged=len(numeric),new_source=SOURCE,native_executed=False,Torch_executed=False),sort_keys=True))
