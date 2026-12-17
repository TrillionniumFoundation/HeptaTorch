import hashlib,importlib.util,inspect,json,sys
from pathlib import Path
root=Path("/data/heptatorch-native-typed-branch24-v1");source=root/"source";source.mkdir(parents=True,exist_ok=False)
payload=json.loads(sys.stdin.read())
for name,body in payload["files"].items():
 path=source/name;raw=body.encode();path.write_bytes(raw)
 if name.endswith(".py"):compile(raw,str(path),"exec")
manifest=(source/"source-manifest.json").read_bytes()
if hashlib.sha256(manifest).hexdigest()!="1728e85b1f392de564f4ec7f2487e0e7dba0e8af68d13e9d2b778a2e6354d6f8":raise ValueError("whole branch24 manifest")
path=source/"process.py";raw=path.read_bytes()
if len(raw)!=9586 or hashlib.sha256(raw).hexdigest()!="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523":raise ValueError("whole original process supervisor")
spec=importlib.util.spec_from_file_location("branch24_original_process",path);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
commands=[
 ("source",["/usr/bin/python3","-I","-S","-B",str(source/"preflight.py"),"--source-manifest-sha256","1728e85b1f392de564f4ec7f2487e0e7dba0e8af68d13e9d2b778a2e6354d6f8"],60),
 ("native",["/usr/bin/python3","-I","-S","-B",str(source/"native.py"),"--source-manifest-sha256","1728e85b1f392de564f4ec7f2487e0e7dba0e8af68d13e9d2b778a2e6354d6f8","--build","/data/heptatorch-root26f138-r46-clone-view2774-v11/paired-v1","--output",str(root/"native24")],1800)]
receipts=[]
for label,command,budget in commands:
 directory=root/("supervised-"+label);directory.mkdir()
 kwargs=dict(cwd=root,mirror_stderr=True)
 inspect.signature(process.execute).bind(command,directory,budget,**kwargs)
 (directory/"request-intent.json").write_text(json.dumps(dict(argv=command,cwd=str(root),timeout_seconds=budget),sort_keys=True,indent=2)+"\n")
 receipt=process.execute(command,directory,budget,**kwargs);receipts.append(dict(stage=label,receipt=receipt))
 print(json.dumps(dict(event="BRANCH24_ACTUAL_STAGE_TERMINAL",stage=label,receipt=receipt),sort_keys=True),flush=True)
 if receipt["exit_code"]!=0 or not receipt["stdout_EOF"] or not receipt["stderr_EOF"] or receipt["forced_cleanup"]:raise SystemExit(1)
(root/"run-report.json").write_text(json.dumps(dict(status="PASS_COMPLETE_NATIVE_BRANCH24_ACTUAL_SUPERVISION",receipts=receipts),sort_keys=True,indent=2)+"\n")
