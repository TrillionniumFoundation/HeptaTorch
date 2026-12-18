#!/usr/bin/env python3
"""Reproduce the five additive source edits in a fresh output directory."""
import argparse,ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--output',type=Path,required=True)
O=parser.parse_args().output
S=R/'basis-derive-v2.py'
O.mkdir(exist_ok=False)
original=S.read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
need(pin(original)==dict(bytes=19398,sha256='3096602459a57b7a267499f4f1903613f0bf6376ef74a82f6435ff4f0f028347'),'whole original source-v2 deriver')
current=original;edits=[]
def edit(before,after):
 global current
 a,b=before.encode(),after.encode();need(current.count(a)==1 and a!=b,'one exact observer source region')
 at=current.index(a);current=current[:at]+b+current[at+len(a):]
 edits.append(dict(before=before,after=after,offset=at))
helper="""  def storage_pointers(values):
   keys=[]
   for value in values:
    storage=value['storage_row_words']
    need(len(storage)==8 and storage[3]==len(bytes.fromhex(value['full_storage_hex'])),'complete observed Storage base and byte extent')
    keys.append(None if storage[3]==0 else storage[2])
   return [[a==b for b in keys]for a in keys]
"""
edit('  def stable_value(value):\n',helper+'  def stable_value(value):\n')
edit('    tensor_alias,storage_alias=relations(held_observed)\n',
     "    tensor_alias,storage_alias=relations(held_observed)\n    storage_pointer_alias=storage_pointers(held_observed)\n    need(storage_pointer_alias==step['same_storage_identity'],'complete actual held Storage base-pointer identity matrix')\n")
edit('same_storage_cdata_identity=storage_alias,original_reference_data_ptr_identity=',
     'same_storage_cdata_identity=storage_alias,same_storage_identity=storage_pointer_alias,original_reference_data_ptr_identity=')
edit('   final_tensor_alias,final_storage_alias=relations(held_final)\n',
     "   final_tensor_alias,final_storage_alias=relations(held_final)\n   final_storage_pointer_alias=storage_pointers(held_final)\n   need(final_storage_pointer_alias==expected['held_final_same_storage_identity'],'complete actual final held Storage base-pointer identity matrix')\n")
edit('final_views=final_views,held_labels=held_labels,',
     'final_views=final_views,held_labels=held_labels,held_final_same_storage_identity=final_storage_pointer_alias,')
recovered=current
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();at=e['offset']
 need(recovered[at:at+len(b)]==b,'whole reverse position')
 recovered=recovered[:at]+a+recovered[at+len(b):]
need(recovered==original,'whole source-v2 deriver inverse')
need(len(edits)==5,'all five additive source edits')
need(pin(current)==dict(bytes=20237,sha256='820554d5313881826d347a3ff7e5c84f2957ceaa6dcd7eb925184cdde4e21976'),'whole pointer-observer deriver source')
compile(current,'derive.py','exec',dont_inherit=True,optimize=0)
for n,b in (('basis-derive-v2.py',original),('derive.py',current)):
 with (O/n).open('xb') as f:f.write(b)
proof=dict(schema='heptatorch.branch252.native-storage-pointer-addition.source.v1',status='PASS_WHOLE_DERIVER_FORWARD_AND_INVERSE_ONLY',original=pin(original),derived=pin(current),edits=edits,whole_original_deriver_inverse=True,original_assertions_removed=False,original_reference_reader_modified=False,native_or_Torch_executed=False,actual_reference_consumed=False)
(O/'whole-deriver-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in proof.items() if k!='edits'},sort_keys=True))
