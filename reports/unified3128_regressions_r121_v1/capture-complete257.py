#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,stat,zipfile
W=Path('/workspace/scratch/26f138161a0c');R=Path('/tmp/heptatorch-root-unified3128-numeric257-r119-v1')
B=Path('/tmp/heptatorch-root-unified3128-r117-v1/paired/native-first');A=W/'r121-numeric257-capture'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
    with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):
    a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
    raw=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'])
    return raw
inputs=json.loads(read(R/'inputs.json'))
for row in inputs['files']:assert pin(read(R/row['path']))=={k:row[k] for k in ['bytes','sha256']}
source=pin(read(B/'runtime.hepta'));native=pin(read(B/'heptatorch'))
assert source==dict(bytes=10215323,sha256='957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342')
assert native==dict(bytes=11694080,sha256='e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85')
groups=[]
for name,count in [('numeric92',92),('boundaries153',153),('nonfinite12',12)]:
    run=R/'runs'/name;s=json.loads(read(run/'summary.json'));t=json.loads(read(run/'terminal.json'));q=json.loads(read(run/'execution/report.json'))
    assert s['status']=='PASS' and s['cases']==count and s['failed']==[] and s['process_exit_code']==0
    assert q['source']==source and q['native']==native and q['cases']==q['full_scope']==count and not q['diagnostic_prefix'] and q['failed']==[]
    assert t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ['timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'])
    for ch in ['stdout','stderr']:assert pin(read(run/'process'/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
    outer=json.loads(read(A/'outer'/(name+'-tool-result.json')));assert outer['status']=='fulfilled' and outer['value']['exit_code']==0
    groups.append(dict(group=name,summary=s,complete_terminal=t,outer_record=pin(read(A/'outer'/(name+'-tool-result.json')))))
summary=dict(schema='heptatorch.unified3128.actual-original257-complete.r121.v1',status='PASS_ALL_ORIGINAL257',groups=groups,cases=sum(g['summary']['cases'] for g in groups),frames=sum(g['summary']['frames'] for g in groups),complete_owner_endpoints=sum(g['summary']['complete_owner_endpoints'] for g in groups),source=source,native=native,full_source_functions=3128,all_original_inputs_and_comparison_unchanged=True,actual_Torch_reexecuted=False,qualification_transferred=False,full_pytorch_rewrite_complete=False,registered_build_commit='ae1e59e81d8c578e26fa4edb69beeb7d387fbf03',complete501_source_cold_library_file_id='libfile_fde3_f-273ace1cedfc81918952f5fe21e7e5b5_8da960a3c0b48191a74898256d846263')
assert (summary['cases'],summary['frames'],summary['complete_owner_endpoints'])==(257,23901,47802)
save(A/'summary.json',summary)
archive=A/'HeptaTorch_Unified3128_Original257_Complete_r121_v1.zip';members=[]
files=[(p,'scope/'+p.relative_to(R).as_posix()) for p in sorted(R.rglob('*')) if p.is_file()]
files += [(B/n,'build/'+n) for n in ['runtime.hepta','heptatorch','build.json']]
files += [(p,'outer/'+p.name) for p in sorted((A/'outer').iterdir()) if p.is_file()]
files += [(A/'summary.json','summary.json'),(Path(__file__),'capture-complete257-r121.py')]
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
    for p,name in files:
        raw=read(p);mode=stat.S_IMODE(p.stat().st_mode)
        info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        members.append(dict(path=name,original_path=str(p),mode=mode,**pin(raw)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and len(z.infolist())==len(members) and set(z.namelist())=={x['path'] for x in members}
    for row in members:assert pin(z.read(row['path']))=={k:row[k] for k in ['bytes','sha256']} and stat.S_IMODE(z.getinfo(row['path']).external_attr>>16)==row['mode']
manifest=dict(schema='heptatorch.original257-complete-original-bytes.r121.v1',status='PASS_COMPLETE_ARCHIVE_READBACK',archive=dict(path=str(archive),**pin(read(archive))),files=len(members),original_bytes=sum(x['bytes'] for x in members),all_CRC_SHA_modes_verified=True,members=members)
save(A/'HeptaTorch_Unified3128_Original257_Complete_r121_v1.members.json',manifest)
print(json.dumps(dict(summary={k:v for k,v in summary.items() if k!='groups'},archive={k:v for k,v in manifest.items() if k!='members'})),flush=True)
