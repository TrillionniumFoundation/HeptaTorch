#!/usr/bin/env python3
import hashlib,importlib.util,json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parent;C=Path('/tmp/heptatorch-interleaved-leaf2876-c10d-v1')
B=C/'repo/tools/current_runtime/typed_leaf_interleave2876_v1/build.py'
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert hashlib.sha256(B.read_bytes()).hexdigest()=='04b3253a93d56acca9b3792d47b625ca1864a8afc006770084f2f280efc8759c'
assert hashlib.sha256((R/'run.py').read_bytes()).hexdigest()=='870428b8b1ee140fa21228095efe25f9e0fa69d339d7e231a73ff742a4bfdaad'
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
s=importlib.util.spec_from_file_location('original2885_capture',B);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
t=m.run([sys.executable,'-I','-S','-B',str(R/'run.py'),'--build',str(C/'cold-v1'),'--binding',str(C/'repo/tests/typed_leaf_interleave2876_v1/binding.py'),
 '--fixture',str(R/'original-reference/fixture-v1/leaf-layout24.py'),'--reference',str(R/'original-reference/reference-v1/actual/report.json'),'--output',str(R/'native-v1')],R/'supervisor-process',1100)
q=json.loads((R/'native-v1/qualification.json').read_bytes());assert q['status']=='PASS_ACTUAL2885_ORIGINAL_LAYOUT24_COMPLETE_NATIVE_PREDICATES' and q['cases']==24
print(json.dumps(dict(status=q['status'],cases=q['cases'],backward_calls=q['backward_calls'],frames=q['frames'],owner_observations=q['owner_observations'],outer_terminal=t)),flush=True)
