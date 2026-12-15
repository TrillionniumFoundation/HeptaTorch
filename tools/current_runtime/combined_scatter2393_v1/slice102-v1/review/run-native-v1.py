"""Execute one new frozen60007 finite batch with original process supervision."""
from pathlib import Path
import importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'slice102-v1'
directory=HERE/'review/native-process-v1';output=HERE/'native-v1'
assert not directory.exists() and not output.exists()
directory.mkdir()
s=importlib.util.spec_from_file_location('combined2393_slice_scatter60007_finite_original_process',HERE/'original-process.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
argv=['/usr/bin/python3','-I','-S','-B',str(HERE/'qualification/qualify.py'),
 '--repository',str(ROOT/'repository'),'--source-package',str(ROOT),
 '--build-report',str(ROOT/'own-cold-v1/native/build.json'),
 '--binary',str(ROOT/'own-cold-v1/native/heptatorch'),'--output',str(output),
 '--source-lock-sha256','09a635731abcff68ac36399b0c320da599d87b9c11d9d0d3a7dd6c4705e6e951']
receipt=m.execute(argv,directory,600,cwd=ROOT,mirror_stderr=True)
print(json.dumps(dict(schema='heptatorch.combined2393.slice-scatter60007.original-finite-process.v1',receipt=receipt),sort_keys=True))
sys.exit(receipt['exit_code'])
