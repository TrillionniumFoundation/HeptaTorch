"""Complete byte identities and explicit physical-path bindings for fixed Torch CI."""
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat

PINS_SHA = '9f4156dab1bbd58e5943f4633717d6fd18acc5b7c2e04c81816af4a789879e7c'
CHUNK = 1 << 20

def need(value, message):
    if not value:
        raise AssertionError(message)

def bytes_pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fields(value):
    return [value.st_dev, value.st_ino, value.st_size, value.st_mode,
            value.st_mtime_ns, value.st_ctime_ns]

def identity(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary complete physical input')
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as source:
        while block := source.read(CHUNK):
            count += len(block)
            digest.update(block)
    after = path.lstat()
    need(fields(before) == fields(after) and count == after.st_size, 'whole file stable through complete EOF')
    return dict(path=str(path), bytes=count, sha256=digest.hexdigest(),
                mode=stat.S_IMODE(after.st_mode), identity=fields(after), nlink=after.st_nlink)

def simple(row):
    return {name: row[name] for name in ('bytes', 'sha256')}

def read(path, expected=None):
    before = identity(path)
    raw = Path(path).read_bytes()
    need(bytes_pin(raw) == simple(before) and identity(path) == before, 'entire source bytes and identity stable')
    need(expected is None or bytes_pin(raw) == expected, 'fixed complete source bytes')
    return raw

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def save(path, value):
    path = Path(path)
    with path.open('xb') as target:
        target.write(encode(value))
    return identity(path)

def safe(name):
    relative = PurePosixPath(name)
    need(name and not relative.is_absolute() and '..' not in relative.parts
         and str(relative) == name and '\\' not in name, 'contained canonical relative path')
    return relative

def load_pins(directory):
    raw = read(Path(directory) / 'pins.json')
    need(bytes_pin(raw)['sha256'] == PINS_SHA, 'entire immutable official source and archive pins')
    return json.loads(raw)

def module(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(Path(result.__file__).resolve(strict=True) == path, 'module retains its real complete physical source')
    return result

def source_manifest(directory, expected_sha):
    directory = Path(directory).resolve(strict=True)
    raw = read(directory / 'source-manifest.json')
    need(bytes_pin(raw)['sha256'] == expected_sha, 'caller fixed complete source manifest')
    manifest = json.loads(raw)
    names = set(manifest['files'])
    paths = list(directory.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),
         'ordinary complete contained producer directories and files')
    need({p.relative_to(directory).as_posix() for p in paths if p.is_file()} == names | {'source-manifest.json'},
         'all and only complete current producer files')
    rows = {}
    for name, expected in sorted(manifest['files'].items()):
        path = directory / safe(name)
        row = identity(path)
        need(simple(row) == {key: expected[key] for key in ('bytes', 'sha256')}, 'whole current producer')
        raw = read(path, simple(row))
        need(hashlib.sha1(('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest() == expected['blob'],
             'current producer matches complete immutable Git blob')
        rows[str(path)] = row
    rows[str(directory / 'source-manifest.json')] = identity(directory / 'source-manifest.json')
    return rows

def unchanged(rows):
    for name, expected in rows.items():
        need(identity(name) == expected, 'every complete bound original input remains physically unchanged')

def physical_files(root):
    root = Path(root).resolve(strict=True)
    paths = sorted(root.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),
         'no symbolic or special file in the complete physical installation')
    return {p.relative_to(root).as_posix(): p for p in paths if p.is_file()}

def complete_receipt(receipt, command):
    return (receipt.get('started') is True and receipt.get('argv') == [str(v) for v in command]
            and receipt.get('exit_code') == 0 and receipt.get('stdout_EOF') is True
            and receipt.get('stderr_EOF') is True and receipt.get('stderr_bytes') == 0
            and receipt.get('forced_cleanup') is False and not receipt.get('timed_out')
            and not receipt.get('error') and not receipt.get('execution_error')
            and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups')
            and not receipt.get('running_descendants_after_cleanup'))
