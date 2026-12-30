"""Install exactly six frozen original65 controls and parse complete syntax."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-controls-v1\",\"bundle\":{\"bytes\":111354,\"sha256\":\"d055a98b06118436aeea1ffbecf18800e0411c7759bb325ec799bce76a45d299\"},\"files\":{\"CURRENT_CANONICAL110_BINDING.py\":{\"bytes\":17744,\"sha256\":\"8f04dc5a57905660972ae334efd666e0aa8fefb867987cff9e2dff2e75533dee\",\"git_blob\":\"b5fb3685115f3482c123ed1cbfd92da3edf1f949\"},\"SUPERVISED_ORIGINAL65.py\":{\"bytes\":15714,\"sha256\":\"101749354f7b3e9c962622391c3c74962b8cdbe9cec84e105c860d60443fc6d6\",\"git_blob\":\"49d4bcaebfd49945a314b6c294b40663a0cd84ba\"},\"COMPLETE_CONTROLLER_INVERSE.json\":{\"bytes\":32574,\"sha256\":\"40d87dd1bfd4c7f16a19dd305bbfcf891f699fd1899508f4034e119b552ef02d\",\"git_blob\":\"065df2966789d014df997231e0f517e19d0ee0c7\"},\"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py\":{\"bytes\":19396,\"sha256\":\"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b\",\"git_blob\":\"1850459ed7a75bdda217f2930d40d0e46ca8741a\"},\"REQUEST.ready.json\":{\"bytes\":7210,\"sha256\":\"f24ce26b4c360cea3d1e04e16503368a3a1f6898a7e7ac03bc21f4e066255bee\",\"git_blob\":\"592e3859f1053cc5483f0df3b02b835237dad565\"},\"LAUNCH.ready.json\":{\"bytes\":8221,\"sha256\":\"6dc62da1ff4b2cd7e543af169294e3e10936ef35a24807a0cae5c5af6fa8d0ca\",\"git_blob\":\"0e3b20f7f1a52d699b594a03500db7b6fe11c5d4\"}}}")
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
q=parse(raw);need(len(q["files"])==6,"all six")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"]),"closed six files")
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
report=dict(schema="r54.c8fd.supervised65.control-materialization.v1",status="PASS_EXACT_SIX_CONTROLS_SYNTAX_AND_WHOLE_INVERSES_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,whole_controller_inverse_steps=9,verbatim_original_blocks=3,build_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed eight-file root");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
