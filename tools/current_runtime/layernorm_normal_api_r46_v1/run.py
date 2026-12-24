#!/usr/bin/env python3
"""Run the frozen actual-Torch180 controls and the original complete native qualifier."""
import pathlib,sys,types,hashlib,json
P=pathlib.Path(__file__).absolute().parent
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
pos=sys.argv.index("--source-inputs-sha256");expected=sys.argv[pos+1];ib=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==expected
for name,row in json.loads(ib)["files"].items():
 rel=pathlib.PurePosixPath(name);assert not rel.is_absolute()and".."not in rel.parts
 raw=(P/rel).read_bytes();assert len(raw)==row["bytes"]and hashlib.sha256(raw).hexdigest()==row["sha256"],name
m=types.ModuleType("common");m.__file__=str(P/"common.py");sys.modules["common"]=m;exec(compile((P/"common.py").read_bytes(),m.__file__,"exec"),m.__dict__)
from common import *

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source","source-report","cold-report","torch-python","output","source-inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();P,C=package(P,a.source_inputs_sha256);G=pathlib.Path(a.source).absolute();O=new_output(a.output,(P,G));put(O/"PUBLIC_REQUEST.json",enc(vars(a)))
try:
 S=source_state(G,C);sr=json.loads(read(pathlib.Path(a.source_report).absolute()));cr=json.loads(read(pathlib.Path(a.cold_report).absolute()))
 assert sr["status"]=="PASS_COMPLETE_SOURCE71_CLIENT14_RECONSTRUCTION"and cr["status"]=="PASS_PUBLIC_COLD54"and sr["source"]==cr["source"]==entry_pin(G/"SOURCE_PROOF.json")
 verify_receipt(sr["process"]);verify_receipt(cr["process"]);read(cr["native"]["path"],C["native"])
 python=pathlib.Path(a.torch_python).absolute();read(python.resolve(strict=True),C["oracle_python"]);plan=entry_pin(P/"controls/PLAN.json");frozen_pin=asset(P,C["reference_asset"],O/"reference.original.json");frozen=json.loads(read(frozen_pin["path"],C["reference"]))
 argv=[str(python),"-I","-B",str(P/"controls/WORKER.original.py"),"--backend","torch","--plan",plan["path"],"--output",str(O/"oracle")]
 oracle_process,orp=child(argv,O/"oracle-process",env={"PATH":"/usr/bin:/bin","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},timeout=3600);verify_receipt(orp)
 reference=json.loads(read(O/"oracle/REPORT.json"));assert reference["backend"]=="torch"and reference["case_count"]==180 and reference["oracle"]==frozen["oracle"]and reference["cases"]==frozen["cases"]
 for path,e in reference["oracle_inputs"].items():read(path,e);assert watch[path]["physical"]==e["physical"]
 original=read(P/"controls/QUALIFY.original.py",C["qualifier_original"]);derived=read(P/"controls/QUALIFY.public.py",C["qualifier_public"]);d=json.loads(read(P/"controls/QUALIFY_TRANSFORM.json"))
 assert original.decode().count(d["before"])==1 and original.decode().replace(d["before"],d["after"],1)==derived.decode()and derived.decode().replace(d["after"],d["before"],1)==original.decode()
 q=dict(output=str(O/"qualification"),program=derived.decode(),source=sr["source"],cold=cr["cold"],native=cr["native"],source_authority=dict(kind="actual_local_os_process",process=sr["process"]),cold_authority=dict(kind="actual_local_os_process",process=cr["process"]),composition=entry_pin(P/"composition.py"),plan=plan,reference=entry_pin(O/"oracle/REPORT.json"),policy=entry_pin(P/"controls/COMPARISON_POLICY.json"),original_worker=entry_pin(P/"controls/WORKER.original.py"),original_worker_utf8=read(P/"controls/WORKER.original.py").decode(),worker=read(P/"controls/WORKER.native.py").decode(),worker_deltas=json.loads(read(P/"controls/WORKER_TRANSFORM.json")),replay_original=entry_pin(P/"controls/replay.original.py"),replay_function=read(P/"controls/replay.function.py").decode(),helpers={n:entry_pin(P/"controls/helpers"/n)for n in C["helpers"]},python=str(python),prior_failure=C["preserved_failure_scope"])
 proc,receipt=child([sys.executable,"-I","-B","-S",str(P/"controls/QUALIFY.public.py")],O/"qualification-process",enc(q),timeout=3900);verify_receipt(receipt)
 result=json.loads(read(O/"qualification/REPORT.json"));assert result["status"]=="PASS"and result["passed"]==result["semantic_passed"]==result["owner_passed"]==result["lifetime_passed"]==result["fresh_replay_passed"]==180 and result["differences"]==0
 done(O,dict(schema="heptatorch.layernorm.public-original180.r46.v1",status="PASS_PUBLIC_ORIGINAL180",source=sr["source"],native=cr["native"],source_reconstruction=entry_pin(pathlib.Path(a.source_report).absolute()),public_cold=entry_pin(pathlib.Path(a.cold_report).absolute()),qualification=entry_pin(O/"qualification/REPORT.json"),actual=result["actual"],comparison=result["comparison"],process=receipt,oracle_process=orp,fresh_oracle=entry_pin(O/"oracle/REPORT.json"),frozen_oracle=C["reference"],fresh_oracle_all180_cases_equal_frozen_reference=True,cases=180,passed=180,owner_passed=180,lifetime_passed=180,fresh_replay_passed=180,complete_frames=result["complete_frames"],owner_reads=result["owner_reads"],raw_bit_difference_records=result["raw_bit_difference_records"],all_original_predicates_CPU_and_tolerances_unchanged=True,source33_or_original35_qualification=False,Saved24_all24_qualification=False,stopped_geometry_or_VM_task_resumed=False,default_profile="HOLD",full_pytorch_rewrite_complete=False))
except BaseException as e:failure(O,e);raise
