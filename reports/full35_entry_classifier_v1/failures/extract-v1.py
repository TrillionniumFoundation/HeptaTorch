"""Read complete fixed 2831 source and export original entry-domain bodies only."""
import hashlib, json, os, re, shutil, stat
from pathlib import Path
ROOT=Path('/tmp/heptatorch-full35-entry-domain-source-c10d-v1')
INPUTS=[
('/data/heptatorch-view2831-c10d/cold-desktop-v1/aggregate.hepta',9255978,'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963',2831),
('/data/heptatorch-view2831-c10d/cold-desktop-v1/native/rng03.hepta',23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865',18)]
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ident(s):return {k:getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')}
def save(path,raw):
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def dump(path,value):save(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
need(__debug__,'assertions enabled')
need(shutil.disk_usage('/tmp').free>=20*1024**3,'original20GiB output floor')
ROOT.mkdir(exist_ok=False)
report={'schema':'heptatorch.full35.entry-domain.fixed-source-extraction.v1','status':'FAIL','inputs':[],'functions':{},'native_executed':False,'Torch_executed':False,'runtime_qualification_transferred':False}
all_functions={}
for original,size,digest,count in INPUTS:
    path=Path(original);before=path.lstat();need(path.resolve()==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,'whole unique regular input')
    raw=path.read_bytes();after=path.lstat();need(ident(before)==ident(after) and len(raw)==size and sha(raw)==digest,'complete immutable original source')
    matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    need(len(matches)==count and raw[:matches[0].start()]+b''.join(m[0] for m in matches)==raw,'all original function coverage')
    need(len({m[1] for m in matches})==count,'unique original names')
    for m in matches:
        name=m[1].decode();need(name not in all_functions or all_functions[name]==m[0],'same whole shared helper')
        all_functions[name]=m[0]
        if name in ('entry','frame_valid','ua_frame_family','state_valid') or 'step' in name or 'dispatch' in name:
            destination=ROOT/(name+'.hepta');save(destination,m[0])
            report['functions'][name]={'path':str(destination),'bytes':len(m[0]),'sha256':sha(m[0]),'original_source':original,'original_offset':m.start(),'original_end':m.end()}
    report['inputs'].append({'path':original,'bytes':size,'sha256':digest,'functions':count,'before':ident(before),'after':ident(after)})
need('entry' in report['functions'] and 'frame_valid' in report['functions'],'both actual core entry and frame_valid present')
for row in report['inputs']:
    path=Path(row['path']);need(ident(path.lstat())==row['before'] and sha(path.read_bytes())==row['sha256'],'all full input bytes unchanged after extraction')
report['status']='PASS_COMPLETE_FIXED_SOURCE_EXTRACTION_ONLY'
dump(ROOT/'report.json',report)
print(json.dumps({'status':report['status'],'functions':len(report['functions']),'output':str(ROOT)},sort_keys=True))
