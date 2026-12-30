from pathlib import Path
import ast,hashlib,json,os,subprocess,sys
os.umask(0o022);q=json.load(sys.stdin);assert q.get("ready")is True,"unbound full-contract launch refused before outputs";root=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/current-r54-contract-check-v1");assert not root.exists();root.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,text in q["files"].items():
 b=text.encode();assert pin(b)==q["pins"][name];p=root/name;p.write_bytes(b);p.chmod(0o644)
 if name.endswith(".py"):ast.parse(b)
argv=[sys.executable,"-I","-S","-B",str(root/"run.py")]
r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800)
(root/"stdout").write_bytes(r.stdout);(root/"stderr").write_bytes(r.stderr)
(root/"process.json").write_text(json.dumps(dict(argv=argv,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True),sort_keys=True,indent=2)+"\n")
sys.stdout.buffer.write(r.stdout);sys.stdout.buffer.flush();sys.stderr.buffer.write(r.stderr);sys.stderr.buffer.flush();raise SystemExit(r.returncode)
