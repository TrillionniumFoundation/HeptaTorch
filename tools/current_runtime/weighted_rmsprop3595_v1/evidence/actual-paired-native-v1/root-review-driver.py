import hashlib,importlib.util,json,os,subprocess,sys,tempfile
from pathlib import Path
root=Path("/run/heptatorch-root-weighted-rmsprop3595-v1")
r=subprocess.run([sys.executable,"-I","-S","-B",str(root/"review-native.py")],capture_output=True)
print(r.stdout.decode(),end="");print(r.stderr.decode(),file=sys.stderr,end="")
assert r.returncode==0 and not r.stderr
spec=importlib.util.spec_from_file_location("joint3595_read_controls",root/"native-source/compose.py")
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
with tempfile.TemporaryDirectory(prefix="single-link-controls-",dir=root) as td:
 p=Path(td)/"ordinary";a=Path(td)/"same-inode";p.write_bytes(b"complete source input\n")
 assert M.read(p)==b"complete source input\n"
 os.link(p,a);assert p.stat().st_nlink==a.stat().st_nlink==2
 rejected=[]
 for x in (p,a):
  try:M.read(x)
  except ValueError as e:assert str(e).startswith("ordinary single-link input: ");rejected.append(x.name)
  else:raise AssertionError("hard link was accepted")
 a.unlink();assert M.read(p)==b"complete source input\n" and p.stat().st_nlink==1
 result=dict(status="PASS_EXPLICIT_SINGLE_LINK_INPUT_PREDICATE",positive_reads=2,hard_link_paths_rejected=rejected,source_inputs_not_modified=True,composer_sha256=hashlib.sha256((root/"native-source/compose.py").read_bytes()).hexdigest())
 (root/"single-link-control.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(json.dumps(result,sort_keys=True))
