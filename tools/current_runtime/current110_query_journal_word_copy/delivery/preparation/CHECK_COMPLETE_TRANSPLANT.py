"""Replay every original58 plus three v11 source operations in both full110 directions."""
import hashlib,json,resource,time
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-word-copy-formal-v1')
PACKAGE=Path('/tmp/heptatorch-owner-word-copy-formal-v1/formal-v11/package/runtime/current110_query_journal_word_copy')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic_ns();before=resource.getrusage(resource.RUSAGE_SELF)
 plan_raw=(PACKAGE/'SOURCE_TRANSPLANT.json').read_bytes();plan=json.loads(plan_raw);profile=json.loads((PACKAGE/'PROFILE.json').read_bytes())
 assert plan['final_files']==profile['files'] and len(plan['operations'])==61 and len(plan['final_files'])==110
 current={name:(PACKAGE/name).read_bytes()for name in profile['files']};assert all(pin(current[n])==p for n,p in profile['files'].items())
 original=dict(current);reverse=[]
 for s in reversed(plan['operations']):
  n=s['path'];at=s['offset'];a=s['old_utf8'].encode();b=s['new_utf8'].encode();v=current[n]
  assert type(at)is int and at>=0 and pin(v)==s['after'] and v[at:at+len(b)]==b
  v=v[:at]+a+v[at+len(b):];assert pin(v)==s['before'];current[n]=v;reverse.append(dict(path=n,offset=at,before=s['after'],after=s['before']))
 assert set(current)==set(plan['base_files'])and all(pin(current[n])==p for n,p in plan['base_files'].items())
 base={n:pin(b)for n,b in current.items()};forward=[]
 for s in plan['operations']:
  n=s['path'];at=s['offset'];a=s['old_utf8'].encode();b=s['new_utf8'].encode();v=current[n]
  assert pin(v)==s['before']and v[at:at+len(a)]==a
  v=v[:at]+b+v[at+len(a):];assert pin(v)==s['after'];current[n]=v;forward.append(dict(path=n,offset=at,before=s['before'],after=s['after']))
 assert current==original and all((PACKAGE/n).read_bytes()==b for n,b in current.items())
 assert (PACKAGE/'SOURCE_TRANSPLANT.json').read_bytes()==plan_raw
 after=resource.getrusage(resource.RUSAGE_SELF)
 report=dict(schema='heptatorch.word-copy-v11.all110-transplant-replay.v1',status='PASS_COMPLETE61_FORWARD_AND_REVERSE_ALL110_BYTES',plan=pin(plan_raw),base_files=base,final_files=profile['files'],all61_forward=forward,all61_reverse=reverse,changed_from_base=plan['changed_files'],unchanged_from_base=plan['unchanged_files'],elapsed_ns=time.monotonic_ns()-start,cpu_seconds=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),maxrss_KiB=after.ru_maxrss,native_executed=False,formal_CI_qualification=None)
 out=ROOT/'COMPLETE_TRANSPLANT_REPLAY.json'
 with out.open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],report=pin(enc(report)),cpu_seconds=report['cpu_seconds'],maxrss_KiB=report['maxrss_KiB']),sort_keys=True))
if __name__=='__main__':main()
