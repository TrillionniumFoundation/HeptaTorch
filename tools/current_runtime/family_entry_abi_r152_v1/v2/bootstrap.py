import hashlib
import json
from pathlib import Path
import runpy
import sys

root = Path('/data/heptatorch-a38-entry-abi-readonly-r152-v2')
raw = json.loads(sys.stdin.read())
assert set(raw) == {'source'}
source = raw['source'].encode('utf-8')
assert len(source) == 18419
assert hashlib.sha256(source).hexdigest() == '145f8003886a252a1072f84317c4782411be5f314265d2ba29e7263979fcbe8c'
root.mkdir(exist_ok=False)
target = root / 'inspect_actual_abi.py'
with target.open('xb') as stream:
    stream.write(source)
assert target.read_bytes() == source
sys.argv = [str(target), '--build', '/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold/native-first', '--output', str(root / 'report.json')]
runpy.run_path(str(target), run_name='__main__')
assert target.read_bytes() == source
