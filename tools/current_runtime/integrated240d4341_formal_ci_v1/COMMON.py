"""Common complete immutable input binding for one composed-alpha native CI."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
PREFIX='tools/current_runtime/integrated240d4341_formal_ci_v1'
PARENT="tools/current_runtime/composed_public_optimizers_v1"
V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
FIXED={'CHECK_COMPLETE_ORIGINAL_HEADER.py': {'bytes': 24974, 'sha256': '039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c', 'git_blob_sha': '56b59b4aaa0bbc167b6998d806a7c34cfc51c344'}, 'ENTRY.py': {'bytes': 11421, 'sha256': '5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f', 'git_blob_sha': '44f2589a0488f942cea958e5a7acd791ceb3e5a9'}, 'ORIGINAL_LOCAL_MACHINE64.py': {'bytes': 15844, 'sha256': 'ce60ae5559ebb367bbffa82a28132d48f5bc41b8db69c30b22802e9605710ec9', 'git_blob_sha': '2749005ccd155b9f8b7cff425febce8676c4c8f0'}, 'ORIGINAL_MACHINE64_CONTROLLER.py': {'bytes': 43046, 'sha256': 'f5f07ff1ad2fe276c2e7b5f389307da29ebed8f7f2582a1df4624109d12830fd', 'git_blob_sha': 'deb5cfeaf45363e0726b70d7205ef565ca88437b'}, 'ORIGINAL_NATIVE65.py': {'bytes': 12203, 'sha256': 'e0f8d060dd831b7c2e7f87939d43b26ceb9babd40cf93a976c239113f984caf2', 'git_blob_sha': 'aa71abcd086bb2b96b24b01bd5982630458dbaf5'}, 'ORIGINAL_SUPERVISED65.py': {'bytes': 21943, 'sha256': '127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8', 'git_blob_sha': 'ce47470da498b565d44cd0177114805f4a83595c'}, 'PROFILE.json': {'bytes': 86249, 'sha256': 'c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314', 'git_blob_sha': '0a4278b5ef5a8a2f372dd7886512c64e23331310'}, 'RESTORE_CURRENT_SOURCE.py': {'bytes': 6033, 'sha256': 'f12b88134af8deb1bac7aed4f805e8a5b127b3468d8c28ab881f1c2a7462f323', 'git_blob_sha': '424c0f18fc9ca656d7cc75c0083e68ea8e82bafc'}, 'RESTORE_FIXED_TOOL_INPUTS.py': {'bytes': 6106, 'sha256': '4afcae74152b0b134f0f3776590db88e54de32789dde07b365ad905cf9c81f73', 'git_blob_sha': '549a3d7a208fe7d87058ea0ea5a4bb8855109612'}, 'SOURCE_CAPSULE_INDEX.json': {'bytes': 44323, 'sha256': '31d1209cf3e1c0c8b753293201710cd86d2bb39c9c09e632ca2f874cdebddbbb', 'git_blob_sha': '95a4077a9af38ece8345079c2092887c3bba54d6'}, 'TOOL_INPUTS_INDEX.json': {'bytes': 2535, 'sha256': '49531f58bea03b69bf30cff0bb86d94e8fb6da822a02f2f2ca545608c86c23d1', 'git_blob_sha': '3a11e57dbc989da9766f7875257ca81af8287f5b'}}
SOURCE={'bytes': 16237479, 'sha256': '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7'}
PROFILE={'bytes': 86249, 'sha256': 'c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314'}
COUNTS={'functions': 4671, 'blocks': 45335, 'instructions': 215204, 'units_planned': 64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
EXPECTED_IMAGE={'bytes': 16384000, 'sha256': 'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4'}
EXPECTED_IMPORTED_CALLS=27476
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
 need(m["schema"]=="heptatorch.integrated240d4341.full65-ci.checkout.v1"and m["file_count"]==len(m["files"])and len({r["path"]for r in m["files"]})==len(m["files"]),"full unique manifest")
 for row in m["files"]:read(relative(a.repo,row["path"]),row)
 for name,w in FIXED.items():read(a.repo/PREFIX/"frozen"/name,w)
 return m,pin(b)
def bounded(cpu,wall,memory,nice=19):
 need(resource.getrlimit(resource.RLIMIT_CPU)==(cpu,cpu)and resource.getrlimit(resource.RLIMIT_AS)==(memory,memory)and os.getpriority(os.PRIO_PROCESS,0)==nice,"original independent process budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("fixed wall bound")));signal.alarm(wall)
def package(a,full_check=False):
 root=a.root/"source";eraw,_=read(root/"ENTRY.py",FIXED["ENTRY.py"]);pb,_=read(root/"package/PROFILE.json",PROFILE)
 need(eraw==read(a.repo/PREFIX/"frozen/ENTRY.py",FIXED["ENTRY.py"])[0],"entire restored entry unchanged")
 e=module(eraw,root/"ENTRY.py","_composed_alpha_entry");need(e.EXPECTED_PROFILE==PROFILE,"exact fixed current profile")
 c=e.load(root/"package");p=c["profile"]
 same(p["source_counts"],COUNTS,"complete4671 source population");same(p["original14_limits"],LIMITS,"all14 original caps")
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
