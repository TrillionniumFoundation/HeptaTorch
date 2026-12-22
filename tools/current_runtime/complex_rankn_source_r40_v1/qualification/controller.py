import sys,os,json,hashlib,subprocess,time
from pathlib import Path
q=json.load(sys.stdin);base=Path(q["base"]);pkg=base/"package";out=base/"public-entry-qualification-v2"
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {"bytes":len(b),"sha256":sha(b)}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(p)
need(not out.exists(),"absent output");out.mkdir()
put(out/"controller.py",q["script"].encode());put(out/"request.json",(json.dumps(q,sort_keys=True,indent=2)+"\n").encode())
indexraw=(base/"INDEX.json").read_bytes();need(sha(indexraw)==q["index_sha256"],"publication index")
index=json.loads(indexraw);before={}
for n,p in index["files"].items():need(pin(pkg/n)==p,"fixed member");before[n]=p
runs=[]
def run(label,args,timeout=600):
 t=time.monotonic();r=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
 a=put(out/(label+".stdout"),r.stdout);b=put(out/(label+".stderr"),r.stderr)
 rec={"label":label,"argv":args,"exit_code":r.returncode,"elapsed_seconds":time.monotonic()-t,"stdout":a,"stderr":b};runs.append(rec)
 put(out/(label+".terminal.json"),(json.dumps(rec,sort_keys=True,indent=2)+"\n").encode())
 need(r.returncode==0 and not r.stderr,"phase "+label)
 return r
py="/usr/bin/python3"
run("restore-source",[py,"-I","-S","-B",str(pkg/"restore.py"),"--output",str(out/"source"),"--inputs-sha256",q["source_sha256"]])
contract=json.loads((pkg/"SOURCE_CONTRACT.json").read_bytes())
need(len(contract["target"])==58,"complete target")
for n,p in contract["target"].items():need(pin(out/"source"/n)==p,"restored bytes")
run("build",[py,"-I","-S","-B",str(out/"source/tools/current_runtime/build.py"),"--manifest",str(out/"source/tools/current_runtime/source/manifest.json"),"--source-root",str(out/"source/tools/current_runtime/source"),"--output",str(out/"build"),"--compiler",q["compiler"],"--linker",q["linker"]])
need(pin(out/"build/heptatorch")==q["image"],"fresh public build exact image")
run("restore-evidence",[py,"-I","-S","-B",str(pkg/"restore_evidence.py"),"--output",str(out/"records"),"--inputs-sha256",q["evidence_sha256"]])
e=json.loads((out/"records/MANIFEST.json").read_bytes());need(len(e["members"])==13640,"complete original records")
for n,p in e["members"].items():need(pin(out/"records"/n)==p,"whole recovered original record")
for n,p in before.items():need(pin(pkg/n)==p,"fixed public bytes after")
report={"schema":"heptatorch.complex-rankn.public-entry-qualification.r40.v1","status":"PASS_RESTORED_COMPLETE_SOURCE_COLD_BUILD_AND_RECORDS","index_sha256":q["index_sha256"],"restored_source_and_helpers":58,"native_build":pin(out/"build/build.json"),"image":pin(out/"build/heptatorch"),"complete_original_records":13640,"source_bytes_equal":True,"image_bytes_equal_to_qualified_image":True,"all_original_record_bytes_equal":True,"all_public_inputs_unchanged":True,"runs":runs,"whole_pytorch_rewrite_complete":False}
pr=put(out/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({"status":report["status"],"report":{"path":str(out/"report.json"),**pr},"image":report["image"],"source_files":58,"records":13640},sort_keys=True))
