#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'repo/tests/typed_leaf_general2912_v1/binding.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='99ac3f3e5c4bc01a08f67ae3c559cc2aacc5d9c4195e1de3509f410726955595'
s=importlib.util.spec_from_file_location('exact_actual2925_complete_reader',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
result=m.bind(R/'cold-v2/build.json',R/'cold-v2/native/heptatorch')
(R/'binding.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','functions','source_sha256','native_sha256','objects','native_processes','exact_full_artifact_reader','exact_source_reconstructed','independent_complete_parent_byte_inverse','complete_outer_build')}))
