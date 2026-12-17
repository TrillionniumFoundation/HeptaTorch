"""Prove no-entry call closures and recover actual read-only helper bodies."""
import hashlib,json,re,os,stat,shutil
from pathlib import Path
R=Path('/tmp/heptatorch-full35-entry-domain-graph-c10d-v1')
B=Path('/data/heptatorch-view2831-c10d/cold-desktop-v1')
P=[(B/'aggregate.hepta',9255978,'b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'),(B/'native/owners.hepta',19708,'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'),(B/'native/rng03.hepta',23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865')]
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def info(p):
    s=p.lstat();need(p.resolve()==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,'original input regular')
    return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
need(shutil.disk_usage('/tmp').free>=20*1024**3,'20GiB floor');R.mkdir(exist_ok=False)
all_rows={};whole=[];functions={}
for p,n,h in P:
    i=info(p);raw=p.read_bytes();need(info(p)==i and len(raw)==n and sha(raw)==h,'full fixed source')
    ms=list(re.finditer(rb'^fn (\w+)\([^\n]* entry\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    for m in ms:
        name=m[1].decode();row={'source':str(p),'bytes':len(m[0]),'sha256':sha(m[0]),'calls':[x.decode() for x in re.findall(rb'\{"function":"(\w+)"\}',m[0])]}
        all_rows.setdefault(name,[]).append(row)
        if p.name=='aggregate.hepta':functions[name]=m[0]
    whole.append({'path':str(p),'bytes':n,'sha256':h,'physical':i,'definitions':len(ms)})
roots=['generator_step','mux_refuse_generator','mux_refuse_tensor','reply_error','native_targeted_grad_error_clear_reply']
closures={}
for root in roots:
    todo=[root];seen=set()
    while todo:
        name=todo.pop()
        if name in seen:continue
        need(name in all_rows,'complete source-resolved callee '+name)
        need(name!='entry','no tensor entry reachable')
        seen.add(name)
        for row in all_rows[name]:todo.extend(row['calls'])
    closures[root]=sorted(seen)
selected=set().union(*[set(x) for x in closures.values()])
for name in ('getr','native_targeted_grad_error_clear_reply','reply_error'):
    need(name in functions,'actual whole helper');save(R/(name+'.hepta'),functions[name])
report={'status':'PASS_COMPLETE_SOURCE_RESOLVED_NO_ENTRY_CLOSURES','whole_sources':whole,'roots':roots,'closures':closures,'bodies':{n:all_rows[n] for n in sorted(selected)},'same_name_definitions_conservatively_unioned':True,'native_executed':False}
for row in whole:
    p=Path(row['path']);need(info(p)==row['physical'] and sha(p.read_bytes())==row['sha256'],'inputs unchanged')
save(R/'report.json',(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
print(json.dumps({'status':report['status'],'bodies':len(selected)},sort_keys=True))
