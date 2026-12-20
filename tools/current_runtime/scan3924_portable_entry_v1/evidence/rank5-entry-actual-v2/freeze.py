"""Freeze complete entry/source/build/480 reports and the exact derived source packages."""
from pathlib import Path
import base64,gzip,hashlib,json,os,stat,zlib
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 os.umask(0o022);out=ROOT/'entry-publication-v1';out.mkdir(exist_ok=False);actual=ROOT/'actual-v2';suite=ROOT/'qualify480-v2';records=[]
 def add(source,relative):
  s=source.lstat();assert stat.S_ISREG(s.st_mode)and not source.is_symlink()and s.st_nlink==1
  b=source.read_bytes();assert ident(s)==ident(source.lstat())and len(b)==s.st_size
  records.append(dict(path=relative,original_path=str(source),mode=stat.S_IMODE(s.st_mode),identity=ident(s),**pin(b),data_base64=base64.b64encode(b).decode()))
 for root,label in [(actual/'parent-v2/source','parent-v2/source'),(actual/'parent-v2/portable-basis','parent-v2/portable-basis'),(actual/'rank5-v3/source','rank5-v3/source'),(actual/'rank5-v3/portable-basis','rank5-v3/portable-basis'),(suite/'controller','qualify480/controller'),(suite/'observer','qualify480/observer'),(suite/'pure','qualify480/pure'),(ROOT/'entry-v2-control','entry-control')]:
  for f in sorted(root.rglob('*')):
   if f.is_file():add(f,label+'/'+f.relative_to(root).as_posix())
 for root,label in [(actual,'entry'),(actual/'paired-native','paired-native')]:
  for f in sorted(root.glob('*.json')):add(f,label+'/'+f.name)
 for name in('parent-v2','rank5-v3'):add(actual/name/'portable-preparation.json',name+'/portable-preparation.json')
 for name in('parent-source','rank5-source','paired'):
  for f in sorted((actual/(name+'-control')).iterdir()):
   if f.is_file():add(f,'entry/'+name+'-control/'+f.name)
 for name in('complete-source','native-first','native-second'):
  for f in sorted((actual/'paired-native'/(name+'-control')).iterdir()):
   if f.is_file():add(f,'paired-native/'+name+'-control/'+f.name)
 for side in('native-first','native-second'):add(actual/'paired-native'/side/'build.json','paired-native/'+side+'/build.json')
 for phase in('native','pure'):
  for f in sorted((suite/(phase+'-process-v1')).iterdir()):
   if f.is_file():add(f,'qualify480/'+phase+'-process/'+f.name)
 for name in('preparation.json','phase-runner-inverse.json','run-phases-v1.py','pure-request-v1.json','actual-phase-receipts-v1.json','primary-session-terminal.json'):
  add(suite/name,'qualify480/'+name)
 for name in('report.json','current-physical-admission.json','native/report.json'):add(suite/'native-actual-v1'/name,'qualify480/native/'+name)
 for name in('report.json','summary.json'):add(suite/'pure-actual-v1'/name,'qualify480/pure-actual/'+name)
 add(ROOT/'entry-v2-sdk-terminal.json','entry-sdk-terminal.json');add(actual/'inputs/report.json','immutable-input-restoration.json');add(ROOT/'prepare-portable480.py','prepare-portable480.py');add(Path(__file__),'freeze-entry-evidence.py')
 assert len({r['path']for r in records})==len(records)
 entry=json.loads((actual/'report.json').read_bytes());pair=json.loads((actual/'paired-native/paired.json').read_bytes());pure=json.loads((suite/'pure-actual-v1/report.json').read_bytes())
 assert entry['status']=='PASS_COMPLETE_PORTABLE_V3_PAIRED_BUILD_ONLY'and pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pure['status']=='PASS'
 assert entry['paired_report']==pin((actual/'paired-native/paired.json').read_bytes())and pure['negative_controls']['count']==25 and pure['replayed_cases']==480 and pure['replayed_frames']==40656
 envelope=enc(dict(schema='scan3924.portable-entry-complete-records.v3',files=records));packed=gzip.compress(envelope,compresslevel=9,mtime=0);z=zlib.decompressobj(31);restored=z.decompress(packed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and restored==envelope
 (out/'complete-entry-records.json.gz').write_bytes(packed);parts=[];(out/'parts').mkdir()
 for start in range(0,len(packed),49152):
  raw=packed[start:start+49152];b=base64.b64encode(raw)+b'\n';name='parts/part-%04d.b64'%len(parts);(out/name).write_bytes(b);parts.append(dict(path=name,offset=start,decoded_bytes=len(raw),**pin(b)))
 index=dict(schema='scan3924.portable-entry-evidence-index.v3',files=[{k:v for k,v in r.items()if k!='data_base64'}for r in records],records=len(records),original_bytes=sum(r['bytes']for r in records),archive=pin(packed),envelope=pin(envelope),parts=parts,entry=pin((actual/'report.json').read_bytes()),paired=pin((actual/'paired-native/paired.json').read_bytes()),native480=pin((suite/'native-actual-v1/native/report.json').read_bytes()),pure25=pin((suite/'pure-actual-v1/report.json').read_bytes()),all_source_records_complete=True,all_actual_reports_complete=True,raw_per_case_480_archived_here=False,object_contents_archived_here=False,producer_reexecuted=False,Torch_executed=False)
 ib=enc(index);(out/'evidence-index.json').write_bytes(ib)
 for r in records:
  p=Path(r['original_path']);assert ident(p.lstat())==r['identity']and pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}
 print(json.dumps(dict(records=len(records),original_bytes=index['original_bytes'],archive=pin(packed),index=pin(ib),parts=len(parts)),sort_keys=True))
if __name__=='__main__':main()
