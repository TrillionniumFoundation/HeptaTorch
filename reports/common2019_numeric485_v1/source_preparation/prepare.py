"""Prepare original numeric485 with explicit current-source admission only."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 assert expected is None or sha(b)==expected,str(p)
 return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin)
base=Path("/data/heptatorch-1b03-numeric485-original-src-v1")
root=Path("/data/heptatorch-1b03-numeric485-current2019-src-v1")
assert not root.exists();root.mkdir();(root/"prepare.py").write_text(sys.argv[1])
authority=payload["recovery"];dump(root/"recovery-authority.json",authority)
assert authority["status"]["state"]=="succeeded" and authority["status"]["exit_code"]==0 and authority["status"]["output_complete"]
assert authority["streams"]["stdout"]["eof"] and authority["streams"]["stderr"]["eof"] and not authority["streams"]["stderr"]["text"]
manifest_raw=read(base/"staging.json","d84b34ae34605de10958c6d10fb3a2cdca1ea7d06bbc39241a1b44a3d5a1e834")
manifest=json.loads(manifest_raw);assert manifest["status"]=="PASS_NUMERIC485_IMMUTABLE_SOURCE_RECOVERY_NOT_RUNTIME" and manifest["source_files"]==493
repo=root/"repository";repo.mkdir()
files={}
for name,row in manifest["files"].items():
 p=base/"repository"/name;b=read(p,row["sha256"]);assert pin(p)=={k:row[k]for k in("bytes","sha256","mode")}
 q=repo/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(row["mode"]);files[name]=pin(q)
helper=repo/"tests/common2019_numeric485_v1/source_binding.py";helper.parent.mkdir()
helper.write_text(payload["source_binding"]);helper.chmod(0o644);ast.parse(read(helper));files[helper.relative_to(repo).as_posix()]=pin(helper)
p=repo/"tests/numeric_predicates/run.py";before=read(p)
changes=[
("actual complete2019 source and full textual inversion",
 "    current=inputs.bind(repository/'tools/current_runtime/source/runtime.hepta')\n",
 "    actual_current=inputs.bind(build/'runtime.hepta',built['source_sha256'])\n"
 "    current_inverse=module(repository/'tests/common2019_numeric485_v1/source_binding.py',\n"
 "        'numeric485_actual2019_source_relation',inputs.bind)\n"
 "    current,current_source_inverse=current_inverse.restore(actual_current,inputs.bind)\n"
 "    require(current_source_inverse['source_sha256']==built['source_sha256'],\n"
 "        'original numerical predicates execute only on the admitted actual2019 image')\n"),
("historical800 inverse identity is not current executable identity",
 "combined_proof['source_sha256']==built['source_sha256']",
 "combined_proof['source_sha256']==current_source_inverse['restored_source_sha256']")]
after=before;history=[]
for label,old,new in changes:
 old,new=old.encode(),new.encode();assert after.count(old)==1,label
 after=after.replace(old,new,1);history.append(dict(label=label,before_hex=old.hex(),after_hex=new.hex()))
inverse=after
for r in reversed(history):
 old,new=bytes.fromhex(r["before_hex"]),bytes.fromhex(r["after_hex"]);assert inverse.count(new)==1
 inverse=inverse.replace(new,old,1)
assert inverse==before
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
old_defs,new_defs=defs(before),defs(after)
assert set(old_defs)==set(new_defs) and [n for n in old_defs if old_defs[n]!=new_defs[n]]==["profile"]
(root/"original-run.py").write_bytes(before);p.write_bytes(after);files["tests/numeric_predicates/run.py"]=pin(p)
spec=importlib.util.spec_from_file_location("prepared_numeric485_source_binding",helper);m=importlib.util.module_from_spec(spec);exec(compile(read(helper),str(helper),"exec",dont_inherit=True,optimize=0),m.__dict__)
actual=read(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"),"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
restored,proof=m.restore(actual,read);assert sha(restored)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
dump(root/"source-proof.json",proof)
for name,row in manifest["files"].items():assert pin(base/"repository"/name)=={k:row[k]for k in("bytes","sha256","mode")}
for name,row in files.items():assert pin(repo/name)==row
assert len(files)==494
dump(root/"derivation.json",dict(status="PREPARED_NUMERIC485_COMMON2019_NOT_RUN",original_commit=manifest["git_commit"],original_stage=pin(base/"staging.json"),original_stage_unchanged=True,files=files,source_files=len(files),edits=history,original_run=pin(root/"original-run.py"),adapted_run=pin(p),whole_original_run_inverse_exact=True,changed_definition="profile",unchanged_definitions={n:sha(v)for n,v in old_defs.items()if n!="profile"},original_cases_unchanged=True,original_reference_unchanged=True,original_numerical_Owner_resource_predicates_unchanged=True,source_relation=pin(root/"source-proof.json"),native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False))
print(json.dumps(dict(status="PREPARED_NUMERIC485_COMMON2019_NOT_RUN",source_files=len(files),derivation=pin(root/"derivation.json"),source_proof=pin(root/"source-proof.json")),sort_keys=True))
