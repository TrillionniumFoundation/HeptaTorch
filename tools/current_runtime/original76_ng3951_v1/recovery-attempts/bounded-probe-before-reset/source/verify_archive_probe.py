import sys,json,hashlib,tarfile,lzma,types,resource,time,os,gc,traceback
from pathlib import Path
P=Path(sys.argv[1]);A=Path(sys.argv[2]);O=Path(sys.argv[3]);O.mkdir(parents=True,exist_ok=False)
resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
rr=(P/'recover.py').read_bytes();rm=types.ModuleType('reader');rm.__file__=str(P/'recover.py');exec(compile(rr,str(P/'recover.py'),'exec'),rm.__dict__)
rm.save(O/'probe.executed.py',Path(__file__).read_bytes());rm.save(O/'recover.input.py',rr)
index=json.loads((P/'transport-index.json').read_bytes());evidence={r['path']:rm.read(P/r['path'],r) for r in index['evidence']}
vr=rm.read(P/'verify.py',index['verifier']);rm.save(O/'verify.input.py',vr)
with lzma.LZMAFile(A,'rb') as z,tarfile.open(fileobj=z,mode='r|') as t:
 first=True;members=set()
 for m in t:
  rm.need(m.name not in members and m.isfile() and m.mode==420,'ordinary unique probe member');members.add(m.name)
  raw=t.extractfile(m).read()
  if first:
   rm.need(m.name=='manifest.json' and rm.pin(raw)==rm.MANIFEST,'probe exact manifest');rows=json.loads(raw)['files'];rm.save(O/'manifest.json',raw);by_digest={r['sha256']:r for r in rows};first=False
  else:
   rm.need(m.name.startswith('blobs/') and m.name[6:] in by_digest,'probe closed CAS');row=by_digest[m.name[6:]];rm.need(rm.pin(raw)=={k:row[k] for k in ('bytes','sha256')},'probe whole CAS pin');rm.save(O/m.name,raw)
 rm.need(members=={'manifest.json'}|{'blobs/'+d for d in by_digest},'all probe CAS')
del raw,t,z;gc.collect()
logical={r['path']:r for r in rows};original={r['original_path']:r for r in rows}
def get(name):
 row=logical[name];return rm.read(O/'blobs'/row['sha256'],row)
def orig(name):return get(original[name]['path'])
v=types.ModuleType('verifier');v.__file__=str(P/'verify.py');v.__dict__.update(need=rm.need,pin=rm.pin,enc=rm.enc,save=rm.save,decode_xz=rm.decode_xz);exec(compile(vr,str(P/'verify.py'),'exec'),v.__dict__)
last=[None,0];t=time.monotonic()
def trace(frame,event,arg):
 if frame.f_code.co_filename==v.__file__:
  if event=='call' and frame.f_code.co_name in ('verify','source_proof','terminal_proof','case_proof','exact_function'):
   print(json.dumps({'event':'call','function':frame.f_code.co_name,'name':frame.f_locals.get('name'),'base':frame.f_locals.get('base'),'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'elapsed':time.monotonic()-t}),flush=True)
  if event=='line' and frame.f_code.co_name in ('source_proof','terminal_proof','verify'):
   peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
   if peak-last[1]>8192 or last[0]!=frame.f_code.co_name:
    last[:]=[frame.f_code.co_name,peak];print(json.dumps({'event':'line','function':frame.f_code.co_name,'line':frame.f_lineno,'maxrss_kib':peak,'elapsed':time.monotonic()-t}),flush=True)
 return trace
sys.addaudithook(rm.audit);sys.settrace(trace)
print(json.dumps({'event':'probe_start','address_limit_bytes':256<<20,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'logical_files':len(logical)}),flush=True)
try:
 result=v.verify(get,orig,logical,evidence,O)
except BaseException:
 sys.settrace(None);rm.save(O/'failure.json',rm.enc({'schema':'heptatorch.original76.verifier-memory-probe.v1','error':traceback.format_exc(),'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'original76_qualification':False}));raise
finally:sys.settrace(None)
rm.save(O/'verification.json',rm.enc(result));print(json.dumps({'complete':True,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'proof':rm.pin(rm.enc(result))}),flush=True)
