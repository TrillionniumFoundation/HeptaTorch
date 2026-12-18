import hashlib,json,os,pathlib,runpy,sys
p=json.load(sys.stdin);root=pathlib.Path(p["root"])
f=json.loads(p["prior_unknown_fence_text"])
assert f["job_id"]=="1a2886f1816-774e-4cb8" and f["request_digest"]=="458635f983b473fc047147512e82a0246230452ea9153d82dd28a7651b7b6203"
assert f["future_original_launch_fenced"] is True and f["historical_execution_outcome"]=="unknown" and f["business_effects_reverted"] is False and f["original_request_must_not_be_replayed"] is True
oldroots=["/tmp/HeptaTorch-fma3395-full35-original33-source-v2","/tmp/HeptaTorch-fma3395-full35-original33-source-code-v2"]
assert all(not pathlib.Path(x).exists() and not pathlib.Path(x).is_symlink() for x in oldroots)
for proc in pathlib.Path("/proc").iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.geteuid():continue
  command=(proc/"cmdline").read_bytes()
 except (FileNotFoundError,ProcessLookupError):continue
 assert not any(x.encode() in command for x in oldroots),"current process references prior original identity"
root.mkdir(parents=True,exist_ok=False);os.umask(0o022)
for row in p["files"]:
 rel=pathlib.PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
 raw=row["content"].encode();assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
 dst=root/str(rel);dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 dst.chmod(0o644);assert dst.read_bytes()==raw

pkg=root/pathlib.PurePosixPath(p["script"]).parent
inv=json.loads((pkg/"source33-inverse-v3.json").read_bytes());original=(pkg/"basis-source33-controller-v1.py").read_bytes();derived=(pkg/"basis-source33-v3.py").read_bytes()
assert len(original)==inv["original"]["bytes"] and hashlib.sha256(original).hexdigest()==inv["original"]["sha256"]
assert len(derived)==inv["derived"]["bytes"] and hashlib.sha256(derived).hexdigest()==inv["derived"]["sha256"]
x=original.decode()
for edit in inv["edits"]:
 assert x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"])
assert x.encode()==derived
for edit in reversed(inv["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"])
assert x.encode()==original
import ast
for source in (original,derived):ast.parse(source)
new_inv=json.loads((pkg/"source33-I64-inverse.json").read_bytes());current=(pkg/"basis-source33-I64-v1.py").read_bytes()
assert len(derived)==new_inv["original"]["bytes"] and hashlib.sha256(derived).hexdigest()==new_inv["original"]["sha256"]
assert len(current)==new_inv["derived"]["bytes"] and hashlib.sha256(current).hexdigest()==new_inv["derived"]["sha256"]
x=derived.decode()
for edit in new_inv["edits"]:
 assert edit["count"]==1 and x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"],1)
assert x.encode()==current
for edit in reversed(new_inv["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"],1)
assert x.encode()==derived
ast.parse(current)
inv2=json.loads((pkg/"source33-tags-inverse.json").read_bytes());candidate=(root/p["script"]).read_bytes()
assert len(current)==inv2["original"]["bytes"] and hashlib.sha256(current).hexdigest()==inv2["original"]["sha256"]
assert len(candidate)==inv2["derived"]["bytes"] and hashlib.sha256(candidate).hexdigest()==inv2["derived"]["sha256"]
x=current.decode()
for edit in inv2["edits"]:
 assert edit["count"]==1 and x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"],1)
assert x.encode()==candidate
for edit in reversed(inv2["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"],1)
assert x.encode()==current
ast.parse(candidate)
runpy.run_path(str(root/p["script"]),run_name="__main__")
