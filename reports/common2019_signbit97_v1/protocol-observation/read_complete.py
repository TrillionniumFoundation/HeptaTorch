"""Replay every frame and complete Owner from the retained bounded protocol observation."""
import hashlib,json,struct,sys
from pathlib import Path
repo=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v2/repository")
root=Path("/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1")
binary=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/heptatorch")
inputs={}
def bind(p,wanted=None):
 p=Path(p);b=p.read_bytes();pin=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 assert wanted is None or pin["sha256"]==wanted
 assert str(p)not in inputs or inputs[str(p)]==pin;inputs[str(p)]=pin;return b
bind(binary,"babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c")
bind(repo/"tests/numeric_predicates/native.py","509884c3e827d3bd01ab11e087c832919ab3e0cacf8e08f549035c2f1e371070")
bind(repo/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
old=json.loads(bind(root/"report.json","1fcdfe555283febab45562cb2e3ef7d8425ce0cd61c025ebf57ac17bd41121a7"))
assert old["status"]=="FAIL"and old["error"]=="ValueError('assigned125 no longer has unknown-opcode status')"
sys.path.insert(0,str(repo/"tests"))
from numeric_predicates.native import Observer,Replay,load_wire
wire=load_wire(repo,bind);session=Replay(binary,wire,root/"native",bind);n=Observer(session,wire,{})
source=n.create(0,[2],struct.pack("<2I",0x80000000,0x3f800000));original=n.tensor(source)[0];statuses={}
for opcode in(125,127,65534,65535):
 status,records,before,after=n.issue(wire.packet([(opcode,source)]));statuses[str(opcode)]=status
 n.check("original input survives complete rejected packet",n.tensor(source)[0],original)
 assert status!=0 and records==[]and before==after
finish=session.finish()
assert finish==old["failed_finish"]==dict(frames=20,owner_reads=13,mapping_reads=0)
assert statuses=={"125":1,"127":10,"65534":4,"65535":4}
assert "torch"not in sys.modules
for name,pin in list(inputs.items()):bind(Path(name),pin["sha256"])
report=dict(status="PASS_COMPLETE_BOUNDED_OPCODE_OBSERVATION_REPLAY",actual_statuses=statuses,
 frames=20,owner_observations=13,assertions=n.checks,complete_failed_packet_owner_rollback=True,
 complete_current_float32_input_metadata_and_storage_unchanged=True,
 original_probe_remains_failed=True,original_probe_incorrect_assumption="assigned125 must return7 for this Float32 fixture",
 observed125_status=1,observed127_status=10,new_unknown_opcodes=[65534,65535],new_unknown_status=4,
 native_executed_by_reader=False,Torch_executed=False,original35_cases_added=0,full_gate_qualified=False,inputs=inputs)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
(root/"complete-observation-readback.json").write_bytes(raw);(root/"complete-observation-reader.py").write_text(sys.argv[1])
print(json.dumps(dict(status=report["status"],actual_statuses=statuses,frames=20,owners=13,assertions=n.checks,report_bytes=len(raw),report_sha256=hashlib.sha256(raw).hexdigest()),sort_keys=True))
