"""Actual local refusal/version checks. Never produces H qualification."""
import copy
import hashlib
import json
from pathlib import Path
import resource
import signal

ROOT = Path(__file__).parent


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(30)
    source = (ROOT / 'BIND_ORIGINAL_INSTALLER_AFTER_RECOVERY.py').read_bytes()
    scope = {'__name__': 'recovery_binder_local_check_only'}
    exec(compile(source, '<complete-pure-recovery-binder>', 'exec'), scope)
    pin, parse = scope['pin'], scope['parse']
    assert pin(source) == {'bytes': 22094, 'sha256': 'c9c5b6c22559f1ec954bb6e7c2982c0a98ade06377e8629bea5f7171e79f9933'}
    q = parse((ROOT / 'BINDER_REQUEST.unbound.json').read_bytes())
    census_raw = (ROOT / 'INPUT_CENSUS.original.json').read_bytes()
    assert pin(census_raw) == scope['PINS']['original_census']
    census = parse(census_raw)
    results = []

    def refused(name, action, contains=None):
        error = None
        try:
            action()
        except (ValueError, KeyError) as e:
            error = dict(type=type(e).__name__, message=str(e))
        assert error is not None, name
        if contains is not None:
            assert contains in error['message'], (name, error)
        results.append(dict(name=name, refused=True, error=error))

    reads = []
    def forbidden_read(row):
        reads.append(row)
        raise RuntimeError('unexpected read before unbound rejection')

    refused('unbound-request-before-any-read', lambda: scope['derive'](forbidden_read, q), 'actual recovery binding required')
    a = copy.deepcopy(q); a['ready'] = True
    refused('null-actual-job-before-any-read', lambda: scope['derive'](forbidden_read, a), 'actual recovery job remains unbound')
    a['actual_job_id'] = 'explicit-local-refusal-only'
    refused('six-null-actual-records-before-any-read', lambda: scope['derive'](forbidden_read, a), 'all complete actual records must be bound')
    a = copy.deepcopy(q); a['extra'] = True
    refused('unknown-request-field-before-any-read', lambda: scope['derive'](forbidden_read, a), 'exact binder request fields')
    assert reads == []
    first = [r for r in census['first_pass'] if r['status'] == 'EXACT']
    second = [r for r in census['second_pass'] if r['status'] == 'EXACT']
    records = [dict(input=r['input'], version=r['before'], result=r['observed']) for r in first + second]
    expected = [r['input'] for r in first + second]
    versions = scope['read_sequence'](records, expected)
    assert len(records) == 3660 and len(versions) == 1830
    results.append(dict(name='all3660-real-census-records-losslessly-verified', passed=True, complete_records=3660, unique_inputs=1830))
    pair = [copy.deepcopy(records[0]), copy.deepcopy(records[0])]
    pair_expected = [expected[0], expected[0]]
    a = copy.deepcopy(pair); a[1]['version']['st_ctime_ns'] += 1
    refused('actual-repeated-version-change', lambda: scope['read_sequence'](a, pair_expected), 'every repeated actual read')
    a = copy.deepcopy(pair); a[0]['version']['st_mtime_ns'] = float(a[0]['version']['st_mtime_ns'])
    refused('rounded-float-nanoseconds', lambda: scope['read_sequence'](a, pair_expected), 'lossless integer versions')
    a = copy.deepcopy(pair); a[0]['version']['st_ino'] = True
    refused('bool-is-not-inode-integer', lambda: scope['read_sequence'](a, pair_expected), 'lossless integer versions')
    a = copy.deepcopy(pair); a[0]['version'].pop('st_ctime_ns')
    refused('missing-original-version-field', lambda: scope['read_sequence'](a, pair_expected), 'all five original version fields')
    a = copy.deepcopy(pair); a[0]['result']['sha256'] = '0' * 64
    refused('wrong-complete-read-hash', lambda: scope['read_sequence'](a, pair_expected), 'each whole read identity')
    refused('complete-population-truncation', lambda: scope['read_sequence'](records[:-1], expected), 'complete ordered original read population')
    refused('original-read-order-change', lambda: scope['read_sequence'](records[:2], list(reversed(expected[:2]))), 'each whole read identity')
    refused('duplicate-JSON-key', lambda: parse(b'{"ready":false,"ready":true}'), 'duplicate JSON key')
    start_raw = (ROOT / 'original-failure/H_START.json').read_bytes()
    status_raw = (ROOT / 'original-failure/H_STATUS.json').read_bytes()
    streams_raw = (ROOT / 'original-failure/H_STREAMS.json').read_bytes()
    assert pin(start_raw) == {'bytes': 48973, 'sha256': 'ccf0cb5f8e711e6549184b0bc0c8782c613d7214cd7277b432208bd07cd841e1'}
    assert pin(status_raw) == {'bytes': 727, 'sha256': '946e43d30d39a7907ef418c303a82f2e61f5075ea70607ef855e3c34dd19bc66'}
    assert pin(streams_raw) == {'bytes': 2864, 'sha256': '890f6a805838ac7081fe37de27a8b93840c400609268ccf22db9d25f35dfc0e9'}
    start, status, streams = parse(start_raw), parse(status_raw), parse(streams_raw)
    launch = {k: start['job'][k] for k in ('args', 'cwd', 'executable', 'host', 'idempotency_key')}
    launch['env'] = {'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin'}
    refused('genuine-original-H-exit1-never-becomes-ready', lambda: scope['verify_terminal'](start, status, streams, launch, start['job']['id'], b''), 'known successful terminal')
    report = dict(schema='r54.unified.recovery-binder.local-check.v1', status='PASS_LOCAL_COMPLETE_VERSION_AND_REFUSAL_CHECKS_ONLY', source=pin(source), original_census=pin(census_raw), cases=results, cases_count=len(results), pre_admission_reads=len(reads), entire_actual_recovery_derive_executed=False, actual_H_recovery_executed=False, actual_installer_retry_executed=False, full_SOURCE_admission=None)
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    path = ROOT / 'LOCAL_BINDER_CHECK.json'
    with path.open('xb') as f:
        f.write(raw)
    signal.alarm(0)
    print(json.dumps(dict(path=str(path), **pin(raw), git_sha=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(), status=report['status'], cases_count=len(results))))


if __name__ == '__main__':
    main()
