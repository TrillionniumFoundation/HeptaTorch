import pathlib,json,hashlib,zlib,base64,resource,signal,os,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));cpu=time.process_time();start=time.monotonic()
S=json.loads("[{\"role\":\"adagrad\",\"root\":\"/home/qq/HeptaTorch-work/source-adagrad-f64-dd860-native17-r71-v1\",\"result\":\"actual-native17-v1/result/REPORT.json\",\"terminal\":\"actual-native17-v1/process/TERMINAL.json\",\"request\":\"APPLICATION_REQUEST.v1.json\",\"request_sha\":\"32f3d775e174fd6ff7e4d9f157a1501c1526dbf22c4c065489f24fa5c7879fce\",\"passed_cases\":17,\"completed_cases\":17,\"completed_stages\":153,\"exit_code\":0},{\"role\":\"graph\",\"root\":\"/home/qq/HeptaTorch-work/source-dd860-graph12-strict-v2-r71-v1\",\"result\":\"actual-native12-v1/result/REPORT.json\",\"terminal\":\"actual-native12-v1/process/TERMINAL.json\",\"request\":\"APPLICATION_REQUEST.v1.json\",\"request_sha\":\"59b2a0332c800b5c4ab7c9ffe8185e1a9c91f7fbe73a8a575a20e8f9c8d665d4\",\"passed_cases\":6,\"completed_cases\":12,\"completed_stages\":24,\"exit_code\":1}]")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def ident(s):return tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
def get(p):
 assert p.is_file()and not p.is_symlink();s=p.stat();b=p.read_bytes();assert ident(p.stat())==ident(s);return b,s
records=[];actual=[]
for x in S:
 d=pathlib.Path(x['root']);rb,rs=get(d/x['result']);tb,ts=get(d/x['terminal']);qb,qs=get(d/x['request']);r=json.loads(rb);t=json.loads(tb)
 assert pin(qb)['sha256']==x['request_sha']and t['request']==pin(qb)and t['worker_report']==pin(rb)
 assert t['exit_code']==x['exit_code']and t['stdout_EOF']is True and t['stderr_EOF']is True and t['cleanup_complete']is True and t['retry_count']==0
 assert r['completed_cases']==x['completed_cases']and r['passed_cases']==x['passed_cases']and r['completed_stages']==x['completed_stages']
 for name,b,s,path in [('REPORT.json',rb,rs,d/x['result']),('TERMINAL.json',tb,ts,d/x['terminal'])]:
  z=zlib.compress(b,9);records.append(dict(path=x['role']+'/'+name,original_path=str(path),original=pin(b),compressed=pin(z),mode=s.st_mode&4095,physical_decimal_strings=[str(v)for v in ident(s)],data_base64=base64.b64encode(z).decode()))
 actual.append(dict(role=x['role'],status=r['status'],report=pin(rb),terminal=pin(tb),passed_cases=r['passed_cases'],completed_cases=r['completed_cases'],completed_stages=r['completed_stages'],actual_child_CPU_seconds=t['actual_child_CPU_seconds'],wall_seconds=t['elapsed_seconds'],exit_code=t['exit_code'],both_EOF=True,cleanup_complete=True))
out=pathlib.Path("/home/qq/HeptaTorch-work/source-adagrad-f64-dd860-native17-r71-v1/BOTH_DD860_APPLICATION_CORE_ORIGINALS.v1.json");raw=(json.dumps(dict(schema='heptatorch.complete-original-zlib-records.v1',files=records,actual=actual),sort_keys=True,indent=2)+'\n').encode()
with out.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
assert out.read_bytes()==raw
print(json.dumps(dict(status='PASS_READONLY_DD860_APPLICATION_ORIGINALS_CAPTURE',carrier=pin(raw),actual=actual,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,original_application_reexecuted=False)),flush=True)
