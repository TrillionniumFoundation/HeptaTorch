#!/usr/bin/env python3
"""Derive a distinct Half observation attempt and retain the complete failed BF16 inverse."""
import ast,hashlib,json
from pathlib import Path
BASE=Path('/dev/shm/heptatorch-root-v26/div36/executed.py')
OUT=Path('/dev/shm/heptatorch-root-v26/f16-physical36')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 before=BASE.read_bytes();need(pin(before)==dict(bytes=12770,sha256='c42112dc77764bb97b3bca5495a1a958a88c0245962b738cf11fc5c41b1885f8'),'whole original failed BF16 producer')
 need(not OUT.exists(),'fresh source root');OUT.mkdir()
 old_patterns='''PATTERNS={"positive_signaling":[0x7f81],"negative_signaling":[0xff81],
 "positive_quiet":[0x7fc0],"positive_quiet_payload":[0x7fc1],"negative_quiet":[0xffff],
 "mixed":[0x7fc1,0xffc2,0x7f81,0xff82,0x7f80,0xff80,0,0x8000,0x0001,0x8001,0x007f,0x807f,0x3f80,0xbf80,0x3eab,0xbeab]}'''
 new_patterns='''PATTERNS={"positive_signaling":[0x7c01],"negative_signaling":[0xfc01],
 "positive_quiet":[0x7e00],"positive_quiet_payload":[0x7e01],"negative_quiet":[0xffff],
 "mixed":[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,0x0001,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}'''
 edits=[
 ('Fixed BF16 first as-strided backward and the complete physical count-division domain.','Fixed Half first as-strided backward and the complete physical count-division domain.'),
 ('/tmp/heptatorch-bf16-physical-div36-c10d-v1','/tmp/heptatorch-f16-physical-div36-c10d-v1'),
 (old_patterns,new_patterns),
 ('heptatorch.reference-only.bf16-physical-count-division36.v1','heptatorch.reference-only.f16-physical-count-division36.v1'),
 ('torch.bfloat16','torch.float16'),('"BF16 output"','"F16 output"'),
 ('(0x3f80,0xc000,0x4060,0x3e80)','(0x3c00,0xc000,0x4300,0x3400)'),
 ('expected_count[address]=0x3f80','expected_count[address]=0x3c00'),
 ("'BF16 count is one at all and only actual addresses'","'F16 count is one at all and only actual addresses'"),
 ('manual_grad=observe_tensor(manual.clone(memory_format=torch.preserve_format))','manual_grad=observe_tensor(manual.clone(memory_format=torch.preserve_format if sorted(addresses)==list(range(size)) else torch.contiguous_format))'),
 ('avx2_physical_prefix_elements=','historical_bf16_32_lane_prefix_elements='),
 ('avx2_physical_scalar_tail_elements=','historical_bf16_32_lane_tail_elements='),
 ('PASS_FIXED_TORCH_BF16_PHYSICAL_DIVISION36_DIAGNOSTICS_ONLY','PASS_FIXED_TORCH_F16_PHYSICAL_DIVISION36_OBSERVATIONS_ONLY')]
 text=before.decode();records=[]
 for old,new in edits:
  count=text.count(old);need(count>0 and new not in text,'exact non-overlapping replacement')
  text=text.replace(old,new);records.append(dict(before=old,after=new,occurrences=count))
 after=text.encode();ast.parse(after)
 inverse=text
 for row in reversed(records):
  need(inverse.count(row['after'])==row['occurrences'],'all replacement occurrences preserved')
  inverse=inverse.replace(row['after'],row['before'])
 need(inverse.encode()==before,'entire original producer byte inverse')
 (OUT/'executed.py').write_bytes(after);(OUT/'basis-bf16-failed-producer.py').write_bytes(before)
 proof=dict(status='PASS_COMPLETE_HALF36_SOURCE_INVERSE_ONLY',original=pin(before),derived=pin(after),edits=records,original_failed_diagnostic_unchanged=True,reference_executed=False,native_executed=False,full_pytorch_rewrite_complete=False,manual_gradient_fix='Fixed official clone_obey_contract uses contiguous layout for non-dense leaf storage; the two actual dense cases preserve leaf strides. Historical BF16 observation FAIL is retained unchanged.')
 (OUT/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps(proof,sort_keys=True))
if __name__=='__main__':main()
