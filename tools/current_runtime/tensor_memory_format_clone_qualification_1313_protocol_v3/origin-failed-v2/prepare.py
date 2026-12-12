#!/usr/bin/env python3
"""Create-only full source successor and actual source controls; no native or Torch."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
OLD=R/"tools/current_runtime/tensor_memory_format_clone_qualification_1313_v1"
N=B/"tensor-memory-format-clone1313-qualification-v1/native"
Q=R/"tools/current_runtime/tensor_memory_format_clone_qualification_1313_protocol_v2"
O=B/"tensor-memory-format-clone1313-protocol-source-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def fixed(p,h):
 p=Path(p);need(not p.is_symlink()and p.stat().st_nlink==1,"regular single-link source");raw=p.read_bytes();need(sha(raw)==h,"fixed complete bytes "+str(p));return raw
def dump(p,value):
 with p.open("x")as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def module(path,name,raw):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and "torch"not in sys.modules,"isolated source-only preparation")
started=time.monotonic()
old_raw=fixed(OLD/"source-contract.json","65ddf23a8b8e7a778e363fb2d928e508a20c3b9233382e0844abd85e969102bb");old=json.loads(old_raw)
need({str(p.relative_to(OLD))for p in OLD.rglob("*")if p.is_file()}==set(old["local_inputs"])|{"source-contract.json"},"entire original29 source census")
old_files={name:fixed(OLD/name,pin)for name,pin in old["local_inputs"].items()};old_files["source-contract.json"]=old_raw
drafts={
 "support.py":("clone1313-protocol-continuation-v2-support-final-draft.py","23d276b591eed3ba21bd93ed72c70c28110898babd5912b2cba4addae8c0ed72"),
 "read_record.py":("clone1313-protocol-continuation-v2-reader-draft.py","98da4360f50e1dd67091e1d716525e30f5e77f26d51fd4f4da388400333496b6"),
 "source_controls.py":("clone1313-protocol-continuation-v2-controls-draft.py","cdeeefc61a604423161fb8054e5a4b82988b78f178281f71e249c9a00b98149b")}
files={name:fixed(C/path,pin)for name,(path,pin)in drafts.items()}
producer=json.loads(fixed(C/"clone1313-protocol-continuation-v2-producer-draft.json","73b2c05e55a5bed1408c658af9efd0398aff888c3da0bd8b5d530628edadd2ac"));files["qualify.py"]=producer["text"].encode()
edits=[
 dict(before='for fmt in (4,0xffffffffffffffff):refused("invalid-format-"+str(fmt),[(143,root,fmt)],1)',after='for fmt in (4,0xffffffffffffffff):refused("invalid-format-"+str(fmt),[(143,root,fmt)],7)'),
 dict(before='refused("whole-request-rollback-after-valid-clone",[(143,root,0),(143,root,4)],1)',after='refused("whole-request-rollback-after-valid-clone",[(143,root,0),(143,root,4)],7)')]
gate=old_files["gate.py"]
for e in edits:
 a=e["before"].encode();b=e["after"].encode();need(gate.count(a)==1,"unique exact protocol edit");gate=gate.replace(a,b,1)
need(sha(gate)=="36787efbaff8a73d336e809003875e4ddf5c85a1562355dda70b76e1aff9bd1e","fixed corrected gate bytes");files["gate.py"]=gate
reader_old=old_files["read_record.py"].decode();reader=files["read_record.py"].decode()
reader_edits=[
 dict(before='"""Pure replay of every clone143 original frame and complete Owner with the exact native gate."""',after='"""Full original1190 replay, preserved historical failure, and actual ten-control continuation."""'),
 dict(before='exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m',after='exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,m.load_base()'),
 dict(before=reader_old[reader_old.index("def main(a):"):],after=reader[reader.index("def main(a):"):])]
framework={}
for name,changes in(("qualify.py",producer["edits"]),("read_record.py",reader_edits)):
 before=old_files[name];derived=before
 for e in changes:
  a=e["before"].encode();b=e["after"].encode();need(derived.count(a)==1,"unique complete framework forward");derived=derived.replace(a,b,1)
 need(derived==files[name],"whole explicit framework forward")
 restored=derived
 for e in reversed(changes):
  a=e["after"].encode();b=e["before"].encode();need(restored.count(a)==1,"unique complete framework inverse");restored=restored.replace(a,b,1)
 need(restored==before,"whole explicit framework inverse")
 framework[name]=dict(before_sha256=sha(before),after_sha256=sha(derived),edits=changes)
doc=dict(path=str(R/"tools/tensor_objects/PROTOCOL.md"),sha256="b4ca3270047c404a3ec01193093f60a025eb83ebcbebba2d05bbe52b70a4e757",invalid_argument_status=7)
fixed(Path(doc["path"]),doc["sha256"])
derivation=dict(schema="heptatorch.clone143-protocol-expectation-whole-inverse.v2",
 old_gate_sha256=sha(old_files["gate.py"]),new_gate_sha256=sha(gate),edits=edits,framework=framework,
 original_modules={n:sha(raw)for n,raw in old_files.items()},public_protocol=doc,
 public_protocol_entry="| 7 | Invalid argument or incompatible owned-state format |",
 original_failure_job="1a267b8c209-10ced-b40b",original_failure_remains_failed=True,original_1190_case_or_predicate_changes=False,
 original350_reference_refusals_unchanged=True,production_HIA_changed=False,budget_reset=False,
 scope="two expected-status literals only; new native protocol10; old1190 complete pure replay plus historical failed4frames")
files["derivation.json"]=(json.dumps(derivation,sort_keys=True,indent=2)+"\n").encode()
for name,raw in old_files.items():files["origin/"+name]=raw
files["README.md"]=b"""# Clone143 explicit protocol continuation

