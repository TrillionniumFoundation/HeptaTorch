"""Materialize and parse exact migration/run controls; start no child process."""
import ast,hashlib,json,os,resource,signal,stat,sys,traceback
from pathlib import Path,PurePosixPath
FIXED=json.loads(r'''{"schema":"r54.c8fd.sgd276.migration-control-materialization.v1","root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-migration-controls-v1","files":{"MIGRATE_BASELINE.py":{"bytes":18544,"sha256":"b23cff454e036cc4f904ba47eb21335ce1ee22b42e55ba1af4d72df9acd1fbad"},"MIGRATION_REQUEST.json":{"bytes":779159,"sha256":"863c7383528b0abde1f98c2d8073c9484ce02d9b8ca0ddd7ebd2057d41d31a57"},"RUN_ORIGINAL276.py":{"bytes":20957,"sha256":"482b5096d820530dd5c17d836b168eb59cc686f58e1c0c6d2dbca3b4b7a0be6a"},"RUN_REQUEST.UNBOUND.json":{"bytes":11654,"sha256":"22de95c3349d0f9404cfa2d54db6243ef54f24430d0defcd17701d022e6533c7"},"RUN_SUPERVISOR_WHOLE_SOURCE_INVERSE.json":{"bytes":52716,"sha256":"03722a68101c58f877f9030c2951292fd1c0d80b87eb1657c404e2be04063654"}},"resource":{"cpu_seconds":15,"alarm_seconds":30,"outer_timeout_seconds":35,"memory_max_bytes":268435456}}''')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key")
  result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
def snapshot(s):
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink","st_uid","st_gid")}
def ordinary_absolute(path):
 p=Path(path)
 need(p.is_absolute()and str(p)==str(path)and ".."not in p.parts,"absolute ordinary path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic path components")
 return p
