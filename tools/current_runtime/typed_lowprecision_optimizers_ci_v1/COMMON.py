"""Common complete immutable input binding for one composed-alpha native CI."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
PREFIX="tools/current_runtime/typed_lowprecision_optimizers_ci_v1"
PARENT="tools/current_runtime/composed_public_optimizers_v1"
V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
FIXED=json.loads('{"ORIGINAL_NATIVE65.py":{"bytes":12237,"sha256":"5d1967172db62dc50eda3fb0dbec7565f393c11734a1c0c171e463563947f95e","git_blob_sha":"85d3cd9af5cd5e7f4d3333621ef7bde341b69b44"},"ORIGINAL_LOCAL_MACHINE64.py":{"bytes":15926,"sha256":"c14a781dc19ddacc9d9b53cc2ec5d265bc527b25462e0d9a13a453ae0201eba0","git_blob_sha":"f4b0def821892284993e469a71dbb7549621a7ec"},"ORIGINAL_MACHINE64_CONTROLLER.py":{"bytes":43046,"sha256":"c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345","git_blob_sha":"e1944f4ffac91f8810a6c046970d35d1e90c7e80"},"ORIGINAL_SUPERVISED65.py":{"bytes":21943,"sha256":"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8","git_blob_sha":"ce47470da498b565d44cd0177114805f4a83595c"},"CHECK_COMPLETE_ORIGINAL_HEADER.py":{"bytes":24974,"sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c","git_blob_sha":"56b59b4aaa0bbc167b6998d806a7c34cfc51c344"},"ENTRY.py":{"bytes":11421,"sha256":"a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73","git_blob_sha":"7d806762b1ba857dfdc68079af8de226df82290c"},"PROFILE.json":{"bytes":36380,"sha256":"b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34","git_blob_sha":"784e08d88141733f4f8504c821bcf7936c5b05a8"},"SOURCE_CAPSULE_INDEX.json":{"bytes":37541,"sha256":"1897b12c557195479162124d361fa460e33fde790acfa88ccfdeeba094607626","git_blob_sha":"abbe7a82d271d627fe420c57a9da7958661ceff3"},"RESTORE_CURRENT_SOURCE.py":{"bytes":6033,"sha256":"f12b88134af8deb1bac7aed4f805e8a5b127b3468d8c28ab881f1c2a7462f323","git_blob_sha":"424c0f18fc9ca656d7cc75c0083e68ea8e82bafc"}}')
SOURCE={"bytes":16105630,"sha256":"d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395"}
PROFILE={"bytes":36380,"sha256":"b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34"}
COUNTS={"blocks":45024,"functions":4633,"instructions":213059,"units_planned":64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return{k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(x):raise ValueError("nonfinite JSON")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def same(a,b,m):need(enc(a)==enc(b),m)
def clean(p):
 p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary complete path");return p
def version(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,expected=None,watch=True,cap=67108864):
 p=clean(p)
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 with os.fdopen(fd,"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size<=cap,"bounded ordinary single-link input")
  b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","whole input EOF")
  need(version(s)==version(os.fstat(f.fileno()))==version(p.lstat()),"same input through complete EOF")
 h=pin(b)
 if expected:
  for k in("bytes","sha256","git_blob_sha"):
   if k in expected:need(h[k]==expected[k],"whole fixed input "+k+" "+str(p))
 row={"path":str(p),**h,"physical":version(s)}
 if watch:
  if str(p)in WATCH:same(WATCH[str(p)],row,"one complete actual input identity")
  WATCH[str(p)]=row
 return b,row
def put(p,b,mode=0o644):
 if not isinstance(b,bytes):b=enc(b)
 p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only file");f.flush();os.fsync(f.fileno())
 p.chmod(mode);q,r=read(p,pin(b),False);need(q==b,"whole written file inverse");return r
def recheck():
 for p,row in list(WATCH.items()):need(read(Path(p),row)[1]==row,"complete final original identity")
def relative(root,n):
 q=PurePosixPath(n);need(type(n)is str and q.as_posix()==n and not q.is_absolute()and ".."not in q.parts and "\\"not in n and "\0"not in n,"canonical relative role");return root.joinpath(*q.parts)
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def args(extra=()):
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("repo","root"):p.add_argument("--"+k,type=Path,required=True)
 p.add_argument("--manifest-bytes",type=int,required=True);p.add_argument("--manifest-sha256",required=True);p.add_argument("--head",required=True)
 for k in extra:p.add_argument("--"+k,required=True)
 a=p.parse_args();a.repo=clean(a.repo);a.root=clean(a.root)
 need(re.fullmatch("[0-9a-f]{40}",a.head),"exact source commit");return a
def checkout(a):
 b,_=read(a.repo/PREFIX/"CHECKOUT_INPUTS.json",{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});m=parse(b)
 need(m["schema"]=="heptatorch.composed-alpha.full65-ci.checkout.v1"and m["file_count"]==len(m["files"])and len({r["path"]for r in m["files"]})==len(m["files"]),"full unique manifest")
 for row in m["files"]:read(relative(a.repo,row["path"]),row)
 for name,w in FIXED.items():read(a.repo/PREFIX/"frozen"/name,w)
 return m,pin(b)
def bounded(cpu,wall,memory,nice=19):
 need(resource.getrlimit(resource.RLIMIT_CPU)==(cpu,cpu)and resource.getrlimit(resource.RLIMIT_AS)==(memory,memory)and os.getpriority(os.PRIO_PROCESS,0)==nice,"original independent process budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("fixed wall bound")));signal.alarm(wall)
def package(a,full_check=False):
 root=a.root/"alpha-source";eraw,_=read(root/"ENTRY.py",FIXED["ENTRY.py"]);pb,_=read(root/"package/PROFILE.json",PROFILE)
 need(eraw==read(a.repo/PREFIX/"frozen/ENTRY.py",FIXED["ENTRY.py"])[0],"entire restored entry unchanged")
 e=module(eraw,root/"ENTRY.py","_composed_alpha_entry");need(e.EXPECTED_PROFILE==PROFILE,"exact fixed current profile")
 c=e.load(root/"package");p=c["profile"]
 same(p["source_counts"],COUNTS,"complete4633 source population");same(p["original14_limits"],LIMITS,"all14 original caps")
 same(p["original_supervised_gate"],{"timeout_seconds":600,"memory_max_bytes":4294967296},"original outer stage policy")
 same(p["original_tool_calls"],{"compiler":64,"linker":1,"per_call_timeout_seconds":120},"original65 calls and120seconds")
 need(p["source_origin_index"]is None and p["runtime_qualified"]is False and p["full_pytorch_rewrite_complete"]is False and p["expected_native_sha256"]is None,"no inherited historical/source/image qualification")
 read(root/"package/source82/tools/current_runtime/source/runtime.hepta",SOURCE)
 for name,w in c["rows"].items():read(root/"package"/name,w)
 if full_check:result=e.check(c)
 else:result=None
 index=parse(read(a.repo/PREFIX/"frozen/SOURCE_CAPSULE_INDEX.json",FIXED["SOURCE_CAPSULE_INDEX.json"])[0])
 need(index["package_files"]==113 and index["entry_files"]==1 and len(index["files"])==114,"complete standalone113 plus ENTRY")
 for row in index["files"]:read(relative(root,row["path"]),row)
 e.recheck(c);return e,c,result
def preceding_process(a,name,argv,cpu,wall,memory,stdout_status=None):
 base=a.root/name;qb,_=read(base/"REQUEST.json");tb,_=read(base/"TERMINAL.json");q,t=parse(qb),parse(tb)
 same(q["argv"],argv,"complete actual prior argv")
 need(q["cpu_seconds"]==cpu and q["wall_seconds"]==wall and q["RLIMIT_AS_bytes"]==memory and q["nice"]==19,"complete actual preceding resource request")
 same(t["request"],short(pin(qb)),"actual preceding request pin")
 need(t["status"]=="PASS"and t["exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["actual_resources_pass"]is True and t["timed_out"]is False and t["total_child_CPU_seconds"]<=cpu and t["elapsed_seconds"]<=wall,"actual preceding zero exit doubleEOF original budget")
 out,_=read(base/"stdout",t["stdout"]);err,_=read(base/"stderr",t["stderr"]);need(not err,"preceding complete stderr empty")
 if stdout_status is not None:need(parse(out)["status"]==stdout_status,"complete preceding stdout status")
 return{"request":pin(qb),"terminal":pin(tb),"stdout":pin(out),"stderr":pin(err)}
