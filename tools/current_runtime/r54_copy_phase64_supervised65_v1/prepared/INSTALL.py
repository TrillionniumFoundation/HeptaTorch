"""Install exactly eight frozen copy-entry and phase64 original65 controls and parse complete syntax."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"bundle":{"bytes":315696,"sha256":"5a9e7e1975ecb327d9f5067897cb8cd0b603a5b221bee64bae8ca80e61133730"},"files":{"COMPLETE_CONTROLLER_INVERSE.json":{"bytes":32368,"git_blob":"9da588c292d7c8b9d40b8a035b8b54a222530f70","sha256":"445113e1071dd568b1f8e69489516c5d6a0718fc83108df55b494ba6448efccf"},"LAUNCH.ready.json":{"bytes":6284,"git_blob":"f112fd3b8cebb66738a408d3b81b7e18d9e3cb9c","sha256":"b2fdd243212792c7891fd0d55b8bcef254ada199363c5248f3f1391296c7aed9"},"MATERIALIZER_PACKET.json":{"bytes":154090,"git_blob":"61aee37640645fb09da369a9393b01544ffad88c","sha256":"f425a6ea27a9a1322a5f08897a722389317ccb7f6acef993691dc1467f83a25b"},"MATERIALIZE_SOURCE110.py":{"bytes":44452,"git_blob":"d4f80e3a5ed6ae6991bae699b41af01054f65ccc","sha256":"53df16951b0f3da1d08946a213deba15a2b328ad562d582709bc0ce7dc75bae4"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"git_blob":"1850459ed7a75bdda217f2930d40d0e46ca8741a","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"REQUEST.ready.json":{"bytes":5389,"git_blob":"8e4bd323d87cb6f24bec73b61e00ec47f499a79e","sha256":"5295bcc216c89d7631aebe1fe492ea56a7a7086c9a3c7aa872268e5bcbb31c8b"},"SMALLINT_SOURCE_BINDING.py":{"bytes":10216,"git_blob":"56598833b0f2e155a2e45544209774c0ad193854","sha256":"6eb55fa28e6784667bd40b35cf80b3c8a979a45829e1e23934a749d8a377fe2a"},"SUPERVISED_ORIGINAL65.py":{"bytes":10899,"git_blob":"aa5de16ac41b9947661fd735b39c461a60c487da","sha256":"851ad01980f43f851ccfc2e50d42a4eac4961c3d11851755ed9b89218b9ea1b7"}},"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-supervised65-controls-v1"}')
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
need(cur==old and len(inv["edits"])==20,"whole twenty inverses")
for r in inv["preserved_blocks"]:
 b=r["whole_utf8"].encode()
 need(pin(b)==r["identity"]and old[r["original_offset"]:r["original_offset"]+len(b)]==b and new[r["current_offset"]:r["current_offset"]+len(b)]==b,"verbatim original computational block")
req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B",req["controller"]["path"]],"exact launch")
need(req["resource"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)and launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==0 and "cpu_quota_percent"not in launch,"unchanged original cold resources")
need(req["limits"]["objects"]==64 and req["limits"]["image_bytes"]==16777216 and len(req["limits"])==14,"original64 and14 and16MiB")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
report=dict(schema="r54.copy-phase64.supervised65.control-materialization.v1",status="PASS_EXACT_EIGHT_CONTROLS_SYNTAX_AND_WHOLE_INVERSES_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,whole_controller_inverse_steps=20,verbatim_original_blocks=3,build_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed ten-file root");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
