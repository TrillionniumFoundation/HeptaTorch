import base64,hashlib,json,runpy,zlib
from pathlib import Path
R=Path('/tmp/heptatorch-root-shared-word-getter-v1');assert not R.exists();R.mkdir();(R/'source').mkdir();(R/'parent-transport').mkdir()
P=Path('/tmp/heptatorch-root-cursor-elision-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,b):(R/n).write_bytes(b)
for f in (P/'model-transport').iterdir():
 if f.is_file():save('parent-transport/'+f.name,f.read_bytes())
save('source/ORIGINAL_VM_AND_MODEL.py',(P/'source/ORIGINAL_VM_AND_MODEL.py').read_bytes())
m=json.loads((R/'parent-transport/MANIFEST.json').read_bytes());packed=b''
for i,r in enumerate(m['parts']):
 raw=(R/'parent-transport'/r['name']).read_bytes();assert pin(raw)=={k:r[k]for k in('bytes','sha256')};j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True);assert j['index']==i and j['offset']==len(packed)and pin(b)==j['raw'];packed+=b
assert pin(packed)==m['compressed'];d=zlib.decompressobj(31);raw=d.decompress(packed,m['decoded']['bytes']+1);assert not d.unconsumed_tail;raw+=d.flush();assert d.eof and not d.unused_data and pin(raw)==m['decoded'];p=json.loads(raw)
M=runpy.run_path(str(R/'source/ORIGINAL_VM_AND_MODEL.py'),run_name='_original_helpers');before=p['all205_after_bodies'];f=M['parse'](before);assert len(f)==205
old=f['getw']['text'];new='''fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)
block b0(v0:mutbuf,v1:u64)
  physical:u64 = call(v0,v1) {"function":"object_address"}
  storage_base:u64 = const() {"value":139264}
  relative:u64 = int.sub.wrap(physical,storage_base)
  result:u64 = call(v0,relative) {"function":"so_uget"}
  ret(result)
end
'''
g=dict(f);g.update(M['parse'](new));after=''.join(g[n]['text']for n in sorted(g))
assert sorted(n for n in f if f[n]['text']!=g[n]['text'])==['getw']
for name,text in [('BEFORE_GETW.hepta',old),('AFTER_GETW.hepta',new),('BEFORE_CLOSURE.hepta',before),('AFTER_CLOSURE.hepta',after),('SO_UGET.hepta',f['so_uget']['text']),('OBJECT_ADDRESS.hepta',f['object_address']['text'])]:save('source/'+name,text.encode())
r=dict(schema='heptatorch.shared-word-getter.preparation.v1',old_getw=pin(old.encode()),new_getw=pin(new.encode()),before_closure=pin(before.encode()),after_closure=pin(after.encode()),parent_complete_model=m['decoded'],only_changed_function='getw',all204_other_closure_functions_unchanged=True,whole_original_VM=pin((R/'source/ORIGINAL_VM_AND_MODEL.py').read_bytes()),native_executed=False)
save('PREPARATION.json',(json.dumps(r,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(r,sort_keys=True))
