#!/usr/bin/env python3
"""Replay the five original conditional owner proofs in a fresh source directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import subprocess
import sys
import time
import traceback


def need(value, message):
    if not value:
        raise ValueError('owner proof replay: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'canonical single-link input')
    raw = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'stable complete input')
    return raw, dict(path=str(path), **pin(raw), mode=stat.S_IMODE(before.st_mode),
                     physical=identity(before))


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path)[0] == raw, 'whole saved replay evidence')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated nonoptimized -I -S -B replay')
    inputs = args.inputs.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(inputs),
         'fresh independent output')
    output.mkdir(parents=True)
    (output / 'source').mkdir()
    (output / 'control').mkdir()
    save(output / 'control/replay.executed.py', read(Path(__file__).resolve())[0])
    expected_raw, _ = read(inputs / 'expected-H-proof-results.json')
    expected = json.loads(expected_raw)
    need(set(expected) == {'projection', 'projection_controls', 'buffer', 'buffer_controls', 'slot'},
         'all five exact H result pins')
    save(output / 'control/expected-H-proof-results.json', expected_raw)
    before = []
    for path in sorted(inputs.rglob('*')):
        need(not path.is_symlink(), 'no input symlinks')
        if path.is_file():
            _, row = read(path)
            before.append(row)
    save(output / 'control/inputs-before.json', enc(before))
    copies = []
    for path in sorted((inputs / 'originals/source').iterdir()):
        if path.is_file():
            raw, row = read(path)
            destination = output / 'source' / path.name
            save(destination, raw, row['mode'])
            copies.append(dict(input=row, copied=read(destination)[1]))
    need(len(copies) == 10, 'all current and retained proof sources')
    save(output / 'control/source-copies.json', enc(copies))
    linked = inputs / 'originals/inputs/linked-proof.json'
    artifact = inputs / 'originals/inputs/artifact'
    base = ['--linked', str(linked), '--source-root', str(artifact)]
    stages = [
        ('projection', 'project_write_addresses_v2.py',
         base + ['--output', str(output / 'actual-v2/report.json')], 'actual-v2/report.json'),
        ('projection_controls', 'check_projection_soundness_v2.py', [], 'actual-v2/negative-controls.json'),
        ('buffer', 'prove_buffer_separation_v3.py',
         base + ['--projection', str(output / 'actual-v2/report.json'),
                 '--output', str(output / 'buffer-v3/report.json')], 'buffer-v3/report.json'),
        ('buffer_controls', 'check_buffer_soundness_v2.py',
         base + ['--old-buffer', str(inputs / 'originals/retained/buffer-v1/report.json'),
                 '--new-buffer', str(output / 'buffer-v3/report.json'),
                 '--independent-review', str(inputs / 'originals/retained/independent-review.json'),
                 '--output', str(output / 'buffer-v3/negative-controls.json')], 'buffer-v3/negative-controls.json'),
        ('slot', 'prove_slot_metadata_ranges_v2.py',
         base + ['--output', str(output / 'slot-ranges-v2/report.json')], 'slot-ranges-v2/report.json'),
    ]
    commands = [dict(name=name, argv=[sys.executable, '-I', '-S', '-B',
                    str(output / 'source' / script), *arguments], timeout_seconds=300,
                    expected=expected[name], report=report)
                for name, script, arguments, report in stages]
    save(output / 'control/request.json', enc(dict(schema='heptatorch.ng3951.owner-memory.replay-request.v1',
        commands=commands, input_root=str(inputs), expected_H=pin(expected_raw),
        source_induction_or_native_qualification_requested=False)))
    started = time.monotonic()
    records = []
    result = dict(schema='heptatorch.ng3951.owner-memory.five-stage-replay.v1',
        status='FAIL_FIVE_CONDITIONAL_OWNER_PROOFS_REPLAY',
        native_executed=False, Torch_executed=False, descriptor_kind_invariant_proved=False,
        full_source33_admission='HOLD', whole_original35_qualified=False,
        default_runtime_promoted=False, full_rewrite_complete=False)
    try:
        for command in commands:
            name = command['name']
            begin = time.monotonic()
            timed_out = False
            process = subprocess.Popen(command['argv'], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            try:
                stdout, stderr = process.communicate(timeout=300)
            except subprocess.TimeoutExpired:
                timed_out = True
                process.kill()
                stdout, stderr = process.communicate()
            save(output / 'control' / (name + '.stdout'), stdout)
            save(output / 'control' / (name + '.stderr'), stderr)
            record = dict(name=name, argv=command['argv'], pid=process.pid, started=True,
                timeout_seconds=300, timed_out=timed_out, exit_code=process.returncode,
                stdout_EOF=True, stderr_EOF=True, stdout=pin(stdout), stderr=pin(stderr),
                elapsed_seconds=time.monotonic() - begin,
                cumulative_child_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
            records.append(record)
            save(output / 'control' / (name + '.terminal.json'), enc(record))
            need(process.returncode == 0 and not stderr and not timed_out,
                 'actual complete original stage terminal: ' + name)
            raw, row = read(output / command['report'])
            need(pin(raw) == expected[name], 'every complete output matches exact recorded H pin: ' + name)
            record['report'] = row
            print(json.dumps(dict(stage=name, status='PASS_EXACT_RECORDED_H_OUTPUT',
                                  report=pin(raw), exit_code=0)), flush=True)
        reports = {c['name']: json.loads(read(output / c['report'])[0]) for c in commands}
        projection, buffer, controls, slot = (reports[n] for n in ('projection', 'buffer', 'buffer_controls', 'slot'))
        need(projection['site_count'] == 3216 and len(buffer['write_sites']) == 3212
             and len(buffer['outside_whole_step']) == 4
             and buffer['definitely_other_than_current_tensor_owner_sites'] == 806
             and buffer['possible_owner_sites'] == 2406, 'entire conditional write population')
        need(len(reports['projection_controls']['cases']) == 3
             and controls['negative_control_count'] == 7
             and controls['actual_writer_call_regression_count'] == 15
             and len(controls['removed_actual_read_only_source_false_positives']) == 1
             and len(slot['semantic_negative_controls']) == 8, 'all source controls and actual repairs')
        new_raw = read(output / 'buffer-v3/report.json')[0]
        old_raw = read(inputs / 'originals/retained-root-v2/buffer-v2/report.json')[0]
        a = b'"schema": "heptatorch.ng3951.complete-buffer-identity-flow.v3"'
        b = b'"schema": "heptatorch.ng3951.complete-buffer-identity-flow.v2"'
        need(new_raw.count(a) == 1 and new_raw.replace(a, b, 1) == old_raw,
             'entire retained v2 report recovered by exact schema inverse')
        need(buffer['fixed_point_steps'] == 38211 and buffer['queue_exhausted'] is True,
             'complete deterministic fixed point')
        for row in before:
            _, after = read(Path(row['path']))
            need(after == row, 'all complete input bytes modes and identities unchanged')
        for row in copies:
            need(read(Path(row['copied']['path']))[1] == row['copied'], 'all executed source copies unchanged')
        result.update(status='PASS_FIVE_CONDITIONAL_OWNER_PROOFS_AND_EXACT_RECORDED_H_OUTPUTS',
            stages=records, reports={c['name']: pin(read(output / c['report'])[0]) for c in commands},
            linked_input=pin(read(linked)[0]), input_files=len(before), source_copies=len(copies),
            all_input_bytes_modes_and_physical_identities_unchanged=True,
            all_executed_source_copies_unchanged=True,
            all_five_outputs_match_recorded_H_complete_byte_hashes=True,
            H_large_report_bytes_physically_downloaded_by_this_replay=False,
            retained_v2_buffer_whole_inverse_exact=True, fixed_point_steps=38211,
            source_write_sites=3216, conditional_whole_step_write_sites=3212,
            definitely_other_than_current_tensor_owner_sites=806, possible_owner_sites=2406,
            original_source_counterexamples=17, additional_duplicate_caller_control=1,
            actual_writer_call_repairs=15, actual_read_only_source_false_positives_removed=1,
            slot_metadata_ranges_remain_conditional_on_stable_S_and_valid_extent=True)
    except BaseException:
        result.update(error=traceback.format_exc(), stages=records)
    result['elapsed_seconds'] = time.monotonic() - started
    save(output / 'report.json', enc(result))
    print(json.dumps(dict(status=result['status'], stages=len(records), report=pin(enc(result)))), flush=True)
    return 0 if result['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
