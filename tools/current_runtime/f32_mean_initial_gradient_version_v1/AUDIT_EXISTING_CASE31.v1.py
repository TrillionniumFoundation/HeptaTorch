#!/usr/bin/env python3
"""Read complete original lawful case31; no runtime, VM, Torch or request replay."""
import base64,hashlib,json,os,resource,signal,struct,sys,time,types
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
Q=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-sum-boundary-v1')
RAW=Path('/tmp/heptatorch-sum36-recovered-prefix-v1/complete-members/executions/native-layout-v1/result/case-31')
B7=Path('/tmp/heptatorch-owner-mean-d5-recovery-v1/restored-composition/restored/source-recovery-v2/result')
PINS={
 'PLAN36.json':(310911,'aad249f3ef0cd6ad14e36ff4c61ef90cc56e3209a9b12e83342ad57eb5a83dfe'),
 'reference-layout-v1/REPORT.json':(126907,'a05bff930e5ee12f56d183086db9e0f3cdf34e447d9626c4bd75c172bcc69caa'),
 'native-layout-v1/REPORT.json':(819393,'b0516fd55d9c928f9f6a2d21058eeecec986d2e61aae30622082d17fc8131982')}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete new write')
 need(p.read_bytes()==b,'complete output readback')
def physical(p):
 s=p.lstat();return {k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def read(p):
 need(p.is_file()and not p.is_symlink(),'regular original input');v=physical(p);b=p.read_bytes();need(v==physical(p),'physical identity stable');return b,dict(path=str(p),content=pin(b),physical_decimal_strings=v)
def diff(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,actual=a,expected=b,reason='type')]
 if isinstance(a,dict):
  need(a.keys()==b.keys(),'same complete field population')
  return[d for k in a for d in diff(a[k],b[k],path+'.'+k)]
 if isinstance(a,list):
  need(len(a)==len(b),'same population')
  return[d for i,(x,y)in enumerate(zip(a,b))for d in diff(x,y,path+'['+str(i)+']')]
 return []if a==b else[dict(path=path,actual=a,expected=b)]
def frames(b,magic):
 at=0;rows=[]
 while at<len(b):
  need(at+16<=len(b)and b[at:at+8]==magic,'complete frame envelope')
  n=struct.unpack_from('<Q',b,at+8)[0];need(at+16+n<=len(b),'complete frame body')
  rows.append((b[at:at+16+n],b[at+16:at+16+n]));at+=16+n
 need(at==len(b),'exact frame EOF');return rows
