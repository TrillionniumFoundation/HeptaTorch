"""Materialize one complete frozen observer package and execute it once."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and len(sys.argv) == 3, 'frozen isolated launch')
    raw = sys.stdin.buffer.read(1048577)
    need(len(raw) <= 1048576 and pin(raw) == dict(bytes=int(sys.argv[2]), sha256=sys.argv[1]), 'whole pinned launch packet')
    package = json.loads(raw)
    need(package['schema'] == 'heptatorch.actual-a38-family-lifecycle-launch.r152.v1', 'one original launch schema')
    root = Path(package['root'])
    need(root.is_absolute() and root.resolve() == root and not root.exists(), 'fresh canonical launch directory')
    config = json.loads(package['files']['config.json']['text'])
    need(config['repository'] == str(root / 'repository') and config['output'] == str(root / 'observer-output')
         and config['lifecycle_output'] == str(root / 'driver-output'), 'separate fixed source and result directories')
    target = root / 'repository/tools/current_runtime/family_watchpoint_r152_v1/server.py'
    need(config['command'][4] == str(target.with_name('lifecycle.py'))
         and config['command'][5:] == ['--config', str(root / 'config.json')], 'fixed actual control command')
    files = {}
    for relative, row in package['files'].items():
        path = Path(relative)
        need(not path.is_absolute() and all(p not in ('.', '..') for p in path.parts), 'confined stage path')
        data = row['text'].encode()
        need(pin(data) == row['pin'] and row['mode'] == 0o644, 'whole frozen source bytes and mode')
        if relative != 'config.json':
            need(config['fixed_inputs'][str(root / relative)] == dict(**row['pin'], mode=row['mode']), 'configuration binds every staged source')
        files[relative] = data
    expected = {str(Path(path).relative_to(root)) for path in config['fixed_inputs'] if Path(path).is_relative_to(root)}
    need(set(files) == expected | {'config.json'}, 'complete stage population without omitted or extra inputs')
    root.mkdir(parents=True, exist_ok=False)
    for relative, data in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(0o644)
        need(path.read_bytes() == data and stat.S_IMODE(path.stat().st_mode) == 0o644, 'whole staged file readback')
    (root / 'launch-packet.json').write_bytes(raw)
    receipt = dict(schema='heptatorch.actual-a38-family-lifecycle-stage.r152.v1', package=pin(raw),
                   files={name: pin(data) for name, data in files.items()}, all_staged_bytes_reread=True)
    (root / 'stage-readback.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    need((root / 'launch-packet.json').read_bytes() == raw, 'whole original launch packet readback')
    print(json.dumps(dict(stage='COMPLETE_FROZEN_OBSERVER_INPUTS', root=str(root), package=pin(raw))), flush=True)
    os.execv(config['python'], [config['python'], '-I', '-S', '-B', str(target), '--config', str(root / 'config.json')])


if __name__ == '__main__':
    main()
