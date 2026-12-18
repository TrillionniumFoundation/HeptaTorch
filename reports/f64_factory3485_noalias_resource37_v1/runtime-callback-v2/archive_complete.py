"""Archive every existing source-proof original; no proof or numerical execution."""
from pathlib import Path
import gzip,hashlib,json,os,stat,sys,time,zipfile
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'heptatorch-noalias-resource37-runtime-archive-c10d-v2'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):n+=len(b);h.update(b)
 return dict(bytes=n,sha256=h.hexdigest())
def physical(p):
 s=p.lstat();return {k:getattr(s,k) for k in FIELDS}
def census():
 result={}
 for p in sorted(ROOT.rglob('*')):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  rel=p.relative_to(ROOT).as_posix();before=physical(p)
  if stat.S_ISREG(s.st_mode):
   need(s.st_nlink==1,'no shared original inode');kind='regular';data=filepin(p);target=None
  elif stat.S_ISLNK(s.st_mode):
   kind='symlink';target=os.readlink(p);data=pin(os.fsencode(target))
  else:raise ValueError('unsupported original kind')
  need(before==physical(p),'whole original unchanged')
  result[rel]=dict(path=rel,kind=kind,mode=stat.S_IMODE(s.st_mode),**data,physical=before)
  if target is not None:result[rel]['target']=target
 return result
def write(p,b):
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole written evidence')
def main():
 need(not OUT.exists(),'fresh independent archive output');OUT.mkdir()
 terminal=json.loads((ROOT/'actual-source-v1/terminal.json').read_bytes())
 summary=json.loads((ROOT/'actual-source-v1/proof/summary.json').read_bytes())
 need(terminal['returncode']==0 and not terminal['timed_out'] and terminal['stderr']['bytes']==0 and terminal['stdout']['eof'] and terminal['stderr']['eof'],'actual clean original source terminal')
 need(summary['full_input_count']==204 and summary['obligations']==37 and summary['original_refusals']==32 and summary['original_BF_refusals']==36 and summary['original_noalias_refusals']==11 and summary['new_refusals']==38,'all original and new populations')
 report=ROOT/'actual-source-v1/proof/report.json.gz';need(filepin(report)==summary['report']['compressed'],'whole gzip source report')
 h=hashlib.sha256();n=0
 with gzip.open(report,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):n+=len(b);h.update(b)
 need(dict(bytes=n,sha256=h.hexdigest())==summary['report']['complete_json'],'full report gzip CRC and EOF plus all JSON bytes')
 before=census();manifest=dict(schema='heptatorch.noalias-resource37.complete-originals.v1',root=str(ROOT),files=list(before.values()),all_existing_files_included=True,source_only=True,native_executed=False,compiler_executed=False,Torch_executed=False)
 raw=enc(manifest);write(OUT/'complete-file-manifest.json',raw)
 archive=OUT/'complete-originals.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
  info=zipfile.ZipInfo('complete-file-manifest.json');info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw)
  for row in before.values():
   p=ROOT/row['path'];info=zipfile.ZipInfo('tree/'+row['path']);info.create_system=3;info.external_attr=((stat.S_IFREG if row['kind']=='regular' else stat.S_IFLNK)|row['mode'])<<16;info.compress_type=zipfile.ZIP_DEFLATED
   if row['kind']=='symlink':z.writestr(info,os.fsencode(row['target']))
   else:
    with z.open(info,'w',force_zip64=True) as out,p.open('rb') as f:
     for b in iter(lambda:f.read(1048576),b''):out.write(b)
 need(census()==before,'all original full bytes/modes/physical identities unchanged after archive')
 with zipfile.ZipFile(archive) as z:
  need(len(z.infolist())==len(before)+1 and len(set(z.namelist()))==len(z.infolist()),'complete unique ZIP population')
  need(z.read('complete-file-manifest.json')==raw,'whole manifest readback')
  for row in before.values():
   info=z.getinfo('tree/'+row['path']);mode=info.external_attr>>16
   need(stat.S_IMODE(mode)==row['mode'] and (stat.S_ISREG(mode) if row['kind']=='regular' else stat.S_ISLNK(mode)),'full member type and mode')
   h=hashlib.sha256();n=0
   with z.open(info) as f:
    for b in iter(lambda:f.read(1048576),b''):n+=len(b);h.update(b)
   need(dict(bytes=n,sha256=h.hexdigest())=={k:row[k] for k in ('bytes','sha256')},'whole original member SHA/CRC/EOF')
 need(census()==before,'all originals remain unchanged after complete archive reread')
 join=[];parts=OUT/'parts';parts.mkdir()
 with archive.open('rb') as f:
  while b:=f.read(786432):
   name='part-%03d.bin'%len(join);write(parts/name,b);join.append(dict(path=name,**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 h=hashlib.sha256();n=0
 for row in join:
  b=(parts/row['path']).read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'each exact part');h.update(b);n+=len(b)
 need(dict(bytes=n,sha256=h.hexdigest())==filepin(archive),'all split bytes rejoin to whole archive')
 receipt=dict(status='PASS_COMPLETE_NOALIAS_RESOURCE37_ORIGINALS_ARCHIVE',archive=filepin(archive),manifest=pin(raw),files=len(before),regular_files=sum(r['kind']=='regular' for r in before.values()),symlinks=sum(r['kind']=='symlink' for r in before.values()),payload_bytes=sum(r['bytes'] for r in before.values()),parts=join,terminal=terminal,summary=summary,complete_crc_sha_modes_eof=True,originals_physical_before_after_unchanged=True,source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False)
 write(OUT/'join.json',enc(receipt));print(json.dumps({k:receipt[k] for k in ('status','archive','manifest','files','regular_files','symlinks','payload_bytes')},sort_keys=True))
if __name__=='__main__':main()
