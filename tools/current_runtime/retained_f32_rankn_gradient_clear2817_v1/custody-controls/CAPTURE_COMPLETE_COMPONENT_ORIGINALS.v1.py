import base64,gzip,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
G=Path('/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/gradient-clear-v1')
O=G/'component-custody-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.stat();return[str(x)for x in(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
cpu=time.process_time();wall=time.monotonic();O.mkdir(parents=True,exist_ok=False)
paths=[]
for d in ('component-case02-v1','component-case02-v2'):
 fs=sorted((G/d).iterdir());assert 1<=len(fs)<=32
 for p in fs:assert p.is_file()and not p.is_symlink();paths.append((str(p.relative_to(G)),p))
q=G/'case02-first438-capture-v1/result/case-02'
for n in ('before-grad-clear.owner.gz','after-grad-clear.owner.gz','before-grad-clear.CENSUS.json','after-grad-clear.CENSUS.json','ORIGINAL_EXACT_REQUEST_PREFIX.frames.bin'):paths.append(('capture-inputs/'+n,q/n))
paths.append(('original-interpreter/ORIGINAL_SOURCE_VM.py',Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/diagnostic-inputs-v1/ORIGINAL_SOURCE_VM.py')))
assert len(paths)==len(set(n for n,p in paths))<=70
rows=[];total=0
for n,p in paths:
 assert p.is_file()and not p.is_symlink();ph=phys(p);b=p.read_bytes();assert phys(p)==ph and len(b)<=8*1024*1024
 total+=len(b);assert total<=32*1024*1024
 rows.append(dict(path=n,original_path=str(p),content=pin(b),physical_decimal_strings=ph,data_base64=base64.b64encode(b).decode()))
r=json.loads((G/'component-case02-v2/REPORT.json').read_bytes())
for k,rk in [('complete_source_closure','complete_source_closure_raw'),('complete_trace','complete_trace_raw'),('complete_original_resolver_trace','complete_original_resolver_trace_raw')]:
 b=Path(r[k]['path']).read_bytes();assert pin(b)==r[k]['content']and pin(gzip.decompress(b))==r[rk]
assert pin(paths[-1][1].read_bytes())['sha256']=='35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'
packet=enc(dict(schema='heptatorch.retained-gradient-clear.complete-component-originals.v1',scope='All files from both original VM result directories, exact actual capture Owner/census/request inputs, unchanged original interpreter; complete native940/capture I/O is separate.',original_count=len(rows),original_bytes=total,originals=rows))
compressed=zlib.compress(packet,6);assert zlib.decompress(compressed)==packet
decoded=json.loads(zlib.decompress(compressed))
for row in decoded['originals']:
 b=base64.b64decode(row['data_base64'],validate=True);p=Path(row['original_path'])
 assert pin(b)==row['content']and b==p.read_bytes()and phys(p)==row['physical_decimal_strings']
put(O/'COMPLETE_COMPONENT_ORIGINALS.json.zlib',compressed)
parts=[]
for i,off in enumerate(range(0,len(compressed),65536)):
 b=compressed[off:off+65536];raw=enc(dict(schema='heptatorch.original-component-zlib-part.v1',part=i,offset=off,content=pin(b),data_base64=base64.b64encode(b).decode()))
 p=O/'parts'/('part-%03d.json'%i);put(p,raw);parts.append(dict(path=str(p),part=i,offset=off,decoded=pin(b),carrier=pin(raw)))
assert b''.join(base64.b64decode(json.loads(Path(x['path']).read_bytes())['data_base64'],validate=True)for x in parts)==compressed
used=time.process_time()-cpu;elapsed=time.monotonic()-wall;assert used<=30 and elapsed<=45
report=dict(status='PASS_COMPLETE_COMPONENT_ORIGINALS_TRANSPORT',CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=30,wall_seconds=45,AS_bytes=268435456,nice=19),original_count=len(rows),original_bytes=total,packet=pin(packet),compressed=pin(compressed),parts=parts,all_raw_bytes_and_physical_bindings_equal=True,complete_gzip_CRC_and_decoded_trace_source_closure_pins_equal=True,native_executed=False,Torch_executed=False,source_VM_executed=False,original_v1_FAIL_preserved=True)
put(O/'REPORT.json',enc(report));print(json.dumps({k:v for k,v in report.items()if k!='parts'}),flush=True)
