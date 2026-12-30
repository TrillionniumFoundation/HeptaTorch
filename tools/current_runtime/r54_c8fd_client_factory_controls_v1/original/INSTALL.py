"""Install exactly six frozen original65 controls and parse complete syntax."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-proof-compact-controls-v1\",\"bundle\":{\"bytes\":16415,\"sha256\":\"ad5338d38eaafabeae0f6c0baee32d9cc8129695e5c13f9354edff6176cdc05b\"},\"files\":{\"CONVERT.py\":{\"bytes\":9597,\"sha256\":\"d9420d1fa71184a750af925a8250d896a9d73fd66c20ae8dc01c45231172dec1\",\"git_blob\":\"4183ecddbf6c4f53253c7f99b2ee87d444a9695a\"},\"REQUEST.ready.json\":{\"bytes\":1436,\"sha256\":\"0110d6e216928f99bb0b031e3721051dd915f9764fd27d6c628c555826a6e0cf\",\"git_blob\":\"4fa87f58000d9e886d2ce0bb79039d3c4aa3c4eb\"},\"LAUNCH.ready.json\":{\"bytes\":2034,\"sha256\":\"6f36c3126000060096dfcb0d1c80229b7f0164572f49d187accda58d7d745bb7\",\"git_blob\":\"73ff474953f3523de3d8da0729da0e9470a5629f\"}}}")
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
q=parse(raw);need(len(q["files"])==3,"all six")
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
req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B",req["controller"]["path"]],"exact launch")
need(req["resource"]==dict(cpu_seconds=15,wall_alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=536870912) and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==536870912 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"frozen separate conversion resources")
need(req["original_consumer_MAX_DECODED"]==134217728 and req["original_artifacts_modified"]is False,"preserved original artifacts and consumer decoder")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
report=dict(schema="r54.c8fd.compact.control-materialization.v1",status="PASS_EXACT_THREE_CONTROLS_SYNTAX_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,conversion_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed eight-file root");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
