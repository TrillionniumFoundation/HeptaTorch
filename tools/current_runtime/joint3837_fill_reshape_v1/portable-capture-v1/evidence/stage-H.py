import hashlib, importlib.util, json, os, sys
from pathlib import Path

ROOT = Path('/tmp/HeptaTorch-portable-parent3836-capture-readback-H-v1')
PAYLOAD = Path('/tmp/HeptaTorch-joint3837-ad84-f64-complete235-publication-H-v1/payload.json')
PREFIX = 'tools/current_runtime/joint3837_fill_reshape_v1/evidence/current-body-capture-v1/'


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes() == raw


os.umask(0o022)
request = json.load(sys.stdin)
script = request['source'].encode()
assert pin(script) == request['source_pin']
raw = PAYLOAD.read_bytes()
assert pin(raw) == dict(bytes=5816704, sha256='f51ccdd5ab441e64f77935ee708cb37f070e41df27ba671abf72456c5150ba61')
rows = [row for row in json.loads(raw)['rows'] if row['path'].startswith(PREFIX)]
assert len(rows) == 12 and len({row['path'] for row in rows}) == 12
ROOT.mkdir(exist_ok=False)
write(ROOT / 'restore_capture.py', script)
for row in rows:
    content = row['content'].encode()
    assert pin(content) == {key: row[key] for key in ('bytes', 'sha256')}
    assert hashlib.sha1(b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest() == row['git_blob']
    write(ROOT / 'repository' / row['path'], content)
spec = importlib.util.spec_from_file_location('complete_portable_capture', ROOT / 'restore_capture.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
report = module.restore(ROOT / 'repository', ROOT / 'actual',
                        Path('/tmp/HeptaTorch-joint3836-public-Make-v1/actual/source/aggregate.hepta'))
assert report['aggregate_bodies_checked'] == 3836 and report['selected_bodies'] == 280
assert pin(PAYLOAD.read_bytes()) == pin(raw)
print(json.dumps({key: report[key] for key in ('status', 'selected_bodies', 'full_index_functions',
                   'aggregate_bodies_checked', 'whole_aggregate_supplied')}, sort_keys=True), flush=True)
