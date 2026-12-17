#!/usr/bin/env python3
"""New physical recapture of frozen2925's read-only failure; archive before returning."""
import gzip,hashlib,importlib.util,json,os,struct,sys,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
N=R/'numeric'
OLD=Path('/dev/shm/heptatorch-generalrank2925-recovery-v2')
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,value):Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def load(path,name,digest):
    need(pin(path)['sha256']==digest,'whole frozen helper '+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)['sha256']==digest,'whole helper unchanged');return module
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
save(N/'affinity-recapture.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
builder=OLD/'repo/tools/current_runtime/typed_leaf_general2912_v1/build.py'
m=load(builder,'frozen2925_full_process_capture','1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d')
fixture=N/'fixture/general-rank4.py'
need(pin(fixture)==dict(bytes=25562,sha256='9ab92daea9084ec81ed4c8cf22eb58a2cc9c634ffc7f7fedf6c3af03187a7b7a'),'complete unchanged original four-case fixture')
need(pin(N/'run-native.py')['sha256']=='3e694611d86228d7c25b837fb81ad451c84bf8961bffee56347f8b09923c6bd1','complete original2925 full-binder supervisor')
need(pin(N/'reference.py')['sha256']=='f9f018cc6fb123235d0f5039276aeb971a45893e3daf9a0837c3b5af257be1f1','complete original fixed-Torch reference supervisor')
prefix=Path('/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix')
args=[sys.executable,'-I','-S','-B',str(N/'reference.py'),'--python',str(prefix/'bin/python3.12'),
      '--wheel',str(prefix/'pytorch-reference-wheel.whl'),'--fixture',str(fixture),
      '--basis',str(N/'basis-original/fixture/five-active4.py'),'--source-admission',str(N/'source-admission.json'),
      '--output',str(N/'fresh-reference-v2')]
m.run(args,N/'fresh-reference-process',1200)
reference=N/'fresh-reference-v2/actual/report.json'
error=None
try:
    m.run([sys.executable,'-I','-S','-B',str(N/'run-native.py'),'--build',str(OLD/'cold-v2'),
        '--fixture',str(fixture),'--reference',str(reference),'--binding',str(OLD/'repo/tests/typed_leaf_general2912_v1/binding.py'),
        '--output',str(N/'frozen2925-failure-v2')],N/'frozen2925-process-v2',1200)
except BaseException:error=traceback.format_exc()
need(error is not None,'the frozen failing image must not be silently requalified')
out=N/'frozen2925-failure-v2';report=json.loads((out/'actual/report.json').read_bytes())
terminal=json.loads((N/'frozen2925-process-v2/terminal.json').read_bytes())
need(terminal['exit_code']==1 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['timed_out'],'complete real original supervisor failure')
need(report['cases']==0 and report['planned_cases']==4 and report['frames']==8 and len(report['failures'])==1
     and 'every Owner byte, length and liveness unchanged by readonly operation'in report['failures'][0]['error'],
     'same first read-only retained-query Owner failure')
before=json.loads((out/'build-binding-before.json').read_bytes());after=json.loads((out/'build-binding-after.json').read_bytes())
need(before==after and before['objects']==55 and before['complete_outer_build']['inputs']==17,'all original cold/parent inputs fully rebound unchanged')
rows=json.loads((out/'actual/owner-snapshots.json').read_bytes());owners={}
for row in rows:old=owners.setdefault(row['sha256'],row['bytes']);need(old==row['bytes'],'consistent full Owner length')
need({p.name for p in (out/'actual/owners').glob('*.bin.gz')}=={key+'.bin.gz'for key in owners},'all exact actual Owner files')
for key,size in owners.items():
    h=hashlib.sha256();n=0
    with gzip.open(out/'actual/owners'/(key+'.bin.gz'),'rb')as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk);n+=len(chunk)
    need(n==size and h.hexdigest()==key,'every complete Owner SHA/CRC/EOF')
query=[x for x in rows if x['label'].startswith('retained-query-0:')]
need(len(query)==2 and query[0]['label'].endswith(':before')and query[1]['label'].endswith(':after'),'exact actual read-only snapshots')
raws=[]
for row in query:
    with gzip.open(out/'actual/owners'/(row['sha256']+'.bin.gz'),'rb')as f:raws.append(f.read())
need(len(raws[0])==len(raws[1])and raws[0]!=raws[1],'complete actual Owner bytes differ')
diff=[dict(byte_offset=i,before=struct.unpack_from('<Q',raws[0],i)[0],after=struct.unpack_from('<Q',raws[1],i)[0])
      for i in range(0,len(raws[0]),8)if raws[0][i:i+8]!=raws[1][i:i+8]]
observed=dict(status='PASS_COMPLETE_RECAPTURE_OF_EXPECTED2925_READONLY_FAILURE',numeric_qualified=False,
    original_failed_process_exit_code=1,outer_capture_catches_expected_failure=True,
    actual_native_failure=report['failures'][0],cases_completed=0,planned_cases=4,frames=8,
    owner_observations=len(rows),unique_owner_files=len(owners),all_unique_owner_bytes=sum(owners.values()),
    all_full_owner_SHA_CRC_EOF=True,complete_cold_binding_before_after_unchanged=True,
    actual_owner_bytes=len(raws[0]),all_changed_u64=diff,complete_query_snapshots=query,
    old64843_raw_still_lost=True,new_physical_scope=True,original_exception=error,
    actual_fresh_reference=pin(reference),all_original_observer_assertions_unchanged=True)
save(N/'frozen2925-complete-failure-readback.json',observed)
pack=load(R/'pack-scopes.py','readonly_failure_complete_archiver','ec178dc2aeae2452ff36d644e0db5d498ca30d6f757284224e93d060cd11069e')
spec=dict(name='HeptaTorch_GeneralRank2925_ReadonlyFailure_Recaptured_Originals_v2',output=str(R/'frozen2925-failure-archives-v2'),
    scopes=[dict(name='numeric',source=str(N)),dict(name='run-recapture.py',source=str(Path(__file__))),
            dict(name='pack-scopes.py',source=str(R/'pack-scopes.py')),dict(name='cold-restoration.json',source=str(R/'cold-restoration.json')),
            dict(name='frozen-binding.py',source=str(OLD/'repo/tests/typed_leaf_general2912_v1/binding.py')),
            dict(name='frozen-builder.py',source=str(builder))],
    context=dict(status='EXPECTED_NATIVE_FAILURE_RECAPTURE_NOT_NUMERIC_PASS',cases_completed=0,planned_cases=4,
                 cold_library_id='libfile_fde3_f-b41adca000dc8191a3acd05572d291f0_8da960a3c0b48191a74898256d846263',
                 old_failure_raw_lost_remains_true=True))
save(R/'failure-archive-spec.json',spec)
ready=pack.pack(spec)
print(json.dumps(dict(observation={k:observed[k]for k in ['status','numeric_qualified','cases_completed','planned_cases','frames','owner_observations','unique_owner_files','all_changed_u64']},archive=ready),sort_keys=True),flush=True)
