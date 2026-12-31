"""Bind exact already executed compact diagnostic bytes to the formal source."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 before=Path('/workspace/heptatorch-capacity-souget-zero-formal-v1/BIND_EXISTING_ROOT_DIAGNOSTIC.py').read_bytes();assert pin(before)==dict(bytes=3901,sha256='e7251db3becbaae39145fa63afdaf91c246cf2f86a834d2e4e3f6d1af3ff3c9b');s=before.decode();steps=[]
 def edit(a,b,count=1):
  nonlocal s
  assert s.count(a)==count,(a,s.count(a),count)
  for _ in range(count):
   old=s;at=s.index(a);s=s[:at]+b+s[at+len(a):];assert s[:at]+a+s[at+len(b):]==old;steps.append(dict(offset=len(old[:at].encode()),before=pin(old.encode()),after=pin(s.encode()),before_utf8=a,after_utf8=b))
 edit('/dev/shm/heptatorch-root-capacity-souget-zero-v1/source/package','/dev/shm/heptatorch-root-capacity-souget-compact-zero-v2/source/package')
 edit('/workspace/heptatorch-root-capacity-souget-zero-v1','/workspace/heptatorch-root-capacity-souget-compact-zero-v2')
 edit('/dev/shm/heptatorch-capacity-souget-zero-formal-v1/formal-combined/package/runtime/current110_capacity_souget_zero','/tmp/heptatorch-capacity-souget-compact-zero-formal-v1/formal-combined/package/runtime/current110_capacity_souget_compact_zero')
 for old in ("dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95')","dict(bytes=24579,sha256='6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee')"):edit(old,"dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')")
 edit(" assert old['files']==new['files']"," assert old_raw==new_raw and old['files']==new['files']")
 edit("(CONTROL/'NATIVE_BUILD_REPORT.json')","(CONTROL/'NATIVE_BUILD_V3_REPORT.json')")
 edit("dict(bytes=428417,sha256='a79a41723ef0c2b507cacd1e5b1ca2321b1ce14fbfe4f5414d8a086ef2096b41')","dict(bytes=428936,sha256='96f8ec6169670a912591a8d2e89dae2e2d91a11ca8d42f4ecf6e088e2a6bcb5a')")
 edit("assert len(r['processes'])==3","assert len(r['processes'])==2")
 edit(" assert len(r['complete_source_reads'])==65"," assert len(r['original64_objects'])==len(r['complete64_objects'])==64 and r['reused_original_objects']==63\n assert sum(x['fresh_compilation']is True for x in r['complete64_objects'])==1\n original_objects={x['name']:x for x in r['original64_objects']}\n for x in r['complete64_objects']:\n  assert x['source']==old['files']['source82/tools/current_runtime/source/units/'+x['name']+'.hepta']\n  if x['fresh_compilation']:\n   assert x['name']=='scan3920v1_25'and x['source']==r['processes'][0]['input']and x['object']==r['processes'][0]['stdout']\n  else:assert x['source']==original_objects[x['name']]['source']and x['object']==original_objects[x['name']]['object']\n assert len(r['complete_source_reads'])==65")
 edit("dict(bytes=16777216,sha256='ae0a748365284e71d93f7c49d4720d47fcd59c3fed6b8c9063e38e1d883cff9b')","dict(bytes=16773120,sha256='f8098b82879f2259edb98a256c5ba598a12a5d63d93fa8ca2e66b697290babcd')")
 edit("assert len(native)==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==0","assert len(native)+4096==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==4096")
 edit('heptatorch.capacity-souget-zero.root-diagnostic-source-binding.v1','heptatorch.capacity-souget-compact-zero.root-diagnostic-source-binding.v1')
 edit('formal_corrected_profile=','formal_identical_profile=');edit('image_headroom_bytes=0,','image_headroom_bytes=4096,');edit('original_actual_native_processes=3,','original_actual_native_processes=2,reused_original_objects=63,fresh_original_provider_objects=1,')
 raw=s.encode();ast.parse(raw);compile(raw,'BIND_EXISTING_ROOT_DIAGNOSTIC.py','exec');restored=raw
 for row in reversed(steps):
  a,b=row['before_utf8'].encode(),row['after_utf8'].encode();at=row['offset'];assert pin(restored)==row['after']and restored[at:at+len(b)]==b;restored=restored[:at]+a+restored[at+len(b):];assert pin(restored)==row['before']
 assert restored==before;(ROOT/'BIND_EXISTING_ROOT_DIAGNOSTIC.py').write_bytes(raw);(ROOT/'COMPLETE_DIAGNOSTIC_BINDING_DERIVATION.json').write_bytes(enc(dict(before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(raw),whole_utf8=s),steps=steps,native_execution=False)))
 print(json.dumps(dict(controller=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
