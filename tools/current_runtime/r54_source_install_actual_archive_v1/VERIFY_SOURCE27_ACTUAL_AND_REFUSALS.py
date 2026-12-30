"""Verify the whole actual original installer and run explicit altered local refusals."""
import copy
import hashlib
import json
from pathlib import Path
import sys

BASE=Path('/workspace/scratch/d5c0a953b5f8/sgd-alias-recovery-v1')
ROOT=Path('/tmp/heptatorch-unified-source27-install-actual-v1')
OLD=Path('/tmp/heptatorch-unified-alias-recovery-actual-v1')
PINS={
 'checker':{'bytes':6951,'sha256':'f1c84102d7ffc4332c6ab1c102cc484a8ae7b8166f1e4da1f68e710c3a2caca8'},
 'binder':{'bytes':22094,'sha256':'c9c5b6c22559f1ec954bb6e7c2982c0a98ade06377e8629bea5f7171e79f9933'},
 'report':{'bytes':4407956,'sha256':'25def3a7a517545218c827ec0da516488db5a45386758dee2d70d821ceb1fd4f'},
 'handoff':{'bytes':2233,'sha256':'dd97a47cc6935867600bfd78a908b66317bdeea06535b1f986a1d7a96d8393e2'},
 'source':{'bytes':639,'sha256':'3c55d62d5de44e3109f7c2e261f63d000cbf6e00569e0844954c9fc49787541e'},
 'launch':{'bytes':949870,'sha256':'306b4dcc9c390c0f87f5cb6e79796b72d5d066bd5757bf9a6574778efe55580c'},
}

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load_module(path,expected,name):
 b=path.read_bytes();assert pin(b)==expected
 n={'__name__':name};exec(compile(b,str(path),'exec'),n);return n

