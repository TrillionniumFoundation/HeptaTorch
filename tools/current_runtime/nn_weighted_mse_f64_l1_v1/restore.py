"""Restore standalone strict F64 and joint F64/L1 records from two fixed predecessor manifests."""
import argparse,base64,hashlib,json,lzma,os,re,shutil,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def safe(s):
 p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '\\'not in s and all(x not in('.','..')for x in p.parts);return s
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p):
 ph=phys(p);b=p.read_bytes();assert phys(p)==ph and len(b)==int(ph['st_size']);return b,ph
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--packet',type=Path,required=True);ap.add_argument('--weighted-restored',type=Path,required=True);ap.add_argument('--weighted-manifest',type=Path,required=True);ap.add_argument('--l1-restored',type=Path,required=True);ap.add_argument('--l1-manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 started=time.monotonic();packet=a.packet.resolve(strict=True);joint=a.weighted_restored.resolve(strict=True);l1root=a.l1_restored.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 traw,tph=read(packet/'transport.json');t=json.loads(traw);assert t['schema']=='heptatorch.weighted-f64-l1.transport.v1'
 jraw,jph=read(a.weighted_manifest);assert pin(jraw)==t['weighted_manifest']=={'bytes':32405840,'sha256':'deac0337ea044cd2b5b79ba2cbdf093151f21f28209b9d95c9d28dbbfe34f957'}
 jm=json.loads(jraw);assert jm['schema']=='heptatorch.weighted-mse.scientific-records.v1'
 jrows={r['path']:r for r in jm['files']};assert len(jrows)==len(jm['files'])==32703
 lraw,lph=read(a.l1_manifest);assert pin(lraw)==t['l1_manifest']=={'bytes':17694672,'sha256':'b97130046a9ad9abe4f70ee799e8f493c60bef59441be9e18340e976ed99b59b'}
 lm=json.loads(lraw);assert lm['schema']=='heptatorch.l1-f32.scientific-records.v1'
 lrows={r['path']:r for r in lm['files']};assert len(lrows)==len(lm['files'])==17380
 archive=out/'scientific-atoms.tar.xz';parts=[];seen=set();size=0;digest=hashlib.sha256()
 with archive.open('xb')as dst:
  for r in t['parts']:
   name=safe(r['path']);assert name not in seen;seen.add(name);b,ph=read(packet/name);assert pin(b)=={k:r[k]for k in('bytes','sha256')}
   assert b.endswith(b'\n')and b'\n'not in b[:-1];decoded=base64.b64decode(b[:-1],validate=True)
   assert pin(decoded)=={'bytes':r['decoded_bytes'],'sha256':r['decoded_sha256']}
   assert dst.write(decoded)==len(decoded);digest.update(decoded);size+=len(decoded);parts.append({'path':str(packet/name),'physical':ph,**pin(b)})
  dst.flush();os.fsync(dst.fileno())
 assert {'bytes':size,'sha256':digest.hexdigest()}==t['archive']
 dec=lzma.LZMADecompressor()
 with archive.open('rb')as src:
  while b:=src.read(1<<16):
   assert not dec.eof;dec.decompress(b,max_length=1<<20)
   while not dec.needs_input and not dec.eof:dec.decompress(b'',max_length=1<<20)
   assert not dec.unused_data
 assert dec.eof and not dec.unused_data
 atoms=out/'atoms';atoms.mkdir();members=set();manifest=None
 with tarfile.open(archive,'r:xz')as tf:
  for m in tf:
   name=safe(m.name);assert m.isfile()and name not in members;members.add(name);inp=tf.extractfile(m);assert inp is not None
   if name=='manifest.json':
    b=inp.read();assert len(b)==m.size and pin(b)==t['manifest.json'];save(out/name,b);manifest=json.loads(b)
   else:
    assert name.startswith('atoms/')and re.fullmatch('[0-9a-f]{64}',name[6:])
    key=name[6:];h=hashlib.sha256();n=0
    with(atoms/key).open('xb')as dst:
     while b:=inp.read(1<<20):assert dst.write(b)==len(b);h.update(b);n+=len(b)
     dst.flush();os.fsync(dst.fileno())
    assert n==m.size and h.hexdigest()==key
 assert manifest and manifest['schema']=='heptatorch.weighted-f64-l1.scientific-records.v1'
 assert manifest['ancestors']==t['ancestors']
 assert manifest['atoms']==t['atoms']and len(members)==manifest['atoms']['count']+1
 assert {p.name for p in atoms.iterdir()}==set(manifest['atoms']['sha256'])
 assert sum(p.stat().st_size for p in atoms.iterdir())==manifest['atoms']['bytes']
 root=out/'restored';root.mkdir();paths=set();sources=set();identities=[];ancestor_inputs={}
 for r in manifest['files']:
  rel=safe(r['path']);assert rel not in paths and r['source']not in sources;paths.add(rel);sources.add(r['source'])
  assert Path(r['source']).is_absolute()and rel=='originals/'+r['source'].lstrip('/')
  assert type(r['bytes'])is int and r['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',r['sha256'])
  assert type(r['mode'])is int and 0<=r['mode']<=0o777
  old=r['physical'];assert set(old)==set(FIELDS)and all(type(x)is str and str(int(x))==x for x in old.values())
  assert int(old['st_nlink'])==1 and int(old['st_size'])==r['bytes']and stat.S_IMODE(int(old['st_mode']))==r['mode']
  recipe=r['recipe'];assert recipe['sha256']==r['sha256']
  if recipe['kind']=='atom':src=atoms/recipe['sha256']
  elif recipe['kind']in('weighted-record','l1-record'):
   ar=(jrows if recipe['kind']=='weighted-record'else lrows)[safe(recipe['path'])];assert {k:ar[k]for k in('bytes','sha256')}=={k:r[k]for k in('bytes','sha256')}
   src=(joint if recipe['kind']=='weighted-record'else l1root)/ar['path'];assert src.resolve(strict=True)==src
   key=recipe['kind']+':'+ar['path']
   if key not in ancestor_inputs:
    b,ph=read(src);assert pin(b)=={k:ar[k]for k in('bytes','sha256')}and stat.S_IMODE(int(ph['st_mode']))==ar['mode']
    ancestor_inputs[key]={'kind':recipe['kind'],'path':str(src),'physical':ph,**pin(b)}
  else:raise AssertionError(recipe)
  dst=root/rel;dst.parent.mkdir(parents=True,exist_ok=True)
  with src.open('rb')as fi,dst.open('xb')as fo:shutil.copyfileobj(fi,fo,1<<20);fo.flush();os.fsync(fo.fileno())
  os.chmod(dst,r['mode']);b,ph=read(dst);assert pin(b)=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(int(ph['st_mode']))==r['mode']
  identities.append({'path':rel,'source':r['source'],'historical':old,'restored':ph,'bytes':r['bytes'],'sha256':r['sha256'],'mode':r['mode'],'complete_bytes_and_mode_equal':True})
 assert len(paths)==t['scientific_files'] and sum(r['bytes']for r in manifest['files'])==t['scientific_bytes']
 needed={r['source']:{k:r[k]for k in('source','path','bytes','sha256','mode','physical')}for r in manifest['files']}
 assert len(needed)==len(manifest['files'])
 save(out/'product-identity-manifest.json',{'restore_root':str(root),'files':[needed[k]for k in sorted(needed)],'historical_identity_distinct_from_restored':True})
 for r in parts+list(ancestor_inputs.values()):assert phys(Path(r['path']))==r['physical']
 assert phys(packet/'transport.json')==tph and phys(a.weighted_manifest)==jph and phys(a.l1_manifest)==lph
 save(out/'new-identities.json',identities)
 save(out/'inputs-before-after.json',{'parts':parts,'ancestor_records':list(ancestor_inputs.values()),'all_unchanged':True})
 report={'status':'PASS_COMPLETE_N_AND_J_SCIENTIFIC_RESTORE','files':len(paths),'bytes':t['scientific_bytes'],'atoms':manifest['atoms']['count'],'ancestor_files_read':len(ancestor_inputs),'product_identity_files':len(needed),'all_logical_files_fully_restored':True,'all_bytes_modes_verified':True,'new_physical_identities_recorded_separately':True,'historical_physical_identities_not_claimed_for_copies':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
 save(out/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
