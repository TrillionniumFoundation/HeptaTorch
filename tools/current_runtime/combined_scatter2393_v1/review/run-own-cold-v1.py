"""Run this combined candidate's new cold once with the unchanged supervisor."""
from pathlib import Path
import importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[1]
directory=ROOT/'review/cold-process-v1'
assert not directory.exists() and not (ROOT/'own-cold-v1').exists()
directory.mkdir()
s=importlib.util.spec_from_file_location('combined2393_original_process',ROOT/'repository/tests/current_runtime_process.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
argv=['/usr/bin/python3','-I','-S','-B',str(ROOT/'cold-v1/build.py'),
      '--source-report-sha256','c8722e1cd50941550de9545f2392bd98fa598b8f6e67336667aa4aa6ac834c39',
      '--cold-source-lock-sha256','a2add904dc1e378589e6d90487d41618553651f459b1719345d0b4d9fec2c2c5']
receipt=m.execute(argv,directory,2300,cwd=ROOT,mirror_stderr=True)
print(json.dumps(dict(schema='heptatorch.combined-scatter2393.original-cold-process.v1',receipt=receipt),sort_keys=True))
sys.exit(receipt['exit_code'])
