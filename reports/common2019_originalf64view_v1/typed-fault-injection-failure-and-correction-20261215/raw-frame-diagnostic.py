import hashlib,json,struct,sys,re
from pathlib import Path
ROOT=Path('/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2')
CASE=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-controls-run-v2/successor-native/packet-controls')
OUT=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-rollback-diagnostic-v1')
sys.path.insert(0,str(ROOT/'tests'))
from half_logical import native as physical
from numeric_predicates.run import Inputs
inputs=Inputs();wire=physical.load_wire(ROOT,inputs.bind)
requests=physical.split_frames(inputs.bind(CASE/'raw/requests.frames.bin'),b'HTOWNR01')
responses=physical.split_frames(inputs.bind(CASE/'raw/responses.frames.bin'),b'HTOWNS01')
transport=json.loads(inputs.bind(CASE/'raw/transport.json'))
assert len(requests)==len(responses)==transport['frames']==29
raw=requests[-1];response=responses[-1];status,records=wire.parse(response)
source=Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta').read_bytes()
assert hashlib.sha256(source).hexdigest()=='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
text=source.decode();names=[x for x in text.splitlines()if 'to_command(' in x][:12]
inputs.recheck()
report=dict(status='ACTUAL_READONLY_TYPED_ROLLBACK_DIAGNOSIS',native_executed=False,Torch_executed=False,
 frames=len(requests),failed_status=status,response_records=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex())for r in records],
 request_hex=raw.hex(),response_hex=response.hex(),source_sha256=hashlib.sha256(source).hexdigest(),source_head=text[:300],to_command_locations=names,checked_inputs=inputs.records)
OUT.mkdir(exist_ok=False);(OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items()if k!='checked_inputs'},sort_keys=True))
