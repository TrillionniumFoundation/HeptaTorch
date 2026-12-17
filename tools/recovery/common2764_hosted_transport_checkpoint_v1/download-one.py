#!/usr/bin/env python3
"""Download one fixed official ZIP; transport only, no runtime or Torch."""
from pathlib import Path
import argparse,hashlib,json,os,time,urllib.request,urllib.parse,zipfile
ROOT=Path(__file__).resolve().parent
CAP=1288490188
FLOOR=2*1024**3
def need(x,msg):
 if not x:raise ValueError(msg)
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def sha_file(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def guard():
 free=os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize
 mem=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 total=sum(p.stat().st_size for root in (ROOT,Path('/tmp/HeptaTorch-common2764-hosted-custody-v1')) for p in root.rglob('*') if p.is_file())
 need(free>=FLOOR,'actual temporary filesystem 2GiB reserve')
 need(mem>=FLOOR,'actual MemAvailable 2GiB reserve')
 need(total<=CAP,'entire transport-only output 1.2GiB cap')
 return dict(disk_free=free,MemAvailable=mem,transport_bytes=total)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--artifact-id',type=int,required=True);p.add_argument('--response',type=Path,required=True);a=p.parse_args()
 rows=json.loads((ROOT/'official-artifacts.json').read_bytes())['structuredContent']['artifacts']
 row=next(v for v in rows if v['id']==a.artifact_id)
 need(row['workflow_run']['id']==49987544063 and row['workflow_run']['head_sha']=='97ce2763621577645d5f558503f71bf3b2b37fea' and row['expired'] is False,'exact original completed run artifact')
 tx=json.loads(a.response.read_bytes())['structuredContent'];need(tx['artifact_id']==a.artifact_id,'authorized exact artifact download tool response')
 u=tx['file_uri']['download_url'];need(urllib.parse.urlsplit(u).scheme=='https','HTTPS provider reference')
 directory=ROOT/'controls'/str(a.artifact_id);out=ROOT/'data'/('artifact-%d.zip'%a.artifact_id)
 need(not directory.exists() and not out.exists(),'fresh provider bytes and process record')
 directory.mkdir();start=time.monotonic();n=0;h=hashlib.sha256();samples=[];last=0
 initial=guard();(directory/'resource-before.json').write_bytes(encoded(initial))
 (directory/'request.json').write_bytes(encoded(dict(artifact=row,private_tool_response=sha_file(a.response),producer=sha_file(Path(__file__)),resource_profile=sha_file(ROOT/'resource-plan.json'))))
 try:
  with urllib.request.urlopen(u,timeout=40) as stream,out.open('xb') as dst:
   need(stream.status==200 and int(stream.headers.get('Content-Length','0'))==row['size_in_bytes'],'complete original provider ZIP response')
   while True:
    b=stream.read1(1024*1024)
    if not b:break
    n+=len(b);need(n<=row['size_in_bytes'],'provider length ceiling');h.update(b);dst.write(b)
    if time.monotonic()-last>2:
     sample=dict(bytes=n,elapsed_seconds=time.monotonic()-start,**guard());samples.append(sample);last=time.monotonic();(directory/'progress.json').write_bytes(encoded(sample))
    need(time.monotonic()-start<300,'bounded first transfer deadline')
  need(n==row['size_in_bytes'] and 'sha256:'+h.hexdigest()==row['digest'],'whole official ZIP SHA and byte count')
  members=[]
  with zipfile.ZipFile(out) as z:
   infos=z.infolist();need(len(infos)==4 and len({i.filename for i in infos})==4,'complete four-member original part ZIP')
   for info in infos:
    need(not info.is_dir() and not info.flag_bits&1 and info.external_attr>>16==0o100644,'every original ZIP member type and mode')
    hh=hashlib.sha256();nn=0
    with z.open(info) as f:
     for b in iter(lambda:f.read(1024*1024),b''):hh.update(b);nn+=len(b)
    need(nn==info.file_size,'every member complete and CRC consumed')
    members.append(dict(path=info.filename,bytes=nn,sha256=hh.hexdigest(),CRC=info.CRC,mode=info.external_attr>>16))
   split=json.loads(z.read('split-manifest.json'))
   index=int(row['name'].rsplit('-',1)[1]);part=split['parts'][index-1]
   raw=next(v for v in members if v['path']==part['filename'])
   need(index==part['index'] and raw['bytes']==part['bytes'] and raw['sha256']==part['sha256'],'whole raw chunk, original index and SHA')
   need(split['part_count']==8 and split['complete_reassembly']['bytes']==804087525 and split['complete_reassembly']['sha256']=='1d5db79c7961cdf5572d631c3c306fdeaa035c2177c0042fc11a4875a2e33869','complete original archive declaration')
  final=guard()
  result=dict(status='PASS_COMPLETE_OFFICIAL_PROVIDER_ZIP_AND_ALL_FOUR_MEMBERS',artifact_id=a.artifact_id,path=str(out),bytes=n,sha256=h.hexdigest(),members=members,original_raw_part=part,elapsed_seconds=time.monotonic()-start,resource_before=initial,resource_after=final,resource_samples=samples,Library_saved=False,all_PAX_read=False,native_executed=False,Torch_executed=False)
 except BaseException as e:
  result=dict(status='FAIL_TRANSPORT_DOWNLOAD_OR_MEMBER_READ_PRESERVED',artifact_id=a.artifact_id,error_type=type(e).__name__,partial_bytes=out.stat().st_size if out.exists() else 0,partial_prefix_sha256=h.hexdigest(),elapsed_seconds=time.monotonic()-start,resource_samples=samples,native_executed=False,Torch_executed=False)
  (directory/'report.json').write_bytes(encoded(result));print(json.dumps(result));raise SystemExit(1)
 (directory/'report.json').write_bytes(encoded(result));print(json.dumps({k:result[k] for k in ('status','artifact_id','bytes','sha256','elapsed_seconds')}))
if __name__=='__main__':main()
