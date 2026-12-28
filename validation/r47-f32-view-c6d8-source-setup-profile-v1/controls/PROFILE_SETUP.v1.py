"""Read-only stopped-source diagnosis and original setup parser profile."""
import hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
BUDGET=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary complete input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"whole identity "+str(p))
 return b
def put(p,v):
 b=v if type(v)is bytes else enc(v);p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary fresh output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full written record");return dict(path=str(p),**pin(b))
def mod(name,b,p):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def inventory(root):
 rows=[]
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no partial output symlinks")
  if not p.is_file():continue
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);h=hashlib.sha256();size=0
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary retained original artifact")
   with os.fdopen(fd,"rb",closefd=False)as f:
    for b in iter(lambda:f.read(1048576),b""):size+=len(b);h.update(b)
   z=os.fstat(fd);c=p.lstat()
   need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))and size==a.st_size,"stable full partial artifact")
  finally:os.close(fd)
  rows.append(dict(path=str(p),relative_path=p.relative_to(root).as_posix(),bytes=size,sha256=h.hexdigest()))
 return rows
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated flags")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 q=json.loads(read(Path(sys.argv[1])));out=Path(q["output"]);need(not out.exists(),"independent new diagnosis");out.mkdir(parents=True)
 clock=time.monotonic();cpu=time.process_time();R=dict(schema="r47.f32-view.c6d8.setup-parser-profile.v1",status="STARTING",budget=BUDGET,SOURCE_executed=False,HIA_model_executed=False,native_executed=False,compiler_executed=False,measured_assembly_parser_cache_enabled=False)
 exit_code=1;created=[];C=None;loader=None
 try:
  own=Path(q["controls"]);runraw=read(own/"RUN_SOURCE_INPUTS.json",q["run_inputs"]);run=json.loads(runraw);a=run["stage"]["command"][5:];a=dict(zip(a[::2],a[1::2]))
  old=Path(a["--original-controls"]);pkg=Path(a["--package"])
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  argv=["/usr/bin/systemctl","--user","show",run["stage"]["unit"],"--property=Id,LoadState,ActiveState,SubState,Result,MainPID,ExecMainCode,ExecMainStatus,CPUUsageNSec,MemoryPeak,MemoryCurrent,MemoryMax,RuntimeMaxUSec"]
  s=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,env=env,timeout=10)
  sr=dict(argv=argv,returncode=s.returncode,stdout=s.stdout.decode(),stderr=s.stderr.decode(),env={k:env[k]for k in("PATH","LC_ALL","XDG_RUNTIME_DIR","DBUS_SESSION_BUS_ADDRESS")})
  props=dict(line.split("=",1)for line in sr["stdout"].splitlines()if"="in line);need(s.returncode==0 and props.get("MainPID")=="0"and props.get("Result")=="timeout","one stopped original failed unit")
  R["unit_totals"]=put(out/"UNIT_TOTALS.json",sr)
  files=inventory(Path(run["proposal_output"]));R["partial_inventory"]=put(out/"COMPLETE_PARTIAL_INVENTORY.json",dict(root=run["proposal_output"],files=files,count=len(files),bytes=sum(x["bytes"]for x in files),read_only=True))
  selected={}
  names={"ACTUAL.json","RESULT.json","REPORT.json","HANDOFF.json","stdout.log","stderr.log","child.stdout.log","child.stderr.log"}
  for row in files:
   p=Path(row["path"])
   if p.name in names and row["bytes"]<=65536 and any(x in p.parts for x in("query-group-child","three-group-child","graph-model")):
    b=read(p,row);selected[row["relative_path"]]=dict(**ident(row),whole_utf8=b.decode())
  R["small_child_records"]=put(out/"COMPLETE_SMALL_CHILD_RECORDS.json",selected)
  parent_index=json.loads(read(a["--base-index"],q["ef9b_index"]));groups={}
  for g,d,n in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
   need(len(parent_index[g])==n,"all110 parent members");groups[g]={name:read(Path(a["--base-assembly"])/d/name,r)for name,r in parent_index[g].items()}
  raw=read(pkg/"COMPOSE.py",q["compose"]);C=mod("_profile_original_compose",raw,pkg/"COMPOSE.py")
  fixed={n:read(pkg/"controls"/n,p)for n,p in C.CONTROL_PINS.items()}
  builder=groups["source82"][C.BP];need(pin(builder)==C.BUILDER,"original18797 builder")
  helper_raw=read(q["parser_helper"]["path"],q["parser_helper"]);helper=mod("_profile_original_parser17",helper_raw,Path(q["parser_helper"]["path"]))
  BM=C.module("profile_boundary_builder",builder);boundary=helper.boundary(BM,builder)
  need(boundary["actual_controls"]==17 and boundary["memo"]["original_callable_restored"],"all original17 parser boundary controls")
  R["parser17"]=put(out/"COMPLETE_ORIGINAL17_PARSER_BOUNDARY.json",boundary)
  calls=[];key_rows={};loader=C.load_modules
  def dependencies(M):return(M.HEADER,M.CALL,M.require,M.signature,M.re,tuple(M.LIMITS.items()),M.re.M)
  def instrument(fixed_arg,parent_arg):
   result=loader(fixed_arg,parent_arg);M=result["M"];original=M.parse_source;state=dependencies(M);code=original.__code__;created.append((M,original,state,code))
   def timed(*args,**kwargs):
    raw_value=args[0]if args else kwargs.get("raw");unit=args[1]if len(args)>1 else kwargs.get("unit",False)
    key=None
    if type(raw_value)is bytes and type(unit)is bool:
     key=(raw_value,unit)
     if key not in key_rows:key_rows[key]=dict(input=pin(raw_value),unit=unit,calls=0,cpu_ns=0,successes=0,errors=0)
    t=time.process_time_ns();value=None;error=None
    try:value=original(*args,**kwargs);return value
    except BaseException as e:error=dict(type=type(e).__name__,message=str(e));raise
    finally:
     elapsed=time.process_time_ns()-t
     item=dict(input=None if key is None else key_rows[key]["input"],unit=unit if type(unit)is bool else None,cpu_ns=elapsed,error=error)
     if error is None:item.update(functions=value["functions"],blocks=value["blocks"],instructions=value["instructions"])
     calls.append(item)
     if key is not None:
      row=key_rows[key];row["calls"]+=1;row["cpu_ns"]+=elapsed;row["errors"if error else"successes"]+=1
   M.parse_source=timed
   return result
  C.load_modules=instrument;start=time.process_time_ns();wall=time.monotonic_ns()
  try:context=C.assemble(groups,fixed,Path(a["--base-assembly"]))
  finally:
   assembly_cpu=time.process_time_ns()-start;assembly_wall=time.monotonic_ns()-wall;C.load_modules=loader
   for M,original,state,code in created:
    M.parse_source=original;need(M.parse_source is original and original.__code__ is code and dependencies(M)==state,"original parser callable and dependencies restored")
   R["parser_calls"]=put(out/"COMPLETE_ORIGINAL_ASSEMBLY_PARSER_CALLS.json",dict(assembly_cpu_ns=assembly_cpu,assembly_wall_ns=assembly_wall,calls=calls,unique_inputs=list(key_rows.values()),original_builder=C.BUILDER,all_measured_results_from_original_parser=True,no_parsed_result_cache=True))
  need(len(created)==1 and C.load_modules is loader,"one original builder with composition loader restored")
  target=json.loads(read(a["--physical-parent-index"],q["c310_index"]));identities={}
  for g,d,n in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
   need(set(context["after"][g])==set(target[g])and len(context["after"][g])==n,"whole110 expected output membership")
   identities[g]={}
   for name,b in context["after"][g].items():
    need(pin(b)==ident(target[g][name])and b==read(Path(a["--physical-parent-assembly"])/d/name,target[g][name]),"all110 bytes equal recorded c310 endpoint")
    identities[g][name]=pin(b)
  R["all110_original_assembly_output"]=put(out/"COMPLETE110_RECONSTRUCTED_IDENTITIES.json",identities)
  hot=sorted(key_rows.values(),key=lambda x:x["cpu_ns"],reverse=True)
  R.update(status="PASS_READONLY_ORIGINAL_SETUP_PROFILE_ONLY",assembly_cpu_ns=assembly_cpu,assembly_wall_ns=assembly_wall,parser_call_count=len(calls),unique_input_count=len(key_rows),original_parser_cpu_ns=sum(r["cpu_ns"]for r in calls),hot_inputs=hot[:20],all110_original_output_equal=True,original_C_assemble_body_unchanged=True,all_original_parser_bindings_restored=True,source_qualification=None)
  exit_code=0
 except BaseException as e:R.update(status="FAIL_READONLY_ORIGINAL_SETUP_PROFILE_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  if C is not None and loader is not None:C.load_modules=loader
  for M,original,state,code in created:M.parse_source=original
  R.update(wall_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",R);ap=put(out/"ACTUAL.json",dict(exit_code=exit_code,report=rp,budget=BUDGET,wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"],pid=os.getpid()))
  print(json.dumps(dict(status=R["status"],report=rp,actual=ap),sort_keys=True),flush=True)
 return exit_code
if __name__=="__main__":raise SystemExit(main())
