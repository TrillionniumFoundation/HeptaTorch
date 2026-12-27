import ast,hashlib,json,pathlib,re,sys,time,traceback
q=json.loads(sys.argv[1]);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 b=pathlib.Path(p["path"]).read_bytes()
 assert pin(b)=={k:p[k]for k in("bytes","sha256")},p["path"]
 return b
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return {"path":str(p),**pin(b)}
started=time.monotonic()
put("REQUEST.json",q)
put("CONTROLLER.py",sys.orig_argv[-2].encode())
try:
 F={n:read(p)for n,p in q["controls"].items()}
 S=json.loads(F["PATCH_SPEC.json"]);E=json.loads(F["SOURCE_EVIDENCE.json"])
 I=json.loads(read(S["parent_index"]))
 runtime=read(I["source82"]["tools/current_runtime/source/runtime.hepta"])
 assert pin(runtime)=={k:E["runtime"][k]for k in("bytes","sha256")}
 definitions={m.group(1).decode():m.group(0)for m in re.finditer(rb"(?ms)^fn (\w+)\([^\n]*\n.*?^end\n",runtime)}
 assert len(definitions)==I["functions"]==4453
 source_bound={}
 for name,e in E["functions"].items():
  body=e["text"].encode("ascii")
  assert pin(body)==e["pin"]and definitions[name]==body,name
  owner=read(I["source82"][e["owner"]])
  assert owner.count(body)==1,name
  source_bound[name]={"pin":e["pin"],"owner":I["source82"][e["owner"]]}
 for role,key in(("canonical","canonical_client14"),("matching","client14")):
  t=read(I[key]["heptatorch/_tensor.py"])
  assert pin(t)==E["clients"][role]["whole_file"]
  for name,e in E["clients"][role]["methods"].items():
   b=e["text"].encode("ascii");assert pin(b)==e["pin"]and t.count(b)==1,(role,name)
 modules={}
 for name in("TRANSFORM.py","INDEPENDENT_VERIFY.py","MODEL.py"):
  ast.parse(F[name],filename=name)
  ns={"__name__":"exact_model_"+name.replace(".","_")}
  exec(compile(F[name],name,"exec"),ns)
  modules[name]=ns
 assert modules["TRANSFORM.py"]["forward"](S["whole_before"],S)==S["whole_after"]
 assert modules["TRANSFORM.py"]["inverse"](S["whole_after"],S)==S["whole_before"]
 V=modules["INDEPENDENT_VERIFY.py"]["verify"](S)
 M=modules["MODEL.py"]["verify"](S,E,F["ACTUAL_WIRE.json"])
 vp=put("EXACT_SOURCE_PROOF.json",V);mp=put("BOUNDED_MODEL_PROOF.json",M)
 R={"status":"PASS_READONLY_SOURCE_BINDING_AND_BOUNDED_DISPATCH_MODEL_ONLY","source_proof":vp,
  "model_proof":mp,"source_evidence":q["controls"]["SOURCE_EVIDENCE.json"],"bound_functions":source_bound,
  "controls":q["controls"],"parent_index":S["parent_index"],"elapsed_seconds":time.monotonic()-started,
  "scope":"Read original source and original wire only; execute Python validators and bounded HIA model only. No HIA compiler, source gate, Torch, native, reference or comparator execution.",
  "source_gate":None,"cold":None,"native":None}
 rp=put("REPORT.json",R)
 print(json.dumps({"status":R["status"],"report":rp,"source_proof":vp,"model_proof":mp},sort_keys=True))
except BaseException as exc:
 put("FAILURE.json",{"status":"FAIL_READONLY_MODEL","type":type(exc).__name__,"error":str(exc),"traceback":traceback.format_exc(),"inputs":q,"elapsed_seconds":time.monotonic()-started,"source_gate":None,"cold":None,"native":None})
 raise
