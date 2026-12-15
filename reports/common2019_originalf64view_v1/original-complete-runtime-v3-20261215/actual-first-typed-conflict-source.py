import hashlib,json,struct,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
CASE=Path("/data/heptatorch-1b03-originalf64view-run-v3/original/packet-controls")
OUT=Path("/data/heptatorch-1b03-f64-typed-refusal-diagnostic-v1")
sys.path.insert(0,str(ROOT/"tests"))
from half_logical import native as physical
from numeric_predicates.run import Inputs
inputs=Inputs();wire=physical.load_wire(ROOT,inputs.bind)
requests=physical.split_frames(inputs.bind(CASE/"raw/requests.frames.bin"),b"HTOWNR01")
responses=physical.split_frames(inputs.bind(CASE/"raw/responses.frames.bin"),b"HTOWNS01")
transport=json.loads(inputs.bind(CASE/"raw/transport.json"))
assert len(requests)==len(responses)==transport["frames"] and len(requests)>=2
create,view=requests[-2:]
assert create[:8]==view[:8]==b"HTORCH03"
assert struct.unpack_from("<Q",create,8)[0]==struct.unpack_from("<Q",view,8)[0]==1
assert struct.unpack_from("<2Q",create,32)==(97,5)
s1,r1=wire.parse(responses[-2]);s2,r2=wire.parse(responses[-1])
assert s1==s2==0 and [r["opcode"] for r in r1]==[97] and [r["opcode"] for r in r2]==[111]
assert struct.unpack_from("<2Q",view,32)==(111,r1[0]["value"])
assert r2[0]["value"]!=r1[0]["value"]
assert create[160:]==b"\0\0"
assert struct.unpack_from("<10Q",view,96)==(1,1,0,0,0,1,0,0,0,0)
original=json.loads(inputs.bind(CASE/"observation.json"))
assert original["status"]=="FAIL" and original["error"]["message"]=="original Half/BF16 direct-view refusal retained"
inputs.recheck()
report=dict(status="OBSERVED_ACTUAL_FIRST_TYPED_REFUSAL_CONFLICT",native_executed=False,Torch_executed=False,
 original_native_transport_pid=transport["pid"],whole_original_frames=len(requests),actual_dtype=5,
 actual_constructor_status=s1,actual_direct_view_status=s2,old_expected_direct_view_status=7,
 complete_literal_input_hex=create.hex(),complete_literal_view_request_hex=view.hex(),
 complete_constructor_response_hex=responses[-2].hex(),complete_direct_view_response_hex=responses[-1].hex(),
 original_failed_record_preserved=True,second_dtype_reached_by_original_control=False,
 complete_typed_Owner_and_data_successor_qualified=False,checked_inputs=inputs.records)
OUT.mkdir(exist_ok=False);(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in report.items() if k!="checked_inputs"},sort_keys=True))
