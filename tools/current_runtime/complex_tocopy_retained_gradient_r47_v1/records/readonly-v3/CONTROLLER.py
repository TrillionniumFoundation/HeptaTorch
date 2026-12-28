import hashlib,json,pathlib,re,sys,time,traceback,types
q=json.loads(sys.argv[1]);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
(O/"REQUEST.json").write_text(sys.argv[1],encoding="ascii")
(O/"CONTROLLER.py").write_text(sys.orig_argv[-2],encoding="ascii")
def pin(b):
 if isinstance(b,str):b=b.encode("ascii")
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
read_inputs=[]
def read(p):
 b=pathlib.Path(p["path"]).read_bytes();assert pin(b)=={k:p[k] for k in ("bytes","sha256")},p
 read_inputs.append(p);return b
def module(name,raw):
 m=types.ModuleType(name);exec(compile(raw,"<"+name+">","exec"),m.__dict__);return m
def write(name,obj):
 b=enc(obj);p=O/name;p.write_bytes(b);assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
started=time.monotonic()
try:
 raw={k:read(p)for k,p in q["inputs"].items()}
 S=json.loads(raw["PATCH_SPEC.json"]);E=json.loads(raw["SOURCE_EVIDENCE.json"]);D=json.loads(raw["PARENT_MODULE_METADATA.json"])
 I=json.loads(read(S["parent_source_index"]));R=I["source82"]["tools/current_runtime/source/runtime.hepta"]
 runtime=read(R).decode("ascii")
 fn={m[1]:m[0]for m in re.finditer(r"(?ms)^fn (\w+)\([^\n]*entry\([^\n]*\n.*?^end\n",runtime)}
 assert len(fn)==4455
 for name,F in E["donors"].items():assert fn[name]==F["whole"] and pin(fn[name])==F["pin"],name
 T=module("retained_transform",raw["TRANSFORM.py"]);V=module("retained_verifier",raw["INDEPENDENT_VERIFY.py"]);M=module("retained_model",raw["MODEL.py"])
 proof=V.verify(S,E)
 modified=runtime;owner_proofs={}
 for row in S["functions"]:
  assert fn[row["name"]]==row["whole_before"]
  after=T.forward_function(row["name"],row["whole_before"],S)
  assert T.inverse_function(row["name"],after,S)==row["whole_before"]
  assert modified.count(row["whole_before"])==1;modified=modified.replace(row["whole_before"],after,1)
 inverse=modified
 for row in reversed(S["functions"]):assert inverse.count(row["whole_after"])==1;inverse=inverse.replace(row["whole_after"],row["whole_before"],1)
 assert inverse==runtime
 afn={m[1]:m[0]for m in re.finditer(r"(?ms)^fn (\w+)\([^\n]*entry\([^\n]*\n.*?^end\n",modified)}
 assert set(afn)==set(fn)
 changed=sorted(k for k in fn if fn[k]!=afn[k])
 assert changed==sorted(r["name"]for r in S["functions"])
 for name,P in S["owners"].items():
  before=read(I["source82"][name]).decode("ascii")
  assert before==E["owners"][name]["whole_before"] and pin(before)==P["before"]
  after=T.forward_owner(name,before,S);assert T.inverse_owner(name,after,S)==before
  oldexport=before.splitlines()[1];assert after.splitlines()[1]==oldexport
  owner_proofs[name]={"before":P["before"],"after":P["after"],"exports_unchanged":True,"whole_inverse":True,"counts":P["counts"],"signatures_before":P["signatures_before"],"signatures_after":P["signatures_after"]}
 for name,U in D["units"].items():
  assert {k:U["pin"][k]for k in ("bytes","sha256")}=={k:I["source82"][name][k]for k in ("bytes","sha256")}
 rename=D["alpha_rename"];scan=E["owners"][rename["owner"]]["whole_before"]
 assert scan.count(rename["whole_after"])==1
 restored=scan.replace(rename["whole_after"],rename["whole_before"],1)
 assert pin(restored)=={k:rename["owner_before"][k]for k in ("bytes","sha256")}
 graph={k:list(v["dependencies"])for k,v in D["units"].items()}
 newfrom="tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta"
 newto="tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta"
 assert newto not in graph[newfrom];graph[newfrom].append(newto)
 visiting=set();visited=set()
 def walk(n):
  if n not in graph:return
  assert n not in visiting,("cycle",n)
  if n in visited:return
  visiting.add(n)
  for p in graph[n]:walk(p)
  visiting.remove(n);visited.add(n)
 for n in graph:walk(n)
 callers={}
 for target in [r["name"]for r in S["functions"]]:
  needle='{"function":"'+target+'"}'
  callers[target]=sorted(n for n,b in fn.items()if needle in b)
 model=M.verify(S,E,raw["FROZEN_INTERPRETER.py"])
 source={"schema":"r47.complex-tocopy-retained-gradient.source-proof.v1","parent":S["parent_source_index"],"runtime_before":R,"runtime_after":pin(modified),"runtime_inverse_identical":True,"changed_functions":changed,"unchanged_functions":len(fn)-len(changed),"owners":owner_proofs,"added_module_edge":[newfrom,newto],"module_dag_nodes":len(graph),"acyclic":True,"original_callers":callers,"query_mode0_and_capture_body_unchanged":all(fn[n]==afn[n]for n in ("complex_ad_query_r46_v1","normalization_cast_capture_r46_v1","complex_command_refusal_v1")),"source_gate":None,"cold":None,"native":None}
 outputs={"source_proof":write("SOURCE_PROOF.json",source),"verifier":write("INDEPENDENT_PROOF.json",proof),"bounded_model":write("BOUNDED_MODEL.json",model)}
 report={"schema":"r47.complex-tocopy-retained-gradient.readonly-control-report.v1","status":"PASS_READONLY_SOURCE_AND_BOUNDED_CALLER_CONTRACTS_ONLY","elapsed_seconds":time.monotonic()-started,"inputs":read_inputs,"outputs":outputs,"model_scope":model["scope"],"original_population_changed":False,"source_gate":None,"cold":None,"native":None}
 rp=write("REPORT.json",report)
 print(json.dumps({"report":rp,"outputs":outputs,"changed":changed,"retained_admitted":model["retained_admitted"],"retained_preserved":model["retained_preserved"],"source_gate":None,"cold":None,"native":None},sort_keys=True))
except BaseException as e:
 write("FAILURE.json",{"schema":"r47.complex-tocopy-retained-gradient.readonly-control-failure.v1","error":type(e).__name__+": "+str(e),"traceback":traceback.format_exc(),"inputs":read_inputs,"source_gate":None,"cold":None,"native":None})
 raise
