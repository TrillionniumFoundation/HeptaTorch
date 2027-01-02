import pathlib,json,zlib,base64,hashlib,os,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
R=pathlib.Path('/home/qq/HeptaTorch-work/source-adagrad-f64-on2817-r71-v1');O=R/'originals-carrier-v1';O.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
paths=['MATERIALIZATION_REPORT.json','complete113-v1/REPORT.json','complete113-v1/PATCH.json','complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json','complete113-v1/ENTRY.py','complete113-v1/package/PROFILE.json','complete113-v1/package/source82/tools/current_runtime/source/manifest.json']
for d in ('prepare-process-v1','source-gate-process-v1'):
 paths.extend(d+'/'+n for n in('REQUEST.json','STARTED.json','stdout','stderr','TERMINAL.json'))
rows=[]
for name in paths:
 p=R/name;assert p.is_file()and not p.is_symlink();s=physical(p);b=p.read_bytes();assert s==physical(p);z=zlib.compress(b,9);d=zlib.decompressobj();v=d.decompress(z,len(b)+1);assert d.eof and not d.unconsumed_tail and not d.unused_data and v+d.flush()==b
 rows.append(dict(path=name,original=pin(b),original_physical_decimal_strings=s,encoding='zlib+base64',compressed=pin(z),data_base64=base64.b64encode(z).decode()))
payload=dict(schema='heptatorch.adagrad-on2817.complete-source-originals-carrier.v1',files=rows,source_root=str(R),originals_unchanged=True,no_original_program_executed=True)
raw=(json.dumps(payload,sort_keys=True,indent=2)+'\n').encode();dest=O/'COMPLETE_ORIGINALS_CARRIER.json'
with dest.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert dest.read_bytes()==raw
for row in rows:assert physical(R/row['path'])==row['original_physical_decimal_strings']and pin((R/row['path']).read_bytes())==row['original']
rep=dict(status='PASS_COMPLETE_SOURCE_ORIGINALS_LOSSLESS_CAPTURE',carrier=pin(raw),files=[{k:v for k,v in x.items()if k!='data_base64'}for x in rows],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,no_member_program_executed=True)
assert rep['CPU_seconds']<=60 and rep['wall_seconds']<=90
rb=(json.dumps(rep,sort_keys=True,indent=2)+'\n').encode()
with(O/'REPORT.json').open('xb')as f:f.write(rb)
print(json.dumps(dict(status=rep['status'],carrier=rep['carrier'],report=pin(rb),files=len(rows),CPU_seconds=rep['CPU_seconds'],wall_seconds=rep['wall_seconds'])),flush=True)
