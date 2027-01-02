#!/usr/bin/env python3
"""Classify complete existing leaf-seed12 wire only; no request replay."""
import hashlib,importlib.util,json,resource,signal,struct,sys,time
from pathlib import Path
D=Path('/home/qq/HeptaTorch-work/precision-leaf-seed12-controls-r68-v1/df393-baseline-v1')
S=Path('/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def content(b):return dict(pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,expected,name):
 b=path.read_bytes();need(pin(b)==expected,'whole fixed original helper')
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m,b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic()
 out=S/'original-seed-wire-readonly-v2';need(not out.exists(),'new readonly output');out.mkdir()
 raw=(D/'result/REPORT.json').read_bytes();need(pin(raw)=={'bytes':820486,'sha256':'455e43f3d5a2afcbaba3bb3b6c14e067406e928ad6038cec481d656e14e4648e'},'whole immutable actual baseline FAIL')
 old=json.loads(raw);need(len(old['cases'])==12,'complete original12 rows')
 ppath=D/'prepared/PROC_EXIT_NATIVE_HELPERS.v2.py';P,praw=load(ppath,{'bytes':43508,'sha256':'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'},'_original_seed_wire_helpers')
 rows=[];originals=[];total=0
 for row in old['cases']:
  case=row['case'];directory=D/'result'/('case-%02d'%case)
  qb=(directory/'requests.frames.bin').read_bytes();rb=(directory/'responses.frames.bin').read_bytes()
  need(content(qb)==row['complete_saved_files']['requests.frames.bin']and content(rb)==row['complete_saved_files']['responses.frames.bin'],'whole original saved three-field frame pins')
  qs=P.frames(qb,b'HTOWNR01');rs=P.frames(rb,b'HTOWNS01');need(len(qs)==len(rs),'complete paired frame population');total+=len(qs)
  refused=[];f64_metadata=[];actual53=[]
  for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
   need(len(q)>=96 and len(r)>=32,'complete native frame minimum');w=struct.unpack_from('<8Q',q,32);status=struct.unpack_from('<Q',r,24)[0]
   if status:
    entry={'frame':i+1,'opcode':w[0],'status':status,'handle':w[1],'request':pin(q),'response':pin(r)}
    if status==7 and w[0]==13:
     need(i+2<len(qs),'complete original metadata fallback context')
     nq=qs[i+1][0];nr=rs[i+1][0];need(len(nq)==96 and struct.unpack_from('<8Q',nq,32)==(147,1,2,w[1],0,0,0,0),'exact adjacent same-handle147 metadata')
     need(len(nr)>=176 and struct.unpack_from('<8s7Q',nr)==(b'HTORSP03',3,1,0,147,0,w[1],len(nr)-64),'whole metadata reply')
     words=struct.unpack('<'+'Q'*((len(nr)-64)//8),nr[64:]);code=words[1]
     entry.update(dtype=code,rank=words[2],requires_grad=words[9],is_input_handle=w[1]==row['input_handle'],is_seed_handle=w[1]==row['seed_handle'],metadata_words=list(words))
     if code==4:
      need(row['spec']['seed_dtype']==4 and w[1]==row['seed_handle']and words[9]==0,'F64 fallback belongs exactly to fixed untracked seed')
      f64_metadata.append(entry)
    refused.append(entry)
   elif w[0]==53:actual53.append(i+1)
  rows.append({'case':case,'original_status':row['status'],'original_finish_ok':row['finish_ok'],'original_observed_stages':len(row['stages']),'original_numeric_differences':sum(len(x['differences'])for x in row['comparisons']),'frames':len(qs),'refusals':refused,'F64_seed_metadata_fallbacks':f64_metadata,'actual_successful53':actual53})
  originals.extend([(directory/'requests.frames.bin',qb),(directory/'responses.frames.bin',rb)])
 for p,b in originals:need(p.read_bytes()==b,'all original wire final unchanged')
 need((D/'result/REPORT.json').read_bytes()==raw and ppath.read_bytes()==praw,'whole report/helper final unchanged')
 r={'schema':'heptatorch.f64-seed.original-wire-readonly.v1','status':'PASS_READONLY_CENSUS_ONLY','original_application_status_unchanged':old['status'],'original_report':pin(raw),'cases':rows,'frames':total,'native_executed':False,'Torch_executed':False,'source_VM_executed':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-wall}
 need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'original readonly bounds')
 (out/'REPORT.json').write_bytes(enc(r));signal.alarm(0)
 print(json.dumps({'status':r['status'],'report':pin(enc(r)),'frames':total,'F64_seed_fallbacks':sum(len(x['F64_seed_metadata_fallbacks'])for x in rows),'refusals':[{k:x[k]for k in ('case','original_observed_stages')}|{'responses':[(y['opcode'],y['status'])for y in x['refusals']]}for x in rows]}),flush=True)
if __name__=='__main__':main()
