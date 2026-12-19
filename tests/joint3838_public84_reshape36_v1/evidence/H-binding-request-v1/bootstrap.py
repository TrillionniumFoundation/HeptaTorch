import base64,hashlib,json,os,sys,zlib
from pathlib import Path
size=int(sys.argv[1]);raw=sys.stdin.buffer.read(size+1);assert len(raw)==size and hashlib.sha256(raw).hexdigest()==sys.argv[2]
v=json.loads(raw);assert set(v)=={'stage_root','stage','bundle_gzip','bundle','arguments'}
root=Path(v['stage_root']);assert root.is_absolute()and'..'not in root.parts
loader=root/'loader';loader.mkdir(parents=True,exist_ok=False)
def put(name,b,want):
 assert len(b)==want['bytes']and hashlib.sha256(b).hexdigest()==want['sha256']
 p=loader/name
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
 return p
stage=put('stage.py',base64.b64decode(v['stage']['base64'],validate=True),v['stage'])
gz=base64.b64decode(v['bundle_gzip']['base64'],validate=True);put('source-bundle.json.gz',gz,v['bundle_gzip'])
d=zlib.decompressobj(31);body=d.decompress(gz,v['bundle']['bytes']+1);body+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
bundle=put('source-bundle.json',body,v['bundle']);args=v['arguments']
assert all(type(x)is str for x in args)
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(stage),'--bundle',str(bundle),'--bundle-bytes',str(v['bundle']['bytes']),'--bundle-sha256',v['bundle']['sha256'],*args])
