import ast,base64,hashlib,json,zlib
from pathlib import Path
P=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge')
Q=Path('/dev/shm/heptatorch-source32-getter-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
report=json.loads((Q/'complete-v1/REPORT.json').read_bytes())
process=json.loads((Q/'complete-v1-execution/PROCESS.json').read_bytes())
assert process['exit_code']==0 and process['timed_out']is False
data=(Q/'complete-v1/COMPLETE_GETTER147_RELATION.json').read_bytes();compressed=(Q/'complete-v1/COMPLETE_GETTER147_RELATION.json.zlib').read_bytes()
assert pin(data)==report['proof']['decoded']and pin(compressed)==report['proof']['compressed']
d=zlib.decompressobj();decoded=d.decompress(compressed,len(data)+1);decoded+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==data
envelope=enc(dict(schema='heptatorch.exact-original-zlib-envelope.v1',compressed=pin(compressed),decoded=pin(data),complete_original_bytes_base64=base64.b64encode(compressed).decode(),single_stream_strictly_decoded=True,recompressed=False))
out=Q/'COMPLETE_GETTER147_RELATION.envelope.json';assert not out.exists();out.write_bytes(envelope)
readonly=json.loads((P/'CURRENT_GETTER_READONLY_CHECKED_WHOLE_INVERSE.json').read_bytes());old=readonly['original_function'].encode();after=readonly['current_function'].encode();x=old
for e in readonly['edits']:
 assert pin(x)==e['whole_before']and x.count(e['before'].encode())==1;x=x.replace(e['before'].encode(),e['after'].encode(),1);assert pin(x)==e['whole_after']
assert x==after==(P/'CURRENT_GETTER_READONLY_CHECKED.py.txt').read_bytes()
for e in reversed(readonly['edits']):
 assert pin(x)==e['whole_after']and x.count(e['after'].encode())==1;x=x.replace(e['after'].encode(),e['before'].encode(),1);assert pin(x)==e['whole_before']
assert x==old
original=(P/'original/CURRENT_GETTER_CONTRACT.py').read_bytes();final=(P/'CURRENT_GETTER147_CONTRACT.py').read_bytes()
assert final.startswith(original)
ot=ast.parse(original);nt=ast.parse(final);nf={n.name:ast.get_source_segment(final.decode(),n)for n in nt.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
preserved=[]
for n in ot.body:
 if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
  before=ast.get_source_segment(original.decode(),n);assert nf[n.name]==before;preserved.append(dict(name=n.name,**pin(before.encode())))
review=dict(status='PASS_WHOLE_GETTER147_PROOF_TRANSPORT_AND_ALL_ORIGINAL_FUNCTIONS',controller=pin(final),original_prefix=pin(original),
 original_functions=preserved,readonly_three_full_edits_replayed_both_directions=True,
 proof=report['proof'],envelope=pin(envelope),strict_single_original_zlib=True,recompressed=False,
 full_SOURCE_admission=None,original32_admission=None,native_admission=None)
dest=Q/'FREEZE_REVIEW.json';assert not dest.exists();dest.write_bytes(enc(review))
print(json.dumps(dict(review=pin(enc(review)),envelope=pin(envelope),original_functions=len(preserved))))
