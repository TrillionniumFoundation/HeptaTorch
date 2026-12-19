#!/usr/bin/env python3
"""Replay every boundary assertion from complete saved frames without a process."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event=='import' and args and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('pure reader cannot import Torch')
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
  AUDIT['process_attempts']+=1;raise RuntimeError('pure reader cannot execute a process')
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,struct
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('package','native','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);inputs={}
 def admit(p,want=None):
  p=p.resolve();assert p.is_file() and not p.is_symlink();b=p.read_bytes();actual=pin(b)
  if want is not None:assert actual==want,(p,actual,want)
  inputs[str(p)]=actual;return b
 report=json.loads(admit(a.native/'report.json'));assert report['status']=='PASS' and report['passed']==report['cases']==88 and report['failed']==0
 for p,want in report['inputs'].items():admit(Path(p),want)
 admit(Path(__file__))
 spec=importlib.util.spec_from_file_location('complete_boundary_observer',a.package/'qualify.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 original_module=C.module;plan=json.loads(admit(a.package/'plan.json'))
 def replay_module(path,name):
  B=original_module(path,name);original_load=B.load_wire
  def load_wire():
   W=original_load()
   class Replay(W.Session):
    def __init__(self,binary,out):
     self.out=Path(out);self.terminal=json.loads(admit(self.out/'transport.json'))
     self.identity=self.terminal['native'];self.binary=Path(binary).resolve()
     assert self.identity==report['inputs'][str(self.binary)] and self.terminal['exit_code']==0
     assert self.terminal['stdin_closed_normally'] and self.terminal['stdout_EOF'] and self.terminal['stderr_EOF']
     assert admit(self.out/'stderr.bin',self.terminal['stderr'])==b'' and admit(self.out/'stdout-after-eof.bin',self.terminal['stdout_after_final_response'])==b''
     self.requests_raw=admit(self.out/'requests.frames.bin',self.terminal['requests'])
     self.responses_raw=admit(self.out/'responses.frames.bin',self.terminal['responses'])
     self.ledger=json.loads(admit(self.out/'frames.json'));self.q_at=self.p_at=0
     self.rows=[];self.identities={};self.snapshots=0;self.finished=False
    def issue(self,body,opcodes):
     request=b'HTOWNR01'+struct.pack('<Q',len(body))+body
     actual=self.requests_raw[self.q_at:self.q_at+len(request)];assert actual==request,'exact next complete public request'
     self.q_at+=len(request);assert self.p_at+16<=len(self.responses_raw)
     magic,size=struct.unpack_from('<8sQ',self.responses_raw,self.p_at)
     assert magic==b'HTOWNS01' and 32<=size<=W.MIB
     whole=self.responses_raw[self.p_at:self.p_at+16+size];assert len(whole)==16+size;self.p_at+=16+size
     rows=W.parse(whole[16:]);assert [x['opcode'] for x in rows]==opcodes
     index=len(self.rows);assert index<len(self.ledger)
     expected=dict(frame=index+1,pid=self.terminal['pid'],opcodes=opcodes,request=pin(request),response=pin(whole))
     assert self.ledger[index]==expected,'complete exact frame ledger';self.rows.append(expected);return rows
    def finish(self):
     assert not self.finished and self.q_at==len(self.requests_raw) and self.p_at==len(self.responses_raw)
     assert len(self.rows)==len(self.ledger)==self.terminal['frames'];self.finished=True;return self.terminal
   W.Session=Replay;return W
  B.load_wire=load_wire;return B
 C.module=replay_module;rows=[]
 candidate_path=Path(__file__).with_name('candidate.json').resolve()
 candidate_raw=admit(candidate_path,report['inputs'][str(candidate_path)]);candidate=json.loads(candidate_raw)
 assert candidate['native_binding_pending'] is False and candidate['source']==report['source'] and candidate['native']==report['native']
 binary=next(Path(p) for p,v in report['inputs'].items() if v==candidate['native'])
 for i,(declared,original) in enumerate(zip(plan['cases'],report['rows'],strict=True)):
  folder=a.native/f'{i:03d}';assert json.loads(admit(folder/'report.json'))==original and original['spec']==declared
  replayed=C.case(binary,folder,declared);assert replayed==original,'every complete recorded boundary observation and assertion reproduced'
  rows.append(dict(index=i,kind=declared['kind'],status='PASS',frames=replayed['frames'],snapshots=replayed['snapshots']))
 for p,want in inputs.items():assert pin(Path(p).read_bytes())==want
 assert AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 result=dict(schema='heptatorch.scalar66.f32-boundary-pure-replay.v1',status='PASS_ALL_COMPLETE_NATIVE_BOUNDARY_ASSERTIONS_REPLAYED',cases=len(rows),frames=sum(r['frames'] for r in rows),snapshots=sum(r['snapshots'] for r in rows),rows=rows,inputs=inputs,all_inputs_unchanged=True,audit=AUDIT,fixed_Torch_numeric_comparison=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 assert result['frames']==report['frames']==8976 and result['snapshots']==report['snapshots']==3064
 (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('status','cases','frames','snapshots','audit')}),flush=True)
if __name__=='__main__':main()
