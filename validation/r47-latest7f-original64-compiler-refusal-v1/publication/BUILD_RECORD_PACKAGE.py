"""Build and verify a compact immutable failed-cold record package; no compiler or native execution."""
import ast,concurrent.futures,hashlib,json,os,pathlib,resource,signal,stat,subprocess,sys,time
P=pathlib.Path
signal.alarm(120)
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
ROOT=P("/home/qq/HeptaTorch-work/r47-latest7f-public-bridge-original64-numeric-v1");OUT=ROOT/"publication-v1";PKG=OUT/"package"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert a.st_nlink==1 and all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
raw=read(sys.argv[1],{"bytes":69778,"sha256":"1e2cc52bf25b568f15ffdca9e007a635287b8abdcfaabe8f743bb26729a6e409"});q=json.loads(raw);assert not OUT.exists()
ast.parse(q["verifier_utf8"]);compile(q["verifier_utf8"],"VERIFY_RECORDS.py","exec")
idx=json.loads(q["record_index_utf8"]);assert idx["files_count"]==len(idx["files"])==75
revision=ROOT/"PACKAGING_MATERIALIZER_REVISION.json";put(revision,q["materializer_revision_utf8"].encode())
OUT.mkdir();PKG.mkdir()
def copy(e):
 b=read(e["original_path"],e);assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha"]
 p=PKG/e["path"];assert PKG in p.parents and ".."not in P(e["path"]).parts
 x=put(p,b);return dict(path=e["path"],**{k:x[k]for k in("bytes","sha256")},git_blob_sha=e["git_blob_sha"],original_path=e["original_path"])
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=list(pool.map(copy,idx["files"]))
for name,key in(("RECORDS_INDEX.json","record_index_utf8"),("VERIFY_RECORDS.py","verifier_utf8"),("README.md","readme_utf8")):
 b=q[key].encode();x=put(PKG/name,b);rows.append(dict(path=name,bytes=x["bytes"],sha256=x["sha256"],git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),original_path=None))
rows.sort(key=lambda x:x["path"]);manifest=put(PKG/"PACKAGE_FILES.json",enc(dict(schema="r47.latest7f.failed-cold.package-files.v1",files=rows,file_count=len(rows),total_bytes=sum(x["bytes"]for x in rows),original_native_result="FAIL",record_verification_only=True)))
command=["/usr/bin/python3","-I","-S","-B",str(PKG/"VERIFY_RECORDS.py")];env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
rq=put(OUT/"CLI_REQUEST.json",enc(dict(command=command,cwd=str(PKG),env=env,stdin=None,timeout_seconds=30,limiter="inherited POSIX memory and CPU bounds; no cgroup qualification",compiler_executed=False,native_executed=False)))
t=time.monotonic();r=subprocess.run(command,cwd=PKG,env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
so=put(OUT/"CLI.stdout.log",r.stdout);se=put(OUT/"CLI.stderr.log",r.stderr)
ar=put(OUT/"CLI_ACTUAL.json",enc(dict(schema="r47.latest7f.failed-cold.record-package.actual.v1",request=rq,exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout=so,stderr=se,output_complete=True,compiler_executed=False,native_executed=False)))
assert r.returncode==0 and not r.stderr
for e in rows:read(PKG/e["path"],e)
report=put(OUT/"REPORT.json",enc(dict(status="PASS_COMPLETE_FAILED_COLD_PACKAGE_AND_RECORD_ONLY_CLI",package=str(PKG),manifest=manifest,files=len(rows)+1,original_data_files=75,original_cold_result="FAIL",cli_actual=ar,compiler_executed=False,native_executed=False)))
h=put(OUT/"HANDOFF.json",enc(dict(status="PASS_COMPLETE_FAILED_COLD_PACKAGE_AND_RECORD_ONLY_CLI",report=report,manifest=manifest,cli_actual=ar)))
print(json.dumps(dict(handoff=h,report=report,cli_actual=ar),sort_keys=True),flush=True)
