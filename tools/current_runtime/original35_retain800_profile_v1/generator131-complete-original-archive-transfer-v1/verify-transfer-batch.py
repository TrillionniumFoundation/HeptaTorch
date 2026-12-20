import base64,hashlib,json,os,sys
from pathlib import Path

BASE=Path('/run/heptatorch-generator131-resume-v1/transfer-parts-v1')
def digest(b):return hashlib.sha256(b).hexdigest()
name=sys.argv[1];start=int(sys.argv[2])
assert name in {x['name'] for x in json.loads((BASE/'index.json').read_text())['sources']}
root=BASE/name
m=json.loads((root/'manifest.json').read_text())
j=json.loads((root/'batches'/('%d.json'%start)).read_text())
assert j['truncated'] is False and j['encoding']=='utf-8' and j['atomic_snapshot'] is False
parts=m['parts'][start:start+4]
assert len(j['files'])==len(parts) and {f['path'] for f in j['files']}=={p['path'] for p in parts}
state_path=root/'received.json'
state=json.loads(state_path.read_text()) if state_path.exists() else {'parts':{},'source':m['source']}
assert state['source']==m['source']
data_path=root/'complete-source.bin'
with data_path.open('r+b' if data_path.exists() else 'w+b') as output:
 for p in parts:
  f=next(f for f in j['files'] if f['path']==p['path'])
  assert f['eof'] is True and f['version']==p['version'] and f['size']==p['bytes'] and f['sha256']==p['sha256']
  t=f['text'].encode('ascii')
  assert len(t)==p['bytes'] and digest(t)==p['sha256']
  b=base64.b64decode(t,validate=True)
  assert len(b)==p['raw_bytes'] and digest(b)==p['raw_sha256']
  assert p['index']>=start and p['index']<start+len(parts) and p['offset']==48000*p['index']
  assert p['offset']+len(b)<=m['source']['bytes']
  output.seek(p['offset'])
  if str(p['index']) in state['parts']:
   assert output.read(len(b))==b and state['parts'][str(p['index'])]==p['raw_sha256']
  else:
   output.write(b);state['parts'][str(p['index'])]=p['raw_sha256']
 output.flush();os.fsync(output.fileno())
state['complete']=len(state['parts'])==len(m['parts'])
if state['complete']:
 assert set(state['parts'])=={str(x['index']) for x in m['parts']}
 h=hashlib.sha256();n=0
 with data_path.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b);n+=len(b)
 assert n==m['source']['bytes'] and h.hexdigest()==m['source']['sha256']
 state['full_source_readback']={'bytes':n,'sha256':h.hexdigest()}
temp=root/'received.next.json';temp.write_text(json.dumps(state,sort_keys=True,indent=2)+'\n');os.replace(temp,state_path)
print(json.dumps({'name':name,'batch_start':start,'batch_count':len(parts),'verified_parts':len(state['parts']),'total_parts':len(m['parts']),'complete':state['complete'],'source':state.get('full_source_readback')},sort_keys=True))
