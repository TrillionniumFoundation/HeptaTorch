#!/usr/bin/env python3
"""Freeze whole component3219 captures and verify an independent ZIP restore."""
import base64,hashlib,json,os,stat,sys,traceback,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def raw(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def attrs(p):return {k:base64.b64encode(os.getxattr(p,k,follow_symlinks=False)).decode() for k in sorted(os.listxattr(p,follow_symlinks=False))}
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def info(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary single-link file '+str(p));x=attrs(p);h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   n+=len(b);h.update(b)
 need(ident(p.lstat())==ident(s) and attrs(p)==x and n==s.st_size,'stable complete input '+str(p))
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),xattrs=x,identity=ident(s))
def read(p,w=None):
 row=info(p);b=Path(p).read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'complete read')
 if w is not None:need(pin(b)=={k:w[k] for k in ('bytes','sha256')},'external whole pin '+str(p))
 return b
def save(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 os.chmod(p,0o644);need(p.read_bytes()==b,'whole write readback')
def census(root):
 root=Path(root);need(stat.S_ISDIR(root.lstat().st_mode) and not root.is_symlink(),'ordinary root');r={}
 for base,ds,fs in os.walk(root,followlinks=False):
  ds.sort();fs.sort();p=Path(base);r[p.relative_to(root).as_posix()]=dict(directories=ds,files=fs)
  for n in ds:need(stat.S_ISDIR((p/n).lstat().st_mode) and not (p/n).is_symlink(),'ordinary directory')
  for n in fs:need(stat.S_ISREG((p/n).lstat().st_mode) and (p/n).lstat().st_nlink==1,'ordinary file')
 return r
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archive')
 cfg=Path(sys.argv[1]);plan=json.loads(read(cfg));out=Path(plan['output']);rp=out/'archive-report.json'
 try:
  pins={};files={};roots={}
  def bind(p,w):
   p=str(Path(p));need(p.startswith('/data/'),'absolute data input');v={k:w[k] for k in ('bytes','sha256')}
   if p in pins:need(pins[p]==v,'consistent complete pins')
   else:pins[p]=v
  for p,w in plan['reports'].items():bind(p,w)
  for p,w in plan['reports'].items():
   q=json.loads(read(p,w))
   for name,v in q.get('inputs',{}).items():bind(name,v)
   v=q.get('actual_torch_module')
   if isinstance(v,dict):bind(v['path'],v)
  for root in plan['complete_roots']+[str(out/'control-v1')]:
   if root!=str(out/'control-v1'):need(not out.is_relative_to(root) and not Path(root).is_relative_to(out),'disjoint capture and output')
   c=census(root);roots[root]=c
   for rel,row in c.items():
    for name in row['files']:files[str(Path(root)/rel/name)]=None
  files.update({p:None for p in pins});dirs={}
  for root,c in roots.items():
   for rel in c:
    directory=Path(root)/rel;s=directory.lstat();dirs[str(directory)]=dict(member='files'+str(directory)+'/',mode=stat.S_IMODE(s.st_mode),xattrs=attrs(directory))
  for p in sorted(files):
   row=info(p)
   if p in pins:need({k:row[k] for k in ('bytes','sha256')}==pins[p],'complete reported input '+p)
   files[p]=dict(member='files'+p,**row)
   for parent in Path(p).parents:
    if str(parent)=='/':break
    s=parent.lstat();need(stat.S_ISDIR(s.st_mode) and not parent.is_symlink(),'ordinary parent')
    dirs[str(parent)]=dict(member='files'+str(parent)+'/',mode=stat.S_IMODE(s.st_mode),xattrs=attrs(parent))
  manifest=dict(schema='heptatorch.component3219.complete-capture.v1',source=plan['source'],native=plan['native'],files=files,directories=dirs,complete_roots=roots,files_count=len(files),raw_bytes=sum(x['bytes'] for x in files.values()),bound_inputs=len(pins),immutable_Git_journals=plan['immutable_Git_journals'],scope=plan['scope'],native_executed=False,Torch_executed=False,Library_saved=False)
  mb=raw(manifest);mp=out/(plan['basename']+'.manifest.json');save(mp,mb);zp=out/(plan['basename']+'.zip')
  with zipfile.ZipFile(zp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
   for p,row in sorted(dirs.items()):
    zi=zipfile.ZipInfo(row['member'],(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFDIR|row['mode'])<<16|0x10;z.writestr(zi,b'')
   for p,row in sorted(files.items()):
    zi=zipfile.ZipInfo(row['member'],(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|row['mode'])<<16;zi.compress_type=zipfile.ZIP_DEFLATED;zi.file_size=row['bytes'];h=hashlib.sha256();n=0
    with Path(p).open('rb') as src,z.open(zi,'w',force_zip64=True) as dst:
     while True:
      b=src.read(1048576)
      if not b:break
      n+=len(b);h.update(b);dst.write(b)
    need(dict(bytes=n,sha256=h.hexdigest())=={k:row[k] for k in ('bytes','sha256')},'complete member bytes')
   zi=zipfile.ZipInfo('manifest.json',(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|0o644)<<16;zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,mb)
  os.chmod(zp,0o644)
  for root,c in roots.items():need(census(root)==c,'entire captured root unchanged')
  for p,row in files.items():need(info(p)=={k:v for k,v in row.items() if k!='member'},'complete source unchanged')
  for p,row in dirs.items():need(stat.S_IMODE(Path(p).lstat().st_mode)==row['mode'] and attrs(p)==row['xattrs'],'directory metadata unchanged')
  restored=out/'independent-restored';restored.mkdir()
  with zipfile.ZipFile(zp,'r') as z:
   names=z.namelist();expected={x['member'] for x in files.values()}|{x['member'] for x in dirs.values()}|{'manifest.json'}
   need(len(names)==len(set(names)) and set(names)==expected and z.testzip() is None,'all ZIP names and CRCs')
   need(z.read('manifest.json')==mb,'whole embedded manifest');m=json.loads(z.read('manifest.json'))
   for p,row in m['directories'].items():
    rel=Path(row['member']);need(not rel.is_absolute() and '..' not in rel.parts,'contained directory');(restored/rel).mkdir(parents=True,exist_ok=True)
   for p,row in m['files'].items():
    rel=Path(row['member']);need(not rel.is_absolute() and '..' not in rel.parts,'contained file');target=restored/rel;zi=z.getinfo(row['member'])
    need(stat.S_IFMT(zi.external_attr>>16)==stat.S_IFREG and stat.S_IMODE(zi.external_attr>>16)==row['mode'] and zi.file_size==row['bytes'],'member metadata')
    with z.open(zi,'r') as src,target.open('xb') as dst:
     while True:
      b=src.read(1048576)
      if not b:break
      dst.write(b)
    for k,v in row['xattrs'].items():os.setxattr(target,k,base64.b64decode(v,validate=True),follow_symlinks=False)
    os.chmod(target,row['mode'])
   for p,row in sorted(m['directories'].items(),key=lambda x:-len(Path(x[0]).parts)):
    target=restored/row['member']
    for k,v in row['xattrs'].items():os.setxattr(target,k,base64.b64decode(v,validate=True),follow_symlinks=False)
    os.chmod(target,row['mode'])
  for p,row in m['files'].items():
   q=info(restored/row['member']);need(all(q[k]==row[k] for k in ('bytes','sha256','mode','xattrs')) and q['identity'][:2]!=row['identity'][:2],'independent whole restored file')
  for root,c in m['complete_roots'].items():need(census(restored/('files'+root))==c,'independent complete restored root')
  for p,row in m['directories'].items():need(stat.S_IMODE((restored/row['member']).lstat().st_mode)==row['mode'] and attrs(restored/row['member'])==row['xattrs'],'independent restored directory metadata')
  zp_pin={k:info(zp)[k] for k in ('bytes','sha256')}
  verification=dict(status='PASS_ALL_MEMBERS_BYTES_MODES_XATTRS_AND_COMPLETE_CENSUS',archive=zp_pin,manifest=pin(mb),files=len(files),raw_bytes=manifest['raw_bytes'],bound_inputs=len(pins),complete_roots=len(roots),all_ZIP_CRCs=True,independent_restore=str(restored),native_executed=False,Torch_executed=False)
  vb=raw(verification);vp=out/(plan['basename']+'.restore.json');save(vp,vb)
  result=dict(status='PASS_COMPONENT3219_COMPLETE_CAPTURE_AND_INDEPENDENT_RESTORE',archive=dict(path=str(zp),**zp_pin),manifest=dict(path=str(mp),**pin(mb)),restore=dict(path=str(vp),**pin(vb)),files=len(files),raw_bytes=manifest['raw_bytes'],bound_inputs=len(pins),Library_saved=False,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
  save(rp,raw(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_COMPLETE_CAPTURE',error=traceback.format_exc(),native_executed=False,Torch_executed=False,Library_saved=False)
  if not rp.exists():save(rp,raw(failure))
  print(json.dumps(failure,sort_keys=True),flush=True);raise
if __name__=='__main__':raise SystemExit(main())
