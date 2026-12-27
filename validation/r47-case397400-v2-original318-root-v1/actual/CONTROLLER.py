import pathlib,json,sys,hashlib,subprocess,time,resource
q=json.loads(sys.argv[1]);root=pathlib.Path(q["package"])
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
for f in q["files"]:
 p=root/f["path"];assert p.is_file() and not p.is_symlink();assert pin(p.read_bytes())=={k:f[k] for k in ("bytes","sha256")}
out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
(out/"REQUEST.json").write_text(json.dumps(q,sort_keys=True,indent=2)+"\n");(out/"CONTROLLER.py").write_text(sys.orig_argv[-2])
def limit():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
t=time.monotonic();p=subprocess.run([sys.executable,"-I","-S","-B",str(root/"VERIFY.py")],capture_output=True,timeout=120,preexec_fn=limit)
(out/"stdout.log").write_bytes(p.stdout);(out/"stderr.log").write_bytes(p.stderr)
r={"exit_code":p.returncode,"elapsed_seconds":time.monotonic()-t,"timeout_seconds":120,"address_space_limit_bytes":2147483648,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"full_18_inputs_verified":True,"native_execution":False}
(out/"ACTUAL.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n");assert p.returncode==0 and p.stderr==b"";r["result"]=json.loads(p.stdout)
r["artifacts"]={x.name:{"path":str(x),**pin(x.read_bytes())}for x in sorted(out.iterdir())};print(json.dumps(r))
