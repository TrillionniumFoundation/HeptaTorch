"""Create two exact readonly ELF diagnostic controls; execute no diagnostic."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"bundle":{"bytes":165772,"sha256":"0f77ef6ff45bfcbb684dffcf812ad5bab7bb1db5b36a20f9077393c0ee7bd687"},"execution_launch":{"bytes":68684,"sha256":"f46ce41490830f34c0457e42be50ed4883310fd19f430631752010edaf286e9f"},"execution_output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-complete128-link-diagnostic-v1","files":{"DIAGNOSE_COMPLETE128.py":{"bytes":20749,"git_blob":"dbeabcac6e83a9af5fab30104321a469df12955c","sha256":"9e64e7537446e63ed42bf1647a4642f159859df6defea40f79c6b62c3ed4828e"},"REQUEST.json":{"bytes":64137,"git_blob":"08bfb599e20a8aad2c6a7b1e7ee028c3bca8cc8d","sha256":"1e38603ecad7d3e66551ab67b5466965307e65605185d97e79df990f8b6459e9"}},"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-autograd-complete128-link-diagnostic-controls-v1"}')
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
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle")
q=parse(raw);need(set(q)=={"schema","file_count","total_bytes","files","execution_launch_whole_utf8","compiler_executed","linker_executed","native_executed","diagnostic_executed"} and q["schema"]=="r54.copy112.autograd.complete128.installation-bundle.v1" and len(q["files"])==q["file_count"]==2 and q["total_bytes"]==84886 and all(q[k]is False for k in("compiler_executed","linker_executed","native_executed","diagnostic_executed")),"exact two-file unexecuted bundle")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"]) and sum(map(len,files.values()))==84886 and syntax==["DIAGNOSE_COMPLETE128.py"],"closed two controls and one complete Python syntax")
req=parse(files["REQUEST.json"]);launch_raw=q["execution_launch_whole_utf8"].encode("utf-8");need(pin(launch_raw)==FIXED["execution_launch"],"entire unchanged execution launch")
launch=parse(launch_raw)
need(req["schema"]=="r54.copy112.autograd.complete128-readonly-link-diagnosis.request.v1" and req["resource"]==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=536870912),"unchanged readonly diagnosis schema and resource")
need(req["output"]==FIXED["execution_output"] and len(req["limits"])==14 and req["limits"]["image_bytes"]==16777216 and req["limits"]["objects"]==64,"same explicit output and all14 original limits")
need(launch["stdin"].encode("utf-8")==files["REQUEST.json"] and launch["args"]==["-I","-S","-B",FIXED["root"]+"/DIAGNOSE_COMPLETE128.py"],"exact unchanged diagnosis request and executable path")
need(launch["executable"]=="/usr/bin/python3" and launch["host"]=="ai395" and launch["cwd"]==str(Path(FIXED["root"]).parent) and launch["env"]=={} and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==536870912 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"unchanged readonly diagnosis outer budget and environment")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
report=dict(schema="r54.copy112.autograd.complete128.control-materialization.v1",status="PASS_EXACT_TWO_CONTROLS_AND_ONE_SYNTAX_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,unchanged_execution_launch=FIXED["execution_launch"],diagnostic_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=536870912),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,diagnostic_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed two controls plus original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
