import hashlib,json,os,sys,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);assert not O.exists();O.mkdir(mode=0o700);os.umask(0o077)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o600);assert p.read_bytes()==b
 return{"path":str(p),"bytes":len(b),"sha256":sha(b)}
P=Path(q["package"]);repo=P.parents[2];raw=(P/"INPUTS.json").read_bytes();assert sha(raw)==q["inputs_sha256"];contract=json.loads(raw)
sup=repo/contract["supervisor_helper"];sraw=sup.read_bytes();assert len(sraw)==29904 and sha(sraw)=="6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39";m=types.ModuleType("fixed_guard_supervisor");m.__file__=str(sup);exec(compile(sraw,str(sup),"exec"),m.__dict__)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def state(p):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents));a={k:str(getattr(p.stat(),k))for k in F};b=p.read_bytes();assert a=={k:str(getattr(p.stat(),k))for k in F};return{"bytes":len(b),"sha256":sha(b),"physical":a}
watched={str(repo/rel):state(repo/rel)for rel in contract["resources"]};watched[str(P/"INPUTS.json")]=state(P/"INPUTS.json")
for item in list(q["products"]["products"].values())+[q["products"]["cold_report"]]:
 actual=state(item["path"]);assert {k:actual[k]for k in("bytes","sha256")}=={k:item[k]for k in("bytes","sha256")};watched[item["path"]]=actual
descriptor=put(O/"products.json",js(q["products"]));badcold=json.loads(Path(q["products"]["cold_report"]["path"]).read_bytes());badcold["products"]["cold1"]["build"]["sha256"]="0"*64
badrow=put(O/"mismatched-cold-report.json",js(badcold));badspec=json.loads(json.dumps(q["products"]));badspec["cold_report"]=badrow;bad_descriptor=put(O/"mismatched-products.json",js(badspec))
base=[sys.executable,"-I","-S","-B",str(P/"run.py"),"--products",descriptor["path"],"--products-sha256",descriptor["sha256"],"--inputs-sha256",q["inputs_sha256"]]
(O/"denied").mkdir();existing=O/"existing-output";existing.mkdir();cases=[("optimized","use isolated -I -S -B without -O"),("wrong-input-index","explicit public INPUTS SHA"),("wrong-products-index","explicit products input SHA"),("existing-output","fresh absolute output required"),("cold-report-build-mismatch","exact build and fourteen capacities")];results=[]
for name,marker in cases:
 target=existing if name=="existing-output"else O/"denied"/name;argv=base+["--output",str(target)]
 if name=="optimized":argv=argv[:4]+["-O"]+argv[4:]
 if name=="wrong-input-index":argv[argv.index("--inputs-sha256")+1]="0"*64
 if name=="wrong-products-index":argv[argv.index("--products-sha256")+1]="0"*64
 if name=="cold-report-build-mismatch":argv[argv.index("--products")+1]=bad_descriptor["path"];argv[argv.index("--products-sha256")+1]=bad_descriptor["sha256"]
 D=O/"cases"/name;D.mkdir(parents=True);put(D/"request.json",js({"argv":argv,"timeout_seconds":60,"automatic_retry":False}))
 with(D/"stdout").open("xb")as out,(D/"stderr").open("xb")as err:receipt=m.supervise(argv,out,err,60)
 put(D/"terminal.json",js(receipt));stdout=(D/"stdout").read_bytes();stderr=(D/"stderr").read_bytes()
 assert receipt["status"]=="FAIL"and receipt.get("error")=="program exited nonzero"and receipt["supervisor_exit_code"]==0 and receipt["supervisor_reaped"]is True and receipt["receipt_pipe_eof"]is True and receipt["exit_code"]==1 and receipt["cleanup_complete"]is True and receipt["all_owned_children_reaped"]is True and receipt["remaining"]==[]and not receipt["timed_out"]
 assert stdout==b""and marker.encode()in stderr
 if name=="existing-output":assert list(target.iterdir())==[]
 else:assert not target.exists()
 results.append({"name":name,"marker":marker,"exit_code":1,"native_executed":False,"output_not_created_or_original_empty_directory_preserved":True,"receipt":receipt,"stdout":state(D/"stdout"),"stderr":state(D/"stderr")})
for path,row in watched.items():assert state(path)==row
report={"status":"PASS_FIVE_PUBLIC_ENTRY_PREFLIGHT_REFUSALS","cases":results,"all_input_bytes_and_nine_fields_unchanged":True,"products":descriptor,"original_numerical_populations_not_executed":True};rp=put(O/"report.json",js(report));put(O/"controller.py",q["source"].encode());put(O/"input.json",js(q));print(json.dumps({"status":report["status"],"report":rp,"products":descriptor},sort_keys=True),flush=True)
