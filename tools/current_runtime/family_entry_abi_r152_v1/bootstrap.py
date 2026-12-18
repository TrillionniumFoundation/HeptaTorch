import hashlib
import json
from pathlib import Path
import runpy
import sys

root = Path('/data/heptatorch-a38-entry-abi-readonly-r152-v1')
raw = json.loads(sys.stdin.read())
assert set(raw) == {'source'}
source = raw['source'].encode('utf-8')
assert len(source) == 12822
assert hashlib.sha256(source).hexdigest() == '245cc9fbc180e621bc735960af71eaee4f15519a1f46ac94041067fa5b04dd0d'
root.mkdir(exist_ok=False)
target = root / 'inspect_actual_abi.py'
with target.open('xb') as stream:
    stream.write(source)
assert target.read_bytes() == source
sys.argv = [str(target), '--build', '/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold/native-first', '--output', str(root / 'report.json')]
runpy.run_path(str(target), run_name='__main__')
assert target.read_bytes() == source
