import ast,hashlib,json
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53240657605-original-v1")
C=Path("/dev/shm/heptatorch-ci53240657605-original-recovery-v1/complete-stream-v2")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return pin(b)
old=(R/"READ_COMPLETE_SUCCESSFUL_STAGES.v1.py").read_bytes();assert pin(old)["git_blob_sha"]=="199c86e59f5860a2e29c800298830048fefbae67"
entry=(C/"source/ENTRY.py").read_bytes();man=json.loads((R/"basis/CHECKOUT_INPUTS.json").read_bytes());existing=json.loads((R/"basis/EXISTING_INPUTS.json").read_bytes())
wanted=next(r for r in man["files"]if r["path"]==existing["roles"]["new_entry"])
assert all(pin(entry)[k]==wanted[k]for k in("bytes","sha256","git_blob_sha"))
assert '"source_bytes": sum(r["bytes"] for r in p["files"].values())'in entry.decode()
profile=json.loads((C/"source/package/PROFILE.json").read_bytes());report=json.loads((C/"source/SOURCE_CHECK_REPORT.json").read_bytes())
assert report["original_check"]["source_bytes"]==sum(v["bytes"]for v in profile["files"].values())==33833182
assert report["original_check"]["source_files"]==len(profile["files"])==110
edits=[
 {'before':'OUT=BASE/"complete-readonly-admission-v1"','after':'OUT=BASE/"complete-readonly-admission-v2"'},
 {'before':'original_check["source_bytes"]==new.SOURCE["bytes"]and original_check["all_inputs_unchanged"]is True',
  'after':'original_check["source_bytes"]==sum(v["bytes"]for v in profile["files"].values())and original_check["source_files"]==len(profile["files"])==110 and original_check["all_inputs_unchanged"]is True'}]
new=old.decode()
for e in edits:assert new.count(e["before"])==1;new=new.replace(e["before"],e["after"])
back=new
for e in reversed(edits):assert back.count(e["after"])==1;back=back.replace(e["after"],e["before"])
assert back.encode()==old
compile(new,str(R/"READ_COMPLETE_SUCCESSFUL_STAGES.v2.py"),"exec",dont_inherit=True,optimize=0)
np=put(R/"READ_COMPLETE_SUCCESSFUL_STAGES.v2.py",new.encode())
relation={"schema":"heptatorch.original-source-bytes-field-scope-correction.v1","before":{"pin":pin(old),"text":old.decode()},"after":{"pin":np,"text":new},"edits":edits,"complete_inverse_equal":True,"fixed_original_ENTRY":{"pin":pin(entry),"text":entry.decode()},"original_field_scope":"sum of all110 PROFILE files; runtime remains independently fixed16107085 bytes","actual_original_field_value":33833182,"actual_original_source_files":110,"earlier_local_admission_v1_actual_failure_retained":True,"original_CI_run_status_not_changed":"success","all_other_algorithms_and_resource_limits_unchanged":True}
rp=put(R/"COMPLETE_ADMISSION_SOURCE_BYTES_CORRECTION.json",relation)
print(json.dumps({"status":"PASS_EXACT_ORIGINAL_FIELD_SCOPE_CORRECTION_ONLY","controller":np,"relation":rp},sort_keys=True))
