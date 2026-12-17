import importlib.util,json,sys
from pathlib import Path
root=Path('/tmp/HeptaTorch-fresh13-source-check-v2/HeptaTorch')
spec=importlib.util.spec_from_file_location('unchanged_source_process',root/'tests/current_runtime_process.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
out=Path('/tmp/HeptaTorch-fresh13-source-check-v2/source-check-execution-v2')
out.mkdir()
(out/'process').mkdir()
command=[sys.executable,'-I','-S','-B',str(root/'tools/ci/inplace_fresh_reference_v1/source_preflight.py'),str(out/'output')]
receipt=m.execute(command,out/'process',120,cwd=root,mirror_stderr=False)
(out/'process.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True))
sys.exit(receipt['exit_code'])
