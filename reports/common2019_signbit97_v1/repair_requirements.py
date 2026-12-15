"""Repair an omitted original strict-reference prerequisite in new immutable stages."""
import copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
payload=json.load(sys.stdin)
requirements=payload["requirements"].encode();blob="ca2a75b08583618df47b76febea18e00bf104e80"
assert hashlib.sha1(b"blob "+str(len(requirements)).encode()+b"\0"+requirements).hexdigest()==blob
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def pin(p):b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
for task,count,stage_sha in(
 ("signbit97",503,"aed35870c78c6b1fba5bf00fe9902cc456f4bec0910f1bb87143295e182ee272"),
 ("index866",501,"5648432617a6e87f7df4db669d918f09e7d670bb0ec4f8150683707d5169c39a")):
 old=Path("/home/qian-qi/heptatorch-1b03-"+task+"-current2019-src-v1")
 new=Path("/home/qian-qi/heptatorch-1b03-"+task+"-current2019-src-v2")
 new.mkdir(exist_ok=False);repo=new/"repository";repo.mkdir()
 stage_raw=read(old/"derivation.json");assert sha(stage_raw)==stage_sha
 stage=json.loads(stage_raw);assert stage["source_files"]==count
 before={}
 for name,row in stage["files"].items():
  source=old/"repository"/name;raw=read(source);assert pin(source)==row
  target=repo/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(row["mode"])
  assert pin(target)==row;before[name]=pin(source)
 for name in("original-run.py","source-proof.json","prepare.py","prepare-inputs.json"):
  raw=read(old/name);(new/name).write_bytes(raw);(new/name).chmod(stat.S_IMODE((old/name).stat().st_mode))
 missing="compatibility/pytorch-reference-requirements.txt"
 assert missing not in stage["files"]and not(old/"repository"/missing).exists()
 q=repo/missing;q.write_bytes(requirements);q.chmod(0o644);stage["files"][missing]=pin(q)
 path=repo/("tests/common2019_"+task+"_v1/source_binding.py")
 spec=importlib.util.spec_from_file_location(task+"_repaired_source_binding",path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 def bind(path,expected=None):
  b=read(Path(path));assert expected is None or sha(b)==expected;return b
 current=read(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"))
 _,proof=m.restore(current,bind);dump(new/"source-proof.json",proof);stage["source_proof"]=pin(new/"source-proof.json")
 stage["source_files"]=len(stage["files"])
 stage["missing_prerequisite_repair"]=dict(original_stage=pin(old/"derivation.json"),original_source_files=count,
  original_fixed_commit="3bc597535a2ae28accddfaa514e4490d0933196a",added_path=missing,git_blob_sha1=blob,
  added_file=pin(q),all_original_source_file_bytes_and_modes_preserved=True,
  original_reference_and_native_and_qualify_predicates_unchanged=True,previous_runtime_failure_retained=(task=="signbit97"))
 assert stage["source_files"]==count+1
 for name,row in stage["files"].items():assert pin(repo/name)==row
 for name,row in before.items():assert pin(old/"repository"/name)==row
 assert read(old/"derivation.json")==stage_raw
 dump(new/"derivation.json",stage);(new/"repair.py").write_text(sys.argv[1]);dump(new/"repair-inputs.json",payload)
 print(json.dumps(dict(task=task,status="PREPARED_ORIGINAL_REQUIREMENTS_REPAIR_NOT_RUNTIME",
  files=len(stage["files"]),derivation=pin(new/"derivation.json"),source_proof=pin(new/"source-proof.json"),
  prerequisite=pin(q),original_stage_unchanged=True),sort_keys=True),flush=True)
