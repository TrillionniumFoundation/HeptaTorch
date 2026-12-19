#!/usr/bin/env python3
"""Read every public response against the unchanged, archived platform-word oracle."""
import argparse,hashlib,importlib.util,json,struct,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
ONE=0x3ff0000000000000
NATIVE='0a3eb416dbfff5923261bded1e58eff6bb783eb063bd1207537a10030b15c085'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def body(cases):return b'HTPWCF01'+struct.pack('<3Q',1,len(cases),32+16*len(cases))+b''.join(struct.pack('<2Q',*x) for x in cases)
def owner(b):return b'HTOWNR01'+struct.pack('<Q',len(b))+b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('native','oracle','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(exist_ok=False,parents=True)
 oracle_raw=a.oracle.read_bytes();oracle=json.loads(oracle_raw);assert oracle['status']=='PASS_NATIVE_PUBLIC_POWER_ENCLOSURES'
 s=importlib.util.spec_from_file_location('unchanged_pow192_plan',R/'frozen-pow192/qualify.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 cases=m.plan();assert len(cases)==5713
 valid={x['index']:x for x in oracle['rows']};assert len(valid)==5663
 plan=[]
 for i,(b,n) in enumerate(cases):
  mag=b&0x7fffffffffffffff;ok=(not b>>63 or mag==0) and mag<=ONE and n<=0xffffffff
  if ok:
   r=valid[i];assert (r['beta_word'],r['exponent'])==(b,n);status=0;word=r['platform_pow_word']
  else:assert i not in valid;status=2;word=0
  plan.append(dict(index=i,beta_word=b,exponent=n,status=status,result_word=word))
 (a.output/'plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
 batches=[cases[i:i+256] for i in range(0,len(cases),256)];frames=[body(x) for x in batches]
 empty=body([]);malformed=[b'',b'HTPWCF01',empty[:31],b'BADMAGIC'+empty[8:],empty[:8]+struct.pack('<Q',2)+empty[16:],empty[:-1],empty+b'\0']
 malformed += [b'HTPWCF01'+struct.pack('<3Q',1,c,32) for c in [1,4097,(1<<64)-1,1<<60]]
 extra=(ONE-1,4294967295);expected_extra=next(x['result_word'] for x in plan if (x['beta_word'],x['exponent'])==extra)
 request=b''.join(owner(x) for x in frames+malformed+[empty,body([extra])]);(a.output/'request.bin').write_bytes(request)
 native=a.native.read_bytes();assert pin(native)['sha256']==NATIVE
 started=time.monotonic();proc=subprocess.run([str(a.native)],input=request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
 (a.output/'response.bin').write_bytes(proc.stdout);(a.output/'stderr.bin').write_bytes(proc.stderr)
 report=dict(schema='heptatorch.powcompat.frozen-platform-public.v1',status='RUNNING',oracle=pin(oracle_raw),native=pin(native),cases=len(plan),process=dict(returncode=proc.returncode,both_eof=True,wall_seconds=time.monotonic()-started,stdin=pin(request),stdout=pin(proc.stdout),stderr=pin(proc.stderr)),rows=[],differences=[],optimizer_step_connected=False,fixed_Torch_qualified=False)
 def save():(a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 save()
 try:
  assert proc.returncode==0 and not proc.stderr
  pos=0;responses=[]
  while pos<len(proc.stdout):
   assert proc.stdout[pos:pos+8]==b'HTOWNS01';length=struct.unpack_from('<Q',proc.stdout,pos+8)[0];pos+=16;raw=proc.stdout[pos:pos+length];assert len(raw)==length;responses.append(raw);pos+=length
  assert pos==len(proc.stdout) and len(responses)==len(frames)+len(malformed)+2
  for i,raw in enumerate(responses):
   magic,version,status,count,length=struct.unpack_from('<5Q',raw)
   assert (magic,version,length)==(int.from_bytes(b'HTPWCR01','little'),1,len(raw)) and length==40+32*count
   malformed_case=len(frames)<=i<len(frames)+len(malformed);assert status==(100 if malformed_case else 0)
   if malformed_case:assert count==0
  observed=[]
  for batch,raw in zip(batches,responses):
   assert struct.unpack_from('<Q',raw,24)[0]==len(batch)
   observed.extend(struct.unpack_from('<4Q',raw,40+32*j) for j in range(len(batch)))
  assert len(observed)==len(plan)
  for expected,actual in zip(plan,observed):
   want=(expected['beta_word'],expected['exponent'],expected['status'],expected['result_word'])
   report['rows'].append(dict(**expected,actual_beta_word=actual[0],actual_exponent=actual[1],actual_status=actual[2],actual_result_word=actual[3]))
   if actual!=want:report['differences'].append(dict(index=expected['index'],expected=want,actual=actual))
  assert struct.unpack_from('<Q',responses[-2],24)[0]==0
  assert struct.unpack_from('<4Q',responses[-1],40)==(*extra,0,expected_extra)
  assert a.native.read_bytes()==native and a.oracle.read_bytes()==oracle_raw
  report.update(status='PASS_NATIVE_PUBLIC_FROZEN_PLATFORM_WORDS' if not report['differences'] else 'FAIL_NUMERICAL_DIFFERENCES',accepted=5663,invalid=50,frames=len(responses),malformed_frames_rejected=len(malformed),complete_stream_consumed=True,native_unchanged=True,oracle_unchanged=True,negative_zero_contract='canonical +0, unchanged pow192 beta domain',all_original_mathematical_enclosure_results_preserved=True)
 except BaseException as e:
  report.update(status='FAIL',error_type=type(e).__name__,error=str(e));save();raise
 save();print(json.dumps({k:v for k,v in report.items() if k not in ('rows','differences')},sort_keys=True));print(json.dumps(report['differences'][:10],sort_keys=True));raise SystemExit(int(bool(report['differences'])))
if __name__=='__main__':main()
