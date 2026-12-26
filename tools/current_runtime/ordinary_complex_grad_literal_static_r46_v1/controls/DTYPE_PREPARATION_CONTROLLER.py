import ast,hashlib,json,pathlib,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();need(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular input");b=p.read_bytes();need(pin(b)=={k:e[k] for k in ("bytes","sha256")},"whole input");return b
q=json.load(sys.stdin);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole output");return dict(path=str(p),**pin(b))
put("CONTROLLER.py",sys.orig_argv[-1].encode());put("REQUEST.json",q)
groups={}
for dtype,d in q["groups"].items():
 b=read(q["original_common"]);a=d["whole_after"].encode();need(b==d["whole_before"].encode(),"original complete common");cur=b
 for x,y in d["exact_edits"]:
  need(cur.count(x.encode())==1,"one fixture forward");cur=cur.replace(x.encode(),y.encode(),1)
 need(cur==a,"whole fixture forward")
 for x,y in reversed(d["exact_edits"]):
  need(cur.count(y.encode())==1,"one fixture inverse");cur=cur.replace(y.encode(),x.encode(),1)
 need(cur==b,"whole fixture inverse");ast.parse(a);controls={}
 for rel,e in q["copies"].items():controls[rel]=put(dtype+"/"+rel,read(e))
 controls["COMPLEX_COMMON.py"]=put(dtype+"/COMPLEX_COMMON.py",a)
 inv=put(dtype+"/FINITE_FIXTURE_WHOLE_FORWARD_INVERSE.json",dict(original_common=q["original_common"],whole_before=b.decode(),whole_after=a.decode(),exact_edits=d["exact_edits"],dtype=dtype,scenarios=d["scenarios"],all_original_assertions_and_observation_functions_unchanged=True,explicit_new_finite_fixture_not_original_upstream_population=True))
 rep=put(dtype+"/REPAIR.json",dict(status="EXPLICIT_DEFERRED_WARNING_CONTRACT_OBSERVER",new_worker=controls["TEST_COMPLEX.py"],new_common=controls["COMPLEX_COMMON.py"],whole_inverse=inv,old_repair=q["old_repair"],original_assertions_unchanged=True,explicit_finite_dtype_extension=True,all_native_Torch_actual_results=None))
 groups[dtype]=dict(controls=controls,repair=rep,inverse=inv,scenarios=d["scenarios"])
rp=put("REPORT.json",dict(status="PASS_PREPARED_TWO_COMPLEX_DTYPE_FINITE_FIXTURES",groups=groups,parent_static=q["parent_static"],changed_product=False,actual_native_Torch_not_run=True))
print(json.dumps(dict(status="PASS_PREPARED_TWO_COMPLEX_DTYPE_FINITE_FIXTURES",report=rp),sort_keys=True),flush=True)
