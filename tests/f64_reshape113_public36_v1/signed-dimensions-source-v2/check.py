#!/usr/bin/env python3
"""Encode signed64 dimensions without changing the36 cases, reference or refusals."""
import argparse,ast,hashlib,importlib.util,json,shutil,stat,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert not a.output.exists()
 old=(HERE/'basis-run.py').read_bytes();new=(HERE/'native/run.py').read_bytes();d=json.loads((HERE/'whole-inverse.json').read_bytes())
 assert pin(old)==d['before']and pin(new)==d['after']and len(d['edits'])==1
 x=old
 for e in d['edits']:assert x.count(e['before'].encode())==e['count'];x=x.replace(e['before'].encode(),e['after'].encode())
 assert x==new
 for e in reversed(d['edits']):assert x.count(e['after'].encode())==e['count'];x=x.replace(e['after'].encode(),e['before'].encode())
 assert x==old
 oldlock=json.loads((HERE/'basis-source-lock.json').read_bytes());newlock=json.loads((HERE/'native/source-lock.json').read_bytes())
 assert newlock==dict(oldlock,files=[dict(r,**pin(new))if r['path']=='run.py'else r for r in oldlock['files']])
 m=load(HERE/'native/run.py','signed_dimension_actual_native_source');m.source()
 fn=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)and n.name=='reshape_command');env=dict(W=m.W)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'<whole-old-reshape-command>','exec'),env);prior=env['reshape_command']
 positive=[]
 for value in[-(1<<63),-2,-1,0,1,2,(1<<63)-1,(1<<63),(1<<64)-1]:
  command=m.reshape_command(19,[value]);words=struct.unpack('<5Q',command[2].data);expect=value+(1<<64)if value<0 else value
  assert words==(1,expect,0,0,0)and command[:2]==(113,19)and command[3:]==(40,0,0,0,0)
  if value>=0:assert prior(19,[value])[2].data==command[2].data
  positive.append(dict(value=value,wire=list(words)))
 rejected=[]
 for value in[-(1<<63)-1,1<<64,1<<65]:
  for f in(prior,m.reshape_command):
   try:f(19,[value])
   except struct.error:pass
   else:raise AssertionError('out-of-range dimension silently wrapped')
  rejected.append(value)
 for target in[[],[2,3],[0,-1],[-1,-1],[1,1,1,1]]:assert len(m.reshape_command(19,target)[2].data)==40
 for payload in[b'',m.W.Q([1,1,0,0]),m.W.Q([5,1,1,1,1])]:assert m.reshape_command(19,[999],declared_size=32,reserved=1,payload=payload)[2].data==payload
 a.output.mkdir(parents=True);report=dict(status='PASS_COMPLETE_SIGNED64_WIRE_SOURCE_ONLY',whole_inverse=True,complete_source_gate=True,encoding=positive,old_out_of_range_refusals=rejected,only_run_and_its_lock_row_changed=True,cases=36,native_executed=False,Torch_executed=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');(a.output/'report.json').chmod(0o644)
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
