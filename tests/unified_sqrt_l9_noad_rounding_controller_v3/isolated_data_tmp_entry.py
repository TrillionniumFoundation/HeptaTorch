#!/usr/bin/env python3
"""Run one unchanged isolated gate with an explicit /data temporary directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import traceback

MAP_SHA256 = '5f3325f05250dfcd78cca57aa99a9e04163edc5ccff5c340f3969140bf77f0f9'
ROOT = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--temporary-root', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--source-map', type=Path, required=True)
    parser.add_argument('target', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert args.target and args.target[0] == '--' and len(args.target) >= 2
    target_argv = args.target[1:]
    target = Path(target_argv[0]).resolve(strict=True)
    assert target.is_relative_to(ROOT / 'source/tests') and not target.is_symlink()
    assert target.name in {'native.py', 'read.py', 'route-native.py', 'route-read.py'}
    raw_map = args.source_map.read_bytes()
    assert identity(raw_map) == dict(bytes=41056, sha256=MAP_SHA256)
    source_map = json.loads(raw_map)
    assert len(source_map['files']) == 34
    def snapshot():
        result = {}
        for row in source_map['files']:
            path = Path(row['desktop_path'])
            assert path.is_absolute() and path.is_relative_to(ROOT / 'source')
            assert path.is_file() and not path.is_symlink()
            raw = path.read_bytes()
            observed = identity(raw)
            assert observed == {key: row[key] for key in ('bytes', 'sha256')}
            result[str(path)] = observed
        assert len(result) == 34 and str(target) in result
        assert args.source_map.read_bytes() == raw_map
        return result
    before = snapshot()
    temporary = args.temporary_root.absolute()
    assert temporary.is_relative_to(Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-rounding-successor-scratch-v3'))
    temporary.mkdir(parents=True, exist_ok=False)
    assert temporary.resolve(strict=True) == temporary
    assert temporary.stat().st_dev == Path('/data').stat().st_dev
    assert temporary.stat().st_dev != Path('/tmp').stat().st_dev
    tempfile.tempdir = str(temporary)
    assert tempfile.gettempdir() == str(temporary)
    # The fixed child environment in the original supervisor cannot undo this
    # in-process selection. The original gate and reader files remain unchanged.
    original_entry = Path(__file__).read_bytes()
    physical_argv = Path('/proc/self/cmdline').read_bytes().split(b'\0')
    record = dict(schema='heptatorch.unified-l9.rounding-successor-data-temp-entry.v3',
        status='FAIL_INCOMPLETE', target_argv=target_argv,
        physical_argv=[value.decode() for value in physical_argv if value],
        target=before[str(target)], entry=identity(original_entry),
        source_map=identity(raw_map), complete_gate_source_files=34,
        temporary_root=str(temporary), temporary_device=temporary.stat().st_dev,
        source_files_before=before, original_gate_sources_modified=False,
        numerical_predicates_modified=False, original_process_supervisor_modified=False)
    exit_code = 1
    try:
        sys.argv = target_argv
        try:
            runpy.run_path(str(target), run_name='__main__')
            exit_code = 0
        except SystemExit as error:
            exit_code = error.code if isinstance(error.code, int) else (0 if error.code is None else 1)
            if error.code is not None and not isinstance(error.code, int):
                record['system_exit_message'] = str(error.code)
        record.update(status='COMPLETE_ORIGINAL_GATE_ENTRY', target_exit_code=exit_code)
    except BaseException as error:
        record.update(status='FAIL_ORIGINAL_GATE_ENTRY', error=dict(type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        after = snapshot()
        assert before == after and Path(__file__).read_bytes() == original_entry
        assert tempfile.gettempdir() == str(temporary)
        record.update(all_34_successor_source_files_unchanged=True,
            source_files_after=after, source_map_unchanged=True, entry_source_unchanged=True)
        with args.receipt.open('x') as output:
            output.write(json.dumps(record, sort_keys=True, indent=2) + '\n')
    return exit_code

if __name__ == '__main__':
    raise SystemExit(main())
