"""Whole-byte, mode and physical identity capture for this independent build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat


def pin(path):
    assert not path.is_symlink()
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        digest = hashlib.sha256()
        count = 0
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            count += len(chunk)
        after = os.fstat(stream.fileno())
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                         s.st_mtime_ns, s.st_ctime_ns)
    assert stat.S_ISREG(before.st_mode) and fields(before) == fields(after)
    assert count == before.st_size
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode),
                physical=list(fields(before)))


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--compiler', type=Path, required=True)
    p.add_argument('--linker', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--before', type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    source = root/'candidate-v4/tools/current_runtime/source'
    manifest = json.loads((source/'manifest.json').read_bytes())
    paths = [source/'manifest.json', source/'runtime.hepta',
             root/'candidate-v4/tools/current_runtime/build.py',
             root/'candidate-v4/tools/stack_budget/inspect_stack.py',
             a.compiler.resolve(), a.linker.resolve(), Path(__file__).resolve(),
             root/'source/generate.py', root/'source/materialize.py',
             root/'tests/run_mean.py', root/'tests/frozen-matrix.json']
    paths += [source/item['path'] for item in manifest['units']]
    paths += sorted((root/'frozen/bindings/python/heptatorch').glob('*.py'))
    paths += sorted(p for p in (root/'delta-v4').rglob('*') if p.is_file())
    rows = {str(path):pin(path) for path in paths}
    if a.before:
        previous = json.loads(a.before.read_bytes())
        assert previous['files'] == rows
    result = dict(status='PASS_COMPLETE_INPUT_IDENTITIES', files=rows,
                  files_count=len(rows), matched_before=bool(a.before),
                  source_sha256=rows[str(source/'runtime.hepta')]['sha256'],
                  source33_qualified=False, original35_qualified=False)
    assert result['source_sha256'] == '6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1'
    with a.output.open('x') as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key:result[key] for key in ('status','files_count','matched_before','source_sha256')}))


if __name__ == '__main__':
    main()
