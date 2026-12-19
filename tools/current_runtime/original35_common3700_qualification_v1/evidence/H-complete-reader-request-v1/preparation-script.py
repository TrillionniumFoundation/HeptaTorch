#!/usr/bin/env python3
"""Preserve the complete original three-phase controller around the new file reader."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HERE = ROOT / "package/source"
basis = (ROOT / "basis-stage-v3.py").read_bytes()
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def enc(value): return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
assert pin(basis) == dict(bytes=8217, sha256="7eed8f7830e4e8b6ca2f8abaa3c8618c8bd31a2153c86cf6538544503820ae53")
old = basis.decode()
a = old.index('need(__debug__ and sys.flags.isolated')
b = old.index(' childenv=')
c = old.index(' admission_raw=read(root/"actual-profile/admission.json")')
d = old.index('except BaseException as error:')
new_prefix = '''need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original Python isolation")
q=json.load(sys.stdin);root=Path(q["root"])
need(str(root)=="/tmp/HeptaTorch-original35-common3700-qualification-H-v1" and root.parent.resolve(strict=True)==root.parent and not root.exists(),"new independent original qualification file-admission root")
os.umask(0o022);root.mkdir();source_repo=root/"repository";source_repo.mkdir()
report=dict(schema="heptatorch.original35.current3700.complete-qualification-controller.v1",status="PREPARING",source_and_files_only=True,source_members={},processes=[],native_executed=False,Torch_executed=False,process_memory_accessed=False,original_fourteen_field_qualification=False,original35_numerically_qualified=False)
def save():
 tmp=root/"report.json.tmp"
 tmp.write_bytes(enc(report));tmp.replace(root/"report.json")
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644)
 need(read(path,pin(raw))[0]==raw,"complete staged byte readback")
try:
 write(root/"exact-payload.json",enc(q));save()
 need(len(q["source"])==18,"complete frozen qualification source capsule")
 for name,row in q["source"].items():
  p=Path(name);need(not p.is_absolute() and p.as_posix()==name and ".." not in p.parts,"safe exact repository path")
  raw=row["content"].encode();need(pin(raw)==row["pin"],"complete frozen stage member")
  write(source_repo/p,raw);report["source_members"][name]=pin(raw)
 package=source_repo/"tools/current_runtime/original35_common3700_qualification_v1/source"
 lock_raw=read(package/"source-lock.json",q["source_lock"])[0]
 lock=json.loads(lock_raw)
 need(set(q["source"])=={"tools/current_runtime/original35_common3700_qualification_v1/source/"+n for n in set(lock["files"])|{"source-lock.json"}},"entire closed qualification source population")
 check_raw=read(package/"source_check.py",lock["files"]["source_check.py"])[0]
 checker=types.ModuleType("original35_current3700_complete_qualification_source")
 checker.__file__=str(package/"source_check.py")
 exec(compile(check_raw,checker.__file__,"exec",dont_inherit=True,optimize=0),checker.__dict__)
 saved_argv=sys.argv[:]
 try:
  sys.argv=[checker.__file__,"--expected-lock-sha256",q["source_lock"]["sha256"],"--output",str(root/"source-only-preflight")]
  checker.main()
 finally:sys.argv=saved_argv
 preflight_raw=read(root/"source-only-preflight/report.json")[0]
 preflight=json.loads(preflight_raw)
 need(preflight["status"]=="PASS_COMPLETE_ORIGINAL_QUALIFICATION_READER_SOURCE_ONLY" and len(preflight["all_sixteen_role_and_whole_source_refusals"])==16,"complete new source gate and all actual refusals")
 policy=json.loads(read(package/"policy.json",lock["files"]["policy.json"])[0])
 need(policy["output_root"]==str(root) and policy["candidate_repository"]==str(root/"qualification-admission/candidate-repository"),"all new output paths are explicit before any child")
 repo=Path(policy["profile_repository"])
 need(repo==Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository") and repo.resolve(strict=True)==repo,"complete original immutable profile repository")
 active_profile=repo/"tools/current_runtime/original35_common3700_profile_v3"
 callback=repo/"tools/current_runtime/original35_common3700_source_inverse_v1"
 observed=json.loads(read(package/"actual-profile.json",lock["files"]["actual-profile.json"])[0])
 paired=Path(observed["build_directory"]).parent;py=["/usr/bin/python3","-I","-S","-B"]
 need(pin(read(active_profile/"profile.py")[0])==policy["original_profile_script"]["pin"],"exact original active profile entry")
 need(pin(read(callback/"source-lock.json")[0])["sha256"]==policy["callback_lock_sha256"] and pin(read(callback/"source_inverse.py")[0])["sha256"]==policy["callback_sha256"],"complete original callback entry pins")
 report.update(source_repository=str(source_repo),original_profile_repository=str(repo),source_preflight=pin(preflight_raw),source_lock=pin(lock_raw))
 save()
 phases=[
  ("original-profile-source",py+[str(active_profile/"source_check.py"),"--expected-lock-sha256","fd91dd300f5af16bd5252e8c6101fb0e14a7b71fe197aeca0c59f5e567dc4913","--recorded-builds",str(paired),"--output",str(root/"original-profile-source")]),
  ("complete-callback-source",py+[str(callback/"source_check.py"),"--expected-lock-sha256",policy["callback_lock_sha256"],"--source",str(paired/"native-first/runtime.hepta"),"--output",str(root/"complete-callback-source")]),
  ("complete-qualification-admission",py+[str(package/"run.py"),"--expected-lock-sha256",q["source_lock"]["sha256"],"--output",str(root/"qualification-admission")])
 ]
'''
new_final = ''' admission_raw=read(root/"qualification-admission/report.json")[0]
 admission=json.loads(admission_raw)
 replay_raw=read(root/"qualification-admission/profile-replay/admission.json")[0]
 need(admission["status"]=="PASS_ORIGINAL_QUALIFICATION_READER_CURRENT3700_FILES_ONLY" and admission["per_build_original_physical_roles"]==[146,146] and admission["total_distinct_physical_roles"]==250,"complete original qualification reader actually returned twice")
 need(admission["complete_profile_replay_bytes_equal"] is True and admission["complete_profile_replay"]==pin(replay_raw) and pin(replay_raw)==policy["actual_admission"]["pin"],"the entire original full profile admission was independently replayed")
 need(admission["original35_numerically_qualified"] is False and admission["original_fourteen_field_qualification"] is False and admission["numerical_qualification_transferred"] is False and admission["original_build_json_created"] is False,"no replacement build or numerical qualification")
 for name,row in q["source"].items():need(read(source_repo/name,row["pin"])[0]==row["content"].encode(),"all frozen qualification producer bytes unchanged")
 report.update(status="PASS_COMPLETE_CURRENT3700_ORIGINAL_QUALIFICATION_FILES_ONLY",qualification=pin(admission_raw),complete_profile_replay=pin(replay_raw),all_18_source_members_unchanged=True,current_source=admission["source"],current_native=admission["native"],functions=3700,units=32,full_pytorch_rewrite_complete=False)
 save()
 print(json.dumps({k:report[k] for k in ("status","qualification","complete_profile_replay","current_source","current_native","original35_numerically_qualified")},sort_keys=True),flush=True)
'''
edits = [
    ("explicit standard module namespace only", "import hashlib,json,os,stat,subprocess,sys,time,traceback\n",
     "import hashlib,json,os,stat,subprocess,sys,time,traceback,types\n"),
    ("independent closed qualification capsule and original profile phase inputs", old[a:b], new_prefix),
    ("actual complete original qualification reports and whole-source reread", old[c:d], new_final),
    ("distinct failure identity with original traceback and exception propagation",
     'report.update(status="FAIL_COMPLETE_CURRENT3700_SOURCE_PROFILE_ONLY",',
     'report.update(status="FAIL_COMPLETE_CURRENT3700_ORIGINAL_QUALIFICATION_FILES_ONLY",'),
]
actual, records = basis, []
for label, before, after in edits:
    before, after = before.encode(), after.encode()
    assert actual.count(before) == 1, label
    offset = actual.index(before)
    records.append(dict(label=label,offset=offset,before=before.decode(),after=after.decode()))
    actual = actual[:offset]+after+actual[offset+len(before):]
inverse = actual
for row in reversed(records):
    offset, before, after = row["offset"],row["before"].encode(),row["after"].encode()
    assert inverse[offset:offset+len(after)] == after
    inverse = inverse[:offset]+before+inverse[offset+len(after):]
assert inverse == basis
frozen_loop = old[b:c].encode()
assert actual.count(frozen_loop) == 1
assert actual.count(b"timeout=1200") == 1 and actual.count(b"timeout_seconds=1200") == 2
assert actual.count(b"process.communicate(timeout=10)") == 1
assert actual.count(b"os.killpg(process.pid,15)") == 1 and actual.count(b"os.killpg(process.pid,9)") == 1
old_ast,new_ast = ast.parse(basis),ast.parse(actual)
for name in ("need","pin","enc","identity","read","save","write"):
    old_node=next(n for n in old_ast.body if isinstance(n,ast.FunctionDef) and n.name==name)
    new_node=next(n for n in new_ast.body if isinstance(n,ast.FunctionDef) and n.name==name)
    assert ast.dump(old_node,include_attributes=False)==ast.dump(new_node,include_attributes=False),name
files={p.name:p.read_bytes() for p in HERE.iterdir()}
payload=dict(root="/tmp/HeptaTorch-original35-common3700-qualification-H-v1",
    source={"tools/current_runtime/original35_common3700_qualification_v1/source/"+n:
            dict(content=r.decode(),pin=pin(r)) for n,r in sorted(files.items())},
    source_lock=pin(files["source-lock.json"]))
request=dict(host="desktop",executable="/usr/bin/python3",args=["-I","-S","-B","-c",actual.decode()],
    cwd="/tmp",stdin=enc(payload).decode(),timeout_seconds=3600,
    idempotency_key="heptatorch-original35-current3700-complete-qualification-files-H-v1")
assert len(request["stdin"].encode()) <= 1048576
output=ROOT/"controller-prepared-v1";output.mkdir(exist_ok=False)
proof=dict(schema="heptatorch.original35.current3700.qualification-controller-inverse.v1",
    original=pin(basis),derived=pin(actual),edits=records,whole_original_inverse=True,
    original_three_phase_supervision_bytes_unchanged=True,
    original_phase_loop=pin(frozen_loop),original_child_budget_seconds=1200,
    original_outer_budget_seconds=3600,original_failure_EOF_signal_group_cleanup_unchanged=True)
preflight=dict(schema="heptatorch.original35.current3700.qualification-controller-preflight.v1",
    status="PASS_COMPLETE_CONTROLLER_INVERSE_AND_SOURCE_BINDING_ONLY",whole_inverse=proof,
    package_sources={n:pin(r) for n,r in files.items()},source_lock=pin(files["source-lock.json"]),
    exact_payload=pin(enc(payload)),exact_request=pin(enc(request)),source_members=len(files),
    complete_original_helpers_AST_equal=True,original_three_phase_supervision_bytes_unchanged=True,
    actual_H_file_admission_performed=False,native_Torch_Owner_capture_executed=False,
    original35_numerically_qualified=False)
contents={"stage-and-read.py":actual,"basis-profile-stage-v3.py":basis,
    "stage-whole-inverse.json":enc(proof),"exact-payload.json":enc(payload),
    "exact-request.json":enc(request),"controller-preflight.json":enc(preflight)}
for name,raw in contents.items():
    (output/name).write_bytes(raw);(output/name).chmod(0o644)
    assert (output/name).read_bytes()==raw
print(json.dumps(dict(status=preflight["status"],stage=pin(actual),payload=pin(enc(payload)),
    request=pin(enc(request)),files=len(contents),whole_edits=len(edits),
    source_members=len(files),original_child_budget_seconds=1200,
    original_outer_budget_seconds=3600),sort_keys=True))
