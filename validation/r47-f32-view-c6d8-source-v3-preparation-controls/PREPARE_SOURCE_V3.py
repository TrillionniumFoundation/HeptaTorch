"""Create-only source controls, full inverses, AST, and original Owner-spec interface.
No SOURCE, HIA interpreter, compiler, native executable, or Torch is invoked.
"""
import ast,concurrent.futures,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
BUDGET=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"whole input "+str(p))
 return b
def put(p,v):
 b=v if type(v)is bytes else enc(v);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable readback")
 return dict(path=str(p),**pin(b))
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def literals(raw):
 d={}
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
   try:d[n.targets[0].id]=ast.literal_eval(n.value)
   except (ValueError,TypeError):pass
 return d
def function(raw,name):
 tree=ast.parse(raw);rows=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 need(len(rows)==1,"one complete callable "+name);n=rows[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def inverse(row,raw,expected_before):
 before=row["before"]["whole_utf8"].encode();after=row["after"]["whole_utf8"].encode()
 need(pin(before)==ident(row["before"])and pin(after)==ident(row["after"])and raw==after and expected_before==before,"whole control inverse endpoints")
 value=before
 for e in row["edits"]:
  a=e["before"].encode();b=e["after"].encode();at=e["offset"]
  need(a and value.count(a)==1 and value[at:at+len(a)]==a,"unique sequential forward edit")
  value=value[:at]+b+value[at+len(a):]
 need(value==after,"complete forward control")
 for e in reversed(row["edits"]):
  a=e["after"].encode();b=e["before"].encode();at=e["offset"]
  need(value[at:at+len(a)]==a,"exact sequential inverse offset");value=value[:at]+b+value[at+len(a):]
 need(value==before,"complete inverse control")
 return dict(before=pin(before),after=pin(after),edits=len(row["edits"]),all_offsets_checked=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated flags")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 cfgraw=read(Path(sys.argv[1]));q=parse(cfgraw);out=Path(q["output"]);need(not out.exists(),"new preparation output");out.mkdir(parents=True)
 started=time.time_ns();clock=time.monotonic();cpu=time.process_time();R=dict(schema="r47.f32-view-c6d8.source-preparation.v3",status="STARTING",budget=BUDGET,started_ns=started,inputs=pin(cfgraw),SOURCE_executed=False,HIA_model_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 exit_code=1
 try:
  transport=b"".join(read(x["path"],x)for x in q["transport_parts"]);need(pin(transport)==q["transport"],"complete exact transport")
  patch=parse(transport)["files"];prior=Path(q["prior_controls"])
  prior_manifest_raw=read(prior/"CONTROL_MANIFEST.json",q["prior_control_manifest"]);prior_manifest=parse(prior_manifest_raw)
  need({p.relative_to(prior).as_posix()for p in prior.rglob("*")if p.is_file()}==set(prior_manifest["files"])|{"CONTROL_MANIFEST.json"},"entire original54 V2 control closure")
  files={n:dict(**pin(b),whole_utf8=b.decode())for n,p in prior_manifest["files"].items()for b in(read(prior/n,p),)}
  need(len(files)==53 and len(q["changed_current"])==8,"all original53 V2 manifest members and exact eight revisions")
  for n in q["changed_current"]:
   need(n in files and "prior_v2/"+n not in files,"new isolated original-v2 body");files["prior_v2/"+n]=copy.deepcopy(files[n])
  need(set(patch)==set(q["patch_members"]),"complete explicit patch membership")
  for n,row in patch.items():files[n]=row
  own=Path(q["controls"]);need(not own.exists(),"create-only complete control directory");own.mkdir(parents=True)
  need(type(files)is dict and len(files)==78,"complete78 frozen execution controls")
  jobs=[]
  for n,row in files.items():
   p=Path(n);need(n==p.as_posix()and not p.is_absolute()and not any(x in(".","..","")for x in p.parts),"normalized control name")
   b=row["whole_utf8"].encode();need(pin(b)==ident(row),"whole UTF8 transport identity");jobs.append((n,own/p,b))
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   written=list(pool.map(lambda j:(j[0],put(j[1],j[2])),jobs))
  actual={n:read(row["path"],row)for n,row in written};mf=parse(actual["CONTROL_MANIFEST.json"])
  need(pin(actual["CONTROL_MANIFEST.json"])==q["source_control_manifest"],"entire frozen V3 manifest")
  need(set(actual)==set(mf["files"])|{"CONTROL_MANIFEST.json"},"exact complete control membership")
  for n,p in mf["files"].items():need(pin(actual[n])==p,"whole manifest member "+n)
  ast_rows={}
  for n,b in actual.items():
   if n.endswith(".py"):tree=ast.parse(b,n);compile(tree,n,"exec");ast_rows[n]=dict(**pin(b),nodes=sum(1 for _ in ast.walk(tree)))
  originals={"SOURCE.py":"SOURCE.original.py","RUN_SOURCE.py":"RUN.original.py","FULL_SEMANTIC_CORE.py":"FULL_CORE.original.py","GRAPH_GROUP_CHILD.py":"GRAPH_CHILD.original.py","FP8_QUERY_INTEGRATION.py":"QUERY_INTEGRATION.original.py","QUERY_PHYSICAL_GATE.py":"QUERY_GATE.original.py","QUERY_GROUP_TASK.py":"QUERY_TASK.original.py","RUN_SOURCE_INPUTS.json":"RUN_SOURCE_INPUTS.original.json"}
  inverses={n:inverse(parse(actual[n+".WHOLE_INVERSE.json"]),actual["prior_v1/"+n]if n in q["changed_current"]else actual[n],actual[orig])for n,orig in originals.items()}
  new_inverses={n:inverse(parse(actual["V1_TO_V2/"+n+".WHOLE_INVERSE.json"]),actual["prior_v2/"+n],actual["prior_v1/"+n])for n in q["v1_changed_current"]}
  v3_inverses={n:inverse(parse(actual["V2_TO_V3/"+n+".WHOLE_INVERSE.json"]),actual[n],actual["prior_v2/"+n])for n in q["changed_current"]}
  gate_draft_inverse=inverse(parse(actual["DRAFT_TO_V3/PHYSICAL_GATE_CHILD.py.WHOLE_INVERSE.json"]),actual["PHYSICAL_GATE_CHILD.py"],actual["PHYSICAL_GATE_CHILD.draft.py"])
  need(actual["prior_v2/CONTROL_MANIFEST.json"]==prior_manifest_raw,"entire immutable V2 control manifest retained")
  source=literals(actual["SOURCE.py"]);qt=literals(actual["QUERY_GROUP_TASK.py"]);core=literals(actual["FULL_SEMANTIC_CORE.py"])
  for key,n in {"FULL_CORE":"FULL_SEMANTIC_CORE.py","QUERY_INTEGRATION":"FP8_QUERY_INTEGRATION.py","QUERY_PHYSICAL_GATE":"QUERY_PHYSICAL_GATE.py","QUERY_TASK":"QUERY_GROUP_TASK.py","VIEW_COMPONENT":"VIEW_COMPONENT.py","VIEW_FIXED_INPUTS":"VIEW_FIXED_INPUTS.json","RECORDED_PRELUDE":"RECORDED_BINDING_PRELUDE.py","PHYSICAL_GATE_CHILD":"PHYSICAL_GATE_CHILD.py"}.items():need(source[key]==pin(actual[n]),"SOURCE exact executable pin "+key)
  need(qt["QUERY_INTEGRATION"]==pin(actual["FP8_QUERY_INTEGRATION.py"])and qt["QUERY_FUNCTION"]==pin(function(actual["FP8_QUERY_INTEGRATION.py"],"replay_query_groups")),"whole query child function and module")
  need(core["GRAPH_CHILD"]==pin(actual["GRAPH_GROUP_CHILD.py"])and core["THREE_FUNCTION"]==pin(function(actual["FULL_SEMANTIC_CORE.py"],"three_original_groups")),"original three-group callable and current graph child")
  rq=parse(actual["RUN_SOURCE_INPUTS.json"]);old=Path(rq["original_controls"]);mi=read(old/"CONTROL_MANIFEST.json",rq["original_control_manifest"])
  need(mi==actual["ORIGINAL_CONTROL_MANIFEST.json"]and pin(mi)==source["ORIGINAL_CONTROL_MANIFEST"],"entire original371 manifest unchanged")
  oldm=parse(mi);need(len(oldm["files"])==370 and {p.relative_to(old).as_posix()for p in old.rglob("*")if p.is_file()}==set(oldm["files"])|{"CONTROL_MANIFEST.json"},"complete original371 physical closure")
  for n,p in oldm["files"].items():read(old/n,p)
  need(rq["stage"]["command"][:5]==["/usr/bin/python3","-I","-S","-B",str(own/"SOURCE.py")],"exact new SOURCE argv")
  need(rq["stage"]["unit"]=="heptatorch-r47-c188-"+rq["stage"]["name"]+"-followupv2.service"and rq["stage"]["timeout_seconds"]==180 and rq["stage"]["memory_max_bytes"]==2147483648,"unchanged total SOURCE budget")
  PB=module("_prepare_recorded_binding_schedule",actual["RECORDED_BINDING_PRELUDE.py"],own/"RECORDED_BINDING_PRELUDE.py")
  need(PB.UNIT==rq["stage"]["unit"]and PB.BUDGET==dict(timeout_seconds=180,memory_max_bytes=2147483648),"same exact active unit and shared total resource envelope")
  need(PB.BINDING_PROGRAM==pin(read(old/"MODEL_BINDING_CHECK.py"))and PB.VIEW_PROGRAM==pin(actual["VIEW_COMPONENT.py"]),"both complete original recorded-binding programs")
  need(qt["QUERY_RESULT_KEYS"]==literals(actual["prior_v1/QUERY_GROUP_TASK.py"])["QUERY_RESULT_KEYS"],"all original query-result fields unchanged")
  GC=module("_prepare_original_gate_schedule",actual["PHYSICAL_GATE_CHILD.py"],own/"PHYSICAL_GATE_CHILD.py")
  need(GC.UNIT==PB.UNIT==rq["stage"]["unit"]and GC.BUDGET==PB.BUDGET and GC.PG_PROGRAM==pin(actual["QUERY_PHYSICAL_GATE.py"]),"original gate program and one original resource envelope")
  dep=parse(actual["GATE_DEPENDENCIES.json"]);need(dep["verifier"]==pin(actual["VERIFY_GATE_DEPENDENCIES.py"]),"whole static dependency verifier")
  D=module("_prepare_complete_gate_dependencies",actual["VERIFY_GATE_DEPENDENCIES.py"],own/"VERIFY_GATE_DEPENDENCIES.py")
  dep_order=("SOURCE_before","SOURCE_after","original_physical_gate","original_integration","gate_helper","query_task_before","query_task_after","core_before","core_after","graph_before","graph_after")
  dependency_proof=D.verify(*(actual[dep["files"][n]["path"]]for n in dep_order),expected={n:ident(p)for n,p in dep["files"].items()})
  need(dependency_proof["status"]=="PASS_EXACT_STATIC_DEPENDENCIES_ONLY"and len(dependency_proof["static_negative_controls"])==6,"complete original dependency relation and all6 scheduling negatives")
  args=rq["stage"]["command"][5:];need(len(args)%2==0 and len(set(args[::2]))==len(args)//2,"unique original CLI arguments");args=dict(zip(args[::2],args[1::2]))
  need(set(args)=={"--package","--base-assembly","--base-index","--physical-parent-assembly","--physical-parent-index","--original-controls","--current-parent-assembly","--current-parent-index","--output"},"complete source CLI interface")
  current=read(args["--current-parent-index"],source["CURRENT_PARENT"]);need(current==actual["PARENT_INDEX.original.json"],"entire actual c6d8 index")
  I=parse(current);RP="tools/current_runtime/source/runtime.hepta";BP="tools/current_runtime/build.py";OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
  groups={};rows={}
  for g,d,count in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
   base=Path(args["--current-parent-assembly"])/d;need(len(I[g])==count and {p.relative_to(base).as_posix()for p in base.rglob("*")if p.is_file()}==set(I[g]),"whole actual110 membership")
   groups[g]={};rows[g]={}
   for n,e in I[g].items():b=read(base/n,e);groups[g][n]=b;rows[g][n]=dict(path=str(base/n),**pin(b))
  T=module("_prepare_view_T",actual["view/TRANSFORM.py"],own/"view/TRANSFORM.py");V=module("_prepare_view_V",actual["view/VERIFY.py"],own/"view/VERIFY.py")
  S=parse(actual["view/PATCH_SPEC.json"]);checker=read(old/"component/controls/SSA_CHECK.original.py")
  shape=V.verify(actual["view/PATCH_SPEC.json"],groups["source82"][OWNER],actual["view/TRANSFORM.py"],checker)
  after=T.apply_runtime(groups["source82"][RP],S);need(T.apply_runtime(after,S,True)==groups["source82"][RP],"whole actual current runtime inverse")
  C=module("_prepare_original_C",actual["COMPOSE.original.py"],own/"COMPOSE.original.py")
  need(pin(actual["ORIGINAL_GATE_INTEGRATION.py"])==C.CONTROL_PINS["GETW32_INTEGRATION.py"]and GC.BUILDER==C.BUILDER,"entire original physical gate integration and builder")
  need(pin(groups["source82"][BP])==C.BUILDER,"original builder bytes");M=module("_prepare_original_builder",groups["source82"][BP],Path(args["--current-parent-assembly"])/"source82"/BP)
  parsed=M.parse_source(after);need(len(parsed["definitions"])==4460 and parsed["instructions"]==211154,"entire current view aggregate")
  Core=module("_prepare_current_core",actual["FULL_SEMANTIC_CORE.py"],own/"FULL_SEMANTIC_CORE.py")
  sf=parse(read(old/"FULL_SEMANTIC_INPUTS.json",source["FULL_INPUTS"]));root=old/"semantic_core";fixed={n:read(root/n,e)for n,e in sf["files"].items()}
  O=parse(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);dead=parse(fixed["DEAD_BLOCK_SPEC.json"]);leaf=dead["function"]
  need(O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"original dead-block specification")
  O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
  efidx=parse(read(args["--base-index"],source["PARENT"]));parent=read(Path(args["--base-assembly"])/"source82"/RP,efidx["source82"][RP])
  baseline=Core.inverse_functions(parent,O,True);base=M.parse_source(baseline);need(len(base["definitions"])==4456,"whole original Owner baseline")
  F=parse(read(old/"component/controls/FP8_SPEC.json",C.CONTROL_PINS["FP8_SPEC.json"]));frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
  need(len(O["functions"])==9 and len(O["new_helpers"])==3 and len(frows)==7 and not(set(O["functions"])&set(frows)),"complete original9 plus7 rows")
  combined=copy.deepcopy(O);combined["parent_runtime"]=pin(baseline)
  for n,r in frows.items():combined["functions"][n]=dict(before=dict(text=r["whole_before"],**r["before"]),after=dict(text=r["whole_after"],**r["after"]),exact_edits=copy.deepcopy(r["edits"]))
  combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
  for vr in S["functions"]:
   r=combined["functions"][vr["name"]];need(r["after"]["text"]==vr["before"]["text"]and ident(r["after"])==ident(vr["before"]),"entire original Owner/view overlap")
   r["after"]=dict(text=vr["after"]["text"],**ident(vr["after"]));r["exact_edits"].extend(copy.deepcopy(vr["exact_edits"]))
  made=Core.apply_dictionary(base["definitions"],combined);need(len(made)==4460 and set(made)==set(parsed["definitions"]),"complete current Owner dictionary")
  s25=parse(read(old/"component/controls/GETW25_SPEC.json",C.CONTROL_PINS["GETW25_SPEC.json"]));s7=parse(read(old/"component/controls/GETW7_SPEC.json",C.CONTROL_PINS["GETW7_SPEC.json"]))
  getter_names=set(s25["functions"])|set(s7["functions"]);need(len(getter_names)==32,"all32 exact getter projections")
  excluded=getter_names|{"native_f32_graph_external_owner_r46_v1"};need(len(excluded)==33,"only declared query/getter projections")
  for n,b in made.items():
   if n not in excluded:need(parsed["definitions"][n]==b,"every4427 ordinary model body equals current physical "+n)
  need({r["name"]for r in S["functions"]}.isdisjoint(excluded),"both view postimages remain in semantic groups")
  viewq=parse(actual["view/MODEL_INPUTS.json"]);input_rows={}
  for n,e in viewq.items():
   if type(e)is dict and {"path","bytes","sha256"}<=set(e):input_rows[n]=dict(path=e["path"],**pin(read(e["path"],e)))
  vr=parse(actual["view/MODEL_REPORT.json"]);read(vr["proof"]["path"],vr["proof"])
  R.update(status="PASS_COMPLETE_C6D8_VIEW_SOURCE_PREPARATION_ONLY",all78_controls=dict(written),all_python_AST=ast_rows,all8_whole_control_inverses=inverses,all6_v1_to_v2_whole_inverses=new_inverses,all8_v2_to_v3_whole_inverses=v3_inverses,gate_helper_draft_whole_inverse=gate_draft_inverse,complete_dependency_proof=dependency_proof,original371_closed=True,all110_current_parent=rows,view_structure=shape,whole_current_runtime_before=pin(groups["source82"][RP]),whole_current_runtime_after=pin(after),original_owner_baseline=pin(baseline),original4456_current4460_dictionary=True,all4427_ordinary_bodies_exact=True,both_view_postimages_retained=True,complete16_composed_rows={n:dict(before=ident(r["before"]),after=ident(r["after"]))for n,r in combined["functions"].items()},complete4_helpers={n:ident(r)for n,r in combined["new_helpers"].items()},recorded_view_model_inputs=input_rows,source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648))
  for n,e in written:need(read(e["path"],e)==actual[n],"all control bytes unchanged")
  exit_code=0
 except BaseException as e:R.update(status="FAIL_COMPLETE_C6D8_VIEW_SOURCE_PREPARATION_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),wall_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",R);ap=put(out/"ACTUAL.json",dict(exit_code=exit_code,report=rp,budget=BUDGET,pid=os.getpid(),wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"]))
  print(json.dumps(dict(status=R["status"],report=rp,actual=ap),sort_keys=True),flush=True)
 return exit_code
if __name__=="__main__":raise SystemExit(main())
