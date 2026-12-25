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
report=dict(status="PREPARING_TWO_OWNER19_NLL_CASCADE_PREDICATE_OBJECT_MEASUREMENT",processes=[],no_link_or_native_or_Torch=True,no_full65_cold_qualification=True)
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

def derive_cascade_contract(q,proof):
 def rd(e):return read(e["path"],e)
 def module(raw,name,path=None):
  m=types.ModuleType(name);m.__file__=path or("<"+name+">");exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 assert proof["status"]=="PASS_FINITE_SEVENTH_OWNER_NLL_CASCADE_PREDICATE_STATIC_ONLY"
 assert proof["actual_source"]is None and proof["actual_cold"]is None and proof["actual_object_measurement"]is None
 M=module(rd(q["builder"]),"fixed_original_build_parser",q["builder"]["path"])
 I=module(rd(proof["parser"]),"original_typed_parser")
 T=module(rd(proof["transform"]),"frozen_predicate_transform")
 V=module(rd(proof["verifier"]),"frozen_predicate_verifier")
 assert M.LIMITS==q["limits"]==proof["all14_limits"]and len(M.LIMITS)==14
 assert M.COMPILER==q["compiler"]["sha256"]and q["timeout_seconds_per_tool"]==120
 whole=json.loads(rd(proof["inverse"]));scope=json.loads(rd(proof["scope"]));effect=json.loads(rd(proof["effect"]));capacity=json.loads(rd(proof["capacity"]))
 assert capacity["all14_limits"]==M.LIMITS and len(capacity["parent_source82"])==82 and len(capacity["parent_client14"])==14
 assert len(capacity["after_local_owner_projection"])==64 and len(capacity["module_DAG_before_and_after"])==64
 target="classnll3410_forward_reduced";helper="capacity_f32_nll_cascade_predicate_r46_v1";dimensions="capacity_f32_nll_dimensions_r46_v1";mask="classnll3410_batch_mask";owner="scan3920v1_19"
 assert [x["label"]for x in q["requests"]]==["before","after"]
 bodies={x["label"]:rd(x["stdin"])for x in q["requests"]}
 assert pin(bodies["before"])=={"bytes":411324,"sha256":"515e5f01d4332ec429be7e73170d70232da2958bd5cfb2bdbf263d8ab07787ed"}
 assert pin(bodies["after"])=={"bytes":410988,"sha256":"ac2d99b7186aae140c7a9623a88ebd9e53a51234a83fb7cba5303835ac2cc985"}
 parsed={side:M.parse_source(raw,unit=True)for side,raw in bodies.items()};a,b=parsed["before"],parsed["after"]
 assert all(b["signatures"][n]==v for n,v in a["signatures"].items())and list(b["signatures"])==list(a["signatures"])+[helper]
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])
 assert b["exports"]==a["exports"]+[helper]and set(b["definitions"])==set(a["definitions"])|{helper}
 assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}=={target}
 assert set(a["exports"])==set(a["definitions"])and set(b["exports"])==set(b["definitions"])
 for side in("before","after"):
  assert parsed[side]["definitions"][target]==rd(proof["functions"][side])
 assert b["definitions"][helper]==rd(proof["functions"]["new_helper"])
 for n,k in((dimensions,"dimensions"),(mask,"mask")):assert a["definitions"][n]==b["definitions"][n]==rd(proof["functions"][k])
 before=a["definitions"][target].decode();after=b["definitions"][target].decode();hb=b["definitions"][helper].decode()
 transformed,new_helper,delta=T.transform(I,before)
 assert transformed==after and new_helper==hb and enc(delta)==enc(whole["whole_function"])
 sigs={n:tuple(tuple(x.decode()for x in part)for part in sig)for n,sig in b["signatures"].items()}
 recomputed=V.verify(I,before,after,hb,a["definitions"][dimensions].decode(),sigs)
 assert enc(recomputed)==enc(effect)and effect["opaque_events"]==49 and effect["expanded_events"]==89
 assert len(effect["blocks"])==23 and len(effect["predicate_sites"])==7 and len(effect["original10_dimension_sites"])==10
 assert effect["all_double96_reads_independent"]and effect["all_carry_FP_blocks_and_finish_and_error_records_unchanged"]
 assert whole["whole_owner_before"].encode()==bodies["before"]and whole["whole_owner_after"].encode()==bodies["after"]
 eb=("exports("+",".join(a["exports"])+")\n").encode();ea=("exports("+",".join(b["exports"])+")\n").encode()
 assert whole["exports_before"].encode()==eb and whole["exports_after"].encode()==ea and whole["whole_new_helper"]==hb
 assert bodies["before"].count(eb)==1 and bodies["after"].count(ea)==1 and bodies["after"].endswith(hb.encode())
 rebuilt=bodies["before"].replace(before.encode(),after.encode(),1).replace(eb,ea,1)+hb.encode()
 restored=bodies["after"][:-len(hb.encode())].replace(ea,eb,1).replace(after.encode(),before.encode(),1)
 assert rebuilt==bodies["after"]and restored==bodies["before"]
 assert whole["helper_appended_at"]==len(bodies["after"])-len(hb.encode())and whole["full_owner_forward_inverse"]
 def counts(side):
  p=parsed[side];return dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[side]))
 assert counts("before")==dict(functions=114,signatures=226,blocks=1030,instructions=4629,source_bytes=411324)
 assert counts("after")==dict(functions=115,signatures=227,blocks=1031,instructions=4613,source_bytes=410988)
 for side in("before","after"):
  assert {**counts(side),"whole":pin(bodies[side])}==proof[side+"_counts"]
 assert proof["net_instructions"]==-16 and proof["net_whole_unit_bytes"]==-336
 sequences={side:[x.decode()for x in M.CALL.findall(bodies[side])]for side in parsed}
 external={side:[x for x in sequences[side]if x in parsed[side]["imports"]]for side in parsed}
 assert external["before"]==external["after"]
 bydefinition={side:{n:sum(x.decode()in parsed[side]["imports"]for x in M.CALL.findall(raw))for n,raw in parsed[side]["definitions"].items()}for side in parsed}
 bycallee={side:{n:external[side].count(n)for n in sorted(parsed[side]["imports"])if n in external[side]}for side in parsed}
 assert {n:v for n,v in bydefinition["after"].items()if n!=helper}==bydefinition["before"]and bydefinition["after"][helper]==0
 def incoming(p,callee):
  out={}
  for n,raw in p["definitions"].items():
   ct=sum(x.decode()==callee for x in M.CALL.findall(raw))
   if ct:out[owner+"::"+n]=dict(call_count=ct,typed_ABI=repr(p["signatures"][n]),whole=pin(raw))
  return out
 assert scope["status"]=="PASS_SAME_CALLER_GUARDED_ORDINARY_F32_RANK_LE2_NEW_LOCAL_PREDICATE"
 assert incoming(a,dimensions)==scope["dimensions_incoming_before"]and incoming(b,dimensions)==scope["dimensions_incoming_after"]
 assert incoming(a,mask)==scope["mask_incoming_before"]and incoming(b,mask)==scope["mask_incoming_after"]
 assert incoming(b,helper)==scope["new_predicate_incoming"]and not incoming(a,helper)
 assert incoming(a,target)==incoming(b,target)==scope["global_target_before_and_after"]
 constructor="classnd3595_previous_classnll3410_nll"
 assert incoming(a,constructor)==incoming(b,constructor)==scope["global_constructor_before_and_after"]
 assert incoming(a,dimensions)[owner+"::"+target]["call_count"]==10
 assert incoming(b,dimensions)[owner+"::"+target]["call_count"]==3 and incoming(b,dimensions)[owner+"::"+helper]["call_count"]==1
 assert incoming(b,helper)[owner+"::"+target]["call_count"]==7
 assert incoming(a,mask)[owner+"::"+target]["call_count"]==7 and owner+"::"+target not in incoming(b,mask)
 assert incoming(b,mask)[owner+"::"+helper]["call_count"]==1
 current=scope["whole_parent_current_scope"]
 for name,key in((constructor,"whole_current_constructor"),("classnll3410_nll","whole_current_route"),("r43_local_getw_scan3920v1_19","whole_current_reader")):
  assert a["definitions"][name]==b["definitions"][name]==current[key].encode()
 assert enc(I.constructor_gate_and_sites(a["definitions"][constructor].decode(),"classnll3410_admit",[target]))==enc(scope["constructor_proof"])
 assert scope["static_dimensions_caller_counts_changed_explicitly"]and scope["expanded_runtime10_dimensions_and_double96_reads_preserved"]
 assert scope["helper_is_not_self_guarded"]and scope["only_original_callers_provide_domain"]
 assert scope["all_entry_guards_errors_Saved_Long_target_FP_and_carry_calls_unchanged"]
 guardraw=rd(scope["full_original14_guard"]);guard=json.loads(guardraw)
 assert len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2
 parent_scope_raw=rd(scope["parent_scope"]);parent_scope=json.loads(parent_scope_raw)
 assert incoming(a,dimensions)==parent_scope["global_helper_incoming_after"]
 graph={side:{n:sorted(v)for n,v in p["calls"].items()}for side,p in parsed.items()}
 assert {n:v for n,v in graph["after"].items()if n not in(target,helper)}=={n:v for n,v in graph["before"].items()if n!=target}
 assert set(graph["after"][target])==set(graph["before"][target])-{mask}|{helper}
 assert graph["after"][helper]==sorted([dimensions,mask])
 reached=set();todo=[dimensions,mask]
 while todo:
  n=todo.pop()
  if n in reached:continue
  reached.add(n);assert n not in(helper,target)
  todo.extend(x for x in b["calls"].get(n,())if x in b["definitions"])
 hp=I.parse_whole(hb);assert hp["order"]==["pred"]and hp["blocks"]["pred"]["params"]==[("pred_s","mutbuf"),("pred_input","u64"),("pred_row","u64"),("pred_level","u64")]
 assert b["signatures"][helper]==((b"mutbuf",b"u64",b"u64",b"u64"),(b"bool",),(b"read",b"trap",b"write"))
 assert len(hp["blocks"]["pred"]["ops"])==5
 entries={side:{}for side in parsed}
 for side,p in parsed.items():
  for n in([target]if side=="before"else[target,helper]):
   pp=I.parse_whole(p["definitions"][n].decode())
   entries[side][n]=dict(whole=pin(p["definitions"][n]),header=p["definitions"][n].splitlines()[0].decode(),entry_block=pp["order"][0],parameter_count=len(p["signatures"][n][0]),result_count=len(p["signatures"][n][1]),blocks=len(pp["blocks"]),max_block_parameters=max(len(x["params"])for x in pp["blocks"].values()),instructions=sum(len(x["ops"])for x in pp["blocks"].values()),ordered_calls=[x.decode()for x in M.CALL.findall(p["definitions"][n])])
 assert entries["before"][target]["instructions"]==111 and entries["after"][target]["instructions"]==90 and entries["after"][helper]["instructions"]==5
 assert entries["after"][helper]["parameter_count"]==4 and entries["after"][helper]["max_block_parameters"]==4 and entries["after"][helper]["result_count"]==1
 assert all(e["parameter_count"]<=16 and e["max_block_parameters"]<=16 and e["result_count"]<=3 for x in entries.values()for e in x.values())
 slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
 assert slots==[dict(name=n,ordinal=i,signature=repr(b["signatures"][n]))for i,n in enumerate(b["signatures"])if n in b["imports"]]
 abis={n:repr(v)for n,v in a["signatures"].items()}
 old_body_refs=[]
 def refs(obj,path,body_strings,body_pins):
  if isinstance(obj,str):
   for label,text in body_strings.items():
    if text in obj:old_body_refs.append(dict(json_path=path,kind="whole_body"if obj==text else"embedded_complete_body",body=label,occurrences=obj.count(text),whole=pin(text.encode()),container=pin(obj.encode())))
  elif isinstance(obj,dict):
   for label,p in body_pins.items():
    if obj.get("bytes")==p["bytes"]and obj.get("sha256")==p["sha256"]:old_body_refs.append(dict(json_path=path,kind="whole_identity",body=label,whole=p))
   for k,v in obj.items():refs(v,path+[k],body_strings,body_pins)
  elif isinstance(obj,list):
   for i,v in enumerate(obj):refs(v,path+[i],body_strings,body_pins)
 texts=dict(before=before,after=after,new_helper=hb);pins={k:pin(v.encode())for k,v in texts.items()}
 for label,doc in(("original_report",proof),("current_scope",scope),("whole_inverse",whole),("original_effect",effect),("frozen_parent_scope_historical",parent_scope),("frozen_proposal_request",json.loads(rd(proof["request"]))),("frozen_proposal_controller",rd(proof["controller"]).decode())):refs(doc,[label],texts,pins)
 assert any(x["body"]=="before"for x in old_body_refs)and any(x["body"]=="after"for x in old_body_refs)and any(x["body"]=="new_helper"for x in old_body_refs)
 assert pin(enc(external["before"]))==pin(enc(external["after"]))
 contract=dict(status="FIXED_SEVENTH_OWNER19_NLL_CASCADE_PREDICATE_MEASUREMENT_CONTRACT",owner=owner,targets=[target],helper=helper,existing_helper=dimensions,mask=mask,baseline_kind="frozen_seventh_increment_owner19_only",baseline_unit=proof["units"]["before"],proof_report=q["proof_report"],complete_effect=proof["effect"],scope=proof["scope"],whole_delta=proof["inverse"],full_functions_delta=proof["inverse"],limits=M.LIMITS,no_actual_source_or_cold=True,no_new_helper=False,all_old_signature_ordinals_unchanged=True,all_ordered_call_names_equal=False,all_ordered_external_call_names_equal=True,old_ABIs_imports_DAG_unchanged=True,old_ABIs=abis,unchanged_external_import_slots=slots,exports_before=eb.decode(),exports_after=ea.decode(),external_call_sites={s:len(v)for s,v in external.items()},external_calls_by_definition=bydefinition,external_calls_by_callee=bycallee,ordered_external_call_sequence=pin(enc(external["before"])),expected_ELF_relocations_recomputed_from_HIA=True,definition_set_additions=[helper],signature_set_additions=[helper],export_additions=[helper],entry_statistics=entries,static_call_graph=graph,static_stack_edge_change=dict(removed_from_target=[mask],retained_dimensions_edge=True,added_target_to_helper=True,new_helper_to=[dimensions,mask],one_extra_call_frame_on_each_predicate_path=True,no_new_recursive_path=True,machine_frames_and_whole_runtime_stack_not_measured=True,stack_path_bytes_limit=M.LIMITS["stack_path_bytes"],stack_bytes_limit=M.LIMITS["stack_bytes"],stack_reserve_bytes=M.LIMITS["stack_reserve_bytes"]),dimensions_static_vs_dynamic=dict(target_before_direct_sites=10,target_after_direct_sites=3,helper_static_sites=1,target_to_helper_sites=7,expanded_original_sites=10,all_ordered49_and_expanded89_events_exact=True,double96_returns_still_independent=True,current_before_incoming=scope["dimensions_incoming_before"],current_after_incoming=scope["dimensions_incoming_after"],frozen_parent_reference_is_historical_before=True),complete_existing_body_reference_index=old_body_refs,original_static_authority=q["original_static_authority"],parent82_14_and_local64_capacity=proof["capacity"])
 for side in parsed:contract[side]=dict(whole=pin(bodies[side]),counts=counts(side),target_calls={target:graph[side][target]},helper_calls={}if side=="before"else{helper:graph[side][helper]})
 return contract,parsed,bodies,M

