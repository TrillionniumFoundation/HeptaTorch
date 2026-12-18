import ast,hashlib,json,pathlib,subprocess,sys,time
C=json.loads(pathlib.Path("/tmp/heptatorch-joint3466-hydration-v1.json").read_text())
R=pathlib.Path(C["root"]);R.mkdir(exist_ok=False);repo=R/"repository";repo.mkdir()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for f in C["files"]:
 p=repo/f["path"];p.parent.mkdir(parents=True,exist_ok=True);raw=f["content"].encode()
 assert pin(raw)==f["pin"]
 with p.open("xb") as out:out.write(raw)
 assert p.read_bytes()==raw
 if p.suffix==".py":ast.parse(raw)
parent=pathlib.Path(C["parent"]);assert pin(parent.read_bytes())==dict(bytes=11188689,sha256="e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf")
logs=R/"process-v1";logs.mkdir()
argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/joint_training3466_v1/compose.py"),"--parent",str(parent),"--repository",str(repo),"--output",str(R/"source-v1")]
(logs/"request.json").write_text(json.dumps(dict(argv=argv,timeout_seconds=180),indent=2)+"\n")
start=time.monotonic()
r=subprocess.run(argv,capture_output=True,timeout=180)
(logs/"stdout.txt").write_bytes(r.stdout);(logs/"stderr.txt").write_bytes(r.stderr)
terminal=dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True,native_compilation_executed=False,Torch_executed=False)
(logs/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2)+"\n")
sys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);print(json.dumps(terminal),flush=True)
raise SystemExit(r.returncode)
