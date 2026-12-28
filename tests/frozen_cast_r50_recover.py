#!/usr/bin/env python3
"""Recover interrupted frozen-cast shards without replacing failed records.

Reuses complete child records, reruns only incomplete shards sequentially, and
recomputes all numerical differences using the unchanged frozen comparer.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(1048576):
            digest.update(chunk)
    return {'bytes': path.stat().st_size, 'sha256': digest.hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ('previous', 'basis', 'assembly', 'build', 'output'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--timeout-per-shard', type=int, default=300)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, 'run with -I -S -B')
    previous, basis, assembly, build, output = (
        getattr(args, key).resolve() for key in ('previous', 'basis', 'assembly', 'build', 'output'))
    need(not output.exists() and args.timeout_per_shard > 0, 'fresh output and positive timeout')
    prior = json.loads((previous / 'RESULT.json').read_text())
    need(prior['schema'] == 'heptatorch.frozen-cast-parallel.r50.v1', 'supported prior execution')
    runner = Path(__file__).resolve().with_name('frozen_cast_r50.py')
    need(pin(runner) == prior['runner'] and pin(basis / 'PLAN.json') == prior['plan'], 'same runner and frozen plan')
    cases = json.loads((basis / 'PLAN.json').read_text())['cases']
    population = prior['population']
    need(population in ('half318', 'highrank196', 'all3043'), 'fixed population')
    selected = [c for c in cases if population == 'all3043' or c['source'] in ('float16', 'bfloat16')
                and (c['rank'] <= 4 if population == 'half318' else c['rank'] > 4)]
    ids = [c['id'] for c in selected]
    need(len(ids) == {'half318': 318, 'highrank196': 196, 'all3043': 3043}[population], 'complete original population')
    groups = [ids[i:i+prior['shard_size']] for i in range(0, len(ids), prior['shard_size'])]
    rows = sorted(prior['shards'], key=lambda row: row['index'])
    need(len(rows) == len(groups) and all(row['index'] == i and row['case_ids'] == groups[i]
         for i, row in enumerate(rows)), 'complete ordered prior shards')
    good = [row for row in rows if row['status'] in ('PASS', 'FAIL_DIFFERENCES')]
    need(good, 'at least one complete shard establishes unchanged inputs')
    first = json.loads((previous / ('shard-%03d' % good[0]['index']) / 'RESULT.json').read_text())
    watched = first['watched_inputs']
    need(str(build / 'heptatorch') == first['native']['path'], 'same native path')
    need(str(assembly / 'source82/tools/current_runtime/source/manifest.json') in watched
         and str(basis / 'REFERENCE_OBSERVATIONS.json') in watched, 'same assembly and basis')
    need(all(pin(Path(path)) == value for path, value in watched.items()), 'original inputs still match')
    output.mkdir(parents=True)
    (output / 'PREVIOUS_RESULT.json').write_bytes((previous / 'RESULT.json').read_bytes())
    report = {'schema': 'heptatorch.frozen-cast-recovery.r50.v1', 'status': 'RUNNING',
              'previous': {'path': str(previous), **pin(previous / 'RESULT.json')},
              'controller': pin(Path(__file__).resolve()), 'runner': pin(runner),
              'population': population, 'client': prior['client'], 'cases': len(ids),
              'workers': 1, 'timeout_per_shard_seconds': args.timeout_per_shard,
              'watched_inputs': watched, 'original_failures_retained': True,
              'original_128_case_session_qualification': False,
              'whole_owner_wire_qualification': False, 'full_pytorch_rewrite_complete': False,
              'case_coverage_complete': False, 'shards': []}
    started = time.monotonic()
    try:
        for row in rows:
            index = row['index']
            reuse = row['status'] in ('PASS', 'FAIL_DIFFERENCES')
            target = (previous if reuse else output) / ('shard-%03d' % index)
            entry = {'index': index, 'case_ids': row['case_ids'], 'reused': reuse,
                     'path': str(target), 'status': 'ERROR', 'exit_code': row['exit_code'] if reuse else None}
            if not reuse:
                command = [sys.executable, '-I', '-S', '-B', str(runner), '--basis', str(basis),
                           '--assembly', str(assembly), '--build', str(build), '--population', population,
                           '--client', prior['client'], '--output', str(target)]
                for case_id in row['case_ids']:
                    command += ['--case', str(case_id)]
                entry.update(command=command, environment={}, timed_out=False)
                with (output / ('shard-%03d.stdout' % index)).open('xb') as stdout, \
                        (output / ('shard-%03d.stderr' % index)).open('xb') as stderr:
                    child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stdout,
                                             stderr=stderr, env={}, start_new_session=True)
                    try:
                        entry['exit_code'] = child.wait(timeout=args.timeout_per_shard)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        entry.update(exit_code=child.wait(), timed_out=True)
                for stream in ('stdout', 'stderr'):
                    entry[stream] = pin(output / ('shard-%03d.%s' % (index, stream)))
            report['shards'].append(entry)
            result = json.loads((target / 'RESULT.json').read_text())
            entry.update(result=pin(target / 'RESULT.json'), counts=result['counts'])
            if reuse:
                need(entry['result'] == row['result'], 'unchanged prior child result')
            need(result['status'] in ('PASS', 'FAIL_DIFFERENCES') and entry['exit_code'] ==
                 (0 if result['status'] == 'PASS' else 1) and not entry.get('timed_out'), 'complete child execution')
            need(result['watched_inputs'] == watched and result['inputs_unchanged'] is True,
                 'identical source, clients, reference, controller and cold build in every shard')
            need(result['case_ids'] == row['case_ids'] and result['counts']['observed'] == len(row['case_ids']), 'exact child cases')
            need(result['native'] == first['native'] and result['client'] == prior['client'], 'same image and client')
            need(all(batch['status'] == 'PASS_CLEANUP' and batch['exit_code'] == 0
                     and batch['audit_after_release'] for batch in result['batches']), 'clean native exits and audits')
            entry['status'] = result['status']
            report['elapsed_seconds'] = time.monotonic() - started
            save(output / 'RESULT.json', report)
            print(json.dumps({'shard': index, 'status': entry['status'], 'reused': reuse}), flush=True)

        comparer = (basis / 'STRICT_COMPARER.py').read_text()
        node = [n for n in ast.parse(comparer).body if isinstance(n, ast.FunctionDef) and n.name == 'diff']
        need(len(node) == 1, 'original comparer function')
        namespace = {}
        exec(compile(ast.Module(body=node, type_ignores=[]), 'original-comparer', 'exec'), namespace)
        expected = json.loads((basis / 'REFERENCE_OBSERVATIONS.json').read_text())
        observed, differences = [], []
        for entry in report['shards']:
            target = Path(entry['path'])
            result = json.loads((target / 'RESULT.json').read_text())
            for name, key in [('OBSERVATIONS.json', 'observations'), ('DIFFERENCES.json', 'differences'), ('CHECKPOINTS.json', 'checkpoints')]:
                need(pin(target / name) == {k: result[key][k] for k in ('bytes', 'sha256')}, 'child evidence file identity')
            child_observed = json.loads((target / 'OBSERVATIONS.json').read_text())
            need([o['case_id'] for o in child_observed] == entry['case_ids'], 'ordered child observations')
            child_diff = []
            for observation in child_observed:
                case_id = observation['case_id']
                fields = namespace['diff'](expected[case_id], observation)
                if fields:
                    child_diff.append({'case_id': case_id, 'case': cases[case_id], 'fields': fields})
            need(child_diff == json.loads((target / 'DIFFERENCES.json').read_text()), 'independent original strict comparison')
            need(entry['counts']['matched'] == len(child_observed)-len(child_diff)
                 and entry['counts']['mismatched'] == len(child_diff), 'recomputed child counts')
            observed += child_observed
            differences += child_diff
        need([o['case_id'] for o in observed] == ids, 'complete ordered case coverage without duplicates')
        need(all(pin(Path(path)) == value for path, value in watched.items()), 'all original inputs unchanged after recovery')
        save(output / 'OBSERVATIONS.json', observed)
        save(output / 'DIFFERENCES.json', differences)
        report.update(status='PASS' if not differences else 'FAIL_DIFFERENCES', native=first['native'],
                      observed=len(observed), matched=len(observed)-len(differences), mismatched=len(differences),
                      case_coverage_complete=True, independent_strict_comparison=True, inputs_unchanged=True)
    except Exception as error:
        report.update(status='ERROR', error={'type': type(error).__name__, 'message': str(error)})
    report['elapsed_seconds'] = time.monotonic() - started
    save(output / 'RESULT.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'observed', 'matched', 'mismatched', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
