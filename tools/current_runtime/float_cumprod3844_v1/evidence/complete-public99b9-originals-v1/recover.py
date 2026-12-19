#!/usr/bin/env python3
"""Restore every archived execution record; no native, compiler or Torch run."""
import argparse,base64,hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path,PurePosixPath
INDEX={'bytes':40352,'sha256':'29c162b704a12cfb95ad801ee4c0e0d10f16b8ebeca8eb69cf4c6decda893718'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular archive input')
 b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole archive input');return b
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts and str(p)==name,'safe exact archive path');return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--bundle',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 indexraw=read(a.bundle/'transport-index.json');need(pin(indexraw)==INDEX,'whole frozen transport index');index=json.loads(indexraw)
 data=bytearray();parts=[]
 for row in index['parts']:
  raw=read(a.bundle/safe(row['path']));need(pin(raw)=={k:row[k]for k in ('bytes','sha256')},'whole part pin')
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob'],'whole part Git blob')
  chunk=base64.b64decode(raw,validate=True);need(len(chunk)==row['raw_bytes']and len(data)==row['offset'],'complete ordered chunk');data.extend(chunk);parts.append(row['path'])
 need(len(parts)==149 and pin(data)==index['archive'],'entire original gzip')
 dec=zlib.decompressobj(31);tarraw=dec.decompress(data)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(tarraw)==index['raw_tar'],'gzip CRC EOF and whole original tar')
 a.output.mkdir(parents=True,exist_ok=False);dest=a.output/'originals';dest.mkdir()
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==365 and len({m.name for m in members})==len(members)and all(m.isfile()for m in members),'all unique regular members')
  mb=tar.extractfile('manifest.json').read();need(pin(mb)==index['manifest'],'whole original manifest');manifest=json.loads(mb)
  records=manifest['files'];need(len(records)==819 and len({r['path']for r in records})==819,'all819 original records')
  digests={r['sha256']for r in records};need(len(digests)==364 and {m.name for m in members}=={'manifest.json'}|{'blobs/'+d for d in digests},'all unique whole blob members')
  by_path={}
  for row in records:
   raw=tar.extractfile('blobs/'+row['sha256']).read();need(pin(raw)=={k:row[k]for k in ('bytes','sha256')},'every original bytes/SHA')
   target=dest/safe(row['path']);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as stream:stream.write(raw)
   need(type(row['mode'])is int and 0<=row['mode']<=0o777,'original POSIX mode');target.chmod(row['mode'])
   need(read(target)==raw and stat.S_IMODE(target.stat().st_mode)==row['mode'],'every restored byte and mode')
   by_path[row['path']]=row
  (a.output/'manifest.json').write_bytes(mb)
 topraw=read(dest/'actual/report.json');need(pin(topraw)==manifest['top'],'whole original top report');top=json.loads(topraw)
 need(top['status']=='PASS_COMPLETE_FRESH3844_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION'and top['units']==31 and top['functions']==3844 and top['paired_products']==66 and top['compiler_linker_processes']==64 and top['external_call_sites']==30931,'original actual top census')
 need(len(top['inputs'])==len(manifest['source_inputs_whole_rechecked'])==552 and top['repository_inputs']==539 and top['entry_source_files']==4,'all physical/source populations')
 for row in manifest['source_inputs_whole_rechecked']:
  original=top['inputs'][row['path']];need({k:row[k]for k in ('bytes','sha256','mode')}=={k:original[k]for k in ('bytes','sha256','mode')}and row['identity']==original['physical'],'complete original input-ledger join')
 admissions={};calls={'parent3838':31568,'saved3840':31609,'current3844':30931}
 for name,row in manifest['stages'].items():
  raw=read(dest/safe(row['path']));need(pin(raw)=={k:row[k]for k in ('bytes','sha256')}==top['stages'][name]['admission_report'],'complete wholeJ three-way join');j=json.loads(raw)
  need(j['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and j['source']==top['stages'][name]['source']and j['native']==top['stages'][name]['native'],'each actual source/image')
  need(j['units']==31 and j['products_per_side']==66 and j['processes']==64 and j['external_call_sites']==calls[name]and j['original_global_patch_capacity']==32768,'all actual three-stage gates')
  need(j['audit']=={'process_attempts':0,'Torch_import_attempts':0}and j['all_inputs_whole_bytes_and_identity_rechecked'],'whole original physical admission scope')
  admissions[name]=pin(raw)
 need(set(admissions)==set(calls),'all3 admissions')
 for row in records:
  target=dest/safe(row['path']);need(pin(read(target))=={k:row[k]for k in ('bytes','sha256')}and stat.S_IMODE(target.stat().st_mode)==row['mode'],'all819 restored bytes/modes reread')
 report=dict(schema='public3844-independent-complete-record-recovery-v1',status='PASS',parts=149,original_files=819,unique_blobs=364,original_bytes=sum(r['bytes']for r in records),archive=index['archive'],raw_tar=index['raw_tar'],manifest=index['manifest'],top=pin(topraw),complete_admissions=admissions,all_restored_bytes_modes_verified=True,gzip_CRC_EOF_verified=True,native_object_contents_archived=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False)
 raw=encode(report);(a.output/'report.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],original_files=819,original_bytes=report['original_bytes'],report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
