#!/usr/bin/env python3
"""Exercise full physical reads without retaining every payload in memory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--reader', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not a.output.exists()
    a.output.mkdir(parents=True)
    raw = a.reader.read_bytes()
    m = types.ModuleType('streaming_F64_inputs_controls')
    m.__file__ = str(a.reader.resolve()); sys.modules[m.__name__] = m
    exec(compile(raw, str(a.reader), 'exec', dont_inherit=True, optimize=0), m.__dict__)
    positives, rejected = [], []

    def reject(name, action):
        try: action()
        except (ValueError, AssertionError, KeyError, OSError) as error:
            rejected.append(dict(name=name, rejected=True, error_type=type(error).__name__, message=str(error)))
        else: raise AssertionError('accepted physical mutation: ' + name)

    def create(name, value=b'whole physical input\n'):
        path = a.output / name
        path.write_bytes(value); path.chmod(0o640)
        return path

    payload = bytes(range(256)) * 4096
    large = create('complete-one-MiB.bin', payload)
    inputs = m.StreamingInputs()
    assert inputs.bind(large, m.sha(payload)) == payload
    assert not hasattr(inputs, 'values')
    assert list(inputs.records) == [str(large)]
    assert inputs.records[str(large)] == dict(bytes=len(payload), sha256=m.sha(payload), mode=0o640)
    assert all(type(v) is not bytes for v in vars(inputs).values())
    inputs.recheck()
    assert inputs.complete_reads == 2
    positives.append('actual_entire_one_MiB_read_and_reread_without_payload_cache')
    m.recheck_original_inputs(inputs.records, inputs.bind)
    assert inputs.complete_reads == 3
    positives.append('whole_original_input_row_recomputed_with_actual_mode')
    reject('incorrect_expected_whole_SHA', lambda: inputs.bind(large, '0' * 64))
    reject('relative_input_path', lambda: m.StreamingInputs().bind(Path('relative-source')))
    sym = a.output / 'symlink.bin'; sym.symlink_to(large)
    reject('symlink_input', lambda: m.StreamingInputs().bind(sym))
    hard = a.output / 'hardlink.bin'; os.link(large, hard)
    reject('multiple_link_input', lambda: m.StreamingInputs().bind(large))
    hard.unlink()

    for name, change in [
            ('same_size_byte_change', lambda path: path.write_bytes(b'X' * path.stat().st_size)),
            ('mode_change', lambda path: path.chmod(0o600)),
            ('byte_identical_inode_replacement', lambda path: replacement(path))]:
        path = create(name)
        bound = m.StreamingInputs(); bound.bind(path)
        change(path)
        reject(name, bound.recheck)

    during = create('change-during-read')
    original_read = Path.read_bytes
    def mutating_read(path):
        value = original_read(path)
        if path == during: path.write_bytes(value + b'changed')
        return value
    Path.read_bytes = mutating_read
    try: reject('physical_identity_changes_during_entire_read', lambda: m.StreamingInputs().bind(during))
    finally: Path.read_bytes = original_read

    path = create('original-record')
    bound = m.StreamingInputs(); value = bound.bind(path)
    original = dict(bound.records[str(path)])
    for name, patch in [('boolean_mode', dict(mode=True)), ('extra_record_field', dict(unrecorded=True)),
                        ('wrong_record_bytes', dict(bytes=len(value) - 1)), ('float_record_bytes', dict(bytes=float(len(value))))]:
        row = dict(original, **patch)
        reject(name, lambda row=row: m.recheck_original_inputs({str(path): row}, bound.bind))
    reject('empty_original_inventory', lambda: m.recheck_original_inputs({}, bound.bind))
    assert len(positives) == 2 and len(rejected) == 13
    assert a.reader.read_bytes() == raw
    result = dict(schema='heptatorch.original35.F64-join-streaming-input-controls.v1',
                  status='PASS_ACTUAL_WHOLE_FILE_AND_PHYSICAL_IDENTITY_CONTROLS_ONLY',
                  producer=dict(path=str(a.reader.resolve()), bytes=len(raw), sha256=m.sha(raw)),
                  control_source_sha256=m.sha(Path(__file__).read_bytes()),
                  positive_controls=positives, rejection_controls=rejected,
                  complete_positive_count=2, complete_rejection_count=13,
                  actual_one_MiB_full_reads=3, original33_executed=False,
                  original_F64_1175_executed=False, native_processes=0, Torch_processes=0)
    (a.output / 'report.json').write_bytes(m.encoded(result))
    print(json.dumps(dict(status=result['status'], positive=2, rejected=13,
                          complete_report_sha256=m.sha(m.encoded(result)))))


def replacement(path):
    value = path.read_bytes(); mode = path.stat().st_mode & 0o7777
    other = path.with_suffix('.replacement')
    other.write_bytes(value); other.chmod(mode); other.replace(path)


if __name__ == '__main__':
    main()
