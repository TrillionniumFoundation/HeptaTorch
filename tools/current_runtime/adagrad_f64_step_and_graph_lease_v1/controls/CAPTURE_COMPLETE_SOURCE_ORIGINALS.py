import pathlib,json,hashlib,zlib,base64,resource,signal,os,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));t=time.monotonic();c=time.process_time()
D=pathlib.Path("/home/qq/HeptaTorch-work/source-adagrad-f64-step-and-lease-r71-v3")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
out=D/'complete-source-originals.v1.json';assert not out.exists();rows=[]
for rel in ["MATERIALIZATION_REPORT.json","complete113-v1/REPORT.json","complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json","complete113-v1/ENTRY.py","complete113-v1/package/PROFILE.json","complete113-v1/package/source82/tools/current_runtime/source/manifest.json","prepare-process-v1/REQUEST.json","prepare-process-v1/STARTED.json","prepare-process-v1/stdout","prepare-process-v1/stderr","prepare-process-v1/TERMINAL.json","source-gate-process-v1/REQUEST.json","source-gate-process-v1/STARTED.json","source-gate-process-v1/stdout","source-gate-process-v1/stderr","source-gate-process-v1/TERMINAL.json"]:
 p=D/rel;assert p.is_file()and not p.is_symlink();s=p.stat();b=p.read_bytes();ss=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(ss.st_dev,ss.st_ino,ss.st_size,ss.st_mtime_ns,ss.st_ctime_ns);z=zlib.compress(b,9);rows.append(dict(path=rel,original=pin(b),compressed=pin(z),mode=s.st_mode&4095,physical_decimal_strings=[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')],data_base64=base64.b64encode(z).decode()))
raw=(json.dumps(dict(schema='heptatorch.complete-original-zlib-records.v1',files=rows),sort_keys=True,indent=2)+'\n').encode()
with out.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
assert out.read_bytes()==raw
print(json.dumps(dict(status='PASS_SIXTEEN_COMPLETE_SOURCE_RECORDS_CAPTURED_NO_EXECUTION',carrier=pin(raw),CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)),flush=True)
