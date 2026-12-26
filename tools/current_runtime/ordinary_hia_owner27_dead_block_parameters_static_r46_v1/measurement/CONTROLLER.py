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
report=dict(status="PREPARING_TWO_UNIT_ABI_COMPILE_ONLY",owner=q["owner"],processes=[],no_link_or_native_or_Torch=True,no_full65_cold_qualification=True)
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
 H=json.loads(read(q["proposal_handoff"]["path"],q["proposal_handoff"]))
 scope=json.loads(read(q["source_static"]["path"],q["source_static"]))
 parent=json.loads(read(q["parent_static"]["path"],q["parent_static"]))
 historical=json.loads(read(q["existing_measurement_report"]["path"],q["existing_measurement_report"]))
 assert H["status"]=="STATIC_DEAD_BLOCK_PARAMETER_CANDIDATE_READY_FOR_TWO_OBJECT_COMPILE"
 assert proof["status"]=="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_STATIC_ONLY"
 assert contract["schema"]=="r46-owner27-internal-dead-block-parameters-compile-contract-v1"
 assert q["source_contract"]==H["source_contract"]==proof["source_contract"]
 assert q["proof_report"]==H["report"]and q["source_static"]==H["scope"]==proof["complete_scope"]
 assert q["parent_static"]==proof["frozen_final4415_index"]==contract["frozen_final4415_index"]
 assert parent["functions"]==4415 and parent["unit_count"]==64 and len(parent["source82"])==82 and len(parent["client14"])==14
 assert proof["unchanged_existing_functions"]==54 and proof["changed_function_count"]==62 and proof["removed_parameters"]==434 and proof["no_actual_source_cold_native_Torch_or_compiler"]
 assert scope["all_function_ABI_import_export_calls_unchanged"]and scope["all_operation_memory_call_FP_checked_trap_condition_return_bytes_unchanged"]and scope["all_block_order_and_targets_unchanged"]and scope["entry_parameters_retained"]and scope["certificate_verifier_does_not_use_liveness"]
 assert q["owner"]==contract["owner"]=="scan3920v1_27"
 assert set(contract["changed_functions"])==set(proof["changed_functions"])and len(contract["changed_functions"])==62
 assert not contract["new_functions"]and contract["all_operation_bytes_and_control_observations_unchanged"]and contract["removed_parameters"]==434
 assert q["baseline_object"]is None
 distinction=json.loads(read(H["public_graph_distinction"]["path"],H["public_graph_distinction"]))
 assert distinction["actual_final4415_parent"]==q["parent_static"]and distinction["no_previous_graph_object_used_as_current_baseline"]
 assert {k:distinction["public_graph_after"][k]for k in("bytes","sha256")}=={k:historical["products"]["after"]["source"][k]for k in("bytes","sha256")}
 for key in("transform","verifier","parser"):read(H[key]["path"],H[key])
 read(H["effects"]["path"],H["effects"])
 for key in("tests","test_report","transform_certificate","functions","membership"):read(H[key]["path"],H[key])
 B=read(q["builder"]["path"],q["builder"]);M=types.ModuleType("fixed_original_build_parser");M.__file__=q["builder"]["path"];exec(compile(B,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==q["limits"]==proof["original14limits"]==contract["limits"]
 assert M.COMPILER==q["compiler"]["sha256"]and q["timeout_seconds_per_tool"]==120
 C=read(q["compiler"]["path"],q["compiler"]);tool=Path(allowed_tool);tool.parent.mkdir(parents=True,exist_ok=False);tool.write_bytes(C);tool.chmod(0o500);assert read(tool)==C
 assert [x["label"]for x in q["requests"]]==["before","after"]
 bodies={x["label"]:read(x["stdin"]["path"],x["stdin"])for x in q["requests"]}
 parsed={n:M.parse_source(b,unit=True)for n,b in bodies.items()};a,b=parsed["before"],parsed["after"]
 assert set(contract["new_functions"])==set(contract["new_function_abis"])
 assert all(n in b["signatures"]and b["signatures"][n]==sig for n,sig in a["signatures"].items())
 assert [n for n in b["signatures"]if n in a["signatures"]]==list(a["signatures"])
 assert set(b["imports"])-set(a["imports"])==set(contract["new_imports"])
 assert all(b["imports"][n]==sig for n,sig in a["imports"].items())
 assert [n for n in b["imports"]if n in a["imports"]]==list(a["imports"])
 assert set(b["definitions"])-set(a["definitions"])==set(contract["new_functions"])
 assert set(a["definitions"])<=set(b["definitions"])
 assert {n for n,raw in a["definitions"].items()if b["definitions"][n]!=raw}==set(contract["changed_functions"])
 assert a["exports"]==contract["exports_before"]and b["exports"]==contract["exports_after"]
 for side in("before","after"):
  assert pin(bodies[side])==contract[side]["whole"]
  p=parsed[side];assert dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[side]))==contract[side]["counts"]
  source_key="tools/current_runtime/source/units/"+q["owner"]+".hepta"
  assert pin(bodies[side])=={k:H[side][k]for k in("bytes","sha256")}
  if side=="before":
   assert pin(bodies[side])=={k:parent["source82"][source_key][k]for k in("bytes","sha256")}
   assert pin(bodies[side])==dict(bytes=633323,sha256="583e5833d59766a0a43f0c5a32cecd92cec88efdd86ebedb0ea563537f788550")
 for n,pair in contract["changed_functions"].items():
  assert pin(a["definitions"][n])==pair["before"]
  assert pin(b["definitions"][n])==pair["after"]
 for n,p in contract["new_functions"].items():assert b["definitions"][n]==read(p["path"],p)
 for n,hp in contract["new_functions"].items():
  hb=read(hp["path"],hp);hs=M.signature(M.HEADER.match(hb))
  assert b["signatures"][n]==hs and repr(hs)==contract["new_function_abis"][n]
 assert set(contract["changed_functions"])==set(contract["changed_function_abis"])
 for n,sig in contract["changed_function_abis"].items():assert repr(a["signatures"][n])==repr(b["signatures"][n])==sig
 assert len(b["signatures"])<=M.LIMITS["functions"]
 assert contract["new_exported_functions"]==[n for n in b["exports"]if n not in a["exports"]]
 assert [n for n in b["exports"]if n in a["exports"]]==a["exports"]
 for n,v in contract["new_import_providers"].items():
  hb=read(v["body"]["path"],v["body"]);assert b["imports"][n]==M.signature(M.HEADER.match(hb))
 pair=json.loads(read(contract["whole_owner_inverse"]["path"],contract["whole_owner_inverse"]))
 assert pair["whole_before"].encode()==bodies["before"]and pair["whole_after"].encode()==bodies["after"]
 rebuilt=pair["whole_before"]
 for e in pair["edits"]:
  at=e["offset"];assert rebuilt[at:at+len(e["before"])]==e["before"]
  rebuilt=rebuilt[:at]+e["after"]+rebuilt[at+len(e["before"]):]
 assert rebuilt==pair["whole_after"]
 inverse=rebuilt
 for e in reversed(pair["edits"]):
  at=e["offset"];assert inverse[at:at+len(e["after"])]==e["after"]
  inverse=inverse[:at]+e["before"]+inverse[at+len(e["after"]):]
 assert inverse==pair["whole_before"]
 slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
 after_slots=[dict(name=n,ordinal=i,signature=repr(b["signatures"][n]))for i,n in enumerate(b["signatures"])if n in a["imports"]]
 assert slots==after_slots==contract["unchanged_external_import_slots"]
 assert contract["symbol_names"]==sorted(set(a["definitions"])|set(b["definitions"]))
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
  if label=="before"and q["baseline_object"]is not None:assert pin(obj)==q["baseline_object"]
  metrics=elf_section_symbols(obj,contract["symbol_names"])
  defined_symbols={r["name"]for r in metrics["symbols"]if r["section"]!=0}
  assert set(parsed[label]["definitions"])<=defined_symbols
  products[label]=dict(source=dict(path=str(O/(label+".hepta")),**pin(raw)),object=dict(path=str(O/(label+".o")),**pin(read(O/(label+".o")))),stderr=dict(path=str(O/(label+".stderr")),**pin(read(O/(label+".stderr")))),elf=metrics,external_relocations=relas)
 assert len(launches)==len(report["processes"])==len(pipe_write_opens)==2 and not pipe_setup_active and read(tool)==C and read(q["compiler"]["path"],q["compiler"])==C
 report["exact_subprocess_stdin_FIFO_write_opens"]=pipe_write_opens
 text_delta=products["after"]["elf"]["text_bytes"]-products["before"]["elf"]["text_bytes"]
 object_delta=products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]
 assert all(r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 for r in report["processes"])
 finish_watch()
 report.update(status="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_ABI_COMPILE_ONLY",controller=cp,request=qp,source_contract=q["source_contract"],proof_report=q["proof_report"],source_static=q["source_static"],frozen_final4415_parent=q["parent_static"],compiler=q["compiler"],compiler_snapshot=dict(path=str(tool),**pin(C)),original14_limits=M.LIMITS,products=products,text_bytes_delta=text_delta,object_bytes_delta=object_delta,optimization_result_measured_without_a_text_decrease_gate=True,whole_runtime_stack_and_link_not_qualified=True,no_machine_image_gain_claim=True,no_behavior_qualification=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))
 save();rp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=rp,status=report["status"],text_bytes_delta=text_delta,object_bytes_delta=object_delta,products=products),sort_keys=True),flush=True)
except BaseException as e:
 report.update(status="FAIL_TWO_UNIT_ABI_COMPILE_ONLY",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_launch_count=len(launches))
 save();put(O/"FAILURE.json",enc(report));put(O/"FAILED_ALL_INPUTS.json",enc(watch));raise
