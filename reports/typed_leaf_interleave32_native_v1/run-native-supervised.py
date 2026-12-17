#!/usr/bin/env python3
import hashlib,importlib.util,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'repo/tests/typed_leaf_interleave32_v1'
CURRENT=Path('/tmp/heptatorch-interleaved-leaf2876-c10d-v1')
BUILDER=CURRENT/'repo/tools/current_runtime/typed_leaf_interleave2876_v1/build.py'
def need(ok,message):
    if not ok:raise AssertionError(message)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
need(hashlib.sha256(BUILDER.read_bytes()).hexdigest()=='04b3253a93d56acca9b3792d47b625ca1864a8afc006770084f2f280efc8759c','whole original complete capture producer')
need(hashlib.sha256((SOURCE/'run.py').read_bytes()).hexdigest()=='5ad44fd7f83b03830779dcfe89e5ec8313ec8f0d681539ef7eb54380b02ff345','entire original-supervisor inverse')
reference=json.loads((ROOT/'reference-v1/qualification.json').read_bytes())
need(reference['status']=='PASS_FRESH_INTERLEAVED32_COMPLETE_THREE_LOADED_TORCH_REFERENCE' and reference['cases']==32,'actual complete fresh32 reference')
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]})
spec=importlib.util.spec_from_file_location('original2885_capture',BUILDER);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
argv=[sys.executable,'-I','-S','-B',str(SOURCE/'run.py'),'--build',str(CURRENT/'cold-v1'),
      '--fixture',str(SOURCE/'fixture/interleaved32.py'),'--reference',str(ROOT/'reference-v1/actual/report.json'),
      '--binding',str(CURRENT/'repo/tests/typed_leaf_interleave2876_v1/binding.py'),'--output',str(ROOT/'native2885-v1')]
terminal=m.run(argv,ROOT/'native-supervisor-process',1100)
report=json.loads((ROOT/'native2885-v1/qualification.json').read_bytes())
need(report['status']=='PASS_ACTUAL2885_INTERLEAVED32_COMPLETE_NATIVE_PREDICATES' and report['cases']==32,'actual complete new32 numerical qualification')
print(json.dumps(dict(status=report['status'],cases=report['cases'],backward_calls=report['backward_calls'],frames=report['frames'],owner_observations=report['owner_observations'],complete_outer_terminal=terminal)),flush=True)