def read_exact(row,expected_snapshot=None):
 need(set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and row["bytes"]>=0,"exact complete input row")
 p=ordinary_absolute(row["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  raw=f.read(row["bytes"]+1);b=os.fstat(f.fileno())
 c=p.lstat();need(snapshot(a)==snapshot(b)==snapshot(c),"stable entire input")
 need(pin(raw)==ident(row),"complete file identity "+str(p))
 if expected_snapshot is not None:need(snapshot(c)==expected_snapshot,"original file identity unchanged")
 return raw,snapshot(c)
def relative(name):
 p=PurePosixPath(name)
 need(type(name)is str and name and str(p)==name and not p.is_absolute()and ".."not in p.parts,"safe complete relative member")
 return Path(*p.parts)
def fsync_dir(path):
 fd=os.open(str(ordinary_absolute(path)),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,raw,mode=0o400):
 p=ordinary_absolute(root/relative(name));p.parent.mkdir(parents=True,exist_ok=True)
 ordinary_absolute(p)
 with p.open("xb")as f:
  f.write(raw);f.flush();os.fchmod(f.fileno(),mode);os.fsync(f.fileno())
 fsync_dir(p.parent)
 row=dict(path=str(p),**pin(raw));again,_=read_exact(row)
 need(again==raw,"whole newly written file equality")
 return row
def put_json(root,name,value):return put(root,name,enc(value))

resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated control materialization")
request_raw=sys.stdin.buffer.read(1048577);need(len(request_raw)<=1048576,"complete bounded materialization request")
q=parse(request_raw)
need(set(q)=={"schema","root","files"}and q["schema"]==FIXED["schema"]and q["root"]==FIXED["root"],"closed fixed materialization request")
need(set(q["files"])==set(FIXED["files"]),"all five complete controls")
raws={}
for name,item in q["files"].items():
 need(set(item)=={"bytes","sha256","whole_utf8"},"whole exact control bytes")
 raw=item["whole_utf8"].encode("utf-8")
 need(pin(raw)==ident(item)==FIXED["files"][name],"whole frozen control")
 raws[name]=raw
 if name.endswith(".py"):ast.parse(raw,filename=name)
 else:parse(raw)
migration=parse(raws["MIGRATION_REQUEST.json"]);run=parse(raws["RUN_REQUEST.UNBOUND.json"]);inverse=parse(raws["RUN_SUPERVISOR_WHOLE_SOURCE_INVERSE.json"])
need(migration["controller"]==dict(path=FIXED["root"]+"/MIGRATE_BASELINE.py",**FIXED["files"]["MIGRATE_BASELINE.py"]),"exact migration controller")
need(run["controller"]==dict(path=FIXED["root"]+"/RUN_ORIGINAL276.py",**FIXED["files"]["RUN_ORIGINAL276.py"]),"exact run controller")
need(run["migration_actual"]==dict(report=None,handoff=None,durable_job_id=None),"run remains unbound until actual successful migration")
need(migration["resource"]==FIXED["resource"]and migration["resource"]==dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),"unchanged original materialization budget")
need(run["resource"]==dict(qualifier_seconds=900,group_seconds=600,native_session_seconds=120,child_cleanup_seconds=10,new_cpu_limit=None,new_memory_limit=None,new_outer_timeout=None),"all original native qualification budgets")
need(len(migration["rows"])==245 and len(migration["required_controls"])==23 and run["required_controls"]==migration["required_controls"],"all245 archive members and all23 fixed controls")
preflight=[];python_asts=[]
for row in run["required_controls"]+run["current_rows"]+[migration["static_report"]]:
 raw,snap=read_exact(row);preflight.append(dict(row=row,identity=snap,whole_read=True))
 if row["path"].endswith(".py"):
  ast.parse(raw,filename=row["path"]);python_asts.append(row["path"])
base=next(x for x in run["required_controls"]if x["path"].endswith("/tools/current_runtime/integrated_sgd_names_r54_v1/ci.py"))
before=read_exact(base)[0].decode("utf-8");after=raws["RUN_ORIGINAL276.py"].decode("utf-8")
need(inverse["whole_before_utf8"]==before and inverse["whole_after_utf8"]==after and pin(before.encode())==inverse["before"]and pin(after.encode())==inverse["after"],"whole original ci.py and derived supervisor")
cur=before
for step in inverse["edits"]:
 need(cur.count(step["before"])==step["count"]==1,"exact complete forward edit count")
 cur=cur.replace(step["before"],step["after"])
need(cur==after,"complete forward supervisor endpoint")
for step in reversed(inverse["edits"]):
 need(cur.count(step["after"])==step["count"]==1,"exact complete reverse edit count")
 cur=cur.replace(step["after"],step["before"])
need(cur==before and len(inverse["edits"])==6,"whole original supervisor restored by all six inverse steps")
need(after.count("C.child(qualify, output, 'qualify', 900)")==1,"unchanged original900 process supervisor")
root=ordinary_absolute(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only materialization root")
root.mkdir(mode=0o700)
written={name:put(root,name,raws[name])for name in sorted(raws)}
original_request=put(root,"MATERIALIZATION_REQUEST.original.json",request_raw)
for row in preflight:read_exact(row["row"],row["identity"])
proof=put_json(root,"COMPLETE_FIXED_INPUT_PREFLIGHT.json",dict(schema=FIXED["schema"],files=preflight,all_inputs_unchanged=True,original23_controls=23,original_current_source_rows=len(run["current_rows"]),new_python_AST=["MIGRATE_BASELINE.py","RUN_ORIGINAL276.py"],existing_python_AST=python_asts,whole_supervisor_inverse_steps=6))
report=put_json(root,"MATERIALIZATION_REPORT.json",dict(schema=FIXED["schema"],status="PASS_COMPLETE_CONTROL_MATERIALIZATION_AST_INVERSE_AND_FIXED_INPUTS_ONLY",files=written,request=original_request,proof=proof,resource=FIXED["resource"],archive_transferred=False,baseline_migrated=False,native276_executed=False,run_actual_migration_binding_pending=True))
need({p.name for p in root.iterdir()}==set(raws)|{"MATERIALIZATION_REQUEST.original.json","COMPLETE_FIXED_INPUT_PREFLIGHT.json","MATERIALIZATION_REPORT.json"},"closed eight-file new control root")
fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status="PASS_COMPLETE_CONTROL_MATERIALIZATION_AST_INVERSE_AND_FIXED_INPUTS_ONLY",report=report),sort_keys=True),flush=True)
