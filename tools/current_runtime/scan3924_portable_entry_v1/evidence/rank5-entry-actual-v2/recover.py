"""Restore every complete entry evidence record without running a producer."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,os,stat,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(n):
 p=PurePosixPath(n);need(not p.is_absolute()and '..'not in p.parts and str(p)==n,'ordinary complete evidence path');return p
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary single-link record');b=p.read_bytes();t=p.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'whole stable record');return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 ib=read(a.package/'evidence-index.json');need(pin(ib)['sha256']==a.index_sha256,'whole explicit evidence index');index=json.loads(ib);packed=bytearray()
 for row in index['parts']:
  b=read(a.package/safe(row['path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')}and b.endswith(b'\n'),'whole original part');raw=base64.b64decode(b[:-1],validate=True);need(len(packed)==row['offset']and len(raw)==row['decoded_bytes'],'exact complete part order');packed.extend(raw)
 need(pin(packed)==index['archive'],'whole complete archive');z=zlib.decompressobj(31);envelope=z.decompress(packed)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(envelope)==index['envelope'],'gzip CRC and exact EOF')
 rows=json.loads(envelope)['files'];need(len(rows)==index['records']and len({r['path']for r in rows})==len(rows),'entire record population');a.output.mkdir(parents=True,exist_ok=False)
 for row,frozen in zip(rows,index['files'],strict=True):
  need({k:v for k,v in row.items()if k!='data_base64'}==frozen,'whole original metadata including exact integers');b=base64.b64decode(row['data_base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'entire original content')
  target=a.output/'originals'/safe(row['path']);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(b)
  need(type(row['mode'])is int and 0<=row['mode']<=0o777,'original data mode');target.chmod(row['mode']);need(read(target)==b,'entire restored original')
 original=a.output/'originals';entry=json.loads(read(original/'entry/report.json'));pair=json.loads(read(original/'paired-native/paired.json'));native=json.loads(read(original/'qualify480/native/native/report.json'));outer=json.loads(read(original/'qualify480/native/report.json'));pure=json.loads(read(original/'qualify480/pure-actual/report.json'))
 need(entry['status']=='PASS_COMPLETE_PORTABLE_V3_PAIRED_BUILD_ONLY'and pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and entry['paired_report']==pin(read(original/'paired-native/paired.json')),'whole actual entry and cold-pair join')
 need(native['status']==outer['status']==pure['status']=='PASS'and native['cases']==pure['replayed_cases']==480 and pure['replayed_frames']==40656 and pure['negative_controls']['count']==25 and pure['negative_controls']['status']=='PASS','whole actual480/pure25 outcomes')
 need(pure['native']==outer['native_report']==pin(read(original/'qualify480/native/native/report.json'))and pure['outer']==pin(read(original/'qualify480/native/report.json'))and pure['image']==entry['native']==pair['native'],'whole actual native/source identity join')
 need(pure['comparison']['difference_fields']==pure['comparison']['missing_snapshots']==pure['comparison']['observation_failures']==0 and not pure['replay_failures'],'all original finite comparisons')
 for row in index['files']:need(pin(read(original/safe(row['path'])))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE((original/row['path']).stat().st_mode)==row['mode'],'every original byte and mode reread')
 report=dict(schema='scan3924.portable-entry-evidence-recovery.v3',status='PASS_COMPLETE_ENTRY_RECORD_RECOVERY',records=len(rows),original_bytes=sum(r['bytes']for r in rows),index=pin(ib),archive=index['archive'],all_records_whole_bytes_and_modes=True,whole_actual_entry_and_paired_join=True,whole_finite480_and25_report_join=True,old_physical_qualification_transferred=False,producer_reexecuted=False,Torch_executed=False,numerical_qualification_granted=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
