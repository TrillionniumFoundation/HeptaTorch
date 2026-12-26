import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

def require(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
q=json.load(sys.stdin);O=Path(q["output"]);out=O;O.mkdir(parents=True,exist_ok=False)
allowed_tool=str(O/"toolchain"/"stack-module-compiler");launches=[];pipe_setup_active=False;pipe_write_opens=[]
def audit(event,args):
 if event=="subprocess.Popen":
  exe,argv,cwd,env=args
  assert exe==allowed_tool and argv==[allowed_tool]and str(cwd)==str(O)and env=={"PATH":""}
  assert pipe_setup_active and len(pipe_write_opens)==len(launches)+1
  launches.append((exe,argv,str(cwd),env));assert len(launches)<=2
 elif event.startswith(("socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(event)
 if event=="open":
  p,m,f=args;writing=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:
   if type(p)is int:
    assert p>=3 and pipe_setup_active and len(launches)<2 and len(pipe_write_opens)==len(launches),(event,p)
    ps=os.fstat(p);assert stat.S_ISFIFO(ps.st_mode),(event,p,ps.st_mode)
    pipe_name=os.readlink("/proc/self/fd/"+str(p));digits=pipe_name[6:-1]
    assert pipe_name.startswith("pipe:[")and pipe_name.endswith("]")and digits.isascii()and digits.isdigit(),(event,p,pipe_name)
    pipe_write_opens.append(dict(fd=p,mode=m,flags=f,anonymous_pipe=pipe_name,st_mode=str(ps.st_mode),st_dev=str(ps.st_dev),st_ino=str(ps.st_ino)))
   else:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),(event,p)
 if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):
  assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O),(event,args[0])
  if event=="os.rename":assert Path(os.fsdecode(args[1])).absolute().is_relative_to(O)
sys.addaudithook(audit)
cp=put(O/"CONTROLLER.py",read(q["controller"]["path"],q["controller"]));assert cp["sha256"]==pin(Path(__file__).read_bytes())["sha256"]
qp=put(O/"REQUEST.json",enc(q))
report=dict(status="PREPARING_MEAN_OVERLOAD_ONE_OBJECT_COMPILE_ONLY",owner=q["owner"],processes=[],no_link_or_native_or_Torch=True,no_full65_cold_qualification=True)
def save():
 tmp=O/"PROCESS_STATUS.json.tmp";tmp.write_bytes(enc(report));tmp.replace(O/"PROCESS_STATUS.json")
def run(tool, payload, label, stdout_path):
    record = {"name": label, "input_sha256": sha(payload), "input_bytes": len(payload),
              "started": False, "stdout_EOF": False, "stderr_EOF": False}
    report["processes"].append(record)
    save()
    started = time.monotonic()
    try:
        process = subprocess.run([str(tool)], input=payload, capture_output=True,
                                 cwd=out, env={"PATH": ""}, timeout=120)
        record.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        stdout, stderr = process.stdout, process.stderr
    except subprocess.TimeoutExpired as error:
        record.update(started=True, timed_out=True, elapsed_seconds=time.monotonic() - started)
        stdout_path.write_bytes(error.stdout or b"")
        (out / (label + ".stderr")).write_bytes(error.stderr or b"")
        raise
    stdout_path.write_bytes(stdout)
    (out / (label + ".stderr")).write_bytes(stderr)
    record.update(elapsed_seconds=time.monotonic() - started, stdout_bytes=len(stdout),
                  stdout_sha256=sha(stdout), stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
    save()
    require(process.returncode == 0 and not stderr, "native tool refused: " + label)
    require(len(stdout) >= 64 and stdout[:6] == b"\x7fELF\x02\x01"
            and struct.unpack_from("<H", stdout, 18)[0] == 62, "invalid x86-64 ELF: " + label)
    return stdout

def elf_section_symbols(raw,wanted):
 off=struct.unpack_from("<Q",raw,40)[0];stride,count,si=struct.unpack_from("<HHH",raw,58);sh=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)for i in range(count)]
 names=raw[sh[si][4]:sh[si][4]+sh[si][5]]
 def word(tab,at):return tab[at:tab.index(b"\0",at)].decode()
 out={"text_bytes":0,"symbols":[]}
 for h in sh:
  if h[2]&4:out["text_bytes"]+=h[5]
  if h[1]==2:
   t=sh[h[6]];tab=raw[t[4]:t[4]+t[5]]
   for at in range(h[4],h[4]+h[5],h[9]):
    no,typ,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,at);name=word(tab,no)
    if any(n in name for n in wanted):out["symbols"].append({"name":name,"bytes":size,"value":value,"section":section,"type":typ})
 return out


