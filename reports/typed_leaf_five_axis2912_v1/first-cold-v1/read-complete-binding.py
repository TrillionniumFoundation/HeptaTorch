#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
path=ROOT/'repo/tests/typed_leaf_five_axis2904_v1/binding.py'
raw=path.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a7ed6eae7501ca206b877dbe7b05d1634e377b1ec2df02455e10cb47dd2535d9'
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
spec=importlib.util.spec_from_file_location('actual2912_complete_frozen_artifact_binding',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
r=m.bind(ROOT/'cold/build.json',ROOT/'cold/native/heptatorch')
assert r['status']=='PASS_COMPLETE_TYPED_LEAF_FIVE_AXIS2912_BUILD_BINDING'and r['functions']==2912 and r['objects']==55 and r['native_processes']==56
assert r['exact_full_artifact_reader']and r['exact_source_reconstructed']and r['independent_complete_parent_byte_inverse']and r['independent_complete_2895_ancestor_byte_inverse']
assert r['complete_outer_build']==dict(inputs=17,processes=3,all_three_outer_processes_read_completely=True)
assert path.read_bytes()==raw
(ROOT/'complete-build-binding.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:r[k]for k in ['status','functions','source_sha256','native_sha256','objects','native_processes','complete_outer_build']}),flush=True)
