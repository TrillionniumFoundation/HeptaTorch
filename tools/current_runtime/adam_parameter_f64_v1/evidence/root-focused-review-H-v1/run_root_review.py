import sys,json,hashlib,subprocess,stat,time
from pathlib import Path,PurePosixPath
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
base=Path("/tmp/HeptaTorch-root-adam-f64-focused-review-H-v1")
base.mkdir(mode=0o700,exist_ok=False); source=base/"source-package"; source.mkdir()
raw=sys.stdin.buffer.read(1048577); assert len(raw)<=1048576
(base/"complete-source-input.json").write_bytes(raw)
files=json.loads(raw)["files"]; seen=set()
for item in files:
    name=item["path"]; rel=PurePosixPath(name)
    assert name and str(rel)==name and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name and name not in seen
    seen.add(name); body=item["content"].encode()
    assert len(body)==item["bytes"] and hashlib.sha256(body).hexdigest()==item["sha256"]
    path=source/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(body); path.chmod(0o644)
argv=[sys.executable,"-I","-S","-B",str(source/"check_source.py"),"--output",str(base/"root-focused-source.json")]
(base/"request.json").write_text(json.dumps(dict(argv=argv,cwd=str(base),timeout_seconds=1200,files=len(files),source_input_sha256=hashlib.sha256(raw).hexdigest()),indent=2)+"\n")
t=time.monotonic(); p=subprocess.run(argv,cwd=base,env={"PATH":""},capture_output=True,timeout=1200)
(base/"stdout.bin").write_bytes(p.stdout); (base/"stderr.bin").write_bytes(p.stderr)
def pin(x): return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
report=dict(schema="heptatorch.root-adam-f64-focused-source-review.v1",exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
    stdout=pin(p.stdout),stderr=pin(p.stderr),files=len(files),elapsed_seconds=time.monotonic()-t)
out=base/"root-focused-source.json"
if out.exists(): report["focused_report"]=pin(out.read_bytes()); report["focused_status"]=json.loads(out.read_bytes())["status"]
(base/"controller.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True))
raise SystemExit(p.returncode)
