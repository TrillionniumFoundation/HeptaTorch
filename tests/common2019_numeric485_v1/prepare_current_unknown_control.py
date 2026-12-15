"""Derive the current unknown-opcode control; preserve every original numerical assertion."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
base=Path("/data/heptatorch-1b03-numeric485-current2019-src-v1")
root=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-src-v2")
assert not root.exists();root.mkdir();repo=root/"repository";repo.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert expected is None or sha(b)==expected,str(p)
 return b
def pin(p):b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
old_raw=read(base/"derivation.json","f9fb49a81dedcd482aced2e0860fd0e63bfe5d5c1738e3001e953b15b874e6f7");old=json.loads(old_raw)
assert old["status"]=="PREPARED_NUMERIC485_COMMON2019_NOT_RUN" and old["source_files"]==494
failed_path=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-run-v2/numeric485/report.json")
failed_raw=read(failed_path);failed=json.loads(failed_raw)
assert failed["status"]=="FAIL" and failed["failures"]==["packet-controls"] and failed.get("error")is None
assert failed["cases"]==485 and len(failed["results"])==496 and failed["Torch_executed"] and failed["native_executed"] and failed["all_inputs_unchanged"]
assert all(r["status"]=="PASS" for r in failed["results"]if r["name"]!="packet-controls")
bad=next(r for r in failed["results"]if r["name"]=="packet-controls")
assert bad["error"]["message"]=="closed dispatch rejects next opcode"
files={}
for name,row in old["files"].items():
 p=base/"repository"/name;b=read(p,row["sha256"]);assert pin(p)==row
 q=repo/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(row["mode"]);files[name]=pin(q)
for name in("original-run.py","source-proof.json"):
 b=read(base/name);(root/name).write_bytes(b);(root/name).chmod(stat.S_IMODE((base/name).stat().st_mode))
p=repo/"tests/numeric_predicates/native.py";before=read(p)
a=b"status,_,_,_=n.issue(n.wire.packet([(125,source)]));n.check('closed dispatch rejects next opcode',status,4);controls+=1"
b=b"status,_,_,_=n.issue(n.wire.packet([(65535,source)]));n.check('current dispatcher rejects unassigned opcode',status,4);controls+=1"
assert before.count(a)==1;after=before.replace(a,b,1);assert after.count(b)==1 and after.replace(b,a,1)==before
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
x,y=defs(before),defs(after);assert set(x)==set(y) and [n for n in x if x[n]!=y[n]]==["packet_controls"]
(root/"original-native.py").write_bytes(before);p.write_bytes(after);files["tests/numeric_predicates/native.py"]=pin(p)
helper=repo/"tests/common2019_numeric485_v1/source_binding.py"
spec=importlib.util.spec_from_file_location("numeric485_control_successor_source",helper);m=importlib.util.module_from_spec(spec);exec(compile(read(helper),str(helper),"exec",dont_inherit=True,optimize=0),m.__dict__)
actual=read(Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta"),"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
restored,proof=m.restore(actual,read)
assert proof==json.loads(read(root/"source-proof.json")) and sha(restored)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
new=dict(old);new["files"]=files
new["protocol_control_adaptation"]=dict(original_native=pin(root/"original-native.py"),adapted_native=pin(p),before_hex=a.hex(),after_hex=b.hex(),whole_original_native_inverse_exact=True,changed_definition="packet_controls",unchanged_definitions={n:sha(v)for n,v in x.items()if n!="packet_controls"},old_opcode=125,current_unassigned_opcode=65535,expected_error_status_unchanged=4,packet_control_count_unchanged=56,all_original_numerical_inputs_and_expectations_unchanged=True,all_Owner_and_resource_predicates_unchanged=True,original_failure=dict(path=str(failed_path),bytes=len(failed_raw),sha256=sha(failed_raw)),original_failure_preserved=True,native_success_not_inferred=True)
new["previous_stage"]=pin(base/"derivation.json")
new["original_cases_unchanged"]=True;new["original_reference_unchanged"]=True
dump(root/"derivation.json",new);(root/"prepare.py").write_text(sys.argv[1])
for name,row in old["files"].items():assert pin(base/"repository"/name)==row
assert read(failed_path)==failed_raw and read(base/"derivation.json")==old_raw
for name,row in files.items():assert pin(repo/name)==row
print(json.dumps(dict(status="PREPARED_CURRENT_UNKNOWN_CONTROL_WITH_ALL_ORIGINAL485_EXPECTATIONS",source_files=len(files),derivation=pin(root/"derivation.json"),old_failure=pin(failed_path),whole_original_native_inverse_exact=True,native_executed=False),sort_keys=True))
