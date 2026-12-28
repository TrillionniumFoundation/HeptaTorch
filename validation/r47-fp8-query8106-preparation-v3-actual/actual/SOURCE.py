"""Create-only complete controls, AST, exact inverses and structural interfaces.
No HIA interpreter, semantic model, compiler or native process is executed.
"""
import ast,base64,builtins,concurrent.futures,hashlib,json,os,resource,signal,stat,symtable,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(90)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,p=None):
 path=Path(path);need(path.is_absolute()and not any(x.is_symlink()for x in(path,*path.parents)),"ordinary absolute path")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 t=path.stat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full bytes")
 if p is not None:need(pin(b)==ident(p),"whole pin "+str(path))
 return b
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"relative member");return p
def put(path,b):
 if type(b)is not bytes:b=enc(b)
 path=Path(path);need(path.is_absolute()and not any(x.is_symlink()for x in(path,*path.parents)),"ordinary output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)==b,"durable complete readback");return dict(path=str(path),**pin(b))
def load(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
qraw=read(Path(sys.argv[1]).absolute());q=json.loads(qraw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out/"SOURCE.py",read(Path(__file__).absolute()));put(out/"INPUTS.json",qraw)
started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];parser_memos=[]
R=dict(schema="r47.fp8-query8106.complete-control-preparation.v3",status="STARTING",started_ns=started,
resource=q["resource"],HIA_executed=False,model_executed=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
def mark(n):
 row=dict(name=n,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row)
 print(json.dumps(dict(preparation_phase=row),sort_keys=True),flush=True)
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict original Python flags")
 root=Path(q["controls"]);need(root.is_dir(),"existing complete V2 controls, never modified by this reader")
 payload=b"".join(read(Path(q["transport_root"])/relative(r["name"]),r)for r in q["parts"])
 need(pin(payload)==q["payload_pin"],"complete transport")
 transport=json.loads(payload);need(transport["schema"]=="r47.fp8-query8106.complete-control-transport.v1","exact transport schema")
 objects=transport["objects"];values={}
 for n,r in q["files"].items():
  relative(n);loc=r["locator"]
  if loc["kind"]=="exact_existing_file":b=read(loc["file"]["path"],loc["file"])
  elif loc["kind"]=="strict_base64_existing":
   t=read(loc["file"]["path"],loc["file"]);need(t.endswith(b"\n")and b"\n"not in t[:-1]and b"\r"not in t,"one canonical base64 line")
   b=base64.b64decode(t[:-1],validate=True)
  else:
   need(loc["kind"]=="payload_object"and loc["sha256"]==r["sha256"],"explicit complete payload locator")
   v=objects[loc["sha256"]];need(v["encoding"]in("utf-8","base64"),"exact representation")
   b=v["content"].encode()if v["encoding"]=="utf-8"else base64.b64decode(v["content"],validate=True)
  need(pin(b)==ident(r),"every full destination byte identity "+n);values[n]=b
 need(len(values)==371,"closed371 control population")
 def one(item):
  n,b=item;p=root/relative(n);need(read(p)==b,"every complete previously materialized V2 control");return n,dict(path=str(p),**pin(b))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:written=dict(pool.map(one,values.items()))
 need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(values),"complete physical control membership")
 manifest=json.loads(values["CONTROL_MANIFEST.json"])
 need(set(manifest["files"])==set(values)-{"CONTROL_MANIFEST.json"}and len(manifest["files"])==370,"closed370 manifest")
 for n,p in manifest["files"].items():need(pin(read(root/n))==p==pin(values[n]),"every manifest file")
 mark("all371_existing_materialization_full_readback")
 ast_rows={}
 for n,b in values.items():
  if n.endswith(".py"):
   ast.parse(b,n);compile(b,n,"exec");ast_rows[n]=pin(b)
 inverse_rows={}
 for n in("SOURCE_WHOLE_INVERSE.json","RUNNER_WHOLE_INVERSE.json","REQUEST_WHOLE_INVERSE.json","FULL_CORE_UNIT_WHOLE_INVERSE.json","GRAPH_CHILD_UNIT_WHOLE_INVERSE.json","QUERY_GROUP_TASK_WHOLE_INVERSE.json","QUERY_PHYSICAL_GATE_WHOLE_INVERSE.json"):
  p=json.loads(values[n]);a=p["whole_before_utf8"].encode();z=p["whole_after_utf8"].encode();current=a
  for e in p["edits"]:
   b=e["before_utf8"].encode();v=e["after_utf8"].encode();count=e.get("count",1)
   need(current.count(b)==count and pin(current)==e["whole_before"],"complete original control step")
   current=current.replace(b,v)if e.get("all_occurrences",False)else current.replace(b,v,1)
   need(pin(current)==e["whole_after"],"whole forward intermediate")
  need(current==z,"whole final forward")
  for e in reversed(p["edits"]):
   b=e["before_utf8"].encode();v=e["after_utf8"].encode();count=e.get("count",1)
   need(current.count(v)==count,"complete inverse control step")
   current=current.replace(v,b)if e.get("all_occurrences",False)else current.replace(v,b,1)
  need(current==a,"whole exact original restored");inverse_rows[n]=dict(before=pin(a),after=pin(z),edits=len(p["edits"]),both_directions=True)
 request=json.loads(values["RUN_SOURCE_INPUTS.json"]);unit=q["expected_unit"]
 need(request["stage"]["unit"]==unit and request["stage"]["timeout_seconds"]==180 and request["stage"]["memory_max_bytes"]==2147483648,"original exact SOURCE180s/2GiB request")
 for name,count in(("FULL_SEMANTIC_CORE.py",2),("GRAPH_GROUP_CHILD.py",1),("QUERY_GROUP_TASK.py",1)):
  tree=ast.parse(values[name]);need(sum(isinstance(n,ast.Constant)and n.value==unit for n in ast.walk(tree))==count,"all fixed active unit guards "+name)
 pop=json.loads(values["CONTROL_POPULATION_MAP.json"])
 need(len(pop["original186"])==186 and len(pop["original163query"])==163,"both original complete control populations")
 for key in("original186","original163query"):
  for n,r in pop[key].items():need(pin(values[r["path"]])==ident(r),"every original control retained")
 parent_manifest=json.loads(read(Path(q["original_parent_root"])/"CONTROL_MANIFEST.json",q["original_parent_manifest"]))
 need(len(parent_manifest["files"])==185,"original closed parent manifest")
 for folder,count in(("component",28),("model_records",70)):
  old={n[len(folder)+1:]:p for n,p in parent_manifest["files"].items()if n.startswith(folder+"/")}
  now={n[len(folder)+1:]:pin(b)for n,b in values.items()if n.startswith(folder+"/")}
  need(len(old)==count and now==old,"complete closed original component/archive "+folder)
 mark("all_AST_full_control_inverses_and_four_active_guards")
 Source=load("_fp8_query_preparation_SOURCE",values["SOURCE.py"],root/"SOURCE.py")
 C=load("_fp8_query_preparation_original_compose",values["component/COMPOSE.py"],root/"component/COMPOSE.py")
 JI=load("_fp8_query_preparation_exact",values["FP8_QUERY_INTEGRATION.py"],root/"FP8_QUERY_INTEGRATION.py")
 PG=load("_fp8_query_preparation_physical",values["QUERY_PHYSICAL_GATE.py"],root/"QUERY_PHYSICAL_GATE.py")
 table=symtable.symtable(values["QUERY_PHYSICAL_GATE.py"].decode(),"QUERY_PHYSICAL_GATE.py","exec")
 required=set()
 def globals_used(t):
  for symbol in t.get_symbols():
   if symbol.is_referenced()and symbol.is_global():required.add(symbol.get_name())
  for child in t.get_children():globals_used(child)
 for child in table.get_children():globals_used(child)
 need(required<=set(PG.__dict__)|set(vars(builtins)),"all extracted gate global dependencies explicitly bound")
 need(PG.RP==C.RP=="tools/current_runtime/source/runtime.hepta","exact original RP module constant")
 correction=json.loads(values["QUERY_PHYSICAL_GATE_WHOLE_INVERSE.json"])["module_binding_inverse"]
 cb=correction["whole_before_utf8"].encode();ca=correction["whole_after_utf8"].encode()
 need(ca==values["QUERY_PHYSICAL_GATE.py"]and len(correction["edits"])==1,"complete module constant correction")
 ce=correction["edits"][0];xb=ce["before_utf8"].encode();xa=ce["after_utf8"].encode()
 need(cb.count(xb)==ca.count(xa)==1 and cb.replace(xb,xa,1)==ca and ca.replace(xa,xb,1)==cb,"module binding complete forward and inverse")
 need(pin(cb)==ce["whole_before"]and pin(ca)==ce["whole_after"],"complete module intermediate pins")
 inverse_rows["QUERY_PHYSICAL_GATE.module_binding"]=dict(before=pin(cb),after=pin(ca),edits=1,both_directions=True,all_global_dependencies=sorted(required))
 cmd=request["stage"]["command"]
 def option(n):return Path(cmd[cmd.index(n)+1])
 base=option("--base-assembly");ix=read(option("--base-index"),C.PARENT);I=json.loads(ix);parent={}
 physical_base=option("--physical-parent-assembly");praw=read(option("--physical-parent-index"),JI.PARENT);PI=json.loads(praw);physical={}
 for g,directory,count in Source.GROUPS:
  parent[g]={n:read(base/directory/relative(n),r)for n,r in I[g].items()}
  physical[g]={n:read(physical_base/directory/relative(n),r)for n,r in PI[g].items()}
  need(len(parent[g])==len(physical[g])==count,"both complete110 current/donor")
 fixed={n[len("component/controls/"):]:b for n,b in values.items()if n.startswith("component/controls/")}
 parser_raw=read(q["parser_memo"]["path"],q["parser_memo"])
 PM=load("_fp8_query_preparation_parser_memo",parser_raw,q["parser_memo"]["path"])
 original_factory=C.module;boundary_proofs=[]
 def memo_factory(name,raw):
  m=original_factory(name,raw)
  if name=="builder":
   need(raw==parent["source82"][C.BP]and pin(raw)==PM.BUILDER,"one exact original builder factory")
   boundary_proofs.append(PM.boundary(m,raw))
   parser_memos.append(PM.ParserMemo(m,raw))
  return m
 C.module=memo_factory
 try:context=C.assemble(parent,fixed,base)
 finally:
  need(C.module is memo_factory,"one declared temporary module factory");C.module=original_factory
 need(len(parser_memos)==1 and len(boundary_proofs)==1 and C.module is original_factory,"original factory restored with one parser memo")
 need(context["after"]==physical,"all actual FP8 parent110 reconstructed")
 qfixed={n[len("query_core/"):]:b for n,b in values.items()if n.startswith("query_core/")}
 joint=JI.prepare(C,context,qfixed,values["QUERY_FIXED_INPUTS.json"],praw);mark("both_complete110_FP8_query_composition_orders")
 current=dict(context);current.update(after=joint["after"],physical_parsed=joint["parsed"])
 shape=PG.physical_gate(current,fixed,physical_base)
 need(current["counts"]==JI.COUNTS,"all final physical counts")
 semantic,projection=JI.project(C,context,joint,fixed,joint["after"]["source82"][C.RP])
 negative=JI.negatives(C,context,joint,fixed);need(negative["actual_negative_controls"]==8,"all original and new projection negatives")
 mark("physical64_14_SSA_CFG_and_complete_semantic_projection")
 mods=joint["mods"];reference=mods["Q"].prepare(context["U"],context["M"],context["G"],context["getw"],qfixed,mods["QT"],mods["Original"],mods["Loop"],mods["LT"],mods["DT"],mods["Physical"])
 need(reference["after"]==joint["query_corner"],"all110 original query reference equals independent corner")
 original_runtime,original_units,summary=context["G"].original_gate(context["M"],reference["after"],physical_base)
 _,external,reference_gate=mods["Q"].physical_gate(reference,context["G"],context["getw"],context["M"],original_runtime,original_units,summary)
 restored,_,_=mods["Q"].project(reference,context["G"],context["getw"],context["M"],original_runtime)
 need(restored==parent["source82"][C.RP]and external==25196,"complete original corrected query integration interfaces")
 mark("original_query_V2_complete_reference_interfaces")
 need(len(parser_memos)==1,"one complete structural parser memo")
 memo_proof=parser_memos[0].seal()
 need(context["M"].parse_source is parser_memos[0].original and parser_memos[0].closed,"entire original parser restored")
 R["parser_memo_proof"]=put(out/"PARSER_MEMO_PROOF.json",dict(complete_boundary=boundary_proofs[0],complete_task=memo_proof,scope="preparation-only complete structural parser; unchanged SOURCE and semantic models"))
 mark("all_unique_parser_inputs_original_reparsed_and_restored")
 for n,b in values.items():need(read(root/n)==b,"all371 final control bytes unchanged")
 R.update(status="PASS_COMPLETE_CONTROL_AST_AND_STRUCTURAL_INTERFACES_ONLY",files=written,python_AST=ast_rows,whole_control_inverses=inverse_rows,
  actual_parent_index=pin(praw),donor_index=pin(ix),counts=current["counts"],physical_runtime=pin(joint["after"]["source82"][C.RP]),
  physical_owner=pin(joint["after"]["source82"][JI.OWNER]),all110_both_orders=True,all110_both_inverses=True,all64_14_SSA_CFG=True,
  original_query_reference110_exact=True,semantic_projection=pin(Source.enc(projection)),negative_controls=negative,
  all_original_semantic_callables_unexecuted=True,all_original_control_population_bytes_retained=True)
except BaseException as e:R.update(status="FAIL_COMPLETE_CONTROL_AST_AND_STRUCTURAL_INTERFACES",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 for memo in parser_memos:
  if not memo.closed:memo.restore()
R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_qualification=None,compiler_qualification=None,native_qualification=None))
print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
