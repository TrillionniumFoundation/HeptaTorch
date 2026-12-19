#!/usr/bin/env python3
import argparse,gzip,hashlib,io,json,stat,struct,tarfile
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  need(at+16<=len(raw) and raw[at:at+8]==magic,'complete frame envelope')
  n=struct.unpack_from('<Q',raw,at+8)[0];end=at+16+n;need(end<=len(raw),'complete frame extent')
  out.append((raw[at:end],raw[at+16:end]));at=end
 need(at==len(raw),'all raw bytes consumed');return out
def main():
 a=argparse.ArgumentParser();a.add_argument('--archive',required=True);a.add_argument('--index',required=True);a.add_argument('--output',required=True);v=a.parse_args()
 archive=Path(v.archive).read_bytes();idx=json.loads(Path(v.index).read_bytes());need(pin(archive)==idx['archive'],'whole compressed bytes')
 import zlib
 z=zlib.decompressobj(31);raw=z.decompress(archive)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail,'complete gzip CRC/EOF');need(pin(raw)==idx['uncompressed'],'whole tar bytes')
 data={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
  allm=t.getmembers();need(len(allm)==idx['members'],'all members')
  for m in allm:
   p=Path(m.name);need(m.isfile() and not p.is_absolute() and '..' not in p.parts and m.name not in data,'regular unique relative member')
   data[m.name]=(t.extractfile(m).read(),m.mode)
 manifest=json.loads(data['archive-manifest.json'][0]);need(len(manifest['files'])==idx['files'],'all manifest files')
 need(set(data)=={x['path'] for x in manifest['files']}|{'archive-manifest.json'},'complete exact archive inventory')
 for x in manifest['files']:
  b,m=data[x['path']];need(pin(b)=={k:x[k] for k in ('bytes','sha256')} and m==int(x['mode'],8),'whole member bytes and mode '+x['path'])
 root=Path(v.output);root.mkdir(parents=True,exist_ok=False)
 for n,(b,m) in data.items():
  p=root/'files'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(m)
 def j(n):return json.loads(data[n][0])
 report=j('native/report.json');need(pin(data['native/report.json'][0])==idx['report'],'original top report')
 need(report['status']=='FAIL_PUBLIC8_NATIVE' and report['cases']==8 and report['frames']==72 and report['snapshots']==0 and len(report['failed_cases'])==8,'preserved actual failure')
 source=j('source/source-lock.json')
 out=[];total=0
 for i,expected in enumerate(report['rows']):
  prefix='native/%02d/'%i;row=j(prefix+'report.json');transport=j(prefix+'transport.json');ledger=j(prefix+'frames.json')
  need(row==expected,'complete case report equals top row')
  need(row['transport']==transport and row['status']=='FAIL' and row['snapshots']==0 and row['frames']==9,'complete child report')
  need(transport['exit_code']==0 and transport['stdin_closed_normally'] and transport['stdout_EOF'] and transport['stderr_EOF'],'actual child clean finish')
  for field,name in [('requests','requests.frames.bin'),('responses','responses.frames.bin'),('stderr','stderr.bin'),('stdout_after_final_response','stdout-after-eof.bin')]:
   need(pin(data[prefix+name][0])==transport[field],'complete raw stream pin')
  need(data[prefix+'stderr.bin'][0]==b'' and data[prefix+'stdout-after-eof.bin'][0]==b'','zero extra streams')
  q=frames(data[prefix+'requests.frames.bin'][0],b'HTOWNR01');s=frames(data[prefix+'responses.frames.bin'][0],b'HTOWNS01')
  need(len(q)==len(s)==10 and len(ledger)==9,'all raw pairs including refused request')
  good=0;bad=[]
  for frame,(rq,rp) in enumerate(zip(q,s),1):
   qraw,qbody=rq;sraw,sbody=rp;need(qbody[:8]==b'HTORCH03','original public protocol in failed construction')
   count,size,version=struct.unpack_from('<3Q',qbody,8);need(version==0 and size==len(qbody) and count==1,'complete request')
   command=list(struct.unpack_from('<8Q',qbody,32))
   magic,rev,records,status=struct.unpack_from('<8s3Q',sbody)
   need(magic==b'HTORSP03' and rev==3,'whole response header')
   if status:
    need(status==5 and records==0 and len(sbody)==32 and command[0]==90 and command[2:]==[1,0,0,0,0,0],'exact observed refusal')
    bad.append(dict(raw_frame=frame,command=command,status=status,request=pin(qraw),response=pin(sraw)))
   else:
    need(records==1 and len(sbody)>=64,'one successful response')
    op,err,value,n=struct.unpack_from('<4Q',sbody,32);need(op==command[0] and err==0 and len(sbody)==64+n,'whole success response')
    l=ledger[good];need(l==dict(frame=good+1,pid=transport['pid'],opcodes=[op],request=pin(qraw),response=pin(sraw)),'original successful-frame ledger')
    good+=1
  need(good==9 and len(bad)==1 and bad[0]['raw_frame']==7,'same failure and successful cleanup')
  need(ledger[-3]['opcodes']==[41] and ledger[-2]['opcodes']==[41] and ledger[-1]['opcodes']==[41],'all three temporary handles released')
  total+=len(q);out.append(dict(case=i,name=row['name'],pid=transport['pid'],raw_frames=10,successful_frames=good,refused=bad,exit_code=transport['exit_code'],snapshots=0))
 need(j('control/terminal-sdk.json')['exit_code']==1,'actual driver terminal remains failed')
 result=dict(schema='wide8-full14-first-native-failure-independent-readback-v1',status='PASS_READBACK_OF_PRESERVED_NATIVE_FAILURE',archive=idx['archive'],uncompressed=idx['uncompressed'],members=len(data),files=idx['files'],all_member_bytes_sha256_modes=True,all_case_reports_equal=True,raw_frames=total,successful_ledger_frames=72,refused_requires_grad_requests=8,case_results=out,actual_native_status='FAIL_PUBLIC8_NATIVE',snapshots=0,optimizer_operations=0,pure_numeric_comparison_executed=False,original14_qualified=False,original35_qualified=False)
 (root/'report.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:result[k] for k in ['status','members','files','raw_frames','successful_ledger_frames','refused_requires_grad_requests','snapshots']}))
if __name__=='__main__':main()
