#!/usr/bin/env python3
"""Reexecute the complete public AD diagnostic from all original raw frames."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,struct,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(package,actual,output,expected):
 D=module(package/'run.py','complete_original_public_ad_diagnostic')
 W=D.W;D.source()
 before={str(p):dict(**pin(p.read_bytes()),mode=p.stat().st_mode&511)for p in actual.rglob('*')if p.is_file()}
 need(not any(p.is_symlink()for p in actual.rglob('*')),'no actual symlinks')
 raw=(actual/'report.json').read_bytes();need(pin(raw)==expected,'whole actual diagnostic report')
 report=json.loads(raw);cases=json.loads((package/'cases.json').read_bytes())['cases']
 need(len(cases)==report['cases']==len(report['rows'])==36,'all original36 declared public reshape cases')
 need({p.name for p in actual.iterdir()}=={'report.json'}|{'case-%03d'%c['index']for c in cases},'complete actual directory population')
 output.mkdir(parents=True,exist_ok=False)
 class Replay(D.Session):
  def __init__(self,binary,folder):
   self.out=Path(folder);self.out.mkdir(parents=True,exist_ok=False);old=actual/self.out.name
   need({p.name for p in old.iterdir()}=={'result.json','frames.json','transport.json','stdout-after-eof.bin','stderr.bin','responses.frames.bin','requests.frames.bin'},'complete per-case raw directory')
   self.original=json.loads((old/'result.json').read_bytes())
   self.expected_rows=json.loads((old/'frames.json').read_bytes())
   self.terminal=json.loads((old/'transport.json').read_bytes())
   self.rq=(old/'requests.frames.bin').read_bytes();self.rp=(old/'responses.frames.bin').read_bytes()
   need(pin(self.rq)==self.terminal['requests']and pin(self.rp)==self.terminal['responses'],'complete request and response pins')
   need(pin((old/'stderr.bin').read_bytes())==self.terminal['stderr']and self.terminal['stderr']['bytes']==0,'whole empty child stderr')
   need(pin((old/'stdout-after-eof.bin').read_bytes())==self.terminal['stdout_after_final_response']and self.terminal['stdout_after_final_response']['bytes']==0,'whole empty child trailing stdout')
   need(self.terminal['exit_code']==0 and self.terminal['stdin_closed_normally']and self.terminal['stdout_EOF']and self.terminal['stderr_EOF'],'original child terminal and EOF')
   need(self.terminal['only_public_protocol_used']and not self.terminal['process_memory_accessed'],'ordinary public protocol scope')
   self.a=self.b=0;self.rows=[];self.identities={};self.snapshots=0;self.finished=False;self.identity=self.terminal['native'];self.p=types.SimpleNamespace(pid=self.terminal['pid'])
  def issue(self,body,opcodes):
   i=len(self.rows);need(i<len(self.expected_rows),'original response available')
   row=self.expected_rows[i];request=b'HTOWNR01'+struct.pack('<Q',len(body))+body
   expected_request=self.rq[self.a:self.a+row['request']['bytes']]
   response=self.rp[self.b:self.b+row['response']['bytes']]
   need(request==expected_request and pin(request)==row['request'],'byte-exact original generated public request')
   need(pin(response)==row['response'],'byte-exact complete original public response')
   need(row['frame']==i+1 and row['pid']==self.p.pid and row['opcodes']==opcodes,'original PID and exact command sequence')
   need(len(response)>=16,'complete response envelope')
   magic,length=struct.unpack_from('<8sQ',response);need(magic==b'HTOWNS01'and length==len(response)-16 and 32<=length<=W.MIB,'original bounded complete public response')
   self.a+=len(expected_request);self.b+=len(response)
   decoded=D.decode_response(response[16:])
   generated=dict(frame=i+1,pid=self.p.pid,opcodes=opcodes,request=pin(request),response=pin(response))
   if decoded['status']or any(r['error']for r in decoded['rows']):
    generated['decoded_refusal']=decoded;need(generated==row,'whole original public refusal');self.rows.append(generated);raise D.Refusal(generated)
   parsed=W.parse(response[16:]);need([r['opcode']for r in parsed]==opcodes and generated==row,'whole original successful public response')
   self.rows.append(generated);return parsed
  def finish(self):
   need(not self.finished,'one replay completion')
   need(self.a==len(self.rq)and self.b==len(self.rp),'both complete raw streams consumed')
   need(self.rows==self.expected_rows and len(self.rows)==self.terminal['frames'],'all original frames consumed')
   self.finished=True;return self.terminal
 D.Session=Replay
 rows=[]
 for case,want in zip(cases,report['rows']):
  need(want['case']==case,'whole original mathematical case')
  got=D.observe(Path('/ordinary-public-replay-no-execution'),output/('case-%03d'%case['index']),case)
  need(got==want,'complete original observations, refusals, cleanup, gradients and metadata')
  rows.append(got)
 need(sum(r['frames']for r in rows)==report['frames']and sum(r['snapshots']for r in rows)==report['snapshots'],'whole frame and snapshot census')
 for path,want in before.items():
  p=Path(path);need(pin(p.read_bytes())=={k:want[k]for k in('bytes','sha256')}and p.stat().st_mode&511==want['mode'],'all original bytes/modes unchanged')
 need(set(before)=={str(p)for p in actual.rglob('*')if p.is_file()},'complete original inventory unchanged')
 D.source()
 result=dict(status='PASS_COMPLETE_RAW_PUBLIC_RESHAPE36_REPLAY',cases=36,frames=report['frames'],snapshots=report['snapshots'],actual_diagnostic_counts=report['counts'],actual_report=pin(raw),raw_files=len(before),all_original_results_byte_semantically_equal=True,all_generated_requests_byte_identical=True,all_responses_pid_exit_eof_verified=True,native_executed=False,Torch_executed=False,fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
 (output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('package','actual','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--report-bytes',type=int,required=True);p.add_argument('--report-sha256',required=True);a=p.parse_args()
 run(a.package,a.actual,a.output,dict(bytes=a.report_bytes,sha256=a.report_sha256))
