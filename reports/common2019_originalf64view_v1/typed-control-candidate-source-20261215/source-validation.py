import ast,hashlib,json
from pathlib import Path
root=Path("/tmp/heptatorch-f64-typed-candidate-v1")
files={}
for name in ("contract.py","reference.py","reference_reader.py","run.py"):
 raw=(root/name).read_bytes()
 ast.parse(raw);compile(raw,str(root/name),"exec",dont_inherit=True,optimize=0)
 files[name]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
prior=json.loads(Path("/tmp/heptatorch-f64-typed-static-v2/report.json").read_bytes())
assert prior["status"]=="PASS_EXACT_SOURCE_INVERSES_ONLY" and prior["original_files_verified"]==25
assert prior["unchanged_source_body_pins"]=={
 "original_owner":"98095b088a976585816bc8ba9bf1f1bd6a3c7a788799153d702f733066e628d7",
 "original_packet_controls":"1281ed5e35e6b96f1dcb7f89cf0939106cc50e428505bebcbcd93ffbe26f82d9",
 "original_qualify":"ff5ab78a4f87a52e6d1b3c5ee6781c04b1a59e16dd1539255fb933ef0ae1dc8d"}
assert (root/"contract.py").read_bytes()==Path("/tmp/heptatorch-f64-typed-static-v2/contract.py").read_bytes()
report=dict(status="PASS_STATIC_SOURCE_AND_WHOLE_PREDECESSOR_INVERSES_ONLY",
 files=files,original_full_body_inverses=prior,native_executed=False,Torch_executed=False,
 actual_original_typed_control_failure_observed=False,runtime_qualified=False)
(root/"source-validation.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