def main():
 C=load_module(BASE/'VERIFY_ORIGINAL_INSTALLER_ACTUAL.py',PINS['checker'],'unchanged_complete_installation_checker')
 B=load_module(BASE/'BIND_ORIGINAL_INSTALLER_AFTER_RECOVERY.py',PINS['binder'],'unchanged_recovery_binder_helpers_only')
 parse,encoded,verify=C['parse'],C['encoded'],C['verify']
 packet=(OLD/'inputs/original_request.json').read_bytes()
 prepared=(OLD/'ORIGINAL_INSTALLER_LOCAL_CHECK.json').read_bytes()
 recovery=(OLD/'inputs/report.json').read_bytes()
 rr=(ROOT/'REPORT.json').read_bytes();hh=(ROOT/'HANDOFF.json').read_bytes();ss=(ROOT/'SOURCE_EXECUTION_ARGS.json').read_bytes()
 launch_raw=(ROOT/'ORIGINAL_INSTALLER_RETRY_EXECUTION_ARGS.json').read_bytes()
 for name,b in [('report',rr),('handoff',hh),('source',ss),('launch',launch_raw)]:assert pin(b)==PINS[name]
 actual=verify(packet,prepared,recovery,rr,hh,ss)
 q=parse(packet)['request'];h=parse(hh)
 stdout=(json.dumps(dict(status=actual['status'].replace('PASS_COMPLETE_ORIGINAL1833_INSTALLATION_REPORT_AND27_OUTPUTS_ONLY','PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY'),stage=q['stage'],report=h['report'],handoff=dict(path=q['audit']+'/HANDOFF.json',**pin(hh)),complete_files=27,full_SOURCE_admission=None),sort_keys=True)+'\n').encode()
 assert len(stdout)==789
 process_raw={k:(ROOT/(k+'.raw.json')).read_bytes()for k in('H_START','H_STATUS','H_STREAMS')}
 process={k:parse(b)for k,b in process_raw.items()}
 terminal=B['verify_terminal'](process['H_START'],process['H_STATUS'],process['H_STREAMS'],parse(launch_raw),'1a2c889cd7e-49c7-26fcb',stdout)
 refusals=[]
 def rejects(name,f,contains):
  error=None
  try:f()
  except ValueError as e:error=str(e)
  assert error is not None and contains in error,(name,error)
  refusals.append(dict(name=name,rejected=True,error=error,altered_local_fixture_only=True))
 def report_case(name,change,contains):
  r=parse(rr);change(r);bad=encoded(r);altered_h=parse(hh);altered_h['report'].update(pin(bad))
  rejects(name,lambda:verify(packet,prepared,recovery,bad,encoded(altered_h),ss),contains)
 report_case('one-after-read-omitted',lambda r:r['runtime_input_readback'].pop(),'all five predecode')
 def swap(r):
  a=r['runtime_input_readback'];a[0],a[1]=a[1],a[0]
 report_case('two-whole-reads-swapped',swap,'complete exact actual ordered input row')
 report_case('unsafe-integer-converted-to-float',lambda r:r['runtime_input_readback'][0]['version'].__setitem__('st_mtime_ns',float(r['runtime_input_readback'][0]['version']['st_mtime_ns'])),'all five lossless actual integer versions')
 def consistent_change(r):
  p=r['runtime_input_readback'][0]['input']['path']
  for x in r['runtime_input_readback']:
   if x['input']['path']==p:x['version']['st_mtime_ns']+=1
 report_case('consistent-but-not-recovered-input-version',consistent_change,'every original input version unchanged after exact recovery')
 report_case('one-complete-source-inverse-omitted',lambda r:r['whole_inverse_checks'].pop(),'every complete deterministic original proof field')
 report_case('one-output-omitted',lambda r:r['output_rows'].pop(next(iter(r['output_rows']))),'all27 full output rows')
 altered_h=parse(hh);altered_h['manifest']['sha256']='0'*64
 rejects('wrong-whole-manifest-in-handoff',lambda:verify(packet,prepared,recovery,rr,encoded(altered_h),ss),'complete actual handoff')
 altered_s=parse(ss);altered_s['timeout_seconds']=421
 rejects('increased-SOURCE-budget',lambda:verify(packet,prepared,recovery,rr,hh,encoded(altered_s)),'entire original639-byte SOURCE launch')
 for label,key,value,contains in [('timeout','timed_out',True,'no timeout'),('unknown-terminal','state','running','known successful terminal')]:
  status=copy.deepcopy(process['H_STATUS']);status[key]=value
  rejects(label,lambda status=status:B['verify_terminal'](process['H_START'],status,process['H_STREAMS'],parse(launch_raw),'1a2c889cd7e-49c7-26fcb',stdout),contains)
 bad_streams=copy.deepcopy(process['H_STREAMS']);bad_streams['stdout']['eof']=False
 rejects('partial-process-output',lambda:B['verify_terminal'](process['H_START'],process['H_STATUS'],bad_streams,parse(launch_raw),'1a2c889cd7e-49c7-26fcb',stdout),'complete stream starts at zero and ends at EOF')
 proof=dict(schema='r54.unified.original-source27-installation.complete-actual-and-refusals.v1',status='PASS_COMPLETE_ACTUAL_ORIGINAL_INSTALLATION_AND11_LOCAL_REFUSALS',actual_review=actual,actual_process=terminal,process_raw_pins={k:pin(b)for k,b in process_raw.items()},exact_launch=pin(launch_raw),unchanged_checker=PINS['checker'],unchanged_terminal_helper_source=PINS['binder'],local_refusals=refusals,original_SOURCE_launch=pin(ss),SOURCE_executed=False,full_SOURCE_admission=None)
 assert len(refusals)==11
 out=encoded(proof);p=ROOT/'COMPLETE_ACTUAL_REVIEW.json'
 with p.open('xb')as f:f.write(out)
 print(encoded(dict(path=str(p),**pin(out),git_sha=hashlib.sha1(b'blob '+str(len(out)).encode()+b'\0'+out).hexdigest(),status=proof['status'])).decode(),end='')

if __name__=='__main__':main()
