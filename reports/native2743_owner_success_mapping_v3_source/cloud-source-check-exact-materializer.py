import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path("/home/agent/heptatorch-native-r3-owner-mapping-v3")
out=root/"source-exact-v2";out.mkdir(exist_ok=False)
files=json.loads((root/"exact-source-payload.json").read_bytes())
for name,body in files.items():
 raw=body.encode("utf-8");(out/name).write_bytes(raw)
 if name.endswith(".py"):compile(raw,str(out/name),"exec")
manifest=json.loads((out/"source-manifest.json").read_bytes())
for name,pin in manifest["files"].items():
 raw=(out/name).read_bytes();assert len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"]
command=[sys.executable,"-I","-S","-B",str(out/"verify-source.py")]
r=subprocess.run(command,capture_output=True)
(root/"source-check-v2.stdout").write_bytes(r.stdout);(root/"source-check-v2.stderr").write_bytes(r.stderr)
report=dict(argv=command,exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=hashlib.sha256(r.stdout).hexdigest(),stderr_sha256=hashlib.sha256(r.stderr).hexdigest(),source_files=len(files))
(root/"source-check-v2.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
if r.returncode: print(r.stderr.decode())
raise SystemExit(r.returncode)
