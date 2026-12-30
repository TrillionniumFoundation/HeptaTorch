"""Restore exact actual unified110 bytes from fixed source and whole reversals.

This local recovery requires all110 resulting identities to equal the actual
published unified index. No source or model qualification is transferred.
"""
from pathlib import Path
import hashlib,json,tarfile

HERE=Path(__file__).resolve().parent
W=Path('/workspace/scratch/d5c0a953b5f8')
R='source82/tools/current_runtime/source/runtime.hepta'
M='source82/tools/current_runtime/source/manifest.json'

def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
records=[]
def load(rel):
    p=W/rel;b=p.read_bytes();records.append({'path':str(p),**pin(b)});return json.loads(b)
def put(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():need(path.read_bytes()==b,'existing recovery output differs')
    else:
        with path.open('xb') as f:f.write(b)
def change(b,row):
    old,new=row['before_utf8'].encode(),row['after_utf8'].encode();offset=row['offset']
    ip=row.get('whole_before',row.get('input'));op=row.get('whole_after',row.get('output'))
    need(pin(b)==ip,'whole edit input')
    need(b[offset:offset+len(old)]==old,'exact original span')
    out=b[:offset]+new+b[offset+len(old):]
    need(pin(out)==op,'whole edit output')
    need(out[:offset]+old+out[offset+len(new):]==b,'whole reverse')
    return out

archive=W/'type54-static/SOURCE.tar.xz';raw=archive.read_bytes()
need(pin(raw)=={'bytes':2585348,'sha256':'4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9'},'original source archive')
records.append({'path':str(archive),**pin(raw)})
with tarfile.open(archive,'r:xz') as t:
    members=t.getmembers();need(len(members)==110 and all(x.isfile() and not x.name.startswith('/') and '..' not in Path(x.name).parts for x in members),'complete regular110 archive')
    data={x.name:t.extractfile(x).read() for x in members};need(len(data)==110,'unique110')

classification=load('r54-smallint-classify-v1/prepared-v2/PATCH_WITH_WHOLE_INVERSES.json')
for e in classification['whole_file_edits']:data[e['path']]=change(data[e['path']],e)
need(data[M]==classification['manifest_before_utf8'].encode(),'classification manifest complete before')
data[M]=classification['manifest_after_utf8'].encode()

command=load('numeric-recovery-v2/COMMAND_WHOLE_INVERSE.json')
old,new=command['before_utf8'].encode(),command['after_utf8'].encode()
targets=[k for k,b in data.items() if k.startswith('source82/tools/current_runtime/source/') and k.endswith('.hepta') and old in b]
need(len(targets)==2 and R in targets,'one aggregate and one owner definition')
for k in targets:
    need(data[k].count(old)==1,'unique whole command')
    changed=data[k].replace(old,new);need(changed.count(new)==1 and changed.replace(new,old)==data[k],'command whole reverse');data[k]=changed
clients=load('numeric-recovery-v2/CLIENT_WHOLE_INVERSES.json')
for e in clients['edits']:data[e['path']]=change(data[e['path']],e)
manifest=load('numeric-recovery-v2/MANIFEST_WHOLE_INVERSE.json')
need(data[M]==manifest['before_utf8'].encode(),'copy manifest complete before')
data[M]=manifest['after_utf8'].encode()

runtime=load('root-copy-phase64-reuse-v1/RUNTIME_WHOLE_EDIT.json')
for e in runtime['edits']:data[R]=change(data[R],e)
unit=load('root-copy-phase64-reuse-v1/UNIT_WHOLE_INVERSE.json')
before=unit['complete_before_utf8'].encode();after=unit['complete_after_utf8'].encode()
targets=[k for k,b in data.items() if b==before]
need(len(targets)==1 and pin(before)==unit['before'] and pin(after)==unit['after'],'complete phase owner')
for e in unit['edits']:before=change(before,e)
need(before==after,'complete phase owner whole forward')
data[targets[0]]=after
manifest=load('root-copy-phase64-reuse-v1/MANIFEST_WHOLE_INVERSE.json')
need(data[M]==manifest['before']['whole_utf8'].encode() and pin(data[M])==manifest['before']['pin'],'phase manifest complete before')
data[M]=manifest['after']['whole_utf8'].encode();need(pin(data[M])==manifest['after']['pin'],'phase manifest complete after')

matching=load('numeric-recovery-v2/MATCHING_CLIENT_OPTIONAL_WHOLE_INVERSE.json')
data['client14/heptatorch/_tensor.py']=matching['whole_after_utf8'].encode()
index_raw=(HERE/'inputs/UNIFIED_SOURCE_INDEX.json').read_bytes()
need(hashlib.sha1(b'blob '+str(len(index_raw)).encode()+b'\0'+index_raw).hexdigest()=='caf3ef57bee6521ada5a158ee537780b97a6e711','published actual unified index Git identity')
index=json.loads(index_raw);expected={}
for field,folder in [('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')]:
    for name,row in index[field].items():expected[folder+'/'+name]={'bytes':row['bytes'],'sha256':row['sha256']}
need(set(data)==set(expected) and len(data)==110,'actual closed110')
for name,b in data.items():need(pin(b)==expected[name],'actual complete member identity: '+name)
output=HERE/'inputs/current110'
for name,b in sorted(data.items()):put(output/name,b)
for name,b in sorted(data.items()):need((output/name).read_bytes()==b,'whole output reread')
report={'schema':'r54.logical-not.current110-local-recovery.v1','status':'PASS_ALL110_EQUALS_ACTUAL_UNIFIED_INDEX','source_index_git':'caf3ef57bee6521ada5a158ee537780b97a6e711','inputs':records,'outputs':[{'member':k,**pin(v)} for k,v in sorted(data.items())],'total_bytes':sum(map(len,data.values())),'runtime':pin(data[R]),'SOURCE_executed':False,'native_executed':False}
put(HERE/'inputs/CURRENT110_RECOVERY.json',enc(report))
print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','outputs')},sort_keys=True))
