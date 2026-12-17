"""Read original source/header closure and actual startup bytes; no HIA process."""
import hashlib,json,os,re,stat,shutil
from pathlib import Path
ROOT=Path('/tmp/heptatorch-full35-entry-domain-closure-c10d-v1')
BASE=Path('/data/heptatorch-view2831-c10d/cold-desktop-v1')
PINS=[(BASE/'aggregate.hepta',9255978,'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'),(BASE/'native/owners.hepta',19708,'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'),(BASE/'native/rng03.hepta',23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'),(BASE/'native/heptatorch',10674176,'adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'),(BASE/'native/build.json',85893,'fbefb9783f30589003da3103ed0deba471c67141606f680be4b408f2a2eb942d')]
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
    s=p.lstat();need(p.resolve()==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular unique actual input')
    return {k:getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')}
def save(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
need(shutil.disk_usage('/tmp').free>=20*1024**3,'20GiB floor')
ROOT.mkdir(exist_ok=False);data={};inputs=[]
for p,n,h in PINS:
    before=ident(p);b=p.read_bytes();need(ident(p)==before and len(b)==n and sha(b)==h,'whole actual input')
    data[p.name]=b;inputs.append(dict(path=str(p),bytes=n,sha256=h,physical=before))
raw=data['aggregate.hepta'];matches=list(re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',raw,re.M|re.S));functions={m[1].decode():m[0] for m in matches}
need(len(functions)==len(matches)==2831 and raw[:matches[0].start()]+b''.join(m[0] for m in matches)==raw,'whole2831partition')
roots=['state_header','ua2019_state_header','object_size','clone_state','init_state','so_state_init','so_uget']
pending=list(roots);selected={}
while pending:
    name=pending.pop()
    if name in selected:continue
    need(name in functions,'complete body '+name)
    body=functions[name];calls=re.findall(rb'\{"function":"(\w+)"\}',body)
    selected[name]={'bytes':len(body),'sha256':sha(body),'calls':[x.decode() for x in calls]}
    save(ROOT/(name+'.hepta'),body)
    pending.extend(x.decode() for x in calls)
    need(len(selected)<=256,'bounded header closure')
save(ROOT/'native-prefix.bin',data['heptatorch'][:4096])
build=json.loads(data['build.json'])
dump(ROOT/'build-top-level.json',{'keys':list(build),'inputs':build.get('inputs'),'source':build.get('source'),'objects':build.get('objects'),'toolchain':build.get('toolchain')})
for row in inputs:
    p=Path(row['path']);need(ident(p)==row['physical'] and sha(p.read_bytes())==row['sha256'],'all original inputs unchanged')
report={'status':'PASS_COMPLETE_ORIGINAL_HEADER_CLOSURE_AND_STARTUP_SOURCE_ONLY','roots':roots,'functions':selected,'inputs':inputs,'native_prefix':{'bytes':4096,'sha256':sha(data['heptatorch'][:4096])},'native_executed':False,'numeric_qualification_transferred':False}
dump(ROOT/'report.json',report)
print(json.dumps({'status':report['status'],'functions':len(selected),'bytes':sum(x['bytes'] for x in selected.values())},sort_keys=True))
