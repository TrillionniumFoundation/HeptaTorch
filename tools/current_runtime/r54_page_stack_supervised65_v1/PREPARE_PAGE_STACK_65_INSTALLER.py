#!/usr/bin/env python3
"""Freeze an exact pure installer for the actual linker-bound original65."""
import ast,base64,hashlib,json,zlib
from pathlib import Path
W=Path(__file__).resolve().parent
P=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
OLD=Path('/tmp/heptatorch-page-stack-tool-prepared-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def object_inverse(before,after,schema):
 a=json.loads(before);b=json.loads(after);edits=[]
 def walk(x,y,path):
  if type(x)is dict and type(y)is dict:
   for k in sorted(set(x)|set(y)):
    if k not in x:edits.append(dict(path=path+[k],before_present=False,after_present=True,after=y[k]))
    elif k not in y:edits.append(dict(path=path+[k],before_present=True,before=x[k],after_present=False))
    else:walk(x[k],y[k],path+[k])
  elif type(x)is list and type(y)is list and len(x)==len(y):
   for i,(xx,yy)in enumerate(zip(x,y)):walk(xx,yy,path+[i])
  elif type(x)!=type(y)or x!=y:edits.append(dict(path=path,before_present=True,before=x,after_present=True,after=y))
 walk(a,b,[])
 def apply(v,reverse):
  v=json.loads(enc(v))
  for e in reversed(edits)if reverse else edits:
   pre,post=('after','before')if reverse else('before','after');t=v
   for k in e['path'][:-1]:t=t[k]
   k=e['path'][-1];present=(0<=k<len(t))if isinstance(t,list)else k in t
   need(present==e[pre+'_present']and(not present or t[k]==e[pre]),'full declared JSON leaf before')
   if e[post+'_present']:t[k]=e[post]
   else:del t[k]
  return v
 need(enc(a)==before and enc(b)==after and enc(apply(a,False))==after and enc(apply(b,True))==before,'whole JSON data forward and reverse')
 return dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,whole_forward_equal=True,whole_inverse_equal=True)
def main():
 names=json.loads((P/'INSTALL_FILES.json').read_bytes());files={n:(P/n).read_bytes()for n in names};need(len(files)==13,'exact13 install inputs')
 exact={n:dict(**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for n,b in files.items()}
 raw=enc(dict(schema='r54.page-stack.supervised65-exact-controls.v1',files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in files.items()}));compressed=zlib.compress(raw,9)
 need(zlib.decompress(compressed)==raw and len(raw)<16<<20 and len(compressed)<1<<20,'entire bounded payload roundtrip')
 q=dict(schema='r54.page-stack.supervised65-create-only-installation.v1',root=H+'/r54-page-stack-supervised65-controls-v1',package=dict(compressed=pin(compressed),decoded=pin(raw),data_base64=base64.b64encode(compressed).decode()),resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19))
 qr=enc(q);old=(OLD/'INSTALL.py').read_bytes();new=old;steps=[]
 def edit(label,a,b):
  nonlocal new
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  need(new.count(a)==1 and a!=b,'one complete installer replacement');at=new.index(a);changed=new[:at]+b+new[at+len(a):]
  steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(new),after=pin(changed)));new=changed
 start=old.index(b'REQUEST_PIN=');end=old.index(b'\nresource.setrlimit',start)
 header='REQUEST_PIN='+repr(pin(qr))+'\nOUTPUT_ROOT='+repr(q['root'])+'\nEXACT_FILES=json.loads('+repr(json.dumps(exact,sort_keys=True,separators=(',',':')))+')'
 edit('fixed actual-bound13 control payload',old[start:end],header)
 edit('full original65 and actual53-output authority checks',old[old.index(b'def payload(q):'):],(W/'PAGE_STACK_65_INSTALL_TAIL.py').read_bytes())
 v=new
 for e in reversed(steps):
  at,a,b=e['offset'],e['removed'].encode(),e['inserted'].encode();need(pin(v)==e['after']and v[at:at+len(b)]==b,'complete inverse range');v=v[:at]+a+v[at+len(b):];need(pin(v)==e['before'],'whole inverse intermediate')
 need(v==old,'entire original pure installer restored')
 def functions(b):
  lines=b.splitlines(keepends=True);return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
 a,b=functions(old),functions(new);same=['alarm','need','pin','enc','read','put','tree','finish_watch','allowed_path','audit','inverse_whole'];need(all(a[n]==b[n]for n in same),'all11 original helper bodies')
 inv=dict(schema='r54.page-stack.actual65-installer.whole-inverse.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),steps=steps,unchanged_helpers={n:pin(a[n])for n in same},whole_forward_equal=True,whole_inverse_equal=True)
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',new.decode()],cwd=H,env={},stdin=qr.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,idempotency_key='r54-page-stack-supervised65-controls-install-v1')
 for name,b in{'INSTALL.py':new,'ORIGINAL_INSTALL.py':old,'INSTALL_WHOLE_INVERSE.json':enc(inv),'INSTALL_REQUEST.json':qr,'INSTALL_LAUNCH.json':enc(launch),'ALL_INSTALLED_FILES.json':enc(exact)}.items():(P/name).write_bytes(b)
 for kind in('REQUEST','LAUNCH'):
  inv=object_inverse((P/('ORIGINAL_'+kind+'.ready.json')).read_bytes(),(P/(kind+'.ready.json')).read_bytes(),'r54.page-stack.actual65-'+kind.lower()+'-whole-data-inverse.v1')
  (P/(kind+'_WHOLE_INVERSE.json')).write_bytes(enc(inv))
 ast.parse(new);compile(new,'INSTALL.py','exec')
 print(json.dumps(dict(files=len(files),input_bytes=sum(map(len,files.values())),payload=pin(raw),installer=pin(new),launch=pin(enc(launch)),request=pin(qr),installer_inverse_steps=2,unchanged_helpers=11),sort_keys=True))
if __name__=='__main__':main()
