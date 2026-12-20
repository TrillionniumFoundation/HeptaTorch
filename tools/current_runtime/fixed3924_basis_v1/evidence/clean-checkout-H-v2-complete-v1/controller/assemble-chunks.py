from pathlib import Path
import hashlib,json,os,sys
state=json.loads(sys.argv[1]);spec=state['spec'];assert state['offset']==spec['bytes']
target=Path(spec['output']);at=0;h=hashlib.sha256()
assert not target.exists()
with target.open('xb')as out:
 for row in state['chunks']:
  assert row['offset']==at
  p=Path(row['path']);b=p.read_bytes()
  assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
  assert row['next_offset']==at+len(b)
  out.write(b);h.update(b);at+=len(b)
 out.flush();os.fsync(out.fileno())
target.chmod(spec['mode'])
assert at==spec['bytes'] and h.hexdigest()==spec['sha256']
assert hashlib.sha256(target.read_bytes()).hexdigest()==spec['sha256']
report={'status':'PASS_COMPLETE_VERSION_PINNED_CHUNK_REASSEMBLY','spec':spec,'chunks':state['chunks'],'complete_bytes':at,'sha256':h.hexdigest(),'remote_chunks_all_individually_verified':True}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
p=target.with_suffix(target.suffix+'.transfer.json');assert not p.exists();p.write_bytes(raw)
print(json.dumps({'status':report['status'],'path':str(target),'bytes':at,'sha256':h.hexdigest(),'chunks':len(state['chunks'])}))

