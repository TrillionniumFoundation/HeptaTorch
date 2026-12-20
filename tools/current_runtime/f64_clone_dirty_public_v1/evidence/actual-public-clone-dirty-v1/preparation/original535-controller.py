"""Fresh combination: frozen 493 prior cases and 42 independent interactions."""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, subprocess, sys, time, traceback

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def write(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('binary', 'runtime-source', 'output', 'archive-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    a = parser.parse_args()
    G = Path(__file__).resolve().parent
    workspace = G.parent
    R = workspace / 'compatibility776_dirty_rebase_recovery_v1'
    I = workspace / 'HeptaTorch-root-recovery-v1/scan-view-integration-v1'
    L = workspace / 'compatibility776_lifecycle_revalidation_v1'
    repository = R / 'frozen-test-repository'
    wrapper = I / 'run-archived-stage.py'
    binding = L / 'native588-inputs-v1/bindings/python'
    runner22 = workspace / 'compatibility776_scan_lifecycle_v1/run_native.py'
    runner4 = L / 'f64-controls-reconstructed-v3/run_native.py'
    expected_pins = {
        R / 'check_native.py': 'a4ee284a5b10a77ccd3f9fd33ebfc2877fa99413e47df35b3761e421713cbb33',
        R / 'frozen-expected-matrix.json': 'f92d062ca11ac358efbafca953a723d213b2e8fe36b46ca4013b7efe41935277',
        I / 'run-integrated-regressions.py': '7a5f234a6ab83b12daee3f1b396b3786cef3bd1e45a8b79af439f87ff5e023df',
        I / 'run-f64-lifecycle-regressions.py': 'de7d90f3d3e1c437c17d5380366022a900476326e36f4783222160fc3a6aeae8',
        I / 'f64-strided-ad-v1/check_native.py': '49b961a778c78b3a118b45151cecde9860583264c11d96efdb90c8b74d2279a0',
        I / 'f64-binary-permute-v1/check_native.py': '9e58c2e1fb4d59d3b3b3c674e27a2094837a0454c82fc39377ec55ebe2335b1f',
        I / 'f64-permute-v1/check_native.py': '156248b40691f81b1368d688472046f7e64aacee2144edc61938d795ed4d7352',
        I / 'original-supervisor.py': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
        wrapper: 'e7c29356a8e6f129e8fa00c063c66101103ed3a6d65aef9acbfb5512b3453626',
        runner22: '962c026de02e0cce66a3b997fe425f22f9c6ac0989000ed828d0672d3c545336',
        runner22.parent / 'cases.py': '8cfd07d0676310866d949f3d0eab0a0882d5035080b499c152ba66527a0725e4',
        runner22.parent / 'basis-shape-runner.py': '4a4c7b6eacb31891b69154f27bd76ff8dbccb0d35e01d5dd570e34b4c39489bf',
        runner4: '822405cca988fec1284ee478196d7665c959b4f3020a5750f0d0c258fe99ec22',
        runner4.parent / 'cases.py': '13398c3ad94e4e06206663eb7445ff8b5786c03c109ec97f8829e358112556f1',
    }
    N = workspace / 'HeptaTorch-root-recovery-v1/f64-clone-parent-view-v1'
    E = workspace / 'HeptaTorch-root-recovery-v1/f64-matmul-view-ad-v1'
    expected_pins.update({
        G/'check_interactions.py': '8c91541493d089eaeb57a86898a967f74f87582a2651b17ca89832768daf05fb',
        G/'frozen-interactions42.json': '11fabacd7dc07faf242d904fa78839cff3b41dd7c081ce6e010adcddf97f95c4',
        N/'check_native.py': '26548cebc8433b9f1ed79eb425b50ee2f5a7ea19a3ec2e063104a64250ca76e2',
        N/'check_matmul.py': 'a0b2483dd97cf755cbb36e1ceb693cbfc624cf2568e2d5432e06ee5032cb9853',
        E/'check_native.py': 'a38682c03592a09f5c2a08ebf17503599309010ef47e6ff7c7679763ee3836e6',
    })
    before = {}
    for path, sha in expected_pins.items():
        identity = pin(path.read_bytes())
        assert identity['sha256'] == sha, str(path)
        before[str(path)] = identity
    restored = json.loads((R / 'frozen19-source-recovery.json').read_bytes())
    assert restored['status'] == 'PASS_EXACT_PRIOR_19_SOURCES' and len(restored['sources']) == 19
    for row in restored['sources']:
        path = repository / row['relative']
        identity = {key: row[key] for key in ('bytes', 'sha256')}
        assert pin(path.read_bytes()) == identity
        before[str(path)] = identity
    for path in sorted(binding.rglob('*.py')):
        relative = path.relative_to(binding)
        assert path.read_bytes() == (repository / 'bindings/python' / relative).read_bytes()
        before[str(path)] = pin(path.read_bytes())
    assert len(list(binding.rglob('*.py'))) == 6
    for path in [L / 'run_once.py', Path(__file__).resolve(), R / 'frozen19-source-recovery.json']:
        before[str(path)] = pin(path.read_bytes())
    image = pin(a.binary.read_bytes())
    runtime = pin(a.runtime_source.read_bytes())
    assert image['sha256'] == a.sha256
    assert runtime == dict(bytes=11882484, sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
    a.output.mkdir(parents=True, exist_ok=False)
    a.archive_root.mkdir(parents=True, exist_ok=False)
    write(a.output / 'controller.executed.py', Path(__file__).read_bytes())
    write(a.output / 'sources-before.json', before)
    base = [sys.executable, '-I', '-S', '-B']
    common = ['--repository', str(repository), '--binary', str(a.binary), '--sha256', a.sha256]
    with_runtime = common + ['--runtime-source', str(a.runtime_source)]
    definitions = [
        ('dirty32', 32, base + [str(R / 'check_native.py')] + with_runtime),
        ('regressions260', 260, base + [str(I / 'run-integrated-regressions.py')] + common),
        ('f64-52', 52, base + [str(I / 'run-f64-lifecycle-regressions.py')] + with_runtime),
        ('strided16', 16, base + [str(I / 'f64-strided-ad-v1/check_native.py')] + with_runtime),
        ('binary9', 9, base + [str(I / 'f64-binary-permute-v1/check_native.py')] + with_runtime),
        ('permutation8', 8, base + [str(I / 'f64-permute-v1/check_native.py')] + with_runtime),
    ]
    definitions += [
        ('matmul18',18,base+[str(E/'check_native.py')]+with_runtime),
        ('clone36',36,base+[str(N/'check_native.py')]+with_runtime),
        ('clone-matmul36',36,base+[str(N/'check_matmul.py')]+with_runtime),
        ('interactions42',42,base+[str(G/'check_interactions.py')]+with_runtime),
    ]
    for name, count, runner in [('lifecycle22', 22, runner22), ('f64-controls4', 4, runner4)]:
        definitions.append((name, count, base + [str(L / 'run_once.py'), '--binary', str(a.binary),
            '--runner', str(runner), '--bindings', str(binding), '--sha256', a.sha256,
            '--cases', str(count), '--identity', 'fresh-clone-dirty-combination-v1-frozen-' + name]))
    write(a.output / 'request.json', dict(native=image, runtime=runtime, workers=3,
          expected_interaction_cases=42, expected_prior_cases=493, stages=[dict(name=n, expected=c, argv=v) for n,c,v in definitions],
          original_cases_and_assertions_unchanged=True, old_unknown_371_replayed=False,
          old_physical_qualification_transferred=False))
    def run(stage):
        name, count, argv = stage
        artifact = a.output / name
        control = a.archive_root / (name + '-control-v1')
        archive = a.archive_root / (name + '-archive-v1')
        command = base + [str(wrapper), '--control', str(control), '--archive', str(archive),
                         '--artifact', str(artifact), '--timeout', '1200', '--'] + argv + ['--output', str(artifact)]
        launch = a.output / (name + '-launch')
        launch.mkdir()
        write(launch / 'request.json', dict(argv=command))
        start = time.monotonic()
        with (launch / 'stdout').open('xb') as out, (launch / 'stderr').open('xb') as err:
            process = subprocess.Popen(command, stdout=out, stderr=err)
            write(launch / 'started.json', dict(pid=process.pid))
            code = process.wait()
        terminal = dict(exit_code=code, elapsed_seconds=time.monotonic()-start,
                        stdout=pin((launch/'stdout').read_bytes()), stderr=pin((launch/'stderr').read_bytes()))
        write(launch / 'terminal.json', terminal)
        report_path = artifact / ('receipt.json' if name in ('lifecycle22','f64-controls4') else 'report.json')
        report = json.loads(report_path.read_bytes()) if report_path.is_file() else {}
        if name == 'regressions260':
            passed = sum(row.get('passed') or 0 for row in report.get('suites', []))
            total = sum(row.get('total') or 0 for row in report.get('suites', []))
        elif name == 'f64-52':
            passed = sum(row.get('passed') or 0 for row in report.get('matrices', []))
            total = sum(row.get('total') or 0 for row in report.get('matrices', []))
        else:
            passed, total = report.get('passed'), report.get('total')
        archive_report = json.loads((archive/'result.json').read_bytes()) if (archive/'result.json').is_file() else {}
        success = code == 0 and report.get('status') == 'PASS' and passed == total == count and archive_report.get('status') == 'PASS'
        row = dict(name=name, status='PASS' if success else 'FAIL', expected=count,
                   passed=passed, total=total, terminal=terminal, report_path=str(report_path),
                   report=pin(report_path.read_bytes()) if report_path.is_file() else None,
                   archive=str(archive), archive_result=archive_report)
        write(a.output / (name + '-result.json'), row)
        print(json.dumps({k: row[k] for k in ('name','status','expected','passed','total')}, sort_keys=True), flush=True)
        return row
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(run, definitions))
    after = {name: pin(Path(name).read_bytes()) for name in before}
    write(a.output / 'sources-after.json', after)
    unchanged = before == after and pin(a.binary.read_bytes()) == image and pin(a.runtime_source.read_bytes()) == runtime
    actual_matrix = (a.output / 'dirty32/frozen-expected-matrix.json').read_bytes()
    matrix_unchanged = actual_matrix == (R / 'frozen-expected-matrix.json').read_bytes()
    interactions_exact = (a.output/'interactions42/frozen-expected-matrix.json').read_bytes() == (G/'frozen-interactions42.json').read_bytes()
    success = unchanged and matrix_unchanged and interactions_exact and all(row['status'] == 'PASS' for row in rows)
    report = dict(schema='heptatorch.clone-dirty-view-combination.fresh-physical-535.v1',
                  status='PASS' if success else 'FAIL', native=image, runtime=runtime,
                  all_inputs_unchanged=unchanged, frozen32_matrix_exact=matrix_unchanged,
                  expected_interaction_cases=42, expected_prior_cases=493, expected_cases=535,
                  frozen42_matrix_exact=interactions_exact, frozen_groups=dict(C371=371,dirty32=32,E18=18,N72=72),
                  passed=sum(row['passed'] or 0 for row in rows), stages=rows,
                  original_371_terminal='UNKNOWN_AFTER_PRIMARY_RESET',
                  original_32_complete_originals_lost=True, old_physical_qualification_transferred=False,
                  unmutated_zero_edge_arithmetic_qualified=False, full_pytorch_rewrite_complete=False)
    write(a.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status','expected_cases','passed','all_inputs_unchanged','frozen32_matrix_exact')}, sort_keys=True), flush=True)
    return 0 if success else 1

if __name__ == '__main__':
    raise SystemExit(main())
