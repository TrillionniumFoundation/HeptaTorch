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
cp=put(O/"CONTROLLER.py",q["controller_utf8"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items() if k!="controller_utf8"}))
report=dict(status="PREPARING_SHARED_EXPANSION_LOCAL_MEASUREMENT",owner="scan3920v1_15",host="desktop",processes=[],no_link_or_native_or_Torch=True,no_full65_cold_qualification=True)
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
 original=read(q["original_controller"]["path"],q["original_controller"]).decode()
 def functions(raw):
  tree=ast.parse(raw);lines=raw.splitlines(keepends=True)
  return {node.name:"".join(lines[node.lineno-1:node.end_lineno]) for node in tree.body if isinstance(node,ast.FunctionDef)}
 original_functions=functions(original);current_functions=functions(q["controller_utf8"])
 retained=("pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols")
 assert all(current_functions[n]==original_functions[n] for n in retained)
 builder=read(q["builder"]["path"],q["builder"]);M=types.ModuleType("fixed_build_parser");M.__file__=q["builder"]["path"];exec(compile(builder,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==q["limits"] and M.COMPILER==q["compiler"]["sha256"]
 verifier=read(q["verifier"]["path"],q["verifier"]);V=types.ModuleType("shared_expansion_verifier");exec(compile(verifier,q["verifier"]["path"],"exec"),V.__dict__)
 bodies={name:read(p["path"],p) for name,p in q["sources"].items()}
 parsed={name:M.parse_source(raw,unit=True) for name,raw in bodies.items()};a,b=parsed["before"],parsed["after"]
 assert a["signatures"]==b["signatures"] and a["imports"]==b["imports"] and a["exports"]==b["exports"]
 assert list(a["signatures"])==list(b["signatures"]) and list(a["imports"])==list(b["imports"])
 assert set(a["definitions"])==set(b["definitions"])
 changed=[n for n in a["definitions"] if a["definitions"][n]!=b["definitions"][n]]
 assert changed==["sd_backward"]
 old=a["definitions"]["sd_backward"];new=b["definitions"]["sd_backward"]
 assert bodies["before"].count(old)==1 and bodies["after"].count(new)==1
 assert bodies["before"].replace(old,new)==bodies["after"] and bodies["after"].replace(new,old)==bodies["before"]
 checked=V.verify(old.decode(),new.decode());sp=put(O/"STATIC_REVIEW.json",enc(checked))
 inverse=put(O/"WHOLE_FUNCTION_FORWARD_INVERSE.json",enc(dict(function="sd_backward",whole_before=old.decode(),whole_after=new.decode(),before=pin(old),after=pin(new),owner_before=pin(bodies["before"]),owner_after=pin(bodies["after"]),single_whole_function_replacement=True)))
 C=read(q["compiler"]["path"],q["compiler"]);tool=Path(allowed_tool);tool.parent.mkdir(parents=True,exist_ok=False);tool.write_bytes(C);tool.chmod(0o500);assert read(tool)==C
 products={}
 for label in ("before","after"):
  raw=bodies[label];put(O/(label+".hepta"),raw);pipe_setup_active=True
  try:obj=run(tool,raw,label,O/(label+".o"))
  finally:pipe_setup_active=False
  assert len(obj)<=M.LIMITS["object_bytes"] and struct.unpack_from("<H",obj,16)[0]==1
  if label=="before":assert pin(obj)==q["recorded_baseline_object"]
  header=struct.unpack_from("<Q",obj,40)[0];stride,nsections=struct.unpack_from("<HH",obj,58);relocations=0
  for i in range(nsections):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,header+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  expected_calls=sum(target.decode() in parsed[label]["imports"] for target in M.CALL.findall(raw))
  assert relocations==expected_calls
  metrics=elf_section_symbols(obj,sorted(a["definitions"]))
  assert set(parsed[label]["definitions"])<={r["name"] for r in metrics["symbols"] if r["section"]!=0}
  products[label]=dict(source=dict(path=str(O/(label+".hepta")),**pin(raw)),object=dict(path=str(O/(label+".o")),**pin(read(O/(label+".o")))),stderr=dict(path=str(O/(label+".stderr")),**pin(read(O/(label+".stderr")))),elf=metrics,external_relocations=relocations)
 assert len(launches)==len(report["processes"])==len(pipe_write_opens)==2 and not pipe_setup_active
 before_symbols={r["name"]:r["bytes"] for r in products["before"]["elf"]["symbols"]}
 after_symbols={r["name"]:r["bytes"] for r in products["after"]["elf"]["symbols"]}
 assert set(before_symbols)==set(after_symbols)
 changed_sizes=[name for name in before_symbols if before_symbols[name]!=after_symbols[name]]
 assert changed_sizes==["sd_backward"],changed_sizes
 text_delta=products["after"]["elf"]["text_bytes"]-products["before"]["elf"]["text_bytes"]
 object_delta=products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]
 assert text_delta<0 and object_delta<0,(text_delta,object_delta)
 assert all(r["started"] and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 for r in report["processes"])
 assert read(q["compiler"]["path"],q["compiler"])==C and read(tool)==C
 finish_watch()
 report.update(status="PASS_SHARED_EXPANSION_SOURCE_AND_LOCAL_COMPILE_SIZE_DECREASE",controller=cp,request=qp,static_review=sp,whole_function_inverse=inverse,compiler=q["compiler"],compiler_snapshot=dict(path=str(tool),**pin(C)),original14_limits=M.LIMITS,unchanged_original_control_functions=list(retained),exact_subprocess_stdin_FIFO_write_opens=pipe_write_opens,products=products,text_bytes_delta=text_delta,object_bytes_delta=object_delta,changed_symbol="sd_backward",changed_symbol_before=before_symbols["sd_backward"],changed_symbol_after=after_symbols["sd_backward"],source_counts={k:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[k])) for k,p in parsed.items()},all_inputs=put(O/"ALL_INPUTS.json",enc(watch)),whole_runtime_capacity_closed=False,numeric_behavior_execution=False,no_qualification_transferred=True)
 save();rp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=rp,status=report["status"],text_bytes_delta=text_delta,object_bytes_delta=object_delta,changed_symbol_before=report["changed_symbol_before"],changed_symbol_after=report["changed_symbol_after"],before_object=products["before"]["object"],after_object=products["after"]["object"]),sort_keys=True),flush=True)
except BaseException as error:
 report.update(status="FAIL_SHARED_EXPANSION_LOCAL_MEASUREMENT",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),compiler_launch_count=len(launches))
 save();put(O/"FAILURE.json",enc(report));raise
