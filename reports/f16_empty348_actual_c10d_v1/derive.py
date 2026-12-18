#!/usr/bin/env python3
"""Derive a separate Half empty-view observation population from the retained BF16 producer."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-root-v26/f16-empty348')
OLD=Path('/workspace/scratch/c10d27f434b9/heptatorch-root-v25/nod120/executed.py')
CORE=Path('/dev/shm/heptatorch-root-v26/div36/executed.py')
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 old=OLD.read_bytes();need_sha='e283e1ad1acb0f76d2fbc8402cc537a7769c4c09677ebd0982ec15bab03181e3'
 assert len(old)==9021 and sha(old)==need_sha
 source=old.decode();edits=[]
 def edit(before,after,count=1):
  nonlocal source
  assert source.count(before)==count,(before,source.count(before),count)
  positions=[];offset=0
  for _ in range(count):
   where=source.index(before,offset);positions.append(where);source=source[:where]+after+source[where+len(before):];offset=where+len(after)
  edits.append(dict(before=before,after=after,count=count,positions_in_result=positions))
 edit('Actual BF16 empty-view backward with non-overlapping dense transposed leaves.','Actual F16 empty-view backward across all retained rank1, rank6 and dense transpose layouts.')
 edit('import hashlib,json,os,stat,sys,traceback,zipfile','import gzip,hashlib,json,os,stat,sys,traceback,zipfile')
 edit('/tmp/heptatorch-bf16-empty-nod-boundaries-c10d-v1','/tmp/heptatorch-f16-empty348-c10d-v1')
 edit('heptatorch.reference-only.bf16-empty-nod-asstrided-boundaries.v1','heptatorch.reference-only.f16-empty348-asstrided-boundaries.v1')
 edit('torch.bfloat16','torch.float16',source.count('torch.bfloat16'))
 edit('"BF16 output"','"F16 output"')
 patterns=source[source.index('PATTERNS='):source.index('def need')]
 edit(patterns,'''PATTERNS={"positive_signaling":[0x7c01],"negative_signaling":[0xfc01],
 "positive_quiet":[0x7e00],"positive_quiet_payload":[0x7e01],"negative_quiet":[0xffff],
 "mixed":[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}
''')
 edit('need(torch.__version__=="2.15.0+cpu" and torch.version.cuda is None',
      'need(torch.__version__=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and torch.version.cuda is None')
 edit('  layouts=[dict(label="non_overlapping_dense_transpose",shape=(2,size),stride=(1,2),offset=1)\n   for size in SIZES]',
 '''  layouts=[dict(label="rank1",shape=(size,),stride=(stride,),offset=1)
   for stride in (1,2,3)for size in (31,32,33,63,64,65)]
  layouts.append(dict(label="rank6_injective_holes",shape=(2,)*6,stride=(2,3,4,8,16,32),offset=1))
  layouts.extend(dict(label="non_overlapping_dense_transpose",shape=(2,size),stride=(1,2),offset=1)
   for size in SIZES)''')
 # Preserve the already executed complete official-member verifier, now before and after every case.
 core_source=CORE.read_text()
 core=core_source[core_source.index('  def verify_core():'):core_source.index('  def canonical(shape):')]
 begin=source.index('  selected=[root/"__init__.py"');end=source.index('  need(len(report["cases"])',begin)
 edit(source[begin:end],'  need(verify_core()==records,"all complete selected core inputs unchanged before and after the matrix")\n')
 anchor='  layouts=[dict(label="rank1"'
 edit(anchor,core+'''  def physical_words(tensor):
   length=tensor.untyped_storage().nbytes()//2
   with torch.no_grad():
    view=torch.empty(0,dtype=torch.float16).set_(tensor.untyped_storage(),0,(length,),(1,))
    return words(view)
'''+anchor)
 edit('contiguous=gradient.is_contiguous(),words=words(gradient)))',
      'contiguous=gradient.is_contiguous(),version=gradient._version,words=words(gradient),physical_words=physical_words(gradient)))')
 edit('     first=words(leaf.grad);version1=leaf.grad._version',
      '     first=words(leaf.grad);version1=leaf.grad._version\n     first_physical=physical_words(leaf.grad)')
 edit('      second_grad_strides=list(leaf.grad.stride()),dense_control_words=words(dense_control),',
      '      second_grad_strides=list(leaf.grad.stride()),dense_control_words=words(dense_control),\n      first_grad_physical_words=first_physical,second_grad_physical_words=physical_words(leaf.grad),\n      second_grad_storage_offset=leaf.grad.storage_offset(),second_grad_storage_bytes=leaf.grad.untyped_storage().nbytes(),')
 edit('len(report["cases"])==120','len(report["cases"])==348')
 edit('PASS_FIXED_TORCH_BF16_EMPTY_NOD_BOUNDARY_DIAGNOSTICS_ONLY','PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY')
 edit('cases_count=120','cases_count=348')
 edit(' save("report.json",enc(report))',''' raw=enc(report);save("report.json",raw)
 compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 need(gzip.decompress(compressed)==raw,"complete original report gzip roundtrip")
 save("report.json.gz",compressed)
 save("report-transport.json",enc(dict(raw_bytes=len(raw),raw_sha256=sha(raw),gzip_bytes=len(compressed),gzip_sha256=sha(compressed),all_original_report_bytes_retained=True)))''')
 restored=source
 for e in reversed(edits):
  for where in reversed(e['positions_in_result']):
   assert restored[where:where+len(e['after'])]==e['after']
   restored=restored[:where]+e['before']+restored[where+len(e['after']):]
 assert restored.encode()==old
 ast.parse(source);compile(source,'f16-empty348.py','exec',dont_inherit=True,optimize=0)
 raw=source.encode()
 with (ROOT/'executed.py').open('xb') as f:f.write(raw)
 proof=dict(schema='heptatorch.f16-empty348.producer-source.v1',original=dict(path=str(OLD),bytes=len(old),sha256=sha(old)),candidate=dict(bytes=len(raw),sha256=sha(raw)),edits=edits,whole_original_inverse=True,layouts=29,empty_layouts=2,patterns=6,expected_cases=348,native_executed=False,Torch_executed=False)
 with (ROOT/'source-inverse.json').open('x') as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 print(json.dumps(dict(status='PASS_COMPLETE_F16_REFERENCE_PRODUCER_SOURCE_INVERSE_ONLY',**proof['candidate'],edits=len(edits))))
if __name__=='__main__':main()