The original b40b job remains FAILED after all1190 reference cases completed.
Its first extra protocol request used invalid format4 and correctly returned7,
while the old observer expected1. The public version3 protocol independently
defines7 as Invalid argument. Only two protocol expected-status literals change.
All original350 reference refusals and all numeric/layout/Owner predicates stay
byte-identical. The new child executes only10 protocol controls; pure replay
consumes75 original complete children, the preserved failed4-frame child, and
the new protocol child. Both original and new authoritative outcomes are required.
The native cumulative budget remains10800 seconds including the old79.410s.
New protocol execution is bounded to900s; pure remains7200s. No cold build,
reference regeneration, old1190 native rerun or cross-image credit is claimed.
"""
for name,raw in files.items():
 if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
metadata_names=["failure.json","actual.jsonl","native-processes.json","source-proof.json","source-controls.json","source-input-manifest.json","original-reference-custody.json","oracle-provenance.json",
 "protocol-native/requests.frames.bin","protocol-native/responses.frames.bin","protocol-native/owner-events.jsonl","protocol-native/transport.json","protocol-native/native-terminal.json"]
metadata={}
for name in metadata_names:
 p=N/name;raw=p.read_bytes();need(not p.is_symlink()and p.stat().st_nlink==1,"regular original evidence")
 metadata[name]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
contract=dict(schema="heptatorch.clone143-protocol-expectation-continuation.v2",original_directory=str(OLD),
 original_contract_sha256=sha(old_raw),original_native_directory=str(N),original_job_id="1a267b8c209-10ced-b40b",
 original_job_state="failed",original_job_exit_code=1,source_sha256=old["source_sha256"],functions=1313,native_sha256=old["native_sha256"],build_sha256=old["build_sha256"],
 original_counts=dict(cases=1190,success=840,rejected=350,backward_calls=240,output_mutations=840,release_checks=1190),
 original_cases_reexecuted=False,new_native_protocol_controls=10,old_partial_protocol_frames=4,historical_failure_must_remain_failed=True,
 pure_replays_all_original_cases=True,public_error_convention=doc,budgets=dict(original_native_total_seconds=10800,new_protocol_max_seconds=900,pure_seconds=7200),
 no_new_build=True,qualification_transferred=False,original_evidence=metadata,local_inputs={n:sha(raw)for n,raw in files.items()})
files["source-contract.json"]=(json.dumps(contract,sort_keys=True,indent=2)+"\n").encode()
Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
for name,raw in files.items():
 p=Q/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(0o644)
h=module(Q/"support.py","clone143_protocol_source_support",files["support.py"]);s=h.load_base();inputs={}
def bind(path,expected=None):
 p=Path(path).absolute();raw=s.read(p,expected);row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
 need(str(p)not in inputs or inputs[str(p)]==row,"stable complete source input");inputs[str(p)]=row;return raw
pin=sha(files["source-contract.json"])
c,previous,rows,proof,failure,processes,receipt=h.admit(s,pin,bind)
gate_m=s.load(Q/"gate.py","clone143_protocol_gate",contract["local_inputs"]["gate.py"],bind)
controls=s.load(Q/"source_controls.py","clone143_protocol_controls",contract["local_inputs"]["source_controls.py"],bind)
control_result=controls.check(h,s,c,previous,gate_m);h.failed_protocol_process(s,bind)
need(len(rows)==1190 and receipt["elapsed_milliseconds"]==79410,"complete original evidence and budget admission")
for spelling,row in list(inputs.items()):need(len(s.read(Path(spelling),row["sha256"]))==row["bytes"],"all source bytes unchanged")
dump(O/"source-controls.json",control_result);dump(O/"source-proof.json",proof);dump(O/"input-manifest.json",inputs)
report=dict(schema="heptatorch.clone143-protocol-source.v2",status="PASS_TWO_EXPECTATION_EDITS_AND_ORIGINAL59_PLUS43_SOURCE_CONTROLS_ONLY",
 source_directory=str(Q),files=len(files),source_contract_sha256=pin,producer_sha256=sha(files["qualify.py"]),reader_sha256=sha(files["read_record.py"]),
 source_sha256=s.SOURCE_SHA,native_sha256=s.NATIVE_SHA,inputs=len(inputs),source_controls_sha256=sha((O/"source-controls.json").read_bytes()),
 source_proof_sha256=sha((O/"source-proof.json").read_bytes()),input_manifest_sha256=sha((O/"input-manifest.json").read_bytes()),
 old_job_id=h.OLD_JOB,old_job_state="failed",original1190_native_reexecuted=False,original350_refusals_unchanged=True,
 public_protocol=doc,budget_reset=False,native_or_Torch_executed=False,seconds=time.monotonic()-started)
dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
