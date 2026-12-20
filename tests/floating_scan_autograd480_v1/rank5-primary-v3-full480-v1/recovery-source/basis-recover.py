#!/usr/bin/env python3
"""Recover every original scan480 record without native or Torch execution."""
import argparse,base64,hashlib,io,json,os,stat,struct,tarfile,zlib
from pathlib import Path,PurePosixPath
INDEX=dict(bytes=35528,sha256='4e7842bfc9e52ce66c270f97713f6c2bd2f71afd7e9b75408cb81b0d0f262430')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular whole record')
 b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable complete record');return b
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts and str(p)==name,'exact relative record path');return p
def frames(raw,magic):
 result=[];pos=0
 while pos<len(raw):
  need(pos+16<=len(raw),'full frame header');actual,n=struct.unpack_from('<8sQ',raw,pos)
  need(actual==magic and 32<=n<=1048576 and pos+16+n<=len(raw),'complete bounded original frame')
  result.append(raw[pos:pos+16+n]);pos+=16+n
 need(pos==len(raw),'all frame bytes consumed');return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--bundle',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 indexraw=read(a.bundle/'transport-index.json');need(pin(indexraw)==INDEX,'entire frozen index');index=json.loads(indexraw);compressed=bytearray()
 for row in index['parts']:
  b=read(a.bundle/safe(row['path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole part')
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'part Git identity')
  chunk=base64.b64decode(b,validate=True);need(len(compressed)==row['offset']and len(chunk)==row['raw_bytes'],'complete ordered parts');compressed.extend(chunk)
 need(len(index['parts'])==131 and pin(compressed)==index['archive'],'entire compressed original archive')
 dec=zlib.decompressobj(31);raw=dec.decompress(compressed)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==index['raw_tar'],'gzip CRC EOF and whole tar')
 a.output.mkdir(parents=True,exist_ok=False);out=a.output/'originals';out.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==2409 and len({m.name for m in members})==2409 and all(m.isfile()for m in members),'all2409 complete regular unique members')
  mb=tar.extractfile('manifest.json').read();need(pin(mb)==index['manifest'],'whole manifest');manifest=json.loads(mb);rows=manifest['files']
  need(len(rows)==3440 and len({r['path']for r in rows})==3440,'complete3440 distinct record paths')
  digests={r['sha256']for r in rows};need(len(digests)==2408 and {m.name for m in members}=={'manifest.json'}|{'blobs/'+d for d in digests},'all unique original contents')
  for row in rows:
   b=tar.extractfile('blobs/'+row['sha256']).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every original full content')
   target=out/safe(row['path']);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as stream:stream.write(b)
   need(type(row['mode'])is int and 0<=row['mode']<=0o777,'original mode');target.chmod(row['mode'])
   need(read(target)==b and stat.S_IMODE(target.stat().st_mode)==row['mode'],'whole restored bytes/mode')
 (a.output/'manifest.json').write_bytes(mb)
 nraw=read(out/'native-originals/native/report.json');oraw=read(out/'native-originals/report.json');praw=read(out/'pure-originals/report.json');rraw=read(out/'reference/scan-ad-report.json')
 native=json.loads(nraw);outer=json.loads(oraw);pure=json.loads(praw);reference=json.loads(rraw)
 need(pin(nraw)==manifest['native_report']==outer['native_report']==pure['native'],'full native report join')
 need(pin(oraw)==manifest['native_outer']==pure['outer']and pin(praw)==manifest['pure_report']and pin(rraw)==manifest['reference']==pure['reference'],'full original report/reference join')
 need(native['status']==outer['status']==pure['status']=='FAIL','preserved original failures')
 need(native['cases']==len(native['observations'])==outer['cases']==pure['replayed_cases']==480,'complete original480')
 need(pure['replayed_frames']==outer['frames']==40656 and not pure['replay_failures']and pure['negative_controls']['status']=='PASS'and pure['negative_controls']['count']==25,'complete pure replay and25 controls')
 need(pure['comparison']['difference_fields']==0 and pure['comparison']['missing_snapshots']==0 and len(pure['comparison']['failures'])==16,'all original audit failures')
 need(not pure['native_reexecuted']and not pure['reference_reexecuted']and pure['audit']=={'process_attempts':0,'Torch_import_attempts':0},'original pure execution scope')
 need(manifest['scope']=='PRIMARY_NEW_HOST_DIAGNOSTIC'and manifest['desktop9e83_status']=='UNKNOWN'and not manifest['historical_physical_custody_transferred'],'new host original scope')
 need(pure['diagnostic_only']and not pure['production_qualification_granted']and not pure['public31_gate_passed']and not pure['original35_qualified'],'no transferred qualification')
 comp=pure['comparison'];need(comp['compared_fields']==comp['expected_fields']==83664 and comp['compared_snapshots']==comp['expected_snapshots']==5976 and not comp['differences']and not comp['missing']and not comp['semantic_mismatches'],'all original14 fields exact')
 expected=[204,205,206,207,216,217,218,219,444,445,446,447,456,457,458,459]
 need([v['index']for v in comp['failures']]==expected and all(v['error']['record']['opcodes']==[53]and v['error']['record']['decoded_refusal']['status']==9 and v['cleanup_audit_error']is None for v in comp['failures']),'all sixteen original audit53 refusals')
 imagepath=out/'exact-native-image/heptatorch';need(pin(read(imagepath))==manifest['image']and stat.S_IMODE(imagepath.stat().st_mode)==0o500,'entire exact native image and original mode')
 for phase in ('native','pure'):
  folder=out/(phase+'-supervisor');receipt=json.loads(read(folder/'runner.json'));control=json.loads(read(folder/'report.json'))
  need(control['receipt']==receipt and control['scope']=='PRIMARY_NEW_HOST_DIAGNOSTIC'and control['desktop9e83_status']=='UNKNOWN'and control['status']=='FAIL','complete original supervisor join')
  need(receipt['exit_code']==1 and receipt['timeout_seconds']==1200 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']and not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup'],'original phase terminal and1200 deadline')
  for stream in ('stdout','stderr'):
   b=read(folder/('runner.'+stream));need(pin(b)==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'both complete original phase streams')
 total=0
 for i,row in enumerate(native['observations']):
  folder=out/'native-originals/native'/('case-%03d'%i)
  need(json.loads(read(folder/'result.json'))==row and row['index']==i,'whole per-case/combined record')
  terminal=json.loads(read(folder/'transport.json'));ledger=json.loads(read(folder/'frames.json'))
  need(terminal==row['transport']and terminal['native']==native['native']==manifest['image'],'whole transport/image join')
  need(terminal['exit_code']==0 and terminal['stdin_closed_normally']and terminal['stdout_EOF']and terminal['stderr_EOF'],'original complete terminal')
  request=read(folder/'requests.frames.bin');response=read(folder/'responses.frames.bin');rq=frames(request,b'HTOWNR01');rp=frames(response,b'HTOWNS01')
  need(pin(request)==terminal['requests']and pin(response)==terminal['responses'],'all original public bytes')
  need(len(rq)==len(rp)==len(ledger)==terminal['frames']==row['frames'],'complete original frame census')
  for k,(left,right,record)in enumerate(zip(rq,rp,ledger)):
   need(record['frame']==k+1 and record['request']==pin(left)and record['response']==pin(right),'every original whole frame ledger pin')
  stderr=read(folder/'stderr.bin');extra=read(folder/'stdout-after-eof.bin');need(not stderr and not extra and pin(stderr)==terminal['stderr']and pin(extra)==terminal['stdout_after_final_response'],'complete original EOF bytes')
  total+=len(ledger)
 need(total==40656,'all480 whole-frame records')
 for row in rows:
  target=out/safe(row['path']);need(pin(read(target))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(target.stat().st_mode)==row['mode'],'all restored records reread')
 report=dict(schema='scan3924-primary-independent-complete480-record-recovery-v1',status='PASS_RECORD_RECOVERY',records=3440,unique_blobs=2408,original_bytes=sum(v['bytes']for v in rows),cases=480,raw_frames=total,parts=131,archive=index['archive'],raw_tar=index['raw_tar'],manifest=index['manifest'],gzip_CRC_EOF_verified=True,all_records_whole_bytes_and_modes=True,complete_native_report=pin(nraw),complete_raw_replay_report=pin(praw),fixed_reference=pin(rraw),numeric_status='FAIL',difference_fields=0,missing_snapshots=0,observation_failures=16,native_executed=False,Torch_executed=False,native_image_contents_archived=True,scope='PRIMARY_NEW_HOST_DIAGNOSTIC',desktop9e83_status='UNKNOWN',historical_physical_custody_transferred=False,compared_snapshots=5976,compared_fields=83664,production_qualification_granted=False,numerical_qualification_granted=False,original35_qualified=False)
 b=encode(report);(a.output/'report.json').write_bytes(b);print(json.dumps(dict(status=report['status'],records=3440,cases=480,raw_frames=total,report=pin(b)),sort_keys=True))
if __name__=='__main__':main()
