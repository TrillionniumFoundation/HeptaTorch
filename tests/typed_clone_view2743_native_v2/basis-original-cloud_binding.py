import hashlib,importlib.util,json,sys
from pathlib import Path
def need(value, rule):
    if not value:
        raise ValueError(rule)

def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'ordinary complete input: ' + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, 'file stable through full read: ' + str(path))
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name, sha=None):
    path = Path(path)
    before = identity(path)
    need(sha is None or before['sha256'] == sha, 'whole fixed source: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    need(identity(path) == before, 'complete producer stable through loading')
    return value

def save(path, value):
    with Path(path).open('x') as out:
        out.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def inventory(root):
    result = {}
    for path in sorted(Path(root).rglob('*')):
        need(not path.is_symlink(), 'ordinary complete source or evidence tree')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result

def configure_transport():
    path=Path('/data/heptatorch-26f138-native-retained-public-boundaries2611-v1/source/tests/retained_public_boundaries_unified_v1/binding.py')
    binding=load(path,'cloud2732_complete_original_boundary_binding','87d9a6cd3b21277907367806605f21db766dbe678d498b4d226d1d16b2cffba8')
    profile,adapter,replay,controls,proof,sources=binding.configure()
    proof=dict(proof,new_cloud_transport_only=True,unrelated_original168_720_references_not_reexecuted=True)
    return adapter,proof,sources
