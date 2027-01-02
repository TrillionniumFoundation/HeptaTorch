import base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
Q=Path('/home/qq/HeptaTorch-work/precision-5af9-graph12-strict-r71-v1')
O=Q/'actual-native12-core-custody-v1'
FILES=['actual-native12-v1/result/REPORT.json','actual-native12-v1/process/TERMINAL.json','actual-native12-v1/process/REQUEST.json','actual-native12-v1/process/stdout.original.log','actual-native12-v1/process/stderr.original.log']
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time();O.mkdir(exist_ok=False);rows=[]
for n in FILES:
 p=Q/n;s=p.stat();need(not p.is_symlink(),'regular complete original');b=p.read_bytes();need(p.stat()==s and len(b)==s.st_size,'complete stable original');need(len(b)<=8388608,'bounded original')
 z=zlib.compress(b,9);d=zlib.decompressobj();v=d.decompress(z);need(d.eof and not d.unused_data and not d.unconsumed_tail and v==b,'complete inverse and EOF')
 rows.append(dict(path=str(p),relative=n,content=pin(b),physical_decimal_strings=[str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns),str(s.st_mode)],compressed=pin(z),data_base64=base64.b64encode(z).decode()))
for r in rows:need(pin(Path(r['path']).read_bytes())==r['content'],'all original bytes unchanged')
v=dict(schema='heptatorch.5af9.graph12.actual-core-exact-byte-carrier.v1',status='PASS_COMPLETE_ORIGINAL_CORE_LOSSLESS_INVERSE',files=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,worker=15,AS=268435456,nice=19),new_native_or_Torch_or_VM_execution=False)
need(v['CPU_seconds']<=10 and v['wall_seconds']<=15,'original preparation limits');raw=enc(v);need(len(raw)<=1048576,'bounded small carrier')
with(O/'CORE_CARRIER.json').open('xb')as f:need(f.write(raw)==len(raw),'whole new carrier')
need((O/'CORE_CARRIER.json').read_bytes()==raw,'whole carrier readback');print(json.dumps(dict(status=v['status'],carrier=pin(raw),path=str(O/'CORE_CARRIER.json'),originals=[dict(path=r['relative'],content=r['content'])for r in rows],CPU_seconds=v['CPU_seconds'],wall_seconds=v['wall_seconds'])),flush=True)
