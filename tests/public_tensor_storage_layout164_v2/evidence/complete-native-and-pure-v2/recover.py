#!/usr/bin/env python3
"""Restore every complete Storage164 original and verify all public stdio records."""
import argparse,gzip,hashlib,io,json,pathlib,struct,tarfile,zlib
ARCHIVE={'bytes':348050,'sha256':'a11b8b7a47b4dfaa4f2844c380ba39d3645e7a7015d2859e689a4f70307546a9'}
TAR={'bytes':6983680,'sha256':'2f057ffb9a06d7b847f1e99412cdf7f1a286b4a3a10dc01619665ca8746c7d30'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def frames(b,magic):
 at=0;n=0
 while at<len(b):
  need(at+16<=len(b)and b[at:at+8]==magic,'complete public envelope')
  size=struct.unpack_from('<Q',b,at+8)[0];need(32<=size<=1048576 and at+16+size<=len(b),'complete bounded public payload')
  at+=16+size;n+=1
 need(at==len(b),'all public bytes consumed');return n
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--archive',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);a=a.parse_args()
 b=a.archive.read_bytes();need(pin(b)==ARCHIVE,'entire compressed archive identity')
 d=zlib.decompressobj(31);whole=d.decompress(b)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(whole)==TAR,'complete gzip CRC/EOF/raw tar identity')
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);data={};modes={}
 with tarfile.open(fileobj=io.BytesIO(whole),mode='r:')as t:
  members=t.getmembers();need(len(members)==1178,'every original tar member')
  for m in members:
   p=pathlib.PurePosixPath(m.name)
   need(m.isfile()and not p.is_absolute()and '..'not in p.parts and m.name==p.as_posix()and m.name not in data,'ordinary unique contained member')
   raw=t.extractfile(m).read();need(len(raw)==m.size,'entire tar member');data[m.name]=raw;modes[m.name]=m.mode
  manifest=json.loads(data['archive-manifest.json']);records=manifest['files']
  need(set(data)==set(records)|{'archive-manifest.json'}and len(records)==1177,'complete original member census')
  for name,want in records.items():need(pin(data[name])=={k:want[k]for k in ('bytes','sha256')}and modes[name]==want['mode'],'whole original member bytes/mode')
 n=json.loads(data['native-v2/report.json']);p=json.loads(data['pure-v2/report.json'])
 need(n['rows']==p['rows']and n['status']==p['status']=='PASS','every original native/pure result equal')
 need(n['native']==p['native']=={'bytes':12996608,'sha256':'b795bfe99ec44a177824dddde1f26b9a8974e79d1c9c16c852bd35e546781bbf'},'actual image identity')
 need(n['source']==p['source']=={'bytes':11127891,'sha256':'0329583049dda01ce51c3778cb8efd3bae4f070b6add88a62316b72471e252a7'},'actual source identity')
 need(n['cases']==p['cases']==n['passed']==p['passed']==164 and n['failed']==p['failed']==0,'all164 original cases')
 need(n['frames']==p['frames']==9094 and n['checks']==p['checks']==25164,'original full frame/check census')
 total=0
 for row in n['rows']:
  prefix='native-v2/case-%03d/'%row['index'];receipt=json.loads(data[prefix+'transport.json'])
  need(json.loads(data[prefix+'result.json'])==row and receipt==row['process'],'whole original per-case result and terminal')
  need(receipt['started']and receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup'],'actual complete terminal')
  need(receipt['public_stdio_only']and receipt['raw_memory_access']is False and receipt['actual_executable']==n['native'],'original process scope and ELF')
  for name,want in receipt['streams'].items():need(pin(data[prefix+name])==want,'every complete public process stream')
  need(not data[prefix+'stderr.bin']and not data[prefix+'stdout.tail.bin'],'empty complete final streams')
  f=frames(data[prefix+'requests.frames.bin'],b'HTOWNR01');g=frames(data[prefix+'responses.frames.bin'],b'HTOWNS01')
  need(f==g==row['frames']==receipt['frames'],'complete request/response census')
  birth=data[prefix+'birth.proc-stat.bin'];parts=birth[birth.rfind(b')')+2:].split()
  need(pin(birth)==receipt['birth']and int(birth.split(b' ',1)[0])==receipt['pid']and int(parts[1])==receipt['parent_pid']and int(parts[19])==receipt['start_ticks'],'original child birth identity');total+=f
 need(total==9094,'all9094 original public exchanges')
 for name,raw in data.items():
  q=out/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:f.write(raw)
  q.chmod(modes[name]);need(q.read_bytes()==raw,'complete restored member reread')
 result={'status':'PASS_COMPLETE_STORAGE164_INDEPENDENT_READBACK','archive':ARCHIVE,'tar':TAR,'members':1178,'files':1177,'cases':164,'passed':164,'failed':0,'frames':total,'checks':25164,'native_report':pin(data['native-v2/report.json']),'pure_report':pin(data['pure-v2/report.json']),'all_member_sha_and_modes_equal':True,'all_native_and_pure_results_equal':True,'every_original_process_and_stream_checked':True,'native_executed':False,'Torch_executed':False,'original14_qualified':False,'Owner_qualified':False}
 (out/'independent-readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
