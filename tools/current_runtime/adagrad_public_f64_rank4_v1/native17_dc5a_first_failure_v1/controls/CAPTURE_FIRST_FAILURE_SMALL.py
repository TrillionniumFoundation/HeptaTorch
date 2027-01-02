import pathlib,json,hashlib,zlib,base64,resource,signal,os,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));t=time.monotonic();c=time.process_time()
D=pathlib.Path("/home/qq/HeptaTorch-work/source-adagrad-f64-native17-r71-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
out=D/'first-failure-small-originals.v1.json';assert not out.exists();rows=[]
for rel in ['actual-native17-v1/result/REPORT.json','actual-native17-v1/process/TERMINAL.json','actual-native17-v1/result/case-16.RESULT.json']:
 p=D/rel;assert p.is_file()and not p.is_symlink();s=p.stat();b=p.read_bytes();ss=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(ss.st_dev,ss.st_ino,ss.st_size,ss.st_mtime_ns,ss.st_ctime_ns);z=zlib.compress(b,9);rows.append(dict(path=rel,original=pin(b),compressed=pin(z),data_base64=base64.b64encode(z).decode()))
raw=(json.dumps(dict(schema='heptatorch.complete-original-zlib-records.v1',files=rows),sort_keys=True,indent=2)+'\n').encode()
with out.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
assert out.read_bytes()==raw
print(json.dumps(dict(status='PASS_THREE_ORIGINAL_RECORDS_CAPTURED_NO_EXECUTION',carrier=pin(raw),CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t)),flush=True)