try:
 H=json.loads(read(q["proposal_handoff"]["path"],q["proposal_handoff"]))
 proof=json.loads(read(q["proof_report"]["path"],q["proof_report"]))
 assert H["status"]=="STATIC_CANDIDATE_ONLY" and proof["status"]=="PASS_NATIVE_MEAN_OVERLOAD_CANDIDATE_STATIC_PREPARATION"
 assert H["report"]==q["proof_report"] and H["whole_inverse"]==proof["whole_inverse"]==q["whole_inverse"]
 assert set(proof["changed_HIA_functions"])=={"f32_multiaxis_reduce_nograd_r46_v1","native_f32_owned_graph_query_r46_v1"}
 assert proof["unchanged_HIA_functions"]==114 and proof["function_ABI_and_import_export_declarations_unchanged"]
 assert proof["actual_compile"] is None and proof["actual_source"] is None and proof["actual_cold"] is None
 inverse=json.loads(read(q["whole_inverse"]["path"],q["whole_inverse"]))
 bodies={side:read(H["files"]["owner"][side]["path"],H["files"]["owner"][side]) for side in ("before","after")}
 for name in ("owner","client"):
  before=read(H["files"][name]["before"]["path"],H["files"][name]["before"])
  after=read(H["files"][name]["after"]["path"],H["files"][name]["after"])
  assert inverse["whole_before"][name].encode()==before and inverse["whole_after"][name].encode()==after
  v=before.decode()
  for e in inverse["plan"][name]["edits"]:
   assert v.count(e["before"])==1;v=v.replace(e["before"],e["after"],1)
  assert v.encode()==after
  for e in reversed(inverse["plan"][name]["edits"]):
   assert v.count(e["after"])==1;v=v.replace(e["after"],e["before"],1)
  assert v.encode()==before
 B=read(q["builder"]["path"],q["builder"]);M=types.ModuleType("fixed_original_build_parser");M.__file__=q["builder"]["path"];exec(compile(B,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==q["limits"]==proof["limits"] and M.COMPILER==q["compiler"]["sha256"]
 assert q["timeout_seconds_per_tool"]==120 and len(q["requests"])==1
 parsed={side:M.parse_source(raw,unit=True) for side,raw in bodies.items()};a,b=parsed["before"],parsed["after"]
 for k in ("signatures","imports","exports","functions"):assert a[k]==b[k],k
 assert list(a["definitions"])==list(b["definitions"])
 assert {n for n in a["definitions"] if a["definitions"][n]!=b["definitions"][n]}==set(proof["changed_HIA_functions"])
 assert len(b["signatures"])==244 and b["functions"]==116
 for side in ("before","after"):
  p=parsed[side]
  assert {k:p[k] for k in ("functions","blocks","instructions")}==proof["owner_counts_"+side]
  assert pin(bodies[side])==proof["owner_"+side]
  assert len(bodies[side])<=M.LIMITS["source_bytes"] and len(p["signatures"])<=M.LIMITS["functions"] and p["blocks"]<=M.LIMITS["blocks"] and p["instructions"]<=M.LIMITS["instructions"]
 baseline=json.loads(read(q["existing_measurement_report"]["path"],q["existing_measurement_report"]))
 assert q["baseline_label"]=="after" and q["baseline_process_index"]==1
 assert baseline["status"]=="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_ABI_COMPILE_ONLY" and baseline["compiler"]==q["compiler"] and baseline["original14_limits"]==M.LIMITS
 assert baseline["products"][q["baseline_label"]]["object"]==q["baseline_object"]
 assert {k:baseline["products"][q["baseline_label"]]["source"][k]for k in("bytes","sha256")}==pin(bodies["before"])
 assert baseline["processes"][q["baseline_process_index"]]["exit_code"]==0 and baseline["processes"][q["baseline_process_index"]]["input_sha256"]==pin(bodies["before"])["sha256"]
 baseline_raw=read(q["baseline_object"]["path"],q["baseline_object"])
 before_metrics=elf_section_symbols(baseline_raw,sorted(a["definitions"]))
 assert before_metrics==baseline["products"][q["baseline_label"]]["elf"] and baseline["products"][q["baseline_label"]]["external_relocations"]==981
 C=read(q["compiler"]["path"],q["compiler"]);tool=Path(allowed_tool);tool.parent.mkdir(parents=True,exist_ok=False);tool.write_bytes(C);tool.chmod(0o500);assert read(tool)==C
 request=q["requests"][0];assert request["label"]=="after" and request["stdin"]==H["files"]["owner"]["after"]
 assert request["argv"]==[allowed_tool] and request["cwd"]==str(O) and request["env"]=={"PATH":""} and request["timeout_seconds"]==120
 put(O/"after.hepta",bodies["after"]);pipe_setup_active=True
 try:obj=run(tool,bodies["after"],"after",O/"after.o")
 finally:pipe_setup_active=False
 require(len(obj)<=M.LIMITS["object_bytes"] and struct.unpack_from("<H",obj,16)[0]==1,"invalid or oversized relocatable object")
 header=struct.unpack_from("<Q",obj,40)[0];stride,nsections=struct.unpack_from("<HH",obj,58);relas=0
 for i in range(nsections):
  h=struct.unpack_from("<IIQQQQIIQQ",obj,header+i*stride)
  if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==proof["external_calls_after"]==983
 metrics=elf_section_symbols(obj,sorted(b["definitions"]));defined={r["name"]for r in metrics["symbols"]if r["section"]!=0}
 assert set(b["definitions"])<=defined
 assert len(launches)==len(report["processes"])==len(pipe_write_opens)==1 and not pipe_setup_active and read(tool)==C
 text_delta=metrics["text_bytes"]-before_metrics["text_bytes"];object_delta=len(obj)-len(baseline_raw)
 finish_watch()
 report.update(status="PASS_MEAN_OVERLOAD_ONE_OBJECT_COMPILE_ONLY",controller=cp,request=qp,proof_report=q["proof_report"],proposal_handoff=q["proposal_handoff"],compiler=q["compiler"],compiler_snapshot=dict(path=str(tool),**pin(C)),original14_limits=M.LIMITS,actual_compiler_launches=1,baseline_reused_without_recompile=dict(report=q["existing_measurement_report"],object=q["baseline_object"],source=pin(bodies["before"]),elf=before_metrics),products={"after":dict(source=dict(path=str(O/"after.hepta"),**pin(bodies["after"])),object=dict(path=str(O/"after.o"),**pin(obj)),stderr=dict(path=str(O/"after.stderr"),**pin(read(O/"after.stderr"))),elf=metrics,external_relocations=relas)},text_bytes_delta=text_delta,object_bytes_delta=object_delta,exact_subprocess_stdin_FIFO_write_opens=pipe_write_opens,no_full65_cold_qualification=True,no_link_or_native_or_Torch=True,no_behavior_qualification=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))
 save();rp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=rp,status=report["status"],text_bytes_delta=text_delta,object_bytes_delta=object_delta,object=report["products"]["after"]["object"]),sort_keys=True),flush=True)
except BaseException as e:
 report.update(status="FAIL_MEAN_OVERLOAD_ONE_OBJECT_COMPILE_ONLY",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_launch_count=len(launches))
 save();put(O/"FAILURE.json",enc(report));put(O/"FAILED_ALL_INPUTS.json",enc(watch));raise
