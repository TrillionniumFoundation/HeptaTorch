import concurrent.futures,subprocess,traceback
import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib
P=pathlib.Path;resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
q=json.loads("".join(sys.argv[1:]));root=P(q["root"]);code=root/"controls-v1";started=time.monotonic();out=root/"portable-reader-v1";package=root/"portable-package-v1";assert not out.exists()and not package.exists();out.mkdir();package.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)==ident(e);return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p,pin(b))==b;return dict(path=str(p),**pin(b))

put(out/"RUN_PACKAGE_READER.py",sys.orig_argv[5].encode())
put(out/"INPUTS.json","".join(sys.argv[1:]).encode())
records=[];result=None;failure=None;status="FAIL_PORTABLE_PACKAGE_READER";returncode=1
def one(item):
 name,e=item;p=P(name)
 assert not p.is_absolute()and str(p)==name and ".."not in p.parts
 b=e["whole_utf8"].encode()if"whole_utf8"in e else read(e["source"],e)
 assert pin(b)==ident(e)
 return dict(member=name,**put(package/p,b))
try:
 assert len(q["files"])==125
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  futures=[pool.submit(one,item)for item in sorted(q["files"].items())]
  records=[f.result()for f in futures]
 assert len(records)==125
 command=["/usr/bin/python3","-I","-S","-B",str(package/"READ_PACKAGE.py")]
 execution=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=max(1,55-(time.monotonic()-started)),check=False)
 stdout=put(out/"stdout.txt",execution.stdout);stderr=put(out/"stderr.txt",execution.stderr)
 assert execution.returncode==0
 result=json.loads(execution.stdout)
 assert result["status"]=="PASS_COMPLETE_PORTABLE_PARENT110_AND_RECORDED_SOURCE"
 assert result["original_members"]==110 and result["source_index"]["sha256"]=="ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"
 assert result["source_reexecuted"]is False and result["native_executed"]is False
 status="PASS_PORTABLE_PACKAGE_READER";returncode=0
except BaseException as ex:
 failure=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
R=dict(status=status,elapsed_seconds=time.monotonic()-started,profile=dict(wall_alarm_seconds=60,cpu_limit_seconds=60,address_space_limit_bytes=2147483648,kind="bounded archive materialization and verification only; not a SOURCE or native gate"),files=records,reader_result=result,failure=failure,source_executed=False,compiler_executed=False,native_executed=False)
if"execution"in globals():R["reader_process"]=dict(command=command,exit_code=execution.returncode,stdout=stdout,stderr=stderr)
rp=put(out/"REPORT.json",R)
print(json.dumps(dict(status=status,report=rp,elapsed_seconds=R["elapsed_seconds"],files=len(records),failure=failure),sort_keys=True),flush=True)
raise SystemExit(returncode)
