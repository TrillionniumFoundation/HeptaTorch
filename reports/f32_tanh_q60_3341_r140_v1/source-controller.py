import sys,json,hashlib,pathlib,os,time,subprocess,stat
q=json.load(sys.stdin);root=pathlib.Path(q["root"]);root.mkdir(parents=True,exist_ok=False);src=root/"source";src.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,raw):
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o600)
def emit(path,obj):save(path,(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode())
assert sys.orig_argv[-1]==q["controller_code"]
save(root/"controller.py",q["controller_code"].encode());emit(root/"request.json",q)
for item in q["package"]:
 raw=item["text"].encode();assert pin(raw)==item["pin"]
 assert pathlib.PurePosixPath(item["name"]).name==item["name"]
 save(src/item["name"],raw)
parent=pathlib.Path(q["parent"]["path"]);before=parent.read_bytes();assert pin(before)=={k:q["parent"][k] for k in ("bytes","sha256")}
argv=["/usr/bin/python3","-I","-S","-B",str(src/"compose.py"),"--parent",str(parent),"--output",str(root/"composed")]
started=time.monotonic();p=subprocess.Popen(argv,cwd=str(root),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
out,err=p.communicate(timeout=600);elapsed=time.monotonic()-started
save(root/"runner.stdout",out);save(root/"runner.stderr",err)
term=dict(schema="heptatorch.f32-tanh-q60-source-process.r140.v1",actual_argv=argv,actual_cwd=str(root),actual_pid=p.pid,actual_returncode=p.returncode,elapsed_seconds=elapsed,stdout={**pin(out),"path":str(root/"runner.stdout"),"eof":True},stderr={**pin(err),"path":str(root/"runner.stderr"),"eof":True})
emit(root/"terminal.json",term)
assert parent.read_bytes()==before
for item in q["package"]:assert (src/item["name"]).read_bytes()==item["text"].encode()
if p.returncode:
 print(json.dumps({"status":"FAILED_ACTUAL_SOURCE_GATE","terminal":term}),flush=True);sys.exit(p.returncode)
r=json.loads((root/"composed"/"report.json").read_bytes());assert r["status"]=="PASS_COMPLETE_SOURCE_ONLY" and r["all_inputs_unchanged"]
summary=dict(status="PASS_COMPLETE_SOURCE_STAGE_AND_GATE",root=str(root),source=r["source"],functions=r["functions"],changed=r["changed"],added=r["added"],report=pin((root/"composed"/"report.json").read_bytes()),inverse=pin((root/"composed"/"inverse.json").read_bytes()),terminal=term)
emit(root/"summary.json",summary);print(json.dumps(summary),flush=True)
