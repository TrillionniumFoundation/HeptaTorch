#!/usr/bin/env python3
"""Original changed entry: exact header-only compiler diagnosis."""
import hashlib,importlib.util,json,os,re,resource,signal,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(600,600))
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
signal.alarm(600);os.nice(max(0,19-os.nice(0)))
started=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular file")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink","uid","gid")}
def read(p,w):
 before=phys(p);b=p.read_bytes();need(phys(p)==before,"stable complete input")
 z=pin(b)
 for k in("bytes","sha256","git_blob_sha"):
  if k in w:need(z[k]==w[k],"exact input "+str(p)+" "+k)
 return b,dict(**z,physical=before)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole saved readback");return pin(b)
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"request bound");q=json.loads(raw)
out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
save(out/"REQUEST.json",raw);save(out/"CONTROLLER.py",q["controller"].encode())
report=dict(schema="heptatorch.sgd.original-compiler.complete-body-isolation.v1",status="STARTED",processes=[],source_population_qualified=False,native_runtime_qualified=False,Torch_executed=False,original_failed_process_rerun=False,linker_executed=False,application_executed=False)
def checkpoint():
 tmp=out/"REPORT.partial";tmp.write_bytes(enc(report));tmp.replace(out/"REPORT.json")
try:
 report["inputs"]={};inputs={}
 for role in("unit","builder","inspector","compiler"):
  row=q[role];b,info=read(Path(row["path"]),row);inputs[role]=b;report["inputs"][role]=info
  save(out/"fixed-inputs"/(role+(".py"if role in("builder","inspector")else".bin"if role=="compiler"else".hepta")),b)
 B=types.ModuleType("original_complete_builder");B.__file__=q["builder"]["path"];exec(compile(inputs["builder"],q["builder"]["path"],"exec"),B.__dict__)
 S=types.ModuleType("original_stack_inspector");exec(compile(inputs["inspector"],"<original4962-byte-inspector>","exec"),S.__dict__)
 need(B.LIMITS==q["original14_limits"],"unchanged all14 limits")
 unit=inputs["unit"];parsed=B.parse_source(unit,unit=True);name=q["function"]
 need(len(parsed["signatures"])==173 and len(parsed["definitions"])==84 and len(parsed["imports"])==89,"original173/84/89")
 before=q["full_before"].encode();after=q["full_after"].encode()
 need(parsed["definitions"][name]==before and before.split(b"\n",1)[1]==after.split(b"\n",1)[1],"all instructions blocks operands and body bytes unchanged")
 old_head=before.split(b"\n",1)[0];new_head=after.split(b"\n",1)[0]
 need(old_head==q["old_header"].encode()and new_head==q["new_header"].encode()and unit.count(before)==1,"unique exact wholefunction relation")
 full=unit.replace(before,after);verify_full=full.replace(after,before)
 need(verify_full==unit and pin(full)==q["candidate_unit"],"entire unit forward/reverse")
 fullparsed=B.parse_source(full,unit=True)
 need(parsed["signatures"]==fullparsed["signatures"]and parsed["exports"]==fullparsed["exports"]and parsed["imports"]==fullparsed["imports"],"all original ABI/export/import equality")
 need(all(fullparsed["definitions"][n]==(after if n==name else b)for n,b in parsed["definitions"].items()),"all84 full bodies conserved except one header")
 headers={m[1].decode():m[0]for m in B.HEADER.finditer(unit)};need(len(headers)==173,"all originalheaders")
 external=b"".join(re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)\n$",b"external()\n",h)for n,h in headers.items()if n!=name)
 prefix=unit.split(b"\n",1)[0]+b"\nexports("+name.encode()+b")\n"+external
 fixtures=[("original_changed_entry",prefix+before),("candidate_header_single",prefix+after),("candidate_complete_unit",full)]
 tool=out/"fixed-original-compiler";save(tool,inputs["compiler"]);tool.chmod(0o500)
 report.update(schema="heptatorch.sgd.original-compiler.entry-header-diagnosis.v1",original14_limits=B.LIMITS,source_relation=q["relation"],child_timeout_seconds=120,controller_CPU_seconds=600,controller_alarm_seconds=600,controller_AS_bytes=4294967296)
 checkpoint()
 for label,payload in fixtures:
  directory=out/label;directory.mkdir()
  z=B.parse_source(payload,unit=True);need(z["signatures"]==parsed["signatures"],"same complete173 ABI")
  record=dict(name=label,input=save(directory/"input.hepta",payload),source_counts={k:z[k]for k in("functions","blocks","instructions")},started=False,stdout_EOF=False,stderr_EOF=False,object_validated=False)
  report["processes"].append(record);checkpoint();st=time.monotonic()
  try:
   process=subprocess.run([str(tool)],input=payload,capture_output=True,cwd=directory,env={"PATH":""},timeout=120)
   stdout,stderr=process.stdout,process.stderr
   record.update(started=True,exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,child_reaped=True,timed_out=False)
  except subprocess.TimeoutExpired as e:
   stdout,stderr=e.stdout or b"",e.stderr or b""
   record.update(started=True,timed_out=True,exit_code=None,child_reaped=True)
   save(directory/"stdout.original",stdout);save(directory/"stderr.original",stderr)
   record.update(elapsed_seconds=time.monotonic()-st,stdout=pin(stdout),stderr=pin(stderr));checkpoint();raise
  record.update(elapsed_seconds=time.monotonic()-st,stdout=save(directory/"stdout.original",stdout),stderr=save(directory/"stderr.original",stderr))
  if process.returncode==0 and not stderr:
   need(64<=len(stdout)<=B.LIMITS["object_bytes"]and stdout[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",stdout,16)[0]==1 and struct.unpack_from("<H",stdout,18)[0]==62,"original relocatable ELF gates")
   machine=S.inspect(payload,stdout);record["machine"]=save(directory/"MACHINE.json",enc(machine));record["object_validated"]=True
  save(directory/"TERMINAL.json",enc(record));checkpoint()
 need(len(report["processes"])==3 and all(x["started"]and x["stdout_EOF"]and x["stderr_EOF"]and x["child_reaped"]and not x["timed_out"]for x in report["processes"]),"all3 actual diagnostics")
 for role in inputs:read(Path(q[role]["path"]),q[role])
 report.update(status="PASS_COMPLETE_3_ENTRY_HEADER_DIAGNOSTICS_ONLY",actual_exit_codes=[x["exit_code"]for x in report["processes"]],header_only_change_resolves_original_unit_refusal=[x["exit_code"]for x in report["processes"]]==[2,0,0]and all(x["object_validated"]for x in report["processes"][1:]),all_input_identities_rechecked=True)
except BaseException as e:
 report.update(status="FAIL_DIAGNOSTIC_CONTROLLER",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,children_cpu_seconds=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
 checkpoint();print(json.dumps(report,sort_keys=True))
sys.exit(0 if report["status"]=="PASS_COMPLETE_3_ENTRY_HEADER_DIAGNOSTICS_ONLY"else 1)
