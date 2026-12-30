"""Install exactly eight frozen smallint original65 controls and parse complete syntax."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"bundle":{"bytes":290168,"sha256":"b15da7dc794cb1e2d91f01632e9153f2476109db9753eac909135c25fcc5d01b"},"files":{"COMPLETE_CONTROLLER_INVERSE.json":{"bytes":26815,"git_blob":"4ca9d788c5a493b07895af933dc0745b282cd76e","sha256":"4c93b7ea3b5a4beb0ce10dae1d3154a9e4f20a1a8bd5da4555469e2a15b5099e"},"LAUNCH.ready.json":{"bytes":6215,"git_blob":"1955d0a67368052dff6c83c75a858e5cde7f2aa7","sha256":"1a995b00f2d4c9fe521a75a54465ea95943dc173c208fb8d81e1c7d1cb5bb02e"},"MATERIALIZER_PACKET.json":{"bytes":138503,"git_blob":"4e1fda9b7d72852dc3fb79df73b7caa16a9d1644","sha256":"fc36237b23a996490a8d575503aabd15f53e0731c9c8f5e1f3dde4375acf9117"},"MATERIALIZE_SOURCE110.py":{"bytes":42398,"git_blob":"359346ac9009d8f660c1836d5e6a3a61a859d8d8","sha256":"0daee125d4336f5de7b04de56102d0659c4692dc6f7540e3788007973f9b835e"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"git_blob":"1850459ed7a75bdda217f2930d40d0e46ca8741a","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"REQUEST.ready.json":{"bytes":5328,"git_blob":"f74fb5f9036ae66560981c0c1bf65e8c93c232bb","sha256":"136aa4f9f1e96db8c81740fa5c1407c8ccbfe880e1b4955937d0d329ebdb190a"},"SMALLINT_SOURCE_BINDING.py":{"bytes":10170,"git_blob":"823559f07c64ab95096adb3ae414403d61494f4a","sha256":"127a295ffd378da3fb7cd2e304432ee68592102e6d9ae48a0a30db06c4338939"},"SUPERVISED_ORIGINAL65.py":{"bytes":10891,"git_blob":"1e9d5079adc0c1695ce6b94078165f1ee4ffcd27","sha256":"a0c506dd13a3768def5c3b7eef7a5be7b200d6b2bdde293d9ce9f728843b3c82"}},"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1"}')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"whole new control")
 return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle")
q=parse(raw);need(len(q["files"])==8,"all eight")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"]),"closed eight files")
inv=parse(files["COMPLETE_CONTROLLER_INVERSE.json"]);old=files["ORIGINAL_PAGE_CURSOR_SUPERVISED65.py"];new=files["SUPERVISED_ORIGINAL65.py"];cur=old
need(pin(old)==inv["before"]and pin(new)==inv["after"],"whole original/current controller")
for e in inv["edits"]:
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode()
 need(cur.count(a)==1 and pin(cur)==e["input"],"whole forward input");cur=cur.replace(a,b,1);need(pin(cur)==e["output"],"whole forward output")
need(cur==new,"whole forward endpoint")
for e in reversed(inv["edits"]):
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode()
 need(cur.count(b)==1 and pin(cur)==e["output"],"whole inverse input");cur=cur.replace(b,a,1);need(pin(cur)==e["input"],"whole inverse output")
need(cur==old and len(inv["edits"])==9,"whole nine inverses")
for r in inv["preserved_blocks"]:
 b=r["whole_utf8"].encode()
 need(pin(b)==r["identity"]and old[r["original_offset"]:r["original_offset"]+len(b)]==b and new[r["current_offset"]:r["current_offset"]+len(b)]==b,"verbatim original computational block")
req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B",req["controller"]["path"]],"exact launch")
need(req["resource"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)and launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==0 and "cpu_quota_percent"not in launch,"unchanged original cold resources")
need(req["limits"]["objects"]==64 and req["limits"]["image_bytes"]==16777216 and len(req["limits"])==14,"original64 and14 and16MiB")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
report=dict(schema="r54.smallint-classify.supervised65.control-materialization.v1",status="PASS_EXACT_EIGHT_CONTROLS_SYNTAX_AND_WHOLE_INVERSES_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,whole_controller_inverse_steps=9,verbatim_original_blocks=3,build_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed ten-file root");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
