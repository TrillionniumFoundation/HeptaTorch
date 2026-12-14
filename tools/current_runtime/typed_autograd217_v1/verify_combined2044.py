#!/usr/bin/env python3
"""Read-only full artifact verification; executes no HIA, ELF, compiler or Torch."""
from pathlib import Path,PurePosixPath
import argparse,tarfile,hashlib,json,gzip,struct,importlib.util,sys

def sha(b):return hashlib.sha256(b).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args();r=a.root
 index=json.loads((r/'combined2044-delivery-index.json').read_bytes());rows=index['files'];seen=[]
 with tarfile.open(r/'combined2044-delivery.tar.xz','r:xz')as tar:
  for i,member in enumerate(tar):
   need(i<len(rows),'no extra archive member');row=rows[i];path=PurePosixPath(member.name)
   need(member.isfile()and not path.is_absolute()and '..'not in path.parts and member.name==row['path'],'safe complete ordered member')
   b=tar.extractfile(member).read();need(len(b)==row['bytes']and sha(b)==row['sha256']and member.mode==row['mode'],'full archived bytes and mode')
   need((r/row['path']).read_bytes()==b,'archive exact to original current file');seen.append(member.name)
 need(seen==[x['path']for x in rows]and len(seen)==index['file_count'],'complete exact archive set')
 d=json.loads((r/'combined2044-native-derivation.json').read_bytes());inverse=d['after']['text']
 for edit in reversed(d['edits']):
  need(inverse.count(edit['after'])==1,'exact original gate inverse');inverse=inverse.replace(edit['after'],edit['before'],1)
 need(inverse==d['before']['text']and len(d['edits'])==4,'only four strict build binding constants changed')
 new=(r/'combined2044-bindings/native/runtime.hepta').read_bytes()
 build=json.loads((r/'combined2044-bindings/native/build.json').read_bytes());elf=(r/'combined2044-bindings/native/heptatorch').read_bytes()
 need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['source_sha256']==sha(new)=='2280f308744eca43f5901f0143dbdd088b1c30b016bd49705a7fbdb2c5a1cf08'and build['functions']==2044 and build['units_planned']==37,'actual own combined build')
 need(sha(elf)==build['native_sha256']=='1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824'and len(elf)==7860224,'exact new combined ELF')
 receipts=[]
 for folder in ['partition-process','cold-process']:
  q=r/'combined2044-bindings'/folder;x=json.loads((q/'runner.json').read_bytes());need(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and not x['forced_cleanup']and not x['cleanup_errors']and not x['running_descendants_after_cleanup'],'build full terminal')
  for stream in ['stdout','stderr']:
   b=(q/('runner.'+stream)).read_bytes();need(len(b)==x[stream+'_bytes']and sha(b)==x[stream+'_sha256'],'build original streams')
  receipts.append(x)
 q=r/'combined2044-native-process-v1';receipt=json.loads((q/'runner.json').read_bytes())
 need(receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']and not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup'],'native complete terminal')
 for stream in ['stdout','stderr']:
  b=(q/('runner.'+stream)).read_bytes();need(len(b)==receipt[stream+'_bytes']and sha(b)==receipt[stream+'_sha256'],'native original streams')
 spec=importlib.util.spec_from_file_location('autograd217_actual_gate_for_pure_decode',r/'native-check-combined2044-v1/qualify.py');gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate;spec.loader.exec_module(gate)
 native,arena,audit,wire,observer=gate.framework();main_report=json.loads((r/'combined2044-native-qualification-v1/report.json').read_bytes());counts={'children':0,'frames':0,'owners':0,'snapshots':0,'owner_unique':0}
 def frames(raw,magic):
  out=[];at=0
  while at<len(raw):
   need(at+16<=len(raw),'whole frame header');m,n=struct.unpack_from('<8sQ',raw,at);need(m==magic and at+16+n<=len(raw),'complete framed body');out.append(raw[at+16:at+16+n]);at+=16+n
  need(at==len(raw),'whole stream EOF');return out
 for dtype in [5,6]:
  for order in ['base-first','view-first']:
   folder=r/'combined2044-native-qualification-v1'/(str(dtype)+'-'+order);case=json.loads((folder/'case-report.json').read_bytes());obs=json.loads((folder/'observations.json').read_bytes());objects=json.loads((folder/'owner-objects.json').read_bytes());events=json.loads((folder/'events.json').read_bytes());transport=json.loads((folder/'transport/transport.json').read_bytes())
   need(case==next(c for c in main_report['cases']if c['dtype']==dtype and c['order']==order)and case['status']=='PASS'and case['child_exit']==transport['exit_code']==0,'same actual successful child report')
   need(transport['executable_sha256']==sha(elf)and transport['responses_before_stdin_eof'],'actual child image and lifetime')
   req=frames((folder/'transport/requests.frames.bin').read_bytes(),b'HTOWNR01');res=frames((folder/'transport/responses.frames.bin').read_bytes(),b'HTOWNS01')
   need(len(req)==len(res)==len(obs['frames'])==transport['frames']==case['frames'],'full native frame census')
   exchanges=[x for x in events if x['kind']=='exchange'];need(len(exchanges)==len(req),'whole ordered events')
   for i,(a,b,row,event)in enumerate(zip(req,res,obs['frames'],exchanges),1):
    status,records=wire.parse(b);need(status==row['expected_status']==row['observed_status']and row['frame']==event['frame']==i,'all original status expectations')
    need(sha(a)==row['request_sha256']==event['request_sha256']and sha(b)==row['response_sha256']==event['response_sha256'],'all raw request/response hashes')
   owners={}
   for digest,x in objects.items():
    z=(folder/x['file']).read_bytes();b=gzip.decompress(z);need(len(z)==x['compressed_bytes']and sha(z)==x['compressed_sha256']and len(b)==x['bytes']and sha(b)==digest==x['sha256'],'whole original compressed Owner');owners[digest]=b
   need(len(obs['owners'])==case['owners']and [dict(x,kind='owner')for x in obs['owners']]==[x for x in events if x['kind']=='owner'],'all actual Owner events')
   for x in obs['owners']:need(x['sha256']in owners and x['length']==len(owners[x['sha256']]),'every entire Owner retained')
   for x in case['snapshots']:
    memory=observer.Memory(owners[x['owner_sha256']]);physical={name:gate.layout(memory,y['node'])for name,y in x['roles'].items()}
    need(physical==x['roles'],'every independent physical byte/word equals actual recorded snapshot')
    need(audit(memory,{name:y['token']for name,y in physical.items()},physical)==x['audit'],'all original eight-table audits reconstruct exactly')
   counts['children']+=1;counts['frames']+=len(req);counts['owners']+=len(obs['owners']);counts['snapshots']+=len(case['snapshots']);counts['owner_unique']+=len(objects)
 need(counts['children']==4 and counts['frames']==118 and counts['owners']==384 and counts['snapshots']==106,'exact final native denominators')
 report={'schema':'heptatorch.typed-autograd217.combined2044-artifact-readback.v1','status':'PASS','archive_members':len(seen),'archive_raw_bytes':sum(x['bytes']for x in rows),'four_gate_binding_constants_inverse':True,'candidate_sha256':sha(new),'native_sha256':sha(elf),'counts':counts,'compiler_executed':False,'HIA_executed':False,'native_executed':False,'Torch_executed':False}
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
