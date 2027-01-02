#!/usr/bin/env python3
"""Source-bound physical binding fixtures; no original bootstrap/native body executes."""
import ast,copy,hashlib,json,os,resource,signal,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NEW=ROOT/"formal-ci-v3";OLD=ROOT/"formal-ci-v2"
OUT=Path("/tmp/heptatorch-disp8-formal-v2-canonical-binding-fixture-v2")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main_node(raw):return next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="main")
def selected_branch(raw):
 n=main_node(raw);cases=[x for x in n.body if isinstance(x,ast.If)and ast.unparse(x.test)=="a.stage == 'bootstrap'"];need(len(cases)==1,"one whole original bootstrap branch");return cases[0].body
def execute(nodes,ns):
 m=ast.Module(body=nodes,type_ignores=[]);exec(compile(ast.fix_missing_locations(m),"<complete source-selected binding block>","exec",dont_inherit=True,optimize=0),ns)
def exact_source(raw,nodes):
 lines=raw.splitlines(keepends=True);return "".join(lines[nodes[0].lineno-1:nodes[-1].end_lineno])
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(15)
 start,cpu=time.monotonic(),time.process_time();OUT.mkdir(exist_ok=False)
 inventory=json.loads((OLD/"EXISTING_INPUTS.json").read_bytes());local=json.loads((OLD/"EXACT_LOCAL_INPUT_MAPPING.json").read_bytes())
 original_by={r["path"]:r for r in inventory["files"]};paths={r["target"]:Path(r["source"])for r in local["mapped"]}
 actual_inputs={}
 def original_role(a,k):
  name=inventory["roles"][k];p=paths[name];raw=p.read_bytes();w=original_by[name];need(pin(raw)=={f:w[f]for f in("bytes","sha256","git_blob_sha")},"entire fixed original role "+k)
  actual_inputs[k]={"path":str(p),**pin(raw)};return p,raw,w
 common=(NEW/"COMMON.py").read_bytes();restore_raw=(NEW/"RESTORE_INPUTS.py").read_text();prepare_raw=(NEW/"PREPARE_STAGE.py").read_text();old_prepare=(OLD/"PREPARE_STAGE.py").read_text()
 ns={"__name__":"_source_bound_fixture","__file__":str(NEW/"COMMON.py")}
 exec(compile(common,str(NEW/"COMMON.py"),"exec",dont_inherit=True,optimize=0),ns)
 roles=next(ast.literal_eval(n.value)for n in ast.parse(restore_raw).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="SOURCE_ROLES")
 rm=main_node(restore_raw)
 index=next(i for i,n in enumerate(rm.body)if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="bootstrap_canonical")
 copy_nodes=rm.body[index:index+2];need(isinstance(copy_nodes[1],ast.For),"complete create-only restoration loop")
 bind_nodes=selected_branch(prepare_raw);old_bind_nodes=selected_branch(old_prepare)
 original_runner=original_role(None,"bootstrap_runner")[1].decode()
 realbase=str(ns["CANONICAL_BASE"]/"source/frame-disp8-compiler-v1")
 fixturebase=str(OUT/"canonical/source/frame-disp8-compiler-v1")
 need(original_runner.count(realbase)==10,"all ten original base occurrences, including computed partition prefix")
 fixture_runner=original_runner.replace(realbase,fixturebase)
 need(fixture_runner.replace(fixturebase,realbase)==original_runner,"complete fixture-only path translation inverse")
 original_pins=next(ast.literal_eval(n.value)for n in ast.parse(original_runner).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="PINS")
 full_source_pins=[]
 for k,name in roles.items():
  raw=original_role(None,k)[1];need(original_pins[realbase+"/"+name]==(len(raw),pin(raw)["sha256"]),"original unmodified PINS against every complete real fixed body")
  full_source_pins.append({"role":k,"original_absolute_path":realbase+"/"+name,**pin(raw)})
 a=types.SimpleNamespace(root=OUT/"stage");ns.update(a=a,CANONICAL_BASE=OUT/"canonical",SOURCE_ROLES=roles,role=original_role)
 execute(copy_nodes,ns);baseline=copy.deepcopy(ns["bootstrap_canonical"])
 need(len(baseline)==6,"all6 real fixture copies")
 def run_binding(rows=None,runner=None,nodes=None,save=None):
  scope=dict(ns);scope["WATCH"]={};scope["restore"]={"bootstrap6_canonical_source_bindings":copy.deepcopy(baseline if rows is None else rows)};scope["edits"]=[];scope["out"]=OUT/("controls-"+(save or "unused"))
  def role(a,k):
   if k=="bootstrap_runner":
    b=(fixture_runner if runner is None else runner).encode();return OUT/"fixture-original-runner.py",b,pin(b)
   return original_role(a,k)
  scope["role"]=role
  # Functions in COMMON share their original global scope; each fixture clears only WATCH.
  ns["WATCH"]={}
  execute(bind_nodes if nodes is None else nodes,scope)
  need(scope["new"]==scope["old"]and scope["edits"]==[],"complete actual binding has no controller edits")
  if save:
   scope["out"].mkdir(exist_ok=False)
   cr,rr=ns["write_control"](scope["out"],scope["name"],scope["old"],scope["new"],scope["edits"])
   return {"controller":cr,"complete_original_relation":rr}
  return True
 tests=[]
 positive=run_binding(save="positive");tests.append({"case":"complete six create-only copies and source-selected new binding","accepted":True,"original_algorithm_executed":False})
 def rejects(label,fn):
  try:fn()
  except(ValueError,AssertionError,KeyError,TypeError,FileExistsError,FileNotFoundError,OSError)as e:
   tests.append({"case":label,"rejected":True,"type":type(e).__name__,"error":str(e)});return
  raise ValueError("binding rejection accepted: "+label)
 rejects("create-only destination cannot overwrite a previous copy",lambda:execute(copy_nodes,ns))
 rejects("v1 original exact-one failure reproduced without running any original algorithm",lambda:run_binding(nodes=old_bind_nodes))
 negative_rows=[]
 r=copy.deepcopy(baseline);r.pop();negative_rows.append(("missing canonical source role",r))
 r=copy.deepcopy(baseline);r.append(copy.deepcopy(r[0]));negative_rows.append(("duplicate canonical row",r))
 for field,value in (("role","unknown"),("name","wrong/name"),("new_physical_entity",False),("old_physical_identity_inherited",True)):
  r=copy.deepcopy(baseline);r[0][field]=value;negative_rows.append(("wrong role metadata "+field,r))
 for role in("staged","canonical"):
  for field,value in(("path","/tmp/different"),("sha256","0"*64),("bytes",0),("git_blob_sha","0"*40)):
   r=copy.deepcopy(baseline);r[0][role][field]=value;negative_rows.append(("wrong whole "+role+" "+field,r))
  for idx in(0,1,2,3,4,5,6):
   r=copy.deepcopy(baseline);r[0][role]["physical"][idx]+=1;negative_rows.append(("wrong observed "+role+" physical field "+str(idx),r))
 for label,r in negative_rows:rejects(label,lambda r=r:run_binding(rows=r))
 fixture_pins=next(ast.literal_eval(n.value)for n in ast.parse(fixture_runner).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="PINS")
 pnode=next(n for n in ast.parse(fixture_runner).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="PINS")
 old_assign=ast.get_source_segment(fixture_runner,pnode)
 def changed_pins(p):return fixture_runner.replace(old_assign,"PINS="+repr(p))
 wrong=copy.deepcopy(fixture_pins);key=fixturebase+"/"+next(iter(roles.values()));wrong[key]=(wrong[key][0],"0"*64)
 rejects("original full PINS digest changed",lambda:run_binding(runner=changed_pins(wrong)))
 missing=copy.deepcopy(fixture_pins);del missing[key];rejects("one original absolute PINS removed",lambda:run_binding(runner=changed_pins(missing)))
 extra=copy.deepcopy(fixture_pins);extra[fixturebase+"/extra"]=(1,"0"*64);rejects("extra original absolute PINS",lambda:run_binding(runner=changed_pins(extra)))
 branch=exact_source(prepare_raw,bind_nodes)
 # Deindent exactly the selected branch body, preserving all actual statements.
 branch_text="\n".join(line[2:]if line.startswith("  ")else line for line in branch.split("\n"))
 mutants=[]
 def mutant(label,before,after,kwargs):
  need(branch_text.count(before)==1,"one exact source-bound mutant "+label)
  changed=branch_text.replace(before,after)
  run_binding(nodes=ast.parse(changed).body,**kwargs)
  mutants.append({"case":label,"mutant_accepts_its_originally_rejected_control":True,"complete_before":branch_text,"complete_after":changed})
 duplicate=copy.deepcopy(baseline);duplicate.append(copy.deepcopy(duplicate[0]))
 mutant("missing six-row guard",'need(len(rows)==6,"all6 actual canonical bootstrap source bindings")','need(True,"all6 actual canonical bootstrap source bindings")',{"rows":duplicate})
 badphysical=copy.deepcopy(baseline);badphysical[0]["canonical"]["physical"][1]+=1
 mutant("missing exact canonical entity join",'same(current,row["canonical"],"same complete canonical input entity since restoration")','need(True,"same complete canonical input entity since restoration")',{"rows":badphysical})
 mutant("missing original PINS binding",'need(original_pins[str(canonical)]==(len(original),pin(original)["sha256"]),"original full PINS accepts the actual canonical body")','need(True,"original full PINS accepts the actual canonical body")',{"runner":changed_pins(wrong)})
 # Apply all other complete stage binding rules as source-only transformations.
 transformations=[]
 for label in("native","machine","paired"):
  rolekey={"native":"native_runner","machine":"machine_adapter","paired":"paired_reader"}[label]
  raw=original_role(None,rolekey)[1].decode();new=raw;ed=[]
  if label=="native":
   values=(("PACKAGE","Path("+repr(str(OUT/"source/package"))+")"),("TOOLS","Path("+repr(str(OUT/"toolchain"))+")"),("OUT","Path("+repr(str(OUT/"native/result"))+")"))
  elif label=="machine":
   values=(("PACKAGE","Path("+repr(str(OUT/"source/package"))+")"),("BUILD_ROOT","Path("+repr(str(OUT/"native/result"))+")"),("EXPECTED_REPORT",repr({"bytes":17,"sha256":"0"*64})),("EXPECTED_BUILD",repr({"bytes":19,"sha256":"1"*64})),("EXPECTED_IMAGE",repr(ns["IMAGE"])))
  else:
   fixed=next(ast.literal_eval(n.value)for n in ast.parse(raw).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="FIXED")
   fixed["new"]["report"]=(17,"0"*64);fixed["new"]["build"]=(19,"1"*64);values=(("FIXED",repr(fixed)),)
  for name,value in values:new=ns["assignment"](new,name,value,ed)
  if label=="machine":new=ns["replace_exact"](new,str(Path("/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1/runtime-e157-binding-v1/toolchain")),str(OUT/"toolchain"),ed)
  folder=OUT/("binding-source-"+label);folder.mkdir(exist_ok=False)
  cr,rr=ns["write_control"](folder,"CONTROLLER.py",raw,new,ed)
  transformations.append({"stage":label,"controller":cr,"whole_forward_inverse_and_all_function_AST_relation":rr,"fixture_REPORT_build_identity_only":True,"algorithm_executed":False})
 report={"schema":"heptatorch.disp8-formal-v2.complete-canonical-binding-source-controls.v1","status":"PASS_COMPLETE_SOURCE_BOUND_BINDINGS_AND_REAL_FILE_REJECTIONS","input_controls":{"COMMON":pin(common),"RESTORE":pin(restore_raw.encode()),"PREPARE":pin(prepare_raw.encode()),"original_PREPARE":pin(old_prepare.encode())},"exact_restore_block":exact_source(restore_raw,copy_nodes),"exact_new_binding_block":branch,"original_fixed_runner":pin(original_runner.encode()),"original_full_six_PINS":full_source_pins,"fixture_only_path_translation":{"before":original_runner,"after":fixture_runner,"original_prefix":realbase,"fixture_prefix":fixturebase,"occurrences":10,"whole_inverse":True,"original_algorithm_executed":False},"actual_six_fixture_bindings":baseline,"positive_original_control_relation":positive,"tests":tests,"effective_source_mutants":mutants,"other_three_whole_binding_source_relations":transformations,"all_actual_fixed_input_bodies":actual_inputs,"only_fixture_paths_and_dummy_REPORT_pins_used":True,"actual_CI_restore_or_SOURCE_gate_run":False,"native_or_VM_or_bootstrap_executed":False,"formal_qualification":False,"original_14_caps_and_resources_unchanged":True,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":10,"wall":15,"AS":268435456,"nice":19}}
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"complete binding fixture original budget")
 raw=enc(report);(OUT/"REPORT.json").write_bytes(raw);need((OUT/"REPORT.json").read_bytes()==raw,"whole report")
 saved=ROOT/"formal-v2-canonical-binding-REPORT.v2.json"
 with saved.open("xb")as f:need(f.write(raw)==len(raw),"persistent complete report")
 signal.alarm(0);print(json.dumps({"status":report["status"],"tests":len(tests),"mutants":len(mutants),"report":pin(raw)},sort_keys=True))
if __name__=="__main__":main()
