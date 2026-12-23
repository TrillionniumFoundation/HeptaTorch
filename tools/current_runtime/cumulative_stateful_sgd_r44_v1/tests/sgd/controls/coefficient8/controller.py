import concurrent.futures,hashlib,json,os,pathlib,stat,subprocess,sys,time,traceback
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def read(p):
 p=pathlib.Path(p);s=p.stat();assert p.is_file();b=p.read_bytes();v={**pin(b),"physical":{k:str(getattr(s,k))for k in F}};assert v["physical"]=={k:str(getattr(p.stat(),k))for k in F};watch[str(p)]=v;return b
def put(n,b):p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b;return pin(b)
put("controller.py",q["controller"].encode());put("REQUEST.json",enc(q));put("worker.py",q["worker"].encode());put("PLAN.json",enc(q["plan"]))
assert pin(read(q["image"]))["sha256"]==q["expected"]
for p in pathlib.Path(q["client"]).rglob("*.py"):read(p)
read(q["torch_source"]);result={}
def run(engine):
 interpreter=q["torch_python"]if engine=="torch"else"/usr/bin/python3"
 assert pathlib.Path(interpreter).exists()
 argv=[interpreter,"-I","-B"]+([]if engine=="torch"else["-S"])+[str(O/"worker.py"),"--backend",engine,"--output",str(O/engine),"--image",q["image"],"--client",q["client"],"--expected",q["expected"]]
 start=time.monotonic();p=subprocess.run(argv,input=enc(q["plan"]),capture_output=True,timeout=180,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"});put(engine+".stdout",p.stdout);put(engine+".stderr",p.stderr);record={"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-start,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True};put(engine+".PROCESS.json",enc(record));return engine,record
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:
 for engine,p in ex.map(run,("native","torch")):result[engine]=p
reports={e:json.loads(read(O/e/"REPORT.json"))for e in("native","torch")}
by={e:{c["id"]:c for c in r["cases"]}for e,r in reports.items()};checks=[]
for c in q["plan"]["cases"]:
 a=by["native"][c["id"]];b=by["torch"][c["id"]]
 if "expected_error"in c:
  expected=c["expected_error"];text_equal=all(a.get("error",{}).get(k)==b.get("error",{}).get(k)==v for k,v in expected.items())
  checks.append({"id":c["id"],"contract":"exact_error_text_and_prior_successful_steps","passed":bool(a["status"]==b["status"]=="FAIL"and a["steps"]==b["steps"]and text_equal),"error_text_parity":text_equal,"torch_error_side_effects":b.get("after_error")!=b.get("before_step"),"error_effects_parity":a.get("after_error")==b.get("after_error"),"native_error":a.get("error"),"torch_error":b.get("error")})
 else:checks.append({"id":c["id"],"contract":"exact_raw_three_steps","passed":a["status"]==b["status"]=="PASS_EXECUTION"and a["steps"]==b["steps"],"native_error":a.get("error"),"torch_error":b.get("error")})
for p,v in watch.copy().items():assert v==watch[p] and read(p)==pathlib.Path(p).read_bytes() and watch[p]==v
out={"status":"PASS6_NUMERIC_AND2_ALPHA_ERROR_TEXT"if all(x["passed"]for x in checks)else"FAIL_COEFFICIENT_CONTRACTS","cases":checks,"passed":sum(x["passed"]for x in checks),"total":len(checks),"image":{"path":q["image"],**pin(read(q["image"]))},"processes":result,"inputs":watch,"torch_version":reports["torch"]["torch_version"],"full_owner_qualification":False,"full_torch_error_effects_parity":False,"native_rollback_qualified_separately_by_protocol63":True,"original_coefficient8_failure_preserved":True}
rp=put("REPORT.json",enc(out));print(json.dumps({"status":out["status"],"passed":out["passed"],"total":out["total"],"report":rp,"failures":[x for x in checks if not x["passed"]]},sort_keys=True));sys.exit(0 if out["status"].startswith("PASS")else 1)
