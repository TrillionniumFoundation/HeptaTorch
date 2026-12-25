import ast,copy,hashlib,json,os,re,stat,struct,subprocess,sys,time,traceback,types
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
report=dict(status="PREPARING_TWO_OWNER19_NLL_LOCAL_CONSTANT_OBJECT_MEASUREMENT",processes=[],no_link_or_native_or_Torch=True,no_full65_cold_qualification=True)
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
 contract=json.loads(read(q["source_contract"]["path"],q["source_contract"]))
 proof=json.loads(read(q["proof_report"]["path"],q["proof_report"]))
 assert proof["status"]=="PASS_FINITE_NLL_REDUCED_NINE_LOCAL_CONSTANT_REUSE_STATIC_ONLY"
 B=read(q["builder"]["path"],q["builder"]);M=types.ModuleType("fixed_original_build_parser");M.__file__=q["builder"]["path"];exec(compile(B,M.__file__,"exec"),M.__dict__)
 scope=json.loads(read(proof["scope"]["path"],proof["scope"]))
 whole=json.loads(read(proof["inverse"]["path"],proof["inverse"]))
 effect=json.loads(read(proof["effects"]["path"],proof["effects"]))
 assert scope["status"]=="PASS_EXISTING_CALLER_GUARDED_F32_RANK_NOT_GREATER_THAN2_SCOPE"
 assert effect["status"]=="PASS_COMPLETE23_BLOCK_ALL_U64_CONSTANT_REUSE_EQUIVALENCE"
 assert len(effect["blocks"])==23 and effect["ordered_events"]==49 and effect["expanded_events"]==89 and len(effect["original10_helper_calls"])==10
 assert len(whole["whole_function"]["edits"])==9 and whole["whole_function"]["full_function_forward_reverse"]
 assert M.LIMITS==q["limits"]==proof["original14_limits"]==contract["limits"]
 assert M.COMPILER==q["compiler"]["sha256"]and q["timeout_seconds_per_tool"]==120
 C=read(q["compiler"]["path"],q["compiler"]);tool=Path(allowed_tool);tool.parent.mkdir(parents=True,exist_ok=False);tool.write_bytes(C);tool.chmod(0o500);assert read(tool)==C
 assert [x["label"]for x in q["requests"]]==["before","after"]
 bodies={x["label"]:read(x["stdin"]["path"],x["stdin"])for x in q["requests"]}
 parsed={n:M.parse_source(b,unit=True)for n,b in bodies.items()};a,b=parsed["before"],parsed["after"]
 targets=contract["targets"];helper=contract["helper"]
 assert targets==["classnll3410_forward_reduced"]and helper=="capacity_f32_nll_dimensions_r46_v1"and contract["owner"]=="scan3920v1_19"
 assert b["signatures"]==a["signatures"]and list(b["signatures"])==list(a["signatures"])
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])
 assert b["exports"]==a["exports"]and set(b["definitions"])==set(a["definitions"])
 assert {n for n,raw in a["definitions"].items()if b["definitions"][n]!=raw}==set(targets)
 hp=proof["functions"]["unchanged_existing_helper"]
 assert a["definitions"][helper]==b["definitions"][helper]==read(hp["path"],hp)
 assert a["calls"]==b["calls"]
 sequence={side:[n.decode()for n in M.CALL.findall(bodies[side])]for side in("before","after")}
 assert sequence["before"]==sequence["after"]
 external_sequence={side:[n for n in sequence[side]if n in parsed[side]["imports"]]for side in("before","after")}
 assert external_sequence["before"]==external_sequence["after"]
 assert pin(enc(external_sequence["before"]))==contract["ordered_external_call_sequence"]
 for side in("before","after"):
  assert pin(bodies[side])==contract[side]["whole"]
  p=parsed[side];assert dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[side]))==contract[side]["counts"]
  assert {n:sorted(p["calls"][n])for n in targets}==contract[side]["target_calls"]
  fp=proof["functions"][side];assert p["definitions"][targets[0]]==read(fp["path"],fp)
  assert sum(n.decode()in p["imports"]for n in re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',bodies[side]))==contract["external_call_sites"][side]
  assert {n:sum(x.decode()in p["imports"]for x in M.CALL.findall(body))for n,body in p["definitions"].items()}==contract["external_calls_by_definition"][side]
  assert {n:external_sequence[side].count(n)for n in sorted(p["imports"])if n in external_sequence[side]}==contract["external_calls_by_callee"][side]
 assert M.LIMITS["parameters"]==16
 assert a["functions"]==b["functions"]==114 and len(a["signatures"])==len(b["signatures"])==226 and a["blocks"]==b["blocks"]==1030
 assert a["instructions"]==4647 and b["instructions"]==4638 and proof["function_instruction_delta"]==-9
 assert len(bodies["after"])-len(bodies["before"])==proof["function_source_delta"]==proof["whole_owner_source_delta"]==-774
 assert contract["external_call_sites"]["before"]==contract["external_call_sites"]["after"]==760
 assert proof["baseline_kind"]=="frozen_five_increment_owner19_only"and pin(bodies["before"])=={k:proof["baseline_unit"][k]for k in("bytes","sha256")}
 assert whole["whole_owner_before"].encode()==bodies["before"]and whole["whole_owner_after"].encode()==bodies["after"]
 assert whole["whole_function"]["whole_before"].encode()==a["definitions"][targets[0]]and whole["whole_function"]["whole_after"].encode()==b["definitions"][targets[0]]
 forward=bodies["before"];reverse=bodies["after"]
 for n in targets:
  tb=a["definitions"][n];ta=b["definitions"][n];assert forward.count(tb)==1;forward=forward.replace(tb,ta,1)
 for n in reversed(targets):
  tb=a["definitions"][n];ta=b["definitions"][n];assert reverse.count(ta)==1;reverse=reverse.replace(ta,tb,1)
 assert forward==bodies["after"]and reverse==bodies["before"]
 assert contract["exports_before"]==contract["exports_after"]and bodies["before"].count(contract["exports_before"].encode())==1 and bodies["after"].count(contract["exports_after"].encode())==1
 slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
 assert slots==contract["unchanged_external_import_slots"]
 products={}

 for request in q["requests"]:
  label=request["label"];raw=bodies[label]
  assert request["argv"]==[allowed_tool]and request["cwd"]==str(O)and request["env"]=={"PATH":""}and request["timeout_seconds"]==120
  put(O/(label+".hepta"),raw);pipe_setup_active=True
  try:obj=run(tool,raw,label,O/(label+".o"))
  finally:pipe_setup_active=False
  require(len(obj)<=M.LIMITS["object_bytes"]and struct.unpack_from("<H",obj,16)[0]==1,"invalid or oversized relocatable object")
  header=struct.unpack_from("<Q",obj,40)[0];stride,nsections=struct.unpack_from("<HH",obj,58);relas=0
  for i in range(nsections):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,header+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
  assert relas==contract["external_call_sites"][label]
  metrics=elf_section_symbols(obj,targets)
  products[label]=dict(source=dict(path=str(O/(label+".hepta")),**pin(raw)),object=dict(path=str(O/(label+".o")),**pin(read(O/(label+".o")))),stderr=dict(path=str(O/(label+".stderr")),**pin(read(O/(label+".stderr")))),elf=metrics,external_relocations=relas)
 assert len(launches)==len(report["processes"])==len(pipe_write_opens)==2 and not pipe_setup_active and read(tool)==C and read(q["compiler"]["path"],q["compiler"])==C
 report["exact_subprocess_stdin_FIFO_write_opens"]=pipe_write_opens
 text_delta=products["after"]["elf"]["text_bytes"]-products["before"]["elf"]["text_bytes"]
 object_delta=products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]
 assert all(r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 for r in report["processes"])
 finish_watch()
 report.update(status="PASS_TWO_OWNER19_NLL_LOCAL_CONSTANT_OBJECTS_TEXT_DECREASE"if text_delta<0 else"REJECT_NON_IMPROVING_OWNER19_NLL_LOCAL_CONSTANT_TEXT",controller=cp,request=qp,source_contract=q["source_contract"],proof_report=q["proof_report"],compiler=q["compiler"],compiler_snapshot=dict(path=str(tool),**pin(C)),original14_limits=M.LIMITS,products=products,text_bytes_delta=text_delta,object_bytes_delta=object_delta,candidate_has_measured_text_decrease=text_delta<0,candidate_stopped_if_no_text_decrease=text_delta>=0,whole_runtime_stack_and_link_not_qualified=True,no_machine_image_gain_claim=True,no_behavior_qualification=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))
 save();rp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=rp,status=report["status"],text_bytes_delta=text_delta,object_bytes_delta=object_delta,products=products),sort_keys=True),flush=True)
except BaseException as e:
 report.update(status="FAIL_TWO_OWNER19_NLL_LOCAL_CONSTANT_OBJECT_MEASUREMENT",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_launch_count=len(launches))
 save();put(O/"FAILURE.json",enc(report));put(O/"FAILED_ALL_INPUTS.json",enc(watch));raise