try:
 proof=json.loads(read(q["proof_report"]["path"],q["proof_report"]))
 contract,parsed,bodies,M=derive_cascade_contract(q,proof)
 assert enc(contract)==read(q["source_contract"]["path"],q["source_contract"])
 targets=contract["targets"];helper=contract["helper"]
 C=read(q["compiler"]["path"],q["compiler"]);tool=Path(allowed_tool);tool.parent.mkdir(parents=True,exist_ok=False);tool.write_bytes(C);tool.chmod(0o500);assert read(tool)==C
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
  metrics=elf_section_symbols(obj,targets+[helper])
  expected_names=targets if label=="before"else targets+[helper]
  assert len(metrics["symbols"])==len(expected_names)and{v["name"]for v in metrics["symbols"]}==set(expected_names)
  assert all((v["type"]&15)==2 and v["section"]>0 and v["bytes"]>0 for v in metrics["symbols"])
  metrics["target_and_helper_bytes"]={n:next((v["bytes"]for v in metrics["symbols"]if v["name"]==n),0)for n in targets+[helper]}
  metrics["target_plus_helper_text_bytes"]=sum(metrics["target_and_helper_bytes"].values())
  products[label]=dict(source=dict(path=str(O/(label+".hepta")),**pin(raw)),object=dict(path=str(O/(label+".o")),**pin(read(O/(label+".o")))),stderr=dict(path=str(O/(label+".stderr")),**pin(read(O/(label+".stderr")))),elf=metrics,external_relocations=relas)
 assert len(launches)==len(report["processes"])==len(pipe_write_opens)==2 and not pipe_setup_active and read(tool)==C and read(q["compiler"]["path"],q["compiler"])==C
 report["exact_subprocess_stdin_FIFO_write_opens"]=pipe_write_opens
 text_delta=products["after"]["elf"]["text_bytes"]-products["before"]["elf"]["text_bytes"]
 object_delta=products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]
 target_helper_delta=products["after"]["elf"]["target_plus_helper_text_bytes"]-products["before"]["elf"]["target_plus_helper_text_bytes"]
 relocation_delta=products["after"]["external_relocations"]-products["before"]["external_relocations"]
 assert all(r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 for r in report["processes"])
 finish_watch()
 report.update(status="PASS_TWO_OWNER19_NLL_CASCADE_PREDICATE_OBJECTS_TEXT_DECREASE"if text_delta<0 else"REJECT_NON_IMPROVING_OWNER19_NLL_CASCADE_PREDICATE_TEXT",controller=cp,request=qp,source_contract=q["source_contract"],proof_report=q["proof_report"],compiler=q["compiler"],compiler_snapshot=dict(path=str(tool),**pin(C)),original14_limits=M.LIMITS,products=products,text_bytes_delta=text_delta,object_bytes_delta=object_delta,target_plus_helper_text_bytes_delta=target_helper_delta,external_relocation_delta=relocation_delta,static_stack_edge_change=contract["static_stack_edge_change"],dimensions_static_vs_dynamic=contract["dimensions_static_vs_dynamic"],candidate_has_measured_text_decrease=text_delta<0,candidate_stopped_if_no_text_decrease=text_delta>=0,whole_runtime_stack_and_link_not_qualified=True,no_machine_image_gain_claim=True,no_behavior_qualification=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))
 save();rp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=rp,status=report["status"],text_bytes_delta=text_delta,object_bytes_delta=object_delta,target_plus_helper_text_bytes_delta=target_helper_delta,external_relocation_delta=relocation_delta,products=products),sort_keys=True),flush=True)
except BaseException as e:
 report.update(status="FAIL_TWO_OWNER19_NLL_CASCADE_PREDICATE_OBJECT_MEASUREMENT",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_launch_count=len(launches))
 save();put(O/"FAILURE.json",enc(report));put(O/"FAILED_ALL_INPUTS.json",enc(watch));raise
