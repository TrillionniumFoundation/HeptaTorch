"""Create-only full semantic SOURCE controls; AST and exact inverse checks, no HIA or models."""
import ast,concurrent.futures,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input pin")
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole durable output");return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated flags")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
 rawq=sys.argv[1].encode();q=parse(rawq);start=time.time_ns();cpu=time.process_time_ns();out=Path(q["output"]);dest=Path(q["destination"]);parent=Path(q["parent_controls"])
 need(not out.exists()and not dest.exists()and out.is_absolute()and dest.is_absolute(),"fresh independent directories");out.mkdir(parents=True)
 rawcode=sys.orig_argv[-2].encode();need(pin(rawcode)==q["controller"],"complete actual controller")
 put(out/"SOURCE.py",rawcode);put(out/"INPUTS.json",rawq)
 R=dict(schema="r47.getw32-fp8.full-semantic-controls-materialization-actual.v4",status="STARTING",started_ns=start,budget=dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=60),source_executed=False,HIA_interpreter_executed=False,model_executed=False,compiler_executed=False,native_executed=False)
 try:
  payload=b"".join(read(p["path"],p)for p in q["parts"]);need(pin(payload)==q["transport"],"complete ordered new control transport")
  bundle=parse(payload);need(bundle["schema"]=="r47.getw32-fp8.full-semantic-v4-new-controls-transport.v1","fixed transport")
  files={n:s.encode()for n,s in bundle["files"].items()};need(len(files)==13,"exact13 new or changed V4 controls")
  manifest=parse(files["CONTROL_MANIFEST.json"]);need(pin(files["CONTROL_MANIFEST.json"])==q["manifest"],"fixed manifest")
  prior=parse(read(parent/"CONTROL_MANIFEST.json",q["parent_manifest"]))
  unchanged=sorted((set(manifest["files"])|{"CONTROL_MANIFEST.json"})-set(files));need(len(unchanged)==173,"exact173 unchanged controls")
  for n in unchanged:
   need(n in prior["files"]and prior["files"][n]==manifest["files"][n],"unchanged prior manifest pin")
   files[n]=read(parent/n,manifest["files"][n])
  need(len(files)==186 and set(files)==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"closed186 control manifest")
  for n,b in files.items():
   p=Path(n);need(str(p)==n and not p.is_absolute()and all(x not in("..",".","")for x in p.parts),"normalized member")
   if n!="CONTROL_MANIFEST.json":need(pin(b)==manifest["files"][n],"whole control "+n)
  compiled={}
  for n,b in files.items():
   if n.endswith(".py"):tree=ast.parse(b,filename=n);compile(tree,n,"exec");compiled[n]=pin(b)
  inverses={}
  for n,target,oldname in(("FULL_CORE_V3_TO_V4_WHOLE_INVERSE.json","FULL_SEMANTIC_CORE.py","FULL_SEMANTIC_CORE.py"),("SOURCE_V3_TO_V4_WHOLE_INVERSE.json","SOURCE.py","SOURCE.py"),("GRAPH_CHILD_V3_TO_V4_WHOLE_INVERSE.json","GRAPH_GROUP_CHILD.py","GRAPH_GROUP_CHILD.py")):
   spec=parse(files[n]);a=spec["before"]["whole_utf8"].encode();z=spec["after"]["whole_utf8"].encode()
   pa={k:spec["before"][k]for k in("bytes","sha256")};pz={k:spec["after"][k]for k in("bytes","sha256")}
   need(pin(a)==pa and pin(z)==pz and a==read(parent/oldname,pa)and z==files[target],"full original/new controller bytes")
   v=a
   for e in spec["edits"]:
    x=e["before"].encode();y=e["after"].encode();need(pin(v)==e["before_file"]and v.count(x)==1,"unique forward controller span");v=v.replace(x,y,1);need(pin(v)==e["after_file"],"forward intermediate pin")
   need(v==z,"whole forward controller")
   for e in reversed(spec["edits"]):
    x=e["before"].encode();y=e["after"].encode();need(pin(v)==e["after_file"]and v.count(y)==1,"unique reverse controller span");v=v.replace(y,x,1);need(pin(v)==e["before_file"],"reverse intermediate pin")
   need(v==a,"whole reverse controller");inverses[n]=dict(before=pin(a),after=pin(z),edits=len(spec["edits"]),both_directions=True)
  spec=parse(files["REQUEST_V3_TO_V4_WHOLE_INVERSE.json"]);a=spec["whole_before_utf8"].encode();z=spec["whole_after_utf8"].encode()
  need(pin(a)==spec["before"]and pin(z)==spec["after"]and a==read(parent/"RUN_SOURCE_INPUTS.json",spec["before"])and z==files["RUN_SOURCE_INPUTS.json"],"complete original/new request bytes")
  before=parse(a);after=parse(z);v=copy.deepcopy(before)
  for e in spec["exact_fields"]:
   obj=v
   for k in e["path"][:-1]:obj=obj[k]
   k=e["path"][-1];need(obj[k]==e["before"],"forward request value");obj[k]=e["after"]
  need(v==after,"complete forward request")
  for e in reversed(spec["exact_fields"]):
   obj=v
   for k in e["path"][:-1]:obj=obj[k]
   k=e["path"][-1];need(obj[k]==e["after"],"reverse request value");obj[k]=e["before"]
  need(v==before and len(spec["exact_fields"])==7,"complete reverse request")
  inverses["REQUEST_V3_TO_V4_WHOLE_INVERSE.json"]=dict(before=pin(a),after=pin(z),fields=7,both_directions=True)
  relation=parse(files["THREE_ORIGINAL_GROUPS_RELOCATION.json"]);span=relation["original_span"]["whole_utf8"].encode();fn=relation["new_callable"]["whole_utf8"].encode()
  need(pin(span)=={k:relation["original_span"][k]for k in("bytes","sha256")}and pin(fn)=={k:relation["new_callable"][k]for k in("bytes","sha256")},"complete relocated original span and callable")
  oldcore=read(parent/"FULL_SEMANTIC_CORE.py",relation["original_core"]);newcore=files["FULL_SEMANTIC_CORE.py"]
  need(pin(newcore)==relation["current_core"]and oldcore.count(span)==newcore.count(span)==fn.count(span)==1,"single original complete span in both controls")
  tree=ast.parse(newcore);fns=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="three_original_groups"]
  need(len(fns)==1,"one explicit child callable");node=fns[0];whole=b"".join(newcore.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
  need(whole==fn,"complete actual callable source identity")
  before_tree=ast.parse(b"def original_complete_span():\n"+span);need([ast.dump(x,include_attributes=False)for x in node.body[:-1]]==[ast.dump(x,include_attributes=False)for x in before_tree.body[0].body],"all original three-group AST statements retained")
  constants={t.id:ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)for t in n.targets if isinstance(t,ast.Name)and t.id in("THREE_ORIGINAL_SPAN","THREE_FUNCTION","THREE_RESULT_KEYS")}
  need(constants["THREE_ORIGINAL_SPAN"]==pin(span)and constants["THREE_FUNCTION"]==pin(fn)and len(constants["THREE_RESULT_KEYS"])==10,"complete child function and result closure pins")
  metadata=parse(files["EXECUTION_V3_TO_V4_METADATA_INVERSE.json"])
  for name,row in metadata["files"].items():
   before=row["whole_before_utf8"].encode();after=row["whole_after_utf8"].encode()
   need(pin(before)==row["before"]and pin(after)==row["after"]and before==read(parent/name,row["before"])and after==files[name],"complete metadata original/new identity")
  relocation=dict(original_span=pin(span),child_callable=pin(fn),all_original_ast_statements_equal=True,exact_result_keys=constants["THREE_RESULT_KEYS"],whole_before_after_controllers=True)
  originals=parse(files["FULL_SEMANTIC_INPUTS.json"]);need(len(originals["files"])==35 and originals["original_outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"35 original semantic donors/resources")
  for n,p in originals["files"].items():need(pin(files["semantic_core/"+n])==p,"complete original semantic donor "+n)
  contract=parse(files["FULL_SEMANTIC_CONTRACT.json"]);need(contract["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and len(contract["historical_groups"])==5,"five original groups")
  stage=parse(files["RUN_SOURCE_INPUTS.json"])["stage"]
  need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648 and stage["command"][:5]==["/usr/bin/python3","-I","-S","-B",str(dest/"SOURCE.py")],"original stage budget/exact entry")
  need(stage["unit"]=="heptatorch-r47-c188-"+stage["name"]+"-followupv2.service","original supervisor unit contract")
  prefix="heptatorch-r47-c188-getw32-fp8-full-semantic-source-cast-v"
  unit_literals={}
  for name,count in(("FULL_SEMANTIC_CORE.py",2),("GRAPH_GROUP_CHILD.py",1)):
   active_tree=ast.parse(files[name]);refs=[n.value for n in ast.walk(active_tree)if isinstance(n,ast.Constant)and type(n.value)is str and n.value.startswith(prefix)]
   need(len(refs)==count and all(x==stage["unit"]for x in refs),"all exact parent/child unit guards equal declared request")
   unit_literals[name]=refs
  assignments=lambda name:{t.id:ast.literal_eval(n.value)for n in ast.parse(files[name]).body if isinstance(n,ast.Assign)for t in n.targets if isinstance(t,ast.Name)and t.id in("GRAPH_CHILD","FULL_CORE")}
  need(assignments("FULL_SEMANTIC_CORE.py")["GRAPH_CHILD"]==pin(files["GRAPH_GROUP_CHILD.py"])and assignments("SOURCE.py")["FULL_CORE"]==pin(files["FULL_SEMANTIC_CORE.py"]),"full child and parent source pins")
  current_contract=parse(files["CONTRACT.json"])
  need(current_contract["exact_source_unit"]==stage["unit"]and current_contract["all_three_unit_guards_equal_declared_request"]is True,"complete contract unit declaration")
  need(current_contract["graph_child"]==pin(files["GRAPH_GROUP_CHILD.py"])and current_contract["core"]==pin(files["FULL_SEMANTIC_CORE.py"])and current_contract["source"]==pin(files["SOURCE.py"]),"complete unit-bound controller declaration")
  for n in("RUN_SOURCE.py","ORIGINAL_SOURCE_SUPERVISOR.py","LOCAL_STAGE_ENTRY.py"):
   need(files[n]==read(parent/n,manifest["files"][n]),"original dynamic stage/request/receipt unit interface unchanged")
  need(len([n for n in files if n.startswith("component/")])==28 and len([n for n in files if n.startswith("model_records/")])==70,"complete unchanged component/archive")
  for n in files:
   if n.startswith(("component/","model_records/")):need(files[n]==read(parent/n,manifest["files"][n]),"original complete nested package")
  dest.mkdir(parents=True)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,dest/n,b)for n,b in files.items()];written=[f.result()for f in futures]
  need({p.relative_to(dest).as_posix()for p in dest.rglob("*")if p.is_file()}==set(files),"closed complete output")
  for n,b in files.items():need(read(dest/n)==b,"final entire output readback")
  R.update(status="PASS_COMPLETE186_CONTROLS_AST_AND_INVERSES_ONLY",destination=str(dest),file_count=186,unchanged_from_V3_controls=173,new_or_changed_controls=13,three_original_group_relocation=relocation,exact_active_unit_references=unit_literals,files={n:dict(path=str(dest/n),**pin(b))for n,b in files.items()},compiled=compiled,complete_controller_inverses=inverses,full_semantic_inputs=pin(files["FULL_SEMANTIC_INPUTS.json"]),historical_semantic_groups=5,full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,scope="METADATA_AND_AST_ONLY")
 except BaseException as e:R.update(status="FAIL_FULL_CONTROL_MATERIALIZATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  row=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=row,file_count=R.get("file_count"),source_executed=False),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE186_CONTROLS_AST_AND_INVERSES_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
