#!/usr/bin/env python3
"""Derive the bounded pure installer without running H or the native builder."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
P=Path('/tmp/heptatorch-page-stack-tool-prepared-v1')
ORIGINAL=Path('/tmp/heptatorch-copy-phase64-probe-chain-prepared-v1/INSTALL_PROBES.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,why):
 if not ok:raise AssertionError(why)
def main():
 old=ORIGINAL.read_bytes();new=old;steps=[]
 need(pin(old)==dict(bytes=11439,sha256='0db93f02e36296c3effcaa295b8490770b6e1ecf754097f372c7304f34b7e815'),'complete prior pure probe installer')
 request=(P/'INSTALL_REQUEST.json').read_bytes();q=json.loads(request);exact=json.loads((P/'ALL_INSTALLED_FILES.json').read_bytes())
 def edit(label,a,b):
  nonlocal new
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  need(new.count(a)==1,'one full installer context '+label);at=new.index(a);z=new[:at]+b+new[at+len(a):]
  steps.append(dict(purpose=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(new),after=pin(z)));new=z
 start=old.index(b'REQUEST_PIN=');stop=old.index(b'\nresource.setrlimit',start)
 header='REQUEST_PIN='+repr(pin(request))+'\nOUTPUT_ROOT='+repr(q['root'])+'\nEXACT_FILES=json.loads('+repr(json.dumps(exact,sort_keys=True,separators=(',',':')))+')'
 edit('complete request, fixed output and exact14-file identities',old[start:stop],header)
 edit('replace only population-specific payload and publication',old[old.index(b'def payload(q):'):],(HERE/'PAGE_STACK_INSTALL_TAIL.py').read_bytes())
 value=new
 for s in reversed(steps):
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode();need(pin(value)==s['after']and value[at:at+len(b)]==b,'whole inverse range')
  value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'whole inverse intermediate')
 need(value==old,'entire prior installer recovered')
 def fns(raw):
  lines=raw.decode().splitlines(keepends=True);return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 a,b=fns(old),fns(new);same=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole']
 need(all(a[n]==b[n]for n in same),'all11 original primitive bodies unchanged')
 inv=dict(schema='r54.page-stack.pure-installer.whole-inverse.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(new),whole_utf8=new.decode()),steps=steps,
  complete_forward_and_reverse_equal=True,unchanged_primitive_bodies={n:pin(a[n])for n in same},resources_unchanged=dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20,outer_seconds=35,nice=19))
 (P/'INSTALL.py').write_bytes(new);(P/'ORIGINAL_INSTALL.py').write_bytes(old);(P/'INSTALL_WHOLE_INVERSE.json').write_bytes(enc(inv))
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',new.decode()],cwd='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1',env={},stdin=request.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,idempotency_key='r54-page-stack-linker-control-install-v1')
 (P/'INSTALL_LAUNCH.json').write_bytes(enc(launch))
 ast.parse(new);compile(new,'INSTALL.py','exec')
 print(json.dumps(dict(status='PREPARED_SOURCE_ONLY',installer=pin(new),launch=pin(enc(launch)),inverse_steps=len(steps),unchanged_helpers=len(same)),sort_keys=True))
if __name__=='__main__':main()
