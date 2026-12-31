"""Recover every binding report byte, then run the exact derived original checker."""
from pathlib import Path
import base64,hashlib,json,os,resource,subprocess,sys,time,zlib
R=Path(__file__).resolve().parent;A=R/'actual-binding'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
before=json.loads((A/'H_COMPRESSED_BEFORE.raw.json').read_bytes())
assert before==json.loads((A/'H_COMPRESSED_AFTER.raw.json').read_bytes())
printed=json.loads(json.loads((A/'H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
chunks=[];offset=0
for p in sorted(A.glob('H_PAGE_*.raw.json')):
 j=json.loads(p.read_bytes());b=base64.b64decode(j['data_base64'],validate=True)
 assert j['path']==before['path']and j['version']==before['version']and j['size']==before['size']and j['offset']==offset and j['chunk_sha256']==pin(b)['sha256']
 offset+=len(b);assert j['next_offset']==offset and j['eof']==(offset==before['size']);chunks.append(b)
assert len(chunks)==2
zb=b''.join(chunks);assert len(zb)==offset==before['size']and pin(zb)=={k:printed['compressed'][k]for k in ['bytes','sha256']}
d=zlib.decompressobj();rb=d.decompress(zb,1347658)
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(rb)=={k:printed['report'][k]for k in ['bytes','sha256']}
info=json.loads((A/'H_REPORT_AFTER.raw.json').read_bytes());assert info['path']==printed['report']['path']and info['size']==len(rb)and info['sha256']==pin(rb)['sha256']
put(A/'REPORT.json.zlib',zb);put(A/'REPORT.json',rb)
decode=dict(schema='heptatorch.source147.v13.complete-binding-report-inverse.v1',status='PASS_ENTIRE_REPORT_FIXED_VERSION_AND_ORIGINAL_DECODE_BOUND',pages=len(chunks),report=pin(rb),compressed=pin(zb),complete_metadata_before_after_equal=True,original_decode_bound=1347658)
put(A/'COMPLETE_REPORT_INVERSE.json',enc(decode))
checker=R/'VERIFY_ACTUAL_BINDING.v13.py';body=checker.read_bytes()
assert pin(body)==dict(bytes=5285,sha256='de351b1be219e1907c3123e0c851821bfb393e52459c3691f1512d71480c8d51')
launcher="import resource,signal,runpy;resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30);runpy.run_path("+repr(str(checker))+",run_name='__main__')"
args=[sys.executable,'-I','-S','-B','-c',launcher];started=time.monotonic_ns();old=resource.getrusage(resource.RUSAGE_CHILDREN)
try:
 p=subprocess.run(args,capture_output=True,timeout=35);out,err=p.stdout,p.stderr;exit_code=p.returncode;timed_out=False
except subprocess.TimeoutExpired as e:
 out=e.stdout or b'';err=e.stderr or b'';exit_code=None;timed_out=True
new=resource.getrusage(resource.RUSAGE_CHILDREN)
result=dict(schema='heptatorch.source147.v13.complete-binding-checker-process.v1',args=args,checker=pin(body),resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=268435456),elapsed_ns=time.monotonic_ns()-started,exit_code=exit_code,timed_out=timed_out,stdout=dict(pin(out),whole_hex=out.hex(),whole_utf8=out.decode()),stderr=dict(pin(err),whole_hex=err.hex(),whole_utf8=err.decode()),child_user_seconds=new.ru_utime-old.ru_utime,child_system_seconds=new.ru_stime-old.ru_stime,children_maxrss_before_kib=old.ru_maxrss,children_maxrss_after_kib=new.ru_maxrss)
put(A/'CHECKER_PROCESS.json',enc(result));print(json.dumps(dict(exit_code=exit_code,timed_out=timed_out,elapsed_ns=result['elapsed_ns'],stdout=out.decode(),stderr=err.decode())),flush=True)
assert exit_code==0 and not timed_out
