"""Create the exact reviewed baseline-recovery controls; start no child process."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
FIXED=json.loads(r'''{"schema":"r54.sgd276.baseline-controls.materialization.v1","root":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-link-recovery-controls-v1","files":{"RESTORE_BASELINE.py":{"bytes":20684,"sha256":"b6a2c678c517485d91ad4beaee5007162266c4c86eae866955782a34c6b4466d"},"REQUEST.json":{"bytes":131485,"sha256":"b0d513ecd198ca5d44060664a188a3086503bea8c149fb42bd0b5e6d58c1323d"},"LAUNCH.json":{"bytes":142316,"sha256":"4cbbd1d6608ad978cc5fe926b1127f6463ecaee7ad48400a5a40b980cf69611c"}},"resource":{"cpu_seconds":15,"alarm_seconds":30,"memory_max_bytes":268435456}}''')
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(pairs):
 d={}
 for k,v in pairs:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute()and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path")
 return p
def put(root,name,b):
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 with p.open("rb")as f:
  a=os.fstat(f.fileno());again=f.read();z=os.fstat(f.fileno())
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and (a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and again==b,"whole written bytes")
 return dict(path=str(p),**pin(b))
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded complete materialization request")
request=parse(raw)
need(set(request)=={"schema","root","files"}and request["schema"]==FIXED["schema"]and request["root"]==FIXED["root"],"closed fixed materialization request")
need(set(request["files"])==set(FIXED["files"]),"three exact control files")
contents={}
for name,item in request["files"].items():
 need(set(item)=={"bytes","sha256","whole_utf8"},"full materialized content")
 b=item["whole_utf8"].encode("utf-8");need(pin(b)==FIXED["files"][name]=={k:item[k]for k in("bytes","sha256")},"whole fixed control")
 contents[name]=b
controller=ast.parse(contents["RESTORE_BASELINE.py"],filename="RESTORE_BASELINE.py")
q=parse(contents["REQUEST.json"]);launch=parse(contents["LAUNCH.json"])
need(q["controller"]==dict(path=FIXED["root"]+"/RESTORE_BASELINE.py",**FIXED["files"]["RESTORE_BASELINE.py"]),"fixed controller request binding")
need(launch["host"]=="desktop"and launch["executable"]=="/usr/bin/python3"and launch["args"]==["-I","-S","-B",q["controller"]["path"]],"exact recovery argv")
need(launch["stdin"].encode("utf-8")==contents["REQUEST.json"],"complete launch stdin")
need(len(q["rows"])==245 and q["resource"]==dict(cpu_seconds=150,wall_alarm_seconds=180,link_timeout_seconds=120,memory_max_bytes=1073741824,outer_timeout_seconds=185),"original recovery populations and bounds")
need(launch["timeout_seconds"]==185 and launch["memory_max_bytes"]==1073741824 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"original fixed outer controls")
assets=[]
for name,a in q["assets"].items():
 b=a["whole_utf8"].encode("utf-8");need(pin(b)=={k:a[k]for k in("bytes","sha256")},"original verifier asset")
 if name.endswith(".py"):ast.parse(b,filename=name);assets.append(name)
 else:parse(b)
need(sorted(assets)==["common.py","verify.py"],"both original Python asset ASTs")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"create-only new control directory");root.mkdir(mode=0o700)
rows={name:put(root,name,contents[name])for name in sorted(contents)}
need({p.name for p in root.iterdir()}==set(contents),"closed installed controls")
report=dict(schema=FIXED["schema"],status="PASS_EXACT_RECOVERY_CONTROLS_AST_AND_MATERIALIZATION_ONLY",files=rows,complete_AST=["RESTORE_BASELINE.py",*sorted(assets)],original_rows=245,original_build_limits=14,resource=FIXED["resource"],recovery_executed=False,linker_executed=False,compiler_executed=False,native276_executed=False,SOURCE_executed=False,full_SGD_qualification=None)
result=put(root,"MATERIALIZATION_REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode("utf-8"))
fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
need({p.name for p in root.iterdir()}==set(contents)|{"MATERIALIZATION_REPORT.json"},"closed four installed files")
print(json.dumps(dict(status=report["status"],report=result),sort_keys=True),flush=True)
