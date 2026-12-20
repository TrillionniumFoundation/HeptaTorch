"""Verify every public byte and recover every complete recorded original."""
import argparse,base64,hashlib,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 assert not p.is_symlink()
 with p.open('rb') as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode) and fields(a)==fields(z)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode),physical=fields(a))
def safe(s):
 p=PurePosixPath(s);assert not p.is_absolute() and '..' not in p.parts and '.' not in p.parts and str(p)==s;return p
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restore',type=Path,required=True);ap.add_argument('--rebuild-source',action='store_true')
 a=ap.parse_args();root=Path(__file__).resolve().parent;out=a.restore;out.mkdir(parents=True,exist_ok=False);t=time.monotonic()
 publication=json.loads((root/'publication-manifest.json').read_bytes());public_before={}
 for r in publication['members']:
  p=root/safe(r['path']);b,m=read(p);assert len(b)==r['bytes'] and sha(b)==r['sha256'];public_before[r['path']]=m
 actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
 assert actual==set(public_before)|{'publication-manifest.json'}
 custody=json.loads((root/'archive/custody.json').read_bytes())
 container=out/'complete-originals.tar.xz'
 with container.open('xb') as f:
  for r in custody['parts']:
   b=(root/safe(r['path'])).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
   raw=base64.b64decode(b,validate=True);assert len(raw)==r['decoded_bytes'] and sha(raw)==r['decoded_sha256'];f.write(raw)
 b,cp=read(container);assert {k:cp[k] for k in ['bytes','sha256']}==custody['archive'];del b
 tarpath=out/'complete-originals.tar';decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);digest=hashlib.sha256();size=0
 with container.open('rb') as f,tarpath.open('xb') as g:
  while chunk:=f.read(65536):
   assert not decoder.eof;raw=decoder.decompress(chunk);g.write(raw);digest.update(raw);size+=len(raw)
  assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
 assert dict(bytes=size,sha256=digest.hexdigest())==custody['uncompressed_tar']
 contents={};seen=set()
 with tarfile.open(tarpath,'r:') as tar:
  for member in tar:
   assert member.isfile() and member.name not in seen;safe(member.name);seen.add(member.name)
   raw=tar.extractfile(member).read();assert len(raw)==member.size
   if member.name=='original-index.json':
    assert len(raw)==custody['index']['bytes'] and sha(raw)==custody['index']['sha256'];index=json.loads(raw);put(out/'original-index.json',raw)
   elif member.name=='registered-input-closure.json':closure=json.loads(raw);put(out/'registered-input-closure.json',raw)
   else:
    assert member.name.startswith('content/');h=member.name.split('/')[1];assert len(h)==64 and sha(raw)==h
    contents[h]=dict(bytes=len(raw),path=out/'content'/h);put(contents[h]['path'],raw)

 assert len(contents)==custody['unique_contents'] and sum(r['bytes'] for r in contents.values())==custody['unique_bytes']
 assert len(index['members'])==custody['members'] and sum(r['bytes'] for r in index['members'])==custody['original_bytes']
 assert {r['sha256'] for r in index['members']}==set(contents)
 assert seen=={'original-index.json','registered-input-closure.json'}|{'content/'+h for h in contents}
 originals=out/'restored';members={};restored_before={}
 for r in index['members']:
  safe(r['path']);assert r['path'] not in members;members[r['path']]=r
  c=contents[r['sha256']];assert c['bytes']==r['bytes'];p=originals/r['path'];put(p,c['path'].read_bytes(),r['mode']);b,m=read(p)
  assert len(b)==r['bytes'] and sha(b)==r['sha256'] and m['mode']==r['mode'];restored_before[r['path']]=m
 for d in sorted(index['directories'],key=lambda x:len(safe(x['path']).parts),reverse=True):
  p=originals/d['path'];p.mkdir(parents=True,exist_ok=True);p.chmod(d['mode'])
 for row in closure['rows']:
  p=row['original_record'];assert row['complete_member_paths']
  for name in row['complete_member_paths']:
   m=members[name];assert(m['sha256'],m['bytes'],m['mode'])==(p['sha256'],p['bytes'],stat.S_IMODE(p['physical'][2]))
 assert len(closure['rows'])==custody['registrations']
 for p in contents.values():p['path'].unlink()
 (out/'content').rmdir();tarpath.unlink()
 put(out/'restored-physical-before.json',enc(restored_before))
 cold=originals/'cold-v1';matrix=originals/'root-matrices-v1/actual-v1'
 build=json.loads((cold/'actual-v1/native-first/build.json').read_bytes())
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and len(build['units'])==31 and len(build['processes'])==32 and not build['objects_reused']
 assert all(p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 for p in build['processes'])
 _,elf=read(cold/'actual-v1/native-first/heptatorch')
 assert elf['sha256']==build['native_sha256']=='a4b6bc87a5eac31c2858b5a860cbf42dc331bd556eb543897f309f2ba77fdad4'
 assert build['source_sha256']=='5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018'
 reproduced=[];processes=[]

 if a.rebuild_source:
  R=out/'source-rebuild';R.mkdir()
  commands=[
   ('generate',[cold/'source/generate.py','--basis',cold/'inputs/basis/source/runtime.hepta','--getter-request',cold/'inputs/getter-request.json','--original-basis',cold/'inputs/original-108770.hepta','--unary-delta',cold/'inputs/unary-delta','--output',R/'delta']),
   ('materialize',[cold/'source/materialize.py','--basis-source',cold/'inputs/basis/source','--basis-build',cold/'inputs/basis/build.json','--builder',cold/'inputs/candidate/tools/current_runtime/build.py','--delta',R/'delta','--output',R/'source'])]
  for name,argv in commands:
   command=[sys.executable,'-I','-S','-B']+[str(v) for v in argv];start=time.monotonic()
   result=subprocess.run(command,cwd=R,capture_output=True,timeout=300)
   put(R/(name+'.stdout.bin'),result.stdout);put(R/(name+'.stderr.bin'),result.stderr)
   row=dict(name=name,argv=command,exit_code=result.returncode,elapsed_seconds=time.monotonic()-start,stdout=dict(bytes=len(result.stdout),sha256=sha(result.stdout)),stderr=dict(bytes=len(result.stderr),sha256=sha(result.stderr)))
   put(R/(name+'.terminal.json'),enc(row));processes.append(row);assert result.returncode==0 and not result.stderr
  m=json.loads((R/'source/materialization.json').read_bytes());assert m['source_sha256']==build['source_sha256']
  assert m['external_calls']==32560 and m['changed_units']==['scan3920v1_24'] and not m['added_imports'] and m['added_functions']==0
  for rel,pin in m['outputs'].items():
   fresh=R/'source'/safe(rel);old=cold/'actual-v1/candidate/tools/current_runtime/source'/rel
   b,fm=read(fresh);ob,om=read(old);assert b==ob and fm['mode']==om['mode']==pin['mode']
   reproduced.append(dict(path=rel,bytes=len(b),sha256=sha(b),mode=fm['mode'],new_physical=fm['physical'],original_member='cold-v1/actual-v1/candidate/tools/current_runtime/source/'+rel))
  assert len(reproduced)==33
  for p in sorted((R/'delta').rglob('*')):
   if p.is_file():assert p.read_bytes()==(cold/'actual-v1/delta'/p.relative_to(R/'delta')).read_bytes()
  put(R/'complete-source-byte-reuse.json',enc(reproduced))

 restored_after={name:read(originals/name)[1] for name in restored_before}
 assert restored_before==restored_after;put(out/'restored-physical-after.json',enc(restored_after))
 assert all(read(root/name)[1]==m for name,m in public_before.items())
 result=dict(status='PASS_COMPLETE_RESTORE_AND_SOURCE_REBUILD' if a.rebuild_source else 'PASS_COMPLETE_RESTORE',members=len(members),original_bytes=custody['original_bytes'],registrations=len(closure['rows']),archive=custody['archive'],single_xz_crc64_and_eof=True,public_bytes_unchanged=True,restored_bytes_modes_and_physical_identity_stable=True,source_products_reproduced=len(reproduced),processes=processes,elapsed_seconds=time.monotonic()-t,native_reexecuted=False,selection_failures_preserved=6,source33_qualified=False,original35_qualified=False,default_promoted=False)
 put(out/'report.json',enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
