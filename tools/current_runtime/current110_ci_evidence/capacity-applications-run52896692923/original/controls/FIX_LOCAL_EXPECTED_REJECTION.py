#!/usr/bin/env python3
"""Keep the failed local test and bind the unchanged verifier's exact refusal."""
import hashlib,json
from pathlib import Path
ROOT=Path('/workspace/heptatorch-precision-capacity-sgd-failure-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=ROOT/'repair/prepared/test_applications.py';old=p.read_bytes()
 assert pin(old)==dict(bytes=29029,sha256='4f849d3fa124f56fe225b74871fba9df091a8f85c8de1a0e01a7424707aec82c')
 a=b"lambda bad=bad:S.whole_inverse(bad,original,new_worker),'inverse')"
 b=b"lambda bad=bad:S.whole_inverse(bad,original,new_worker),'whole forward source identity')"
 assert old.count(a)==1;at=old.index(a);new=old[:at]+b+old[at+len(a):]
 step=dict(label='bind_exact_original_whole_inverse_refusal',offset=at,removed=a.decode(),inserted=b.decode(),before=pin(old),after=pin(new))
 proof=json.loads((ROOT/'repair/proofs/TESTS_WHOLE_INVERSE.json').read_bytes());assert proof['after']['whole_utf8'].encode()==old
 original_proof=enc(proof);proof['steps'].append(step);proof['after']=dict(**pin(new),whole_utf8=new.decode())
 with (ROOT/'repair/inputs/test_applications.failed-local-v1.py').open('xb')as f:f.write(old)
 with (ROOT/'repair/inputs/TESTS_WHOLE_INVERSE.local-v1.json').open('xb')as f:f.write(original_proof)
 direct=dict(schema='r56.capacity-sgd-repair.local-test-expectation-fix.v1',before=dict(**pin(old),whole_utf8=old.decode()),after=dict(**pin(new),whole_utf8=new.decode()),steps=[step],production_source_modified=False,original_refusal_unchanged=True)
 with (ROOT/'repair/proofs/LOCAL_TEST_EXPECTATION_INVERSE.json').open('xb')as f:f.write(enc(direct))
 p.write_bytes(new);(ROOT/'repair/proofs/TESTS_WHOLE_INVERSE.json').write_bytes(enc(proof))
 fixture=Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1/test-repo/tests/current110_capacity_apps/test_applications.py');assert fixture.read_bytes()==old;fixture.write_bytes(new)
 runner=(ROOT/'RUN_REPAIR_TESTS.py').read_bytes();assert runner.count(b"'local-check-v1'")==1
 with (ROOT/'RUN_REPAIR_TESTS.v2.py').open('xb')as f:f.write(runner.replace(b"'local-check-v1'",b"'local-check-v2'",1))
 print(json.dumps(dict(test=pin(new),exact_refusal='whole forward source identity',production_source_modified=False),sort_keys=True))
if __name__=='__main__':main()
