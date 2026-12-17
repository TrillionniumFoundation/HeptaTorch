#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'repo/tests/typed_leaf_interleave32_v1'
CURRENT=Path('/tmp/heptatorch-interleaved-leaf2876-c10d-v1')
BUILDER=CURRENT/'repo/tools/current_runtime/typed_leaf_interleave2876_v1/build.py'
def need(ok,message):
    if not ok:raise AssertionError(message)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
need(hashlib.sha256(BUILDER.read_bytes()).hexdigest()=='04b3253a93d56acca9b3792d47b625ca1864a8afc006770084f2f280efc8759c','whole original complete capture producer')
need(hashlib.sha256((SOURCE/'reference.py').read_bytes()).hexdigest()=='49d1b524756b0b579af3f0a5934807353a47eb35b3aac7d367db70d87e5b089e','whole exact fresh reference supervisor')
spec=importlib.util.spec_from_file_location('original2885_capture',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
prefix=Path('/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix')
argv=[sys.executable,'-I','-S','-B',str(SOURCE/'reference.py'),'--python',str(prefix/'bin/python3.12'),
      '--wheel',str(prefix/'pytorch-reference-wheel.whl'),'--fixture',str(SOURCE/'fixture/interleaved32.py'),
      '--basis',str(CURRENT/'repo/tests/typed_leaf_layout2849_v1/fixture-v1/leaf-layout24.py'),
      '--source-admission',str(SOURCE/'source-admission.json'),'--output',str(ROOT/'reference-v1')]
terminal=m.run(argv,ROOT/'reference-supervisor-process',1000)
report=json.loads((ROOT/'reference-v1/qualification.json').read_bytes())
need(report['status']=='PASS_FRESH_INTERLEAVED32_COMPLETE_THREE_LOADED_TORCH_REFERENCE' and report['cases']==32,'actual entire reference qualification')
print(json.dumps(dict(status=report['status'],cases=report['cases'],backward_calls=report['backward_calls'],complete_outer_terminal=terminal)),flush=True)
