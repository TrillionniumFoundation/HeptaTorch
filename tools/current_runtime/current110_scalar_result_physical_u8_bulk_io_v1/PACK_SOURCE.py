import base64,gzip,hashlib,io,json,os,stat,tarfile,time
from pathlib import Path
R=Path(__file__).resolve().parent;P=R/'composed-source';O=R/'source-capsule';O.mkdir(exist_ok=True);assert not any(O.iterdir())
started=time.monotonic()
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def read(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=lambda x:[getattr(x,k)for k in FIELDS]
 assert stat.S_ISREG(a.st_mode)and fields(a)==fields(z)==fields(p.stat())
 return b,fields(a),fields(z)
profile_raw,_,_=read(P/'PROFILE.json');assert pin(profile_raw)==dict(bytes=28507,sha256='2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59')
profile=json.loads(profile_raw);inputs=[('package/'+n,P/n,v)for n,v in profile['files'].items()]+[('package/PROFILE.json',P/'PROFILE.json',pin(profile_raw)),('package/tools/current_runtime/build.py',R/'v5-source/package/tools/current_runtime/build.py',{k:profile['builder'][k]for k in ('bytes','sha256')})]
rows=[];contents={}
for name,p,want in inputs:
 b,before,after=read(p);assert pin(b)==want
 member='content/'+pin(b)['sha256'];contents.setdefault(member,b);assert contents[member]==b
 rows.append(dict(logical=name,member=member,**pin(b),git_blob_sha=git(b),actual_path=str(p),version_before=before,version_after=after))
manifest=enc(dict(schema='heptatorch.scalar-bulk.complete-source-capsule.v1',files=rows,files_count=len(rows),all_original_bytes=sum(r['bytes']for r in rows),historical_entities_recreated=False))
put(O/'MANIFEST.json',manifest);stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as archive:
 for name,b in [('MANIFEST.json',manifest),*sorted(contents.items())]:
  info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;info.uid=info.gid=0;archive.addfile(info,io.BytesIO(b))
decoded=stream.getvalue();compressed=gzip.compress(decoded,compresslevel=9,mtime=0);assert gzip.decompress(compressed)==decoded
put(O/'COMPLETE_SOURCE.tar.gz',compressed);parts=[]
for i,start in enumerate(range(0,len(compressed),480000)):
 b=compressed[start:start+480000];raw=enc(dict(schema='heptatorch.complete-capsule-part.v1',index=i,offset=start,raw=pin(b),data_base64=base64.b64encode(b).decode()))
 name='parts/part-%03d.json'%i;put(O/name,raw);parts.append(dict(name=name,**pin(raw),git_blob_sha=git(raw)))
envelope=dict(schema='heptatorch.scalar-bulk.complete-source-capsule-envelope.v1',complete_manifest=pin(manifest),compressed=pin(compressed),decoded_tar=pin(decoded),logical_files=len(rows),unique_payloads=len(contents),parts=parts,complete_roundtrip_equal=True)
put(O/'ENVELOPE.json',enc(envelope))
report=dict(schema='heptatorch.scalar-bulk.source-capsule-actual-pack.v1',status='PASS_COMPLETE112_SOURCE_CAPSULE',logical_files=len(rows),unique_payloads=len(contents),logical_bytes=sum(r['bytes']for r in rows),compressed=pin(compressed),decoded_tar=pin(decoded),parts=len(parts),elapsed_seconds=time.monotonic()-started,native_executed=False)
put(O/'REPORT.json',enc(report));print(json.dumps(report))
