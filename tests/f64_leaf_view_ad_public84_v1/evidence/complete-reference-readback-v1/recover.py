#!/usr/bin/env python3
"""Independently verify and restore the ten completed AD84 fixed-reference originals."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,os,stat,tarfile,zlib
ARCHIVE=dict(bytes=1928520,sha256='95836d4713d8719e01547fee9816183fd037822d47b8aa35cd7fad86d5f17382')
TAR=dict(bytes=13660160,sha256='f3e71cf596354520d74ca482ceca2203c38831ab8c7dacbfcde37a9b115009da')
MANIFEST=dict(bytes=5998,sha256='3a192878032888fe2a690036798b5a0dcde7f5bc0ff6c3ad5baa5b77e8031f11')
NAMES={'report.json','complete-source-gate.json','complete-private-before.json','complete-private-after.json','actual-provenance/report.json','actual-provenance/leaf-view-ad-report.json','process/runner.json','process/request-intent.json','process/runner.stdout','process/runner.stderr'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=PurePosixPath(name);need(name and not p.is_absolute()and name==p.as_posix()and all(x not in('','.','..')for x in p.parts)and '\\'not in name,'safe relative file path');return p
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary single-link file')
 b=p.read_bytes();t=p.lstat();need(len(b)==s.st_size and all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')),'whole unchanged physical file');return b
def recover(archive,output):
 compressed=read(archive);need(pin(compressed)==ARCHIVE,'whole fixed archive')
 z=zlib.decompressobj(31);raw=z.decompress(compressed,TAR['bytes']+1)
 need(z.eof and not z.unconsumed_tail and not z.unused_data and pin(raw)==TAR,'complete single gzip CRC/EOF/ISIZE and whole tar SHA')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  members=t.getmembers();need(len(members)==10 and len({x.name for x in members})==10,'all ten unique tar members')
  for x in members:safe(x.name);need(x.isfile()and x.mode==0o644 and not x.linkname,'regular nonlink archive member')
  mb=t.extractfile('manifest.json').read();need(pin(mb)==MANIFEST,'whole original manifest')
  m=json.loads(mb);need(m['original_job']=='1a28df1807f-774e-84c4'and m['original_request_digest']=='bfb9fa9fcca7459134b5cf6e6631ba6282366a3d7449f27d1ac196e34c43dcec','original unique producer')
  need(m['original_files']==10 and m['unique_blobs']==9 and m['original_bytes']==26822748 and len(m['files'])==10,'original complete population')
  need({x.name for x in members}=={'manifest.json'}|{'blobs/'+s for s in m['blobs']},'closed archive members')
  blobs={}
  for s,want in m['blobs'].items():
   b=t.extractfile('blobs/'+s).read();need(pin(b)==want and want['sha256']==s,'whole original content blob');blobs[s]=b
 need({r['path']for r in m['files']}==NAMES and len({r['path']for r in m['files']})==10,'complete original file names')
 files={}
 for r in m['files']:
  safe(r['path']);b=blobs[r['sha256']];need(pin(b)=={k:r[k]for k in('bytes','sha256')}and r['identity']['mode']==0o600 and r['identity']['nlink']==1,'whole original record and original mode');files[r['path']]=b
 need(sum(map(len,files.values()))==26822748,'all original bytes')
 outer=json.loads(files['report.json']);data=json.loads(files['actual-provenance/leaf-view-ad-report.json']);eleven=json.loads(files['actual-provenance/report.json']);terminal=json.loads(files['process/runner.json'])
 need(pin(files['report.json'])==m['outer']and pin(files['actual-provenance/leaf-view-ad-report.json'])==m['mathematics'],'complete mathematical and outer original pins')
 need(outer['status']=='PASS_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84_AND_FULL_CUSTODY'and outer['entire_before_after_custody_equal']and outer['lock_released_before_native_join'],'original actual reference outcome')
 need(files['complete-private-before.json']==files['complete-private-after.json'],'all before/after custody bytes')
 need(eleven['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'and len(eleven['oracle_provenance']['checks'])==11 and all(x is True for x in eleven['oracle_provenance']['checks'].values()),'all eleven original predicates')
 need(outer['process']==terminal and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['forced_cleanup']and not terminal['cleanup_errors']and terminal['timeout_seconds']==1200,'complete original process and resource receipt')
 need(files['process/runner.stderr']==b''and pin(files['process/runner.stdout'])==dict(bytes=terminal['stdout_bytes'],sha256=terminal['stdout_sha256']),'complete original process streams')
 need(data['status']=='OBSERVED_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84'and data['cases']==len(data['rows'])==84 and data['snapshots']==504 and data['successful_backward']==72 and data['saved_error_count']==12 and data['rng_unchanged']and data['inputs_unchanged'],'all actual mathematical observations')
 need(data['actual_process']==eleven['actual_process']and data['original_eleven_report']==pin(files['actual-provenance/report.json']),'same actually proven worker')
 output.mkdir(parents=True,exist_ok=False)
 for r in m['files']:
  p=output/r['path'];p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(files[r['path']])
  p.chmod(r['identity']['mode']);need(read(p)==files[r['path']]and stat.S_IMODE(p.stat().st_mode)==r['identity']['mode'],'all restored original bytes and modes')
 need({p.relative_to(output).as_posix()for p in output.rglob('*')if p.is_file()}==NAMES,'closed ten restored files')
 report=dict(status='PASS_COMPLETE_TEN_ORIGINAL_AD84_REFERENCE_READBACK',archive=ARCHIVE,tar=TAR,manifest=MANIFEST,original_files=10,unique_blobs=9,original_bytes=26822748,cases=84,snapshots=504,successful_backward=72,real_Saved_errors=12,all_eleven_original_predicates=True,all_custody_bytes_equal=True,Torch_executed=False,native_executed=False,fixed_reference_qualified=True,actual_native_join_qualified=False,original35_qualified=False,original_Owner_tables_qualified=False)
 need(read(archive)==compressed,'compressed original unchanged')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();r=recover(a.archive,a.output)
 with a.report.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps(r,sort_keys=True))
