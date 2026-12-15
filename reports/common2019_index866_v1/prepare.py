"""Stage original index_select866 with exact current2019 source admission and official reference support."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
original=Path("/home/qian-qi/heptatorch-1b03-index866-original-src-v1")
root=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v1");assert not root.exists();root.mkdir()
repo=root/"repository";repo.mkdir()
payload=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return raw
def pin(p):raw=read(p);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
stage=json.loads(read(original/"staging.json"))
assert stage["status"]=="PASS_INDEX866_IMMUTABLE_SOURCE_RECOVERY_NOT_RUNTIME"and stage["source_files"]==498 and stage["shared_index_unchanged"]and stage["base_files_unchanged"]
files={}
for name,row in stage["files"].items():
 p=original/"repository"/name;b=read(p);assert pin(p)=={k:row[k]for k in("bytes","mode","sha256")}
 q=repo/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(row["mode"]);files[name]=pin(q)
helper=payload["helper"].replace("__NUMERIC_HELPER_SHA__",files["tests/common2019_numeric485_v1/source_binding.py"]["sha256"])
assert "__NUMERIC_HELPER_SHA__"not in helper
hp=repo/"tests/common2019_index866_v1/source_binding.py";hp.parent.mkdir();hp.write_text(helper);ast.parse(helper);files[str(hp.relative_to(repo))]=pin(hp)
path=repo/"tests/typed_index_select/run.py";before=read(path)
old="    source=inputs.bind(repository/'tools/current_runtime/source/runtime.hepta')\n"
new=("    actual_source=inputs.bind(build/'runtime.hepta', '"+payload["source_sha"]+"')\n"
     "    require(sha(actual_source)==built['source_sha256'], 'exact executing current2019 source')\n"
     "    relation=module(repository/'tests/common2019_index866_v1/source_binding.py', 'index866_actual2019_source_relation', inputs.bind)\n"
     "    source,current_relation=relation.restore(actual_source,inputs.bind)\n")
edits=[("actual source and complete original index core inverse",old,new),
 ("historical800 proof retains its historical identity","proof['source_sha256']==built['source_sha256']","proof['source_sha256']==sha(source)")]
after=before
for label,a,b in edits:assert after.count(a.encode())==1;after=after.replace(a.encode(),b.encode(),1)
inverse=after
for label,a,b in reversed(edits):assert inverse.count(b.encode())==1;inverse=inverse.replace(b.encode(),a.encode(),1)
assert inverse==before
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
one,two=defs(before),defs(after);assert set(one)==set(two)and[n for n in one if one[n]!=two[n]]==["profile"]
(root/"original-run.py").write_bytes(before);path.write_bytes(after);files["tests/typed_index_select/run.py"]=pin(path)
copied={}
for destination,source,size,wanted in payload["copies"]:
 p=Path(source);b=read(p);assert len(b)==size and sha(b)==wanted
 q=repo/destination;assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(0o644)
 files[destination]=pin(q);copied[destination]=dict(source=str(p),original=pin(p),copied=pin(q))
spec=importlib.util.spec_from_file_location("index866_fixed_actual2019_relation",hp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def bind(p,wanted=None):
 b=read(p);assert wanted is None or sha(b)==wanted,str(p);return b
actual=read(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"))
restored,proof=m.restore(actual,bind);dump(root/"source-proof.json",proof)
report=dict(status="PREPARED_COMPLETE_INDEX866_SOURCE_NOT_RUN",source_files=len(files),files=files,
 original_stage=pin(original/"staging.json"),original_commit=stage["git_commit"],
 helper=pin(hp),source_proof=pin(root/"source-proof.json"),
 runner_adaptation=dict(before=pin(root/"original-run.py"),after=pin(path),
  edits=[dict(purpose=l,before=a,after=b)for l,a,b in edits],whole_original_runner_inverse=True,
  changed_definition="profile",all_original_main_and_qualify_bodies_unchanged=True),
 actual_reference_copies=copied,original866_cases_and78_controls_unchanged=True,
 current_protocol_success_not_assumed=True,numerical_expectations_modified=False,
 native_executed=False,Torch_executed=False,installed_snapshot_pending=True)
for name,row in files.items():assert pin(repo/name)==row
for name,row in stage["files"].items():assert pin(original/"repository"/name)=={k:row[k]for k in("bytes","mode","sha256")}
dump(root/"derivation.json",report);(root/"prepare.py").write_text(sys.argv[1]);dump(root/"prepare-inputs.json",payload)
print(json.dumps(dict(status=report["status"],source_files=len(files),source_proof=pin(root/"source-proof.json"),derivation=pin(root/"derivation.json")),sort_keys=True))
