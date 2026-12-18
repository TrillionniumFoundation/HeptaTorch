import ast,base64,gzip,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
PINS={
 '3470':(1194192,'9fb864f589aa8fd3fb2f039830b36327b40673d265b461d95cc49efd0f34217b',109895680,'11cfcf86b5a2551bf9dbb25d57413b216436015e2f32795f0cf4a5bcaa35b768','archive-manifest.json',92755,'4c4281d264d40b6757af36c6e15c9596412fdf7e44e9659bbde53c19a054e64e',139,109691079),
 '3476':(1085612,'eb507350a5185be6487bf077b3a2b9696f988684c001659954bfc00ade37d59c',56872960,'ce5efc8b5c10d67af7d24991622e9bc7526a8f4d90b93d01eb19b7a521c54708','complete-manifest.json',16945,'af785b815fd6a29eca1b466d8c72a95388a25072072010d385530456002a6c78b24',30,56823272),
 '3478':(1091624,'249ca3fe3de687996b042fde816aa20e14776b0e3c5d1b60f08e8514250effa6',57026560,'426b7ed085a570a76602e8917a6192bc14b7aa6ed5a26c88d2feca4109ae6be7','complete-manifest.json',16825,'2fad9c869b63b21e0cb5c03a58052fc42d370b1d675867c85fc5589770619170',30,56976265)}
PINS['3476']=(*PINS['3476'][:6],'af785b815fd6a29eca1b466d8c72a95388a25072010d385530456002a6c78b24',*PINS['3476'][7:])
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def save(path,raw,mode):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode);assert path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode
def exact(raw,size,sha):assert pin(raw)==dict(bytes=size,sha256=sha)
def safe(name):
 p=PurePosixPath(name);assert p.parts and str(p)==name and not p.is_absolute() and '..'not in p.parts and '\\'not in name
 return p
for label,p in PINS.items():
 src=ROOT/'archives'/(label+'.tar.xz');before=src.stat();raw=src.read_bytes();exact(raw,p[0],p[1]);dec=lzma.LZMADecompressor();full=dec.decompress(raw);assert dec.eof and not dec.unused_data;exact(full,p[2],p[3]);output=ROOT/('source-archive'+label);output.mkdir(exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(full),mode='r:')as tar:
  ms=tar.getmembers();names=[m.name for m in ms];assert len(names)==len(set(names))==p[7]+1
  mr=tar.extractfile(p[4]).read();exact(mr,p[5],p[6]);manifest=json.loads(mr);rows=manifest['files'];rows={r['path']:r for r in rows}if isinstance(rows,list)else rows
  assert len(rows)==p[7] and set(names)==set(rows)|{p[4]};last=0;observed={}
  for m in ms:
   safe(m.name);assert m.isfile()and not m.linkname;body=tar.extractfile(m).read();assert len(body)==m.size;last=max(last,m.offset_data+(m.size+511)//512*512)
   if m.name==p[4]:continue
   row=rows[m.name];assert {**pin(body),'mode':m.mode}=={k:row[k]for k in('bytes','sha256','mode')}
   save(output/'files'/m.name,body,m.mode);observed[m.name]=row
  assert len(full[last:])>=1024 and len(full[last:])%512==0 and not any(full[last:])
 assert sum(r['bytes']for r in observed.values())==p[8]
 assert src.stat()==before and src.read_bytes()==raw
 save(output/'original-manifest.json',mr,0o644)
 report={'schema':'heptatorch.portable3478.source-archive-restore.v1','status':'PASS_COMPLETE_FIXED_SOURCE_ARCHIVE_MEMBERS_ONLY','archive':pin(raw),'uncompressed_tar':pin(full),'original_manifest':pin(mr),'files':observed,'historical_physical_identity_transferred':False,'native_or_Torch_executed':False}
 save(output/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode(),0o644)
 print(label,len(rows),p[8],flush=True)
raw=(ROOT/'additional/executed-source-control2962.py').read_bytes();exact(raw,336457,'3dda4c75fc8bbcbae9d5c95217d1cd0e3dc2ba637ef93c8e4c1487f4894d3a12')
tree=ast.parse(raw);value=next(n.value for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='DATA'for t in n.targets))
data=json.loads(base64.b64decode(ast.literal_eval(value.args[0].args[0]),validate=True));deployed=data['deploy-cold2962.py'].encode();tree=ast.parse(deployed)
payload=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PAYLOAD'for t in n.targets)))
packed=base64.b64decode(payload['capsule'],validate=True);assert pin(packed)==payload['manifest']['archive'];full=gzip.decompress(packed);out=ROOT/'source-capsule2962';out.mkdir(exist_ok=False)
with tarfile.open(fileobj=io.BytesIO(full),mode='r:')as tar:
 ms=tar.getmembers();assert len(ms)==len(set(m.name for m in ms))==6 and set(m.name for m in ms)==set(payload['manifest']['files'])
 for m in ms:
  safe(m.name);assert m.isfile()and not m.linkname;body=tar.extractfile(m).read();assert {**pin(body),'mode':m.mode}==payload['manifest']['files'][m.name];save(out/'repository'/m.name,body,m.mode)
save(out/'manifest.json',(json.dumps(payload['manifest'],sort_keys=True,indent=2)+'\n').encode(),0o644)
save(out/'retained-inputs-manifest.json',(json.dumps(payload['retained'],sort_keys=True,indent=2)+'\n').encode(),0o644)
print('2962 six source capsule fully decoded; no archived code executed',flush=True)
