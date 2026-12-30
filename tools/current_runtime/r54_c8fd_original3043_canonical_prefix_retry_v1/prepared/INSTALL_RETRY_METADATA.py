"""Install only frozen canonical prefix retry metadata; execute no prefix or native code."""
import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
REQUEST_PIN={"bytes":105610,"sha256":"fa9d55193dd925d63763a7473c733ddb9fd609f438a1852a401fbf8504799599"}
ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-canonical-prefix-retry-controls-v1"
RESOURCE={"cpu_seconds":15,"wall_alarm_seconds":30,"outer_timeout_seconds":35,"memory_max_bytes":268435456}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
SEEN={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite JSON")))
def ordinary(p):
 p=Path(p);need(p.is_absolute()and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def read(row,keep=False,remember=True):
 p=ordinary(row["path"]);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==row["bytes"],"complete single-link input")
 digest=hashlib.sha256();total=0;parts=[];stamp=tuple(getattr(a,k)for k in FIELDS)
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in FIELDS)==stamp,"same opened input")
  while True:
   b=f.read(1048576)
   if not b:break
   total+=len(b);need(total<=row["bytes"],"bounded full input");digest.update(b)
   if keep:parts.append(b)
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in FIELDS)==stamp,"same full opened input")
 need(tuple(getattr(p.lstat(),k)for k in FIELDS)==stamp and total==row["bytes"]and digest.hexdigest()==row["sha256"],"whole stable input")
 if remember:
  prior=SEEN.get(str(p));current=dict(row=dict(path=str(p),bytes=total,sha256=digest.hexdigest()),identity_decimal_strings=[str(x)for x in stamp])
  need(prior is None or prior==current,"same complete reread");SEEN[str(p)]=current
 return b"".join(parts)if keep else None
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(Path(name).name==name and name not in(".",".."),"single frozen filename");p=ordinary(root/name)
 fd=os.open(str(p),os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o400)
 with os.fdopen(fd,"wb")as f:need(f.write(b)==len(b),"whole new output");f.flush();os.fsync(f.fileno())
 row=dict(path=str(p),**pin(b));need(read(row,True,False)==b,"whole new output readback");return row
def inverse(obj):
 a=obj["before"]["whole_utf8"].encode();b=obj["after"]["whole_utf8"].encode()
 need(pin(a)=={k:obj["before"][k]for k in("bytes","sha256")}and pin(b)=={k:obj["after"][k]for k in("bytes","sha256")},"whole inverse endpoints")
 aa,bb=parse(a),parse(b);fields=obj["fields"]
 need(sorted(k for k in set(aa)|set(bb)if aa.get(k)!=bb.get(k)or(k in aa)!=(k in bb))==fields,"closed inverse fields")
 x=dict(aa)
 for k in fields:x[k]=bb[k]
 need(enc(x)==b,"whole forward metadata")
 for k in fields:x[k]=aa[k]
 need(enc(x)==a,"whole reverse metadata")
def validate(q):
 need(q["schema"]=="r54.c8fd.original3043.canonical-prefix-retry.install-request.v1"and q["ready"]is True and q["output"]==ROOT and q["resource"]==RESOURCE and q["native_execution_requested"]is False,"fixed metadata-only request")
 need(len(q["files"])==15 and len(q["inputs"])==18 and len({r["path"]for r in q["inputs"]})==18,"complete fixed payload/input census")
 files={};inverses=0
 for row in q["files"]:
  name=row["name"];b=row["whole_utf8"].encode();need(Path(name).name==name and name not in files and name not in(".",".."),"unique fixed simple filename")
  need(pin(b)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"],"entire frozen payload")
  obj=parse(b);files[name]=b
  if "INVERSE"in name:inverse(obj);inverses+=1
 need(inverses==6,"all six full inverses")
 gate=parse(files["OPERATOR_FRESH_PREFIX_GATE.json"]);need(gate["ready"]is False and all(gate[k]is None for k in("actual_report","proof_report","proof_handoff")),"actual fresh prefix still required")
 p=parse(files["PREFIX_LAUNCH.json"]);need(p["timeout_seconds"]==600 and p["address_space_limit_bytes"]==4294967296 and p["cgroup_limit_claimed"]is False,"original prefix budget")
 need([p["output"],p["prefix_output"]]==q["prefix_paths_must_remain_absent"],"two exact fresh prefix roots")
 binding=parse(files["FAILURE_AND_RECOVERY_BINDING.json"]);r=parse(binding["recovery"]["whole_utf8"].encode())
 need(r["status"]=="PASS_EXACT_ORIGINAL_REFERENCE_FILE_RESTORED_ONLY"and all(r["target"][k]==binding["required_restored_original"][k]for k in("path","bytes","sha256")),"exact actual original-reference restoration")
 need(not r["original_oracle_recomputed"]and not r["original_prefix_conditions_changed"],"original reference and prefix conditions")
 return files,binding
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized metadata installer")
 started=time.monotonic();cpu=time.process_time();raw=sys.stdin.buffer.read(1048577);need(pin(raw)==REQUEST_PIN,"entire fixed metadata installation request")
 q=parse(raw);files,binding=validate(q);inputs={}
 for row in q["inputs"]:inputs[row["name"]]=read(row,row["bytes"]<=1048576)
 for row in binding["whole_failed_files"]:need(inputs[row["name"]]==row["whole_utf8"].encode(),"old failed evidence exact")
 need(inputs["actual_recovery_report"]==binding["recovery"]["whole_utf8"].encode(),"actual recovery report exact")
 for name in("run_prefix","check_prefix","worker","operator"):ast.parse(inputs[name]);compile(inputs[name],name,"exec")
 root=ordinary(ROOT);need(root.parent.is_dir()and not os.path.lexists(root),"new root beneath existing ordinary parent")
 for path in q["prefix_paths_must_remain_absent"]:need(not os.path.lexists(ordinary(path)),"fresh prefix output")
 root.mkdir(mode=0o700)
 written={n:put(root,n,b)for n,b in sorted(files.items())};request=put(root,"INSTALL_REQUEST.ready.json",raw)
 for row in q["inputs"]:read(row,False)
 for n,row in written.items():need(read(row,True,False)==files[n],"final full installed metadata")
 need({p.name for p in root.iterdir()}==set(files)|{"INSTALL_REQUEST.ready.json"},"closed created metadata census")
 for path in q["prefix_paths_must_remain_absent"]:need(not os.path.lexists(ordinary(path)),"prefix outputs remain absent")
 report=dict(schema="r54.c8fd.original3043.canonical-prefix-retry.metadata-materialization.v1",status="PASS_COMPLETE_FRESH_PREFIX_RETRY_METADATA_ONLY",resource=RESOURCE,request=request,files=written,complete_inputs=list(SEEN.values()),every_input_whole_reread=True,whole_metadata_inverses=6,original_four_controls_AST_only=True,old_failure_preserved=True,original_reference_rechecked=True,original_prefix_limits_changed=False,operator_gate="WAITING_FOR_ACTUAL_FRESH_PREFIX_PASS",prefix_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 rr=put(root,"MATERIALIZATION_REPORT.json",enc(report));need({p.name for p in root.iterdir()}==set(files)|{"INSTALL_REQUEST.ready.json","MATERIALIZATION_REPORT.json"},"final exact census")
 fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=rr,files=len(files),inputs=len(SEEN)),sort_keys=True),flush=True)
if __name__=="__main__":main()
