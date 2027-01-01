#!/usr/bin/env python3
"""Bounded exact three-stage audit comparison of the new isolated unit11 repair. No SGD replay."""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w):
 need(p.is_absolute() and p.is_file() and not p.is_symlink(),'regular absolute input');s=p.stat();b=p.read_bytes();need(p.stat()==s and (len(b),pin(b)['sha256'])==w,'entire input pin '+str(p));return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('parent','candidate','vm','case_root','output'):ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 t,c=time.monotonic(),time.process_time();R=dict(schema='heptatorch.lowp-captured-owner-audit-diagnostic.v1',status='FAIL',rows=[],new_SGD_execution=False,native_execution=False,Torch_execution=False,qualification=False,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,VM_steps=20000000,nice=19))
 def emit(name,b):
  p=a.output/name;p.write_bytes(b);need(p.read_bytes()==b,'whole output');return dict(path=name,**pin(b))
 try:
  raw={}
  for role,p,w,n in [('parent',a.parent,(15737580,'9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d'),4525),('candidate',a.candidate,(15740871,'065447fb10aa6aaf24e1cba636c93f443adf361bf3c17dd0d5bc2da054f60b82'),4526)]:
   b=read(p,w);raw[role]=b;m=list(re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',b,re.M));d={z[1].decode():z[0].decode() for z in m};need(len(m)==len(d)==n,'whole function population');R[role]=dict(path=str(p),**pin(b));raw[role+'defs']=d
  vb=read(a.vm,(7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'));vs=importlib.util.spec_from_file_location('fixed_vm',a.vm);V=importlib.util.module_from_spec(vs);vs.loader.exec_module(V)
  report=a.case_root/'REPORT.json';rb=read(report,(150363,'8390af3bf86019ebb8f16f82058099d4dc262e143c5b1059adb8c1738d98725f'));original=json.loads(rb);need(original['case']==3 and original['status']=='FAIL' and original['failure']['message']=='full public Owner audit after retained error state','exact existing failure identity');R['captured_report']=dict(path=str(report),**pin(rb))
  pins={r['path']:r for r in original['files']};providers=original['complete_external_provider_bodies']
  for d in (raw['parentdefs'],raw['candidatedefs']):
   for name,text in providers.items():need(name not in d,'actual external provider');d[name]=text
  stages=['fixture.complete-owner.gz','public92-gradient-assignment.trial-owner.after.gz','first-error.trial-owner.after.gz']
  request=struct.pack('<12Q',3978420459511174216,1,96,1,53,0,0,0,0,0,0,0);invoked=set()
  for stage in stages:
   row=pins[stage];compressed=read(a.case_root/stage,(row['content']['bytes'],row['content']['sha256']));data=gzip.decompress(compressed);need(pin(data)==row['decoded'],'whole recorded snapshot inverse')
   for role in ('parent','candidate'):
    state=bytearray(data);out=bytearray(256);scratch=bytearray(5056);req=bytearray(request);before=[bytes(x)for x in(req,out,state,scratch)];m=V.VM(raw[role+'defs'],maximum_steps=20000000);value=None;error=None
    try:value=m.run('entry',[req,out,state,scratch])
    except Exception as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,'hia_stack',None))
    after=[bytes(x)for x in(req,out,state,scratch)];invoked.update(m.calls);label=stage.removesuffix('.gz')+'.'+role;files=[]
    for name,b in zip(('request','response','trial-owner','scratch'),after):files.append(emit(label+'.'+name+'.after.gz',gzip.compress(b,mtime=0)))
    trace=enc(dict(calls=dict(m.calls),blocks=[[n,b,k]for(n,b),k in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,steps=m.steps,result=value,exception=error));files.append(emit(label+'.trace.json.gz',gzip.compress(trace,mtime=0)))
    need(before[0]==after[0] and before[3]==after[3],'immutable request/scratch');need(error is None,'original HIA complete audit call')
    r=dict(stage=stage,source=role,source_pin=R[role],snapshot=pin(data),result=value,reply=list(struct.unpack_from('<10Q',out)),owner_status=struct.unpack_from('<Q',state)[0],steps=m.steps,full_trace=pin(trace),all_before=[pin(x)for x in before],all_after=[pin(x)for x in after],files=files)
    R['rows'].append(r);print(json.dumps({k:r[k]for k in ('stage','source','result','reply','owner_status','steps')}),flush=True)
  need(len(R['rows'])==6,'all three captured stages under both complete fixed full sources')
  need([r['owner_status']for r in R['rows']]==[0,0,9,0,9,0],'original actual failure and candidate repair at both post-binding stages')
  for row in R['rows']:
   need(row['reply'][4]==53 and row['reply'][3]==row['owner_status'] and row['reply'][5]==row['owner_status'],'complete public53 error/status binding')
   if row['source']=='candidate':need(row['reply'][6]==1 and row['all_before'][2]==row['all_after'][2],'candidate complete audit succeeds with entire Owner unchanged')
  closure={n:raw['candidatedefs'].get(n,raw['parentdefs'].get(n))for n in sorted(invoked)};need(all(closure.values()),'complete invoked source closure');R['closure']=emit('COMPLETE_ACTUAL_AUDIT_CLOSURE.json',enc(closure))
  need(a.parent.read_bytes()==raw['parent'] and a.candidate.read_bytes()==raw['candidate'] and a.vm.read_bytes()==vb and report.read_bytes()==rb,'full final inputs reread')
  for stage in stages:
   row=pins[stage];read(a.case_root/stage,(row['content']['bytes'],row['content']['sha256']))
  R['status']='PASS_ISOLATED_PUBLIC53_THREE_CAPTURED_STAGES_AND_ORIGINAL_REFUSALS_ONLY'
 except BaseException as e:R['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  R.update(CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)
  if R['status'].startswith('PASS')and(R['CPU_seconds']>90 or R['wall_seconds']>120):R['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
  emit('REPORT.json',enc(R));print(json.dumps(dict(status=R['status'],CPU=R['CPU_seconds'],wall=R['wall_seconds'],failure=R.get('failure'))),flush=True)
 return 0 if R['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
