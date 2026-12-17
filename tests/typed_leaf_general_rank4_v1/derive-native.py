#!/usr/bin/env python3
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
P=Path('/dev/shm/heptatorch-generalrank2925-recovery-v2/restored2912/cold-root/repo/tests/typed_leaf_five_axis2904_v1/run-five.py')
raw=P.read_bytes();assert hashlib.sha256(raw).hexdigest()=='3306dcb0f0b0341729b2d4ed0fc8f8bebac1405e04c2cf79007f2ba5a76e9011'
s=raw.decode();edits=[]
def replace(a,b,count=1):
 global s
 assert s.count(a)==count,(a,s.count(a));s=s.replace(a,b);edits.append(dict(before=a,after=b,count=count))
replace('Run all 4 five-active-axis leaf sessions with the full original numerical and Owner predicates.','Run all 4 general-rank leaf sessions with the full original numerical and Owner predicates.')
replace('b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635','9ab92daea9084ec81ed4c8cf22eb58a2cc9c634ffc7f7fedf6c3af03187a7b7a')
replace('a7ed6eae7501ca206b877dbe7b05d1634e377b1ec2df02455e10cb47dd2535d9','99ac3f3e5c4bc01a08f67ae3c559cc2aacc5d9c4195e1de3509f410726955595')
replace('7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a','1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d')
replace('pentaleaf2912','leafmap2925',2)
replace('PASS_FIVE_ACTIVE_LEAF4_NATIVE_LIFECYCLE','PASS_GENERAL_RANK_LEAF4_NATIVE_LIFECYCLE')
replace('PASS_ACTUAL2912_FIVE_ACTIVE4_COMPLETE_NATIVE_PREDICATES','PASS_ACTUAL2925_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES')
replace('FAIL_FIVE_ACTIVE4_COMPLETE_NATIVE_SUPERVISOR','FAIL_GENERAL_RANK4_COMPLETE_NATIVE_SUPERVISOR')
inverse=s
for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==raw;ast.parse(s)
(R/'run-native.py').write_text(s);(R/'basis-native-supervisor.py').write_bytes(raw)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
report=dict(status='PASS_COMPLETE_ORIGINAL_FIVE_ACTIVE4_NATIVE_SUPERVISOR_INVERSE_ONLY',basis=pin(raw),derived=pin(s.encode()),substitutions=edits,complete_original_source_byte_inverse=True,original900s_timeout_full_inputs_response_and_all_Owner_bytes_CRC_EOF_unchanged=True,actual_native_executed=False)
(R/'native-source-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],derived=report['derived'])))
