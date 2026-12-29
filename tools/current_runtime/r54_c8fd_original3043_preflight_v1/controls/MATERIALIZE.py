"""Install frozen current original3043 controls; no model or native execution."""
import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-preparation-v1")
NAMES=("PREPARE_ORIGINAL3043_C8FD.v1.py","CONTROL_INPUTS.json","CHECK_ORIGINAL3043_FIXED_INPUTS.v1.py","FIXED_INPUTS_REQUEST.json","FIXED_INPUTS_LAUNCH.json","SELF_CHECK_LAUNCH.json","FULL_SOURCE_COLD_ENDPOINT.unbound.json","QUALIFIED_PREPARATION_COMMAND.unbound.json","CLASSIFY_ORIGINAL3043_C8FD.v1.py","CENSUS_INPUTS.unbound.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def alarm(s,f):raise TimeoutError("bounded control installation")
def put(path,b):
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 st=path.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and path.read_bytes()==b,"complete new regular file readback")
 return dict(path=str(path),**pin(b))
def main():
 start=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated Python")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm);signal.alarm(30)
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded whole installation request");q=parse(raw)
 need(set(q)=={"schema","root","files"}and q["schema"]=="r54.c8fd.original3043.control-install.v1"and q["root"]==str(ROOT),"closed installation domain")
 need(type(q["files"])is list and [r["name"]for r in q["files"]]==list(NAMES),"all ten exact controls in declared order")
 files={};syntax=[]
 for r in q["files"]:
  need(set(r)=={"name","bytes","sha256","whole_utf8"}and type(r["whole_utf8"])is str,"whole control member")
  b=r["whole_utf8"].encode();need(pin(b)=={k:r[k]for k in("bytes","sha256")},"entire frozen control identity")
  if r["name"].endswith(".py"):ast.parse(b,filename=r["name"]);compile(b,r["name"],"exec");syntax.append(r["name"])
  else:parse(b)
  files[r["name"]]=b
 e=parse(files["FULL_SOURCE_COLD_ENDPOINT.unbound.json"]);c=parse(files["CENSUS_INPUTS.unbound.json"])
 need(e["ready"]is False and e["binding"]is None and e["binding_request"]is None and e["cold_report"]is None,"unbound current authority retained")
 need(c["ready"]is False and c["new_reports"]==dict(canonical=None,matching=None),"both actual numerical outputs remain pending")
 selfq=parse(files["SELF_CHECK_LAUNCH.json"]);fixed=parse(files["FIXED_INPUTS_LAUNCH.json"])
 for launch,seconds,memory in((selfq,30,268435456),(fixed,60,1073741824)):
  need(launch["host"]=="ai395"and launch["executable"]=="/usr/bin/python3"and launch["args"][:3]==["-I","-S","-B"]and launch["timeout_seconds"]==seconds and launch["memory_max_bytes"]==memory and launch["nice"]==0,"original exact preparatory budget")
 need(ROOT.parent.is_dir()and all(not x.is_symlink()for x in(ROOT,*ROOT.parents))and not ROOT.exists(),"fresh ordinary fixed control root")
 ROOT.mkdir(mode=0o700);rows={}
 for name in NAMES:rows[name]=put(ROOT/name,files[name])
 request=put(ROOT/"INSTALL_REQUEST.json",raw)
 for name,row in rows.items():need((ROOT/name).read_bytes()==files[name],"entire final control readback")
 need(set(p.name for p in ROOT.iterdir())==set(NAMES)|{"INSTALL_REQUEST.json"},"closed complete installation")
 result=dict(schema="r54.c8fd.original3043.control-install-actual.v1",status="PASS_ALL10_EXACT_CONTROLS_INSTALLED",files=rows,request=request,all_python_AST_and_compile=syntax,all10_complete_readbacks=True,original_preparatory_budgets_preserved=True,create_only=True,control_code_executed=False,native_executed=False,model_executed=False,SOURCE_executed=False,ready=False,full_SOURCE_to_cold_binding=None,original3043_qualification=None,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 report=put(ROOT/"INSTALL_REPORT.json",enc(result));signal.alarm(0)
 print(json.dumps(dict(status=result["status"],report=report,installed=len(rows),AST=len(syntax),ready=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
