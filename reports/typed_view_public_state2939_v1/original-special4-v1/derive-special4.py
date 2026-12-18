import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
old=Path('/dev/shm/heptatorch-view-countdiv2937-c10d-v1/repository/tests/typed_view_countdiv2937_v1/run-special4.py').read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(old)==dict(bytes=6153,sha256='70240513c5b275e22eaef7efa4807fb1af2af6b7337be1f14d5deaf08ae335f2')
new=old;edits=[]
for a,b in [('8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db','5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'),('691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5','f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65'),('PASS_ACTUAL2937_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2939_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES')]:
 assert new.count(a.encode())==1 and b.encode()not in new;new=new.replace(a.encode(),b.encode());edits.append(dict(before=a,after=b,count=1))
inverse=new
for e in reversed(edits):assert inverse.count(e['after'].encode())==1;inverse=inverse.replace(e['after'].encode(),e['before'].encode())
assert inverse==old;ast.parse(new)
proof=dict(status='PASS_COMPLETE2939_SPECIAL4_SUPERVISOR_SOURCE_INVERSE_ONLY',basis=pin(old),source=pin(new),edits=edits,whole_original_supervisor_inverse=True,all_original_numeric_Version_physical_storage_held_Owner_release_assertions_unchanged=True,original900s_inner_deadline_unchanged=True,actual_numeric_executed_by_derivation=False)
rows={'run-special4.py':new,'basis-run-special4-2937.py':old,'special4-source-inverse.json':(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()}
target=R/'repository/tests/typed_view_public_state2939_v1'
for name,b in rows.items():
 with (target/name).open('xb')as f:f.write(b)
payload={name:dict(text=b.decode('ascii'),**pin(b))for name,b in rows.items()}
raw=(json.dumps(payload,sort_keys=True,indent=2)+'\n').encode();(R/'special4-launch-payload.json').write_bytes(raw)
print(json.dumps(dict(source=pin(new),payload=pin(raw),original_supervisor_entire_inverse=True)))
