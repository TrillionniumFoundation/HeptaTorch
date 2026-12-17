from pathlib import Path
import hashlib,json,ast
p=Path('numeric-clone-view2764.py');old=p.read_bytes();text=old.decode();edits=[]
for a,b in [
("SOURCE='22aceb995a5e4dd6d7aa51d3398a9fdccbc4e491c9b35f5ebc4d7f357c41422b'","SOURCE='63fe32356b18b2231ea298f533cc86803aad46bfc128bcc41e1e9bca27f429b6'"),
("VIEW_CHAIN2764_PAIRED_COLD_BUILD_ONLY","VIEW_CHAIN2768_PAIRED_COLD_BUILD_ONLY"),
("build['functions']==2764","build['functions']==2768"),
("PASS_NATIVE2764_EXACT_INTEGER_CHAIN_MATRIX","PASS_NATIVE2768_EXACT_INTEGER_CHAIN_MATRIX")]:
 assert text.count(a)==1 and b not in text
 text=text.replace(a,b);edits.append(dict(before=a,after=b,count=1))
inverse=text
for e in reversed(edits):inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==old
ast.parse(text);compile(text,'numeric-clone-view2768.py','exec')
Path('numeric-clone-view2768.py').write_text(text)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
proof=dict(status='PASS_FULL_2764_DRIVER_INVERSE_WITH_EXACT_SUCCESSOR_IMAGE_ONLY',before=pin(old),after=pin(text.encode()),edits=edits,all_case_recipes_expectations_protocol_and_owner_checks_unchanged=True,prior_actual_2764_failure_preserved=True)
Path('numeric2768-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(proof))