def main():
 t=time.monotonic();c=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
 os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
 def expired(*a):raise TimeoutError('15 second read-only bound')
 signal.signal(signal.SIGALRM,expired);signal.alarm(15)
 out=ROOT/'existing-case31-audit-v1';out.mkdir(exist_ok=False)
 objects={};inputs=[]
 for name,(size,sha)in PINS.items():
  raw,binding=read(Q/name);need(len(raw)==size and pin(raw)['sha256']==sha,'whole original pin');inputs.append(binding);objects[name]=json.loads(raw)
 case=lambda o:next(x for x in o['cases']if x['case']==31)
 spec=case(objects['PLAN36.json']);reference=case(objects['reference-layout-v1/REPORT.json']);actual=case(objects['native-layout-v1/REPORT.json'])
 need(spec==reference['spec']==actual['spec'],'same exact lawful input')
 need(diff(actual['stages'],reference['stages'])==[dict(path='$[2].base_gradient.version',actual=1,expected=0)],'only original first-gradient version difference')
 need(actual['status']=='FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'and actual['finish_ok']is True,'original failure retained')
 files={}
 for name,want in actual['complete_saved_files'].items():
  raw,binding=read(RAW/name);need(pin(raw)==want,'whole original stream pin '+name);files[name]=raw;inputs.append(binding)
 qs=frames(files['requests.frames.bin'],b'HTOWNR01');rs=frames(files['responses.frames.bin'],b'HTOWNS01')
 js=[json.loads(line)for line in files['frames.jsonl'].splitlines()]
 need(len(qs)==len(rs)==len(js)==98,'original complete98 frame population')
 operations=[]
 for i,((fullq,q),(fullr,r),j)in enumerate(zip(qs,rs,js),1):
  need(j['frame']==i and j['status']==0,'original frame number/status')
  need(j['request']=={k:pin(fullq)[k]for k in ('bytes','sha256')}and j['response']=={k:pin(fullr)[k]for k in ('bytes','sha256')},'complete JSONL/raw frame join')
  need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'original request header')
  count=struct.unpack_from('<Q',q,8)[0];need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'original response header');at=32
  for k in range(count):
   need(32+64*(k+1)<=len(q)and at+32<=len(r),'whole command and reply')
   words=struct.unpack_from('<8Q',q,32+64*k);op,status,value,size=struct.unpack_from('<4Q',r,at);at+=32
   need(op==words[0]and status==0 and at+size<=len(r),'associated successful response')
   payload=r[at:at+size];at+=size
   if op in(20,53,57,58):operations.append(dict(frame=i,words=list(words),status=status,value=value,payload=pin(payload)))
  need(at==len(r),'whole reply EOF')
 need([r['frame']for r in operations if r['words'][0]==53]==[26,58,98],'three original public53')
 need([r['frame']for r in operations if r['words'][0]==20]==[29]and[r['frame']for r in operations if r['words'][0]in(57,58)]==[63],'actual mean/backward association')
 transport=json.loads(files['transport.json']);need(transport['clean_eof']is True and transport['exit_code']==0 and transport['process_stopped']is True and not transport['cleanup_errors'],'original normal lifecycle')
 need(files['stderr.bin']==files['stdout-after-responses.bin']==b'','original stream EOF')
 observation=dict(schema='heptatorch.mean.original-case31-observation.v1',input=spec,reference_case=reference,original_native_case=actual,
  original_complete_reports=[x for x in inputs if x['path'].startswith(str(Q))],
  observations_are_not_new_execution=True,original_failure_not_reclassified=True)
 put(out/'COMPLETE_ORIGINAL_CASE31.json',enc(observation))
 put(out/'COMPLETE_ORIGINAL_CASE31_STREAMS.json',enc(dict(schema='heptatorch.complete-original-streams-base64.v1',
  files={name:dict(pin=pin(raw),base64=base64.b64encode(raw).decode())for name,raw in files.items()})))
 # A fresh physical source manifest, independent from historical identity.
 eraw,eb=read(B7/'ENTRY.py');need(pin(eraw)['sha256']=='2dbe70674afcc66b9380728a090c598bb4a444adcba5fecfb974b799d5d05ec1','fixed restored b7 ENTRY')
 E=types.ModuleType('_fixed_b7');E.__file__=str(B7/'ENTRY.py');exec(compile(eraw,E.__file__,'exec'),E.__dict__)
 source=E.load(B7/'package');E.recheck(source)
 entries=[dict(path=name,content=pin(raw),physical_decimal_strings=dict(zip(('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'),map(str,source['versions'][name]))))for name,raw in sorted(source['data'].items())]
 need(len(entries)==113,'complete original source113')
 put(out/'B7_NEW_PHYSICAL_MANIFEST.json',enc(dict(schema='heptatorch.b7-restored-physical-source113.v1',package=str(B7/'package'),ENTRY=eb,files=entries,old_physical_identity_inherited=False,HIA_VM_native_Torch_executed=False)))
 for b in inputs:need(physical(Path(b['path']))==b['physical_decimal_strings'],'all original inputs stable after audit')
 report=dict(schema='heptatorch.mean.original-case31-readonly-audit.v1',status='PASS_COMPLETE_ORIGINAL98_READBACK',inputs=inputs,
  source_manifest=pin((out/'B7_NEW_PHYSICAL_MANIFEST.json').read_bytes()),frames=98,actual_operations=operations,
  sole_observed_difference=dict(path='$.base_gradient.version',actual=1,expected=0),
  all_other_complete_stage_fields_equal=True,original_native_failure_preserved=True,
  HIA_VM_native_Torch_executed=False,request_replay=False,limits=dict(CPU=10,wall=15,AS=256<<20),
  CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original read-only bounds')
 put(out/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:report[k]for k in('status','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
