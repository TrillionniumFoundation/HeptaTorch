#!/usr/bin/env python3
"""Verify every complete native successor inverse before any Tensor process is admitted."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
PINS={
 'basis-native48-template.py':dict(bytes=19415,sha256='1f6a466754b6a8c6aa3053a6ac8943fcd66e24bab5cc2b0a40412ceffcea95ff'),
 'basis-matrix48.py':dict(bytes=2711,sha256='7b2261705510f2873cc7b6af84d201cfaf7919050452ea1db763f945231b4ce1'),
 'basis-bootstrap-normal4-v3.py':dict(bytes=6777,sha256='a967dcf1b65ceeb4228c54f90c7b12a9865c33777b744abedfc82222733c977a'),
 'basis-complete-chain-owner.py':dict(bytes=21147,sha256='73e6d04b63ba58260a87d5983ba7b6ebfa0c7c2fdfcedb291d17455e9d10acc3'),
 'native48-template.py':dict(bytes=18124,sha256='b174f69635938fc5191b1375d3677b7facc0ea2f4fc3d3e571a87e926512ffca'),
 'native96-template.py':dict(bytes=21854,sha256='81c27c161acfd3536c3cc21b7df45a1a4578dd894ecc26b76fbf7c9340d6cb56'),
 'matrix-direct96.py':dict(bytes=3180,sha256='aaf8dcb8767423926a424fd7e19e41d25b8d37d28c478fccc1eaa7644380404b'),
 'reference-admission.py':dict(bytes=10763,sha256='64e9fc4b75abfee2da09a9263caa67012db07af40bf0bec5fae0e3cc259f62e3'),
}
PAIRS=(
 ('basis-native48-template.py','native48-template.py','native48-template-inverse.json'),
 ('native48-template.py','native96-template.py','native96-template-inverse.json'),
 ('basis-matrix48.py','matrix-direct96.py','matrix-direct96-inverse.json'),
)
def need(value,message):
 if not value:
  raise ValueError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def functions(raw):
 text=raw.decode()
 return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def check(directory=HERE):
 directory=Path(directory).resolve(strict=True)
 originals={}
 for name,expected in PINS.items():
  raw=(directory/name).read_bytes()
  need({k:pin(raw)[k] for k in ('bytes','sha256')}==expected,'complete fixed source '+name)
  ast.parse(raw)
  originals[name]=raw
 pairs=[]
 for before,after,proof_name in PAIRS:
  proof_raw=(directory/proof_name).read_bytes()
  proof=json.loads(proof_raw)
  old,new=originals[before],originals[after]
  need(pin(old)==proof['original'] and pin(new)==proof['derived'],'whole exact inverse endpoints')
  value=old.decode()
  for edit in proof['edits']:
   need(value.count(edit['before'])==edit['count'] and edit['after'] not in value,
    'each complete counted source substitution')
   value=value.replace(edit['before'],edit['after'])
  need(value.encode()==new,'entire forward source equals its immutable endpoint')
  for edit in reversed(proof['edits']):
   need(value.count(edit['after'])==edit['count'],'every complete inverse substitution cardinality')
   value=value.replace(edit['after'],edit['before'])
  need(value.encode()==old,'entire old source recovered byte for byte')
  pairs.append(dict(original=before,derived=after,proof=pin(proof_raw),
   whole_original_forward_and_inverse=True))
 a=originals['basis-native48-template.py'].decode()
 b=originals['native48-template.py'].decode()
 c=originals['native96-template.py'].decode()
 maps=[functions(value.encode()) for value in (a,b,c)]
 for name in ('acquire_bound','public_gradient_roundtrip'):
  need(maps[0][name]==maps[1][name]==maps[2][name],
   'full original publication, complete Owner and generation function unchanged: '+name)
 start="            for event in reference_row['retentions']:"
 end='            for i in range(len(clones)-1,-1,-1):'
 need(a[a.index(start):a.index(end)]==b[b.index(start):b.index(end)]==c[c.index(start):c.index(end)],
  'whole original retain/backward/gradient hold/clear/held release loops are byte-identical')
 need(maps[1]['full_build']==maps[2]['full_build'],
  'entire final2743 two-cold product admission unchanged between native families')
 need('new_memory_tampering_tests=False' in b and 'new_memory_tampering_tests=False' in c,
  'both new normal API entries retain their explicit scope')
 for name,raw in originals.items():
  need((directory/name).read_bytes()==raw,'every complete source remains unchanged')
 return dict(status='PASS_COMPLETE_NATIVE2743_SOURCE_INVERSES_AND_ORIGINAL_NUMERICAL_OWNER_LOOPS',
  sources={name:pin(raw) for name,raw in originals.items()},pairs=pairs,
  complete_original_publication_and_acquire_functions_unchanged=True,
  complete_original_retain_backward_hold_clear_held_release_loops_unchanged=True,
  native_executed=False,Torch_executed=False,numerical_qualification=False)
if __name__=='__main__':
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  'actual pure source check uses -I -S -B without optimization')
 print(json.dumps(check(),sort_keys=True),flush=True)
