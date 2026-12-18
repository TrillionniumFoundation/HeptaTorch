#!/usr/bin/env python3
"""Read the whole original probe, process terminal, streams and source."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def verify(directory, source):
    directory, source = Path(directory), Path(source)
    files = {}

    def read(name):
        raw = (directory / name).read_bytes()
        files[name] = pin(raw)
        return raw

    report_raw, parent_raw = read('probe-report.json'), read('probe-parent.json')
    report, parent = json.loads(report_raw), json.loads(parent_raw)
    terminal_raw = read('job-exit.json')
    terminal = json.loads(terminal_raw)
    witness = json.loads(read('job-exit.witness.json'))
    child = json.loads(read('job-child.json'))
    intent = json.loads(read('job-owner-intent.json'))
    request = json.loads(read('job-request.json'))
    stdin = read('job-stdin.json')
    stdout, stderr = read('job-stdout.log'), read('job-stderr.log')
    source_raw = source.read_bytes()
    frozen_request = json.loads((source.parent / 'desktop-request.json').read_bytes())
    need(report['schema'] == 'heptatorch.ancestor-family-watchpoint-probe.r152.v1'
         and report['status'] == 'PASS_NEW_CHILD_ANCESTOR_EIGHT_BYTE_WATCHPOINT',
         'complete actual ancestor probe')
    need(report['source'] == pin(source_raw) and json.loads(stdin)['probe']['text'].encode() == source_raw
         and stdin == frozen_request['stdin'].encode(), 'actual whole frozen source and packet')
    for key in ('args', 'cwd', 'executable', 'timeout_seconds'):
        need(request[key] == frozen_request[key], 'original exact launch ' + key)
    job = '1a2885e63b8-774e-4c28'
    need(terminal['job_id'] == request['job_id'] == intent['job_id'] == witness['job_id'] == job
         and terminal['launch_nonce'] == request['launch_nonce'] == intent['launch_nonce'] == witness['launch_nonce']
         and witness['exit_sha256'] == pin(terminal_raw)['sha256'], 'one original durable terminal witness')
    need(terminal['exit_code'] == 0 and terminal['cancelled'] is False
         and terminal['timed_out'] is False and terminal['output_complete'] is True
         and terminal['output_durable'] is True and terminal['terminal_publication_protocol'] == 1,
         'actual original exit0 with both durable streams')
    for name, raw in (('stdout', stdout), ('stderr', stderr)):
        need(terminal['log_bytes'][name] == dict(seen=len(raw), stored=len(raw))
             and terminal['log_synced'][name] is True and terminal['log_truncated'][name] is False
             and terminal['log_errors'][name] is None, 'whole original ' + name)
    need(stderr == b'' and json.loads(stdout) == dict(native_heptatorch_executed=False,
        report=pin(report_raw), status=report['status']), 'original terminal binds whole actual report')
    need(report['permission_changes'] is False and report['own_new_processes_only'] is True
         and report['native_heptatorch_executed'] is False and report['original35_qualified'] is False
         and report['family_source_proof_complete'] is False and report['cleanup_errors'] == []
         and not report.get('forced_owned_cleanup') and not report.get('error')
         and report['all_children_exited'] is True, 'capability-only scope and clean termination')
    need(child['pid'] == report['parent']['ppid']
         and report['parent']['pid'] == report['target']['ppid'] == parent['pid']
         and report['target']['pid'] == parent['child_pid']
         and report['original_parent'] == parent
         and report['original_parent_full_output'] == pin(parent_raw)
         and parent['statuses'] == [0] and parent['exit_code'] == 0
         and parent['normal_wait_flags'] == 1, 'ancestry and ordinary-parent wait semantics')
    need(report['target_word_address'] % 8 == 0 and report['target_initial_value'] == 0
         and report['final_value_observed'] is True and report['final_value'] == 0
         and [e['value'] for e in report['events']] == [217, 0], 'actual interior write and restoration')
    for event in report['events']:
        regs, siginfo = bytes.fromhex(event['registers_hex']), bytes.fromhex(event['siginfo_hex'])
        need(len(regs) == 216 and len(siginfo) == 128
             and struct.unpack_from('<iii', siginfo) == (5, 0, 4)
             and event['dr6'] & 15 == 2 and event['dr6'] & (7 << 13) == 0
             and event['status'] == 1407, 'complete original TRAP_HWBKPT record')
    need(all(row['errno'] == 0 for row in report['ptrace_calls']), 'all original ptrace calls succeeded')
    return dict(schema='heptatorch.ancestor-watchpoint-complete-readback.r152.v1',
        status='PASS_COMPLETE_ORIGINAL_ANCESTOR_WATCHPOINT_PROBE', files=files,
        executed_source=pin(source_raw), actual_original_job=job, hardware_write_events=2,
        original_parent_only_observed_normal_exit=True, original_terminal_exit_code=0,
        original_stdout_bytes=len(stdout), original_stderr_bytes=len(stderr),
        native_heptatorch_executed=False, original35_qualified=False,
        family_source_proof_complete=False, permission_changes=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.directory, args.source)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True))
