from pathlib import Path
import hashlib,json,subprocess,sys
out=Path("/run/heptatorch-root-public12-complete-review-v1");cfg=json.loads((out/"remote-files.json").read_text());root=Path(cfg["root"])
for row in cfg["files"]:
 p=root/row["path"];a=p.lstat();assert p.is_file() and not p.is_symlink() and a.st_nlink==1
 b=p.read_bytes();assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob"]
 assert p.lstat()==a
check=dict(status="PASS_ALL240_LOCAL_FILES_EQUAL_COMPLETE_REMOTE_GIT_BYTES",files=len(cfg["files"]),bytes=sum(x["bytes"] for x in cfg["files"]))
(out/"complete-local-vs-remote.json").write_text(json.dumps(check,sort_keys=True,indent=2)+"\n")
print(json.dumps(check),flush=True)
argv=[sys.executable,"-I","-S","-B",str(root/"tests/ce_adam_adamw_public3595_e2e_v1/recover_public.py"),"--bundle",str(root/"reports/ce_adam_adamw_public3595_e2e_v1/actual-public12-v1"),"--manifest-sha256","38fe5d46c6d6cdf4bd4fa3e3d9a77b9d5743af8d5d29971f873a2c2ed3db0c2b","--output",str(out/"replayed")]
r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
(out/"replay.stdout").write_bytes(r.stdout);(out/"replay.stderr").write_bytes(r.stderr)
record=dict(argv=argv,exit_code=r.returncode,stdout=dict(bytes=len(r.stdout),sha256=hashlib.sha256(r.stdout).hexdigest()),stderr=dict(bytes=len(r.stderr),sha256=hashlib.sha256(r.stderr).hexdigest()))
(out/"process.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
print(json.dumps(record),flush=True);print(r.stdout.decode(),end="");print(r.stderr.decode(),end="",file=sys.stderr)
raise SystemExit(r.returncode)
