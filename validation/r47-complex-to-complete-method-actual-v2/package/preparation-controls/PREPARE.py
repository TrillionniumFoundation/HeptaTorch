"""Create-only exact component preparation; no routing fixtures, HIA or native."""
import ast,copy,hashlib,json,os,resource,signal,sys,time,traceback,types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BUDGET=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60)
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,q=None):
 b=Path(p).read_bytes()
 if q:need(pin(b)=={k:q[k]for k in("bytes","sha256")},"whole input "+str(p))
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=b if isinstance(b,bytes)else enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full create-only output");return dict(path=str(p),**pin(b))
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def alarm(_n,_f):raise TimeoutError("original preparation60 alarm")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
 qpath=Path(sys.argv[1]).absolute();qraw=read(qpath);Q=json.loads(qraw);out=Path(Q["output_root"]);out.mkdir(parents=True,exist_ok=False)
 start=time.time_ns();clock=time.monotonic();cpu=time.process_time();R=dict(schema="r47.complex-to-route.preparation.v2",status="FAIL_COMPONENT_PREPARATION",budget=BUDGET,pid=os.getpid(),SOURCE_executed=False,HIA_executed=False,model_executed=False,native_executed=False);code=1
 try:
  need(read(__file__,Q["controller"])==read(__file__),"entire executing preparation")
  payload=read(Q["transport"]["path"],Q["transport"]);P=json.loads(payload)
  need(P["schema"]=="r47.complex-to-route.transport.v2"and set(P["files"])==set(Q["files"]),"complete frozen transport")
  dest=Path(Q["controls_root"]);need(dest.is_absolute(),"absolute isolated controls root");dest.mkdir(parents=True,exist_ok=False)
  jobs=[]
  for name,item in sorted(P["files"].items()):
   need(Path(name).name==name and name not in(".",".."),"one simple exact control name")
   raw=item["utf8"].encode();need(pin(raw)==item["pin"]==Q["files"][name],"transport identity "+name)
   jobs.append((name,dest/name,raw))
  need(len({str(p)for _,p,_ in jobs})==len(jobs),"independent unique output paths")
  with ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,p,b)for _,p,b in jobs]
   written={name:f.result()for(name,_,_),f in zip(jobs,futures)}
  original={name:b for name,_,b in jobs};parses={}
  for name,b in original.items():
   if name.endswith(".py"):
    tree=ast.parse(b,str(dest/name));compile(tree,str(dest/name),"exec");parses[name]=dict(**pin(b),nodes=sum(1 for _ in ast.walk(tree)))
   elif name.endswith(".json"):json.loads(b)
  T=module("_route_prepare_transform",original["TRANSFORM.py"],dest/"TRANSFORM.py")
  S=json.loads(original["PATCH_SPEC.json"]);inverses={r:json.loads(original[c["inverse_filename"]])for r,c in S["clients"].items()}
  relation=T.verify(S,inverses)
  inv=json.loads(original["MODEL_V1_TO_V2_WHOLE_INVERSE.json"]);before=inv["whole_before_utf8"].encode();after=inv["whole_after_utf8"].encode()
  need(pin(before)==inv["before"]and pin(after)==inv["after"]and after==original["MODEL.py"],"complete portable model endpoints")
  cur=before
  for e in inv["edits"]:
   b=e["before_utf8"].encode();a=e["after_utf8"].encode();need(cur.count(b)==1 and cur.index(b)==e["offset"],"exact model location span");cur=cur[:e["offset"]]+a+cur[e["offset"]+len(b):]
  need(cur==after,"whole portable forward")
  for e in reversed(inv["edits"]):
   b=e["before_utf8"].encode();a=e["after_utf8"].encode();i=e["offset"];need(cur[i:i+len(a)]==a,"whole exact model inverse location");cur=cur[:i]+b+cur[i+len(a):]
  need(cur==before,"whole portable inverse")
  qi=json.loads(original["INPUTS_V1_TO_V2_WHOLE_INVERSE.json"])
  need(pin(qi["whole_before_utf8"].encode())==qi["before"]and pin(qi["whole_after_utf8"].encode())==qi["after"],"full request inverse")
  need(qi["whole_after_utf8"].encode()==original["INPUTS.json"],"actual request exact new endpoint")
  request=json.loads(original["INPUTS.json"]);need(request["controls_root"]==str(dest),"one actual model package")
  for name,p in request["files"].items():need(pin(original[name])==p,"all model control input pins")
  M=module("_route_prepare_model",original["MODEL.py"],dest/"MODEL.py")
  Pop=module("_route_prepare_population",original["POPULATION.py"],dest/"POPULATION.py")
  cases=Pop.generate();need(Pop.identity(cases)==S["population"]==json.loads(original["POPULATION_EXPECTED.json"]),"full original population and order")
  mutations=M.mutation_rows(S["method"]["whole_after_utf8"],cases);need(len(mutations)==12,"all exact whole-method mutations")
  for row in mutations:ast.parse("".join(s[4:]if s.startswith("    ")else s for s in row["whole_mutant_utf8"].splitlines(keepends=True)))
  indexraw=read(request["parent_index"]["path"],request["parent_index"]);need(pin(indexraw)=={k:S["parent_source_index"][k]for k in("bytes","sha256")},"immutable original c6d8 index");index=json.loads(indexraw)
  all28={};factories=[];negative=[]
  for role,item in S["clients"].items():
   group=index[item["group"]];need(group==item["full_parent14"],"original whole parent14")
   actual=request["physical_client_paths"][role];need(set(actual)==set(group),"explicit complete actual14")
   raws={n:read(actual[n],p)for n,p in group.items()}
   need(raws["heptatorch/_tensor.py"]==inverses[role]["whole_before_utf8"].encode(),"current tensor complete before")
   need(pin(raws["heptatorch/_native.py"])==item["native_exact"]and pin(raws["heptatorch/_grad_mode.py"])==item["grad_mode_exact"],"exact native/grad-mode cutpoint implementations")
   parent=Path(actual["heptatorch/_tensor.py"]).parent
   for n,b in raws.items():
    need(Path(actual[n]).parent==parent and Path(actual[n]).name==Path(n).name,"complete package directory");all28[role+"/"+n]=dict(original=group[n],actual_path=actual[n],**pin(b))
   for stage in("before","after"):
    B=M.load_role(role,stage,raws,inverses[role],parent,"prepare");factories.append(dict(role=role,stage=stage,identity=M.check_modules(B)))
    for name in list(sys.modules):
     if name==B["name"]or name.startswith(B["name"]+"."):del sys.modules[name]
  for role in("canonical","matching"):
   for stage in("before","after"):
    bad=copy.deepcopy(inverses);key="whole_"+stage+"_utf8";bad[role][key]+="# invalid extra text\n"
    try:T.verify(S,bad)
    except AssertionError:negative.append(dict(role=role,stage=stage,rejected=True))
    else:raise AssertionError("whole endpoint negative accepted")
  need(len(negative)==4,"all full-source identity negatives")
  need(read(qpath)==qraw and read(Q["transport"]["path"],Q["transport"])==payload,"original transport/request unchanged")
  for n,b in original.items():need(read(dest/n)==b,"all output controls unchanged")
  R.update(status="PASS_EXACT_TO_COMPONENT_MATERIALIZATION_AST_AND_FACTORY_ONLY",all_controls=written,all_python_AST=parses,
   complete_original28=all28,whole_client_relation=relation,whole_model_inverse=pin(original["MODEL_V1_TO_V2_WHOLE_INVERSE.json"]),
   whole_request_inverse=pin(original["INPUTS_V1_TO_V2_WHOLE_INVERSE.json"]),population=S["population"],
   all12_complete_mutants_parsed=True,all4_endpoint_negatives=negative,all4_isolated_full_modules_constructed=factories,
   actual_model_request=dict(path=str(dest/"INPUTS.json"),**pin(original["INPUTS.json"])),model_budget=request["budget"]);code=0
 except BaseException as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  R.update(started_ns=start,finished_ns=time.time_ns(),exit_code=code,wall_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",R);ap=put(out/"ACTUAL.json",dict(report=rp,status=R["status"],exit_code=code,pid=os.getpid(),budget=BUDGET,wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"]))
  print(json.dumps(dict(status=R["status"],report=rp,actual=ap),sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
