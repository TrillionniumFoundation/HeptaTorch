#!/usr/bin/env python3
"""Verify every complete native successor inverse before any Tensor process is admitted."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
PINS={
 "basis-native48-template.py":dict(bytes=19415,sha256="1f6a466754b6a8c6aa3053a6ac8943fcd66e24bab5cc2b0a40412ceffcea95ff"),
 "basis-native48-before-transport.py":dict(bytes=18124,sha256="b174f69635938fc5191b1375d3677b7facc0ea2f4fc3d3e571a87e926512ffca"),
 "basis-native96-before-transport.py":dict(bytes=21854,sha256="81c27c161acfd3536c3cc21b7df45a1a4578dd894ecc26b76fbf7c9340d6cb56"),
 "basis-matrix48.py":dict(bytes=2711,sha256="7b2261705510f2873cc7b6af84d201cfaf7919050452ea1db763f945231b4ce1"),
 "basis-bootstrap-normal4-v3.py":dict(bytes=6777,sha256="a967dcf1b65ceeb4228c54f90c7b12a9865c33777b744abedfc82222733c977a"),
 "basis-complete-chain-owner.py":dict(bytes=21147,sha256="73e6d04b63ba58260a87d5983ba7b6ebfa0c7c2fdfcedb291d17455e9d10acc3"),
 "native48-template.py":dict(bytes=19311,sha256="99a8139fed180c1fa923db9a9e12b0d6c120572b9459e270a35449aa7f86ca29"),
 "native96-template.py":dict(bytes=23041,sha256="ff43d9678e2a73d1bf17e524db553e8572dad9623ce7fcbe42cb91ee9fa582f7"),
 "matrix-direct96.py":dict(bytes=3180,sha256="aaf8dcb8767423926a424fd7e19e41d25b8d37d28c478fccc1eaa7644380404b"),
 "reference-admission.py":dict(bytes=10763,sha256="64e9fc4b75abfee2da09a9263caa67012db07af40bf0bec5fae0e3cc259f62e3"),
 "basis-complete-pure-controller.py":dict(bytes=6852,sha256="8f6be73caa5c03f1457ab15f5ed733dfcfaa917f890b68d8c1acb7a72147378f"),
 "pure48-template.py":dict(bytes=6850,sha256="c803cb9001064b6090241d75115c4d1fd9016036818260e42d6120085d758d45"),
 "pure96-template.py":dict(bytes=6925,sha256="ecdcfd3f210d7ef8ba5c01e14b2d3dc6d05c05c6bc9e8fcf80835a169ef250f5"),
 "basis-original-cloud_binding.py":dict(bytes=2069,sha256="e557fa5a235e804affbd80d1d8566be5123a01d7b07ea0eeb8ba08ed5511d368"),
 "basis-original-typed_observer.py":dict(bytes=3776,sha256="133538d27dbcd6f30598849eb8ff002e4d5320ebb15e6689c892ba3041067434"),
}
PAIRS=(
 ('basis-native48-template.py','basis-native48-before-transport.py','native48-template-inverse.json'),
 ('basis-native48-before-transport.py','basis-native96-before-transport.py','native96-template-inverse.json'),
 ('basis-native48-before-transport.py','native48-template.py','native48-transport-inverse.json'),
 ('basis-native96-before-transport.py','native96-template.py','native96-transport-inverse.json'),
 ('basis-matrix48.py','matrix-direct96.py','matrix-direct96-inverse.json'),
 ('basis-complete-pure-controller.py','pure48-template.py','pure48-controller-inverse.json'),
 ('basis-complete-pure-controller.py','pure96-template.py','pure96-controller-inverse.json'),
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
 need(maps[0]['public_gradient_roundtrip']==maps[1]['public_gradient_roundtrip']==maps[2]['public_gradient_roundtrip'],
  'whole original first-publication generation function unchanged')
 predicate=json.loads((directory/'owner-success-mapping-predicate-inverse.json').read_bytes())
 before_predicate,after_predicate=predicate['before'],predicate['after']
 original_acquire=maps[0]['acquire_bound']
 need(original_acquire.count(before_predicate)==1 and after_predicate not in original_acquire,
  'one exact old host-pointer predicate in the complete original acquire function')
 acquired=original_acquire.replace(before_predicate,after_predicate)
 need(acquired==maps[1]['acquire_bound']==maps[2]['acquire_bound']
  and acquired.count(after_predicate)==1 and acquired.replace(after_predicate,before_predicate)==original_acquire,
  'every other original whole-Owner, Tensor, Storage, Version, generation and reference statement is byte-identical')
 transaction={}
 for name,wanted in (
  ('transaction-owners.hepta',predicate['whole_owners_source']),
  ('transaction-owner_client.py',predicate['whole_owner_client']),
  ('transaction-actual-compile-readback.json',predicate['actual_compiler_readback'])):
  raw=(directory/name).read_bytes()
  need(pin(raw)==wanted,'whole frozen real transaction implementation or compiler receipt')
  transaction[name]=pin(raw)
 owners=(directory/'transaction-owners.hepta').read_text()
 need(owners.count('fn make_trial(')==1 and owners.count('fn step_impl(')==1,
  'complete actual transaction functions exist once')
 trial=owners[owners.index('fn make_trial('):owners.index('fn step_impl(')]
 need('trial:buffer,ok:bool = buffer.try_new(amount)' in trial
  and 'ret(s3,t3,good3)' in trial and 'owner.drop' not in trial,
  'old Owner remains live throughout allocation and complete state clone')
 need('block commit(original9:buffer,trial9:buffer,returned9:u32,rw_commit:mutbuf)\n  _ = owner.drop(original9)\n  ret(trial9,returned9)' in owners,
  'successful transaction explicitly drops original and returns trial')
 client=(directory/'transaction-owner_client.py').read_text()
 need("pointer,length=struct.unpack('<QQ',self.memory(base+32,16))" in client,
  'actual original Owner client reads current published host mapping')

 start="            for event in reference_row['retentions']:"
 end='            for i in range(len(clones)-1,-1,-1):'
 need(a[a.index(start):a.index(end)]==b[b.index(start):b.index(end)]==c[c.index(start):c.index(end)],
  'whole original retain/backward/gradient hold/clear/held release loops are byte-identical')
 need(maps[1]['full_build']==maps[2]['full_build'],
  'entire final2743 two-cold product admission unchanged between native families')
 need('new_memory_tampering_tests=False' in b and 'new_memory_tampering_tests=False' in c,
  'both new normal API entries retain their explicit scope')
 helper=ast.parse(originals['basis-original-cloud_binding.py'])
 methods={node.name:node for node in helper.body if isinstance(node,ast.FunctionDef)}
 need('configure_transport' in methods and 'configure' not in methods,
  'the complete original helper exports the exact transport interface used here')
 function=methods['configure_transport']
 need(not function.args.args and not function.args.posonlyargs and not function.args.kwonlyargs,
  'whole original transport function takes no arguments')
 returns=[node for node in ast.walk(function) if isinstance(node,ast.Return)]
 need(len(returns)==1 and isinstance(returns[0].value,ast.Tuple) and len(returns[0].value.elts)==3,
  'original complete transport returns adapter, proof and sources')
 for name in ('native48-template.py','native96-template.py'):
  nodes=ast.parse(originals[name])
  calls=[node for node in ast.walk(nodes) if isinstance(node,ast.Call)
   and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name)
   and node.func.value.id=='binding' and node.func.attr in ('configure','configure_transport')]
  need(len(calls)==1 and calls[0].func.attr=='configure_transport'
   and not calls[0].args and not calls[0].keywords,'one exact original transport invocation')
  bindings=[node for node in ast.walk(nodes) if isinstance(node,ast.Assign)
   and node.value is calls[0]]
  need(len(bindings)==1 and len(bindings[0].targets)==1
   and isinstance(bindings[0].targets[0],ast.Tuple) and len(bindings[0].targets[0].elts)==3,
   'all three original transport results are bound directly')
 for count in (48,96):
  native=originals['native%d-template.py'%count].decode()
  pure=ast.parse(originals['pure%d-template.py'%count])
  edits=[node for node in pure.body if isinstance(node,ast.Assign)
   and any(isinstance(target,ast.Name) and target.id=='edits' for target in node.targets)]
  need(len(edits)==1,'one complete original pure controller adaptation table')
  pure_edits=ast.literal_eval(edits[0].value)
  value=native
  for before,after in pure_edits:
   need(value.count(before)==1 and after not in value,'actual full native source matches each pure adaptation')
   value=value.replace(before,after)
  ast.parse(value)
  for before,after in reversed(pure_edits):
   need(value.count(after)==1,'actual pure adaptation reverse cardinality')
   value=value.replace(after,before)
  need(value==native,'entire current native producer recovered from its pure derivative')
 old_manifest_raw=(directory/'basis-original-source-manifest.json').read_bytes()
 need(pin(old_manifest_raw)['sha256']=='5b6375fc63047bb5e15dcd877d84970ef43ccefcd0da09121d16364dbc94cbc2',
  'complete fixed original14 source manifest')
 old_names={'README.md':'basis-source-only-README.md',
  'native48-template.py':'basis-native48-before-transport.py',
  'native96-template.py':'basis-native96-before-transport.py',
  'verify-source.py':'basis-verify-source-v1.py','prepare.py':'basis-v2-prepare.py'}
 for name,expected in json.loads(old_manifest_raw)['files'].items():
  need(pin((directory/old_names.get(name,name)).read_bytes())==expected,
   'all original14 complete sources recovered byte-identically')
 previous_raw=(directory/'basis-v2-source-manifest.json').read_bytes()
 need(pin(previous_raw)['sha256']=='ec29a071e116b809bc34d00a78928bb29a8257a41d8ffb0d17ed49babde5a8ca',
  'entire original47 native/pure source manifest')
 previous_aliases=["native48-template.py","native96-template.py","native48-transport-inverse.json","native96-transport-inverse.json","prepare.py","verify-source.py","run-native.py","run.py","README.md"]
 for name,wanted in json.loads(previous_raw)['files'].items():
  path=directory/(('basis-v2-'+name) if name in previous_aliases else name)
  need(pin(path.read_bytes())==wanted,'all47 entire original sources preserved: '+name)
 for name,raw in originals.items():
  need((directory/name).read_bytes()==raw,'every complete source remains unchanged')
 return dict(status='PASS_COMPLETE_NATIVE2743_TRANSACTION_MAPPING_SOURCE_INVERSES_AND_ORIGINAL_TENSOR_OWNER_LOOPS',
  sources={name:pin(raw) for name,raw in originals.items()},pairs=pairs,
  complete_original_publication_function_unchanged=True,
  complete_acquire_function_preserved_except_exact_outer_mapping_predicate=True,
  actual_transaction_sources=transaction,munmap_observation_claimed=False,
  complete_original_retain_backward_hold_clear_held_release_loops_unchanged=True,
  native_executed=False,Torch_executed=False,numerical_qualification=False)
if __name__=='__main__':
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  'actual pure source check uses -I -S -B without optimization')
 print(json.dumps(check(),sort_keys=True),flush=True)
