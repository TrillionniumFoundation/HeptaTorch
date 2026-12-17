#!/usr/bin/env python3
"""Source/input boundary controls only; no HIA, Torch or numerical executions."""
import argparse
import copy
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import sys
import tarfile
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--producer', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--original-repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.version_info[:2] == (3, 12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    forbidden = []

    def guard(event, values):
        if event in ('subprocess.Popen', 'os.fork', 'os.forkpty', 'os.exec', 'os.posix_spawn', 'ctypes.dlopen'):
            forbidden.append(event)
            raise AssertionError('process/native load forbidden during input-only controls')
    sys.addaudithook(guard)
    assert not args.output.exists()
    args.output.mkdir(parents=True)
    source = args.producer.read_bytes()
    subject = types.ModuleType('full35_materialization_control_subject')
    subject.__file__ = str(args.producer.resolve())
    exec(compile(source, subject.__file__, 'exec'), subject.__dict__)
    lock_raw = (args.producer.parent / 'inputs.json').read_bytes()
    assert subject.sha(lock_raw) == subject.LOCK_SHA
    lock = subject.strict_json(lock_raw)
    capsule = args.producer.parent / lock['capsule']['path']
    raw = capsule.read_bytes()
    assert subject.sha(raw) == lock['capsule']['sha256']
    with tarfile.open(fileobj=io.BytesIO(lzma.decompress(raw)), mode='r:') as archive:
        members = [(copy.copy(m), archive.extractfile(m).read()) for m in archive]
    assert len(members) == 55
    records = []

    def positive(name, call):
        value = call()
        records.append(dict(name=name, expected='accept', accepted=True))
        return value

    def negative(name, call, expected):
        try:
            call()
        except (ValueError, EOFError, lzma.LZMAError, FileNotFoundError) as error:
            assert any(x in str(error) for x in expected), (name, str(error), expected)
            records.append(dict(name=name, expected='reject', rejected=True,
                                exception_type=type(error).__name__, error=str(error)))
        else:
            raise AssertionError('control was accepted: ' + name)

    def package(rows):
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode='w', format=tarfile.PAX_FORMAT) as archive:
            for member, content in rows:
                archive.addfile(member, io.BytesIO(content) if member.isfile() else None)
        return lzma.compress(output.getvalue(), format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=0)

    def capsule_control(name, change, expected):
        entries = [(copy.copy(member), content) for member, content in members]
        changed_lock = copy.deepcopy(lock)
        data = change(entries, changed_lock)
        if data is None:
            data = package(entries)
        changed_lock['capsule']['sha256'] = subject.sha(data)
        changed_lock['capsule']['bytes'] = len(data)
        path = args.output / (name + '.tar.xz')
        path.write_bytes(data)
        negative(name, lambda: subject.extract_capsule(path, changed_lock,
                 args.output / (name + '-decoded'), subject.Inputs()), expected)

    complete = positive('complete-original55-capsule', lambda: subject.extract_capsule(capsule, lock,
                        args.output / 'positive-complete55', subject.Inputs()))
    assert complete['files'] == 55 and complete['payload_bytes'] == 4442848

    def changed_bytes(rows, value):
        member, content = rows[0]
        rows[0] = (member, bytes([content[0] ^ 1]) + content[1:])
    capsule_control('member-full-bytes-with-refreshed-outer', changed_bytes, ['every entire original capsule member'])
    capsule_control('wrong-member-mode', lambda rows, value: setattr(rows[0][0], 'mode', rows[0][0].mode ^ 0o111),
                    ['every entire original capsule member'])
    capsule_control('duplicate-member', lambda rows, value: rows.insert(1, rows[0]), ['one declared ordinary'])

    def escaping(rows, value):
        rows[0][0].name = '../not-allowed'
    capsule_control('parent-path-escape', escaping, ['canonical relative file path'])

    def alias(rows, value):
        rows[0][0].name = rows[0][0].name.replace('/', '//', 1)
    capsule_control('noncanonical-alias', alias, ['canonical relative file path'])

    def link(rows, value):
        rows[0][0].type = tarfile.SYMTYPE
        rows[0][0].size = 0
        rows[0][0].linkname = '/tmp/forbidden'
    capsule_control('symlink-member', link, ['one declared ordinary'])

    def hardlink(rows, value):
        rows[0][0].type = tarfile.LNKTYPE
        rows[0][0].size = 0
        rows[0][0].linkname = rows[1][0].name
    capsule_control('hardlink-member', hardlink, ['one declared ordinary'])

    def wrong_git(rows, value):
        value['capsule']['files'][rows[0][0].name]['git_blob_sha1'] = '0' * 40
    capsule_control('wrong-whole-Git-object', wrong_git, ['complete original Git blob object'])

    def incomplete(rows, value):
        rows.pop()
    capsule_control('omitted-final-original', incomplete, ['all fifty-five fixed source files'])

    def wrong_total(rows, value):
        value['capsule']['payload_bytes'] += 1
    capsule_control('wrong-total-original-bytes', wrong_total, ['all fifty-five fixed source files'])
    capsule_control('second-XZ-stream', lambda rows, value: raw + lzma.compress(b''), ['one complete XZ stream'])
    capsule_control('truncated-XZ', lambda rows, value: raw[:-12], ['one complete XZ stream'])

    def boolean_count(rows, value):
        value['capsule']['file_count'] = True
    capsule_control('boolean-file-count', boolean_count, ['entire fixed original-input capsule'])

    data = args.output / 'physical.bin'
    data.write_bytes(b'fixed complete input\x00\xff')
    inputs = subject.Inputs()
    row = positive('complete-physical-input', lambda: inputs.scan(data))
    positive('whole-input-recheck', inputs.recheck)
    data.write_bytes(b'changed complete input\x00\xff')
    negative('changed-after-first-bind', inputs.recheck, ['complete file SHA'])
    data.write_bytes(b'fixed complete input\x00\xff')
    negative('restored-bytes-new-physical-epoch', inputs.recheck, ['complete final input recheck'])
    linked = args.output / 'physical-hardlink.bin'
    os.link(data, linked)
    negative('multiple-hardlinks', lambda: subject.complete_file(data), ['one independent regular file'])
    linked.unlink()
    linkpath = args.output / 'physical-symlink.bin'
    linkpath.symlink_to(data)
    negative('physical-symlink', lambda: subject.complete_file(linkpath), ['canonical physical file'])
    linkpath.unlink()
    negative('JSON-duplicate-key', lambda: subject.strict_json(b'{"a":1,"a":2}'), ['no duplicate JSON fields'])
    negative('JSON-nonfinite', lambda: subject.strict_json(b'{"a":NaN}'), ['NaN'])
    assert not subject.same({'x': 1}, {'x': True})
    assert not subject.same({'x': 1}, {'x': 1.0})
    positive('JSON-scalar-type-preserved', lambda: subject.need(not subject.same([1], [True]), 'strict JSON'))

    candidate = subject.files(args.candidate)
    originals = subject.files(args.original_repository)
    original_result = positive('all206-whole-observer-inverses', lambda: subject.restore_observers(
        candidate, originals, subject.Inputs(), lock))
    config, config_raw, _, _, inverses = original_result
    assert len(inverses) == 206 and all(row['whole_file_inverse_exact'] for row in inverses.values())
    records_raw = candidate[subject.RECORDS].read_bytes()
    original_records = subject.strict_json(records_raw)
    name = next(n for n, r in original_records['files'].items()
                if r['stages'] and r['stages'][-1]['replacements'])

    def source_control(label, change, expected):
        current = dict(candidate)
        history = dict(originals)
        cfg = copy.deepcopy(config)
        rec = copy.deepcopy(original_records)
        local_lock = copy.deepcopy(lock)
        folder = args.output / label
        folder.mkdir()
        change(current, history, cfg, rec, local_lock, folder)
        recraw = subject.encoded(rec)
        cfg['derivations_sha256'] = subject.sha(recraw)
        current[subject.RECORDS] = folder / 'derivations.json'
        current[subject.CONFIG] = folder / 'run-config.json'
        current[subject.RECORDS].write_bytes(recraw)
        current[subject.CONFIG].write_bytes(subject.encoded(cfg))
        negative(label, lambda: subject.restore_observers(current, history, subject.Inputs(), local_lock), expected)

    def bool_edit(current, history, cfg, rec, value, folder):
        rec['files'][name]['stages'][-1]['replacements'][0]['count'] = True
    source_control('source-boolean-replacement-count', bool_edit, ['one exact entire source inverse anchor'])

    def omit_stage(current, history, cfg, rec, value, folder):
        rec['files'][name]['stages'] = []
    source_control('source-drop-complete-stage-chain', omit_stage, ['every original observer byte'])

    def refreshed_body(current, history, cfg, rec, value, folder):
        raw = b'# Source control changes a full observer.\n' + current[name].read_bytes()
        path = folder / 'changed-observer.py'
        path.write_bytes(raw)
        current[name] = path
        rec['files'][name]['derived_sha256'] = subject.sha(raw)
        for stage in reversed(rec['files'][name]['stages']):
            stage['derived_sha256'] = subject.sha(raw)
            for edit in reversed(stage['replacements']):
                raw = raw.replace(edit['after'].encode(), edit['before'].encode(), 1)
            stage['original_sha256'] = subject.sha(raw)
        rec['files'][name]['original_sha256'] = subject.sha(raw)
    source_control('source-body-with-all-stage-hashes-refreshed', refreshed_body, ['same fixed original source subject'])

    def missing_original(current, history, cfg, rec, value, folder):
        history.pop(name)
    source_control('source-missing-original-subject', missing_original, ['all original205 plus constructor'])

    def extra_original(current, history, cfg, rec, value, folder):
        history['tests/extra-unregistered.py'] = next(iter(history.values()))
    source_control('source-extra-original-subject', extra_original, ['all original205 plus constructor'])

    def wrong_gate_count(current, history, cfg, rec, value, folder):
        inventory = subject.strict_json(current[subject.INVENTORY].read_bytes())
        inventory['original_case_count'] = 16364
        data = subject.encoded(inventory)
        path = folder / 'original-inputs.json'
        path.write_bytes(data)
        current[subject.INVENTORY] = path
        value['original_inputs_sha256'] = subject.sha(data)
    source_control('source-change-original16365-denominator', wrong_gate_count, ['all original complete gate denominators'])

    def wrong_image(current, history, cfg, rec, value, folder):
        key = subject.PREFIX + 'actual-profile.json'
        profile = subject.strict_json(current[key].read_bytes())
        profile['native_sha256'] = '0' * 64
        data = subject.encoded(profile)
        path = folder / 'actual-profile.json'
        path.write_bytes(data)
        current[key] = path
        cfg['actual_profile_sha256'] = subject.sha(data)
    source_control('source-change-actual-image', wrong_image, ['same explicit full2831 source and image'])

    def false_inverse(current, history, cfg, rec, value, folder):
        rec['files'][name]['stages'][-1]['whole_file_inverse_exact'] = False
    source_control('source-false-whole-inverse', false_inverse, ['whole recorded source stage'])

    assert not forbidden and args.producer.read_bytes() == source
    result = dict(schema='heptatorch.full35.input-materializer-controls.v1',
        status='PASS_ALL_INPUT_AND_SOURCE_BOUNDARY_CONTROLS_ONLY',
        producer=dict(path=str(args.producer), bytes=len(source), sha256=hashlib.sha256(source).hexdigest()),
        lock_sha256=subject.sha(lock_raw), original_capsule=lock['capsule']['sha256'],
        controls=records, positive=sum(row['expected'] == 'accept' for row in records),
        rejected=sum(row['expected'] == 'reject' for row in records),
        original_source_inverses=206, complete_original_capsule_files=55,
        outer_hashes_refreshed_for_capsule_and_source_mutations=True,
        native_executed=False, Torch_executed=False, original35_qualified=False,
        full_validation_materialization_performed=False, forbidden_process_events=forbidden)
    (args.output / 'report.json').write_bytes(subject.encoded(result))
    print(json.dumps({key: result[key] for key in ('status', 'positive', 'rejected', 'original_source_inverses')}), flush=True)


if __name__ == '__main__':
    main()
