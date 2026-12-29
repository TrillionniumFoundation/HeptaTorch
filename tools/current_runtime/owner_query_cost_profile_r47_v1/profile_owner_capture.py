"""Time the unchanged original full Owner collector on a pinned native child."""
import argparse
import cProfile
import gc
import hashlib
import json
import lzma
import os
from pathlib import Path
import pstats
import resource
import sys
import time
import types


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def cpu(pid):
    fields = Path("/proc/%s/stat" % pid).read_text().rsplit(")", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def timed(native, fn):
    start_wall = time.perf_counter_ns()
    start_python = time.process_time_ns()
    start_native = cpu(native.pid)
    value = fn()
    return value, {"wall_ns": time.perf_counter_ns() - start_wall,
                   "python_cpu_ns": time.process_time_ns() - start_python,
                   "native_cpu_seconds": cpu(native.pid) - start_native}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    root = Path('/home/qq/HeptaTorch-work/r47-complex32-native-integration-39d4e389')
    index_path = root / 'source-v5/STATIC_SOURCE_INDEX.json'
    assert pin(index_path)['sha256'] == '92dc75644bf19746563a2ea2dc49db66f9481c3e7cbd99cb5f0ca4b64f2d5cc1'
    index = json.loads(index_path.read_text())
    input_files = {}
    for group, count in [('source82', 82), ('client14', 14), ('canonical_client14', 14)]:
        assert len(index[group]) == count
        for name, item in index[group].items():
            path = Path(item['path'])
            identity = {k: item[k] for k in ['bytes', 'sha256']}
            assert pin(path) == identity
            input_files[str(path)] = identity
    binary = root / 'cold-v2/heptatorch'
    assert pin(binary)['sha256'] == '83e04701393b98eb0508c4583aafdd7b42d2bea6f56660155e6612f3974668ab'
    cold_path = root / 'cold-v2/build.json'
    cold = json.loads(cold_path.read_text())
    assert cold['native_sha256'] == pin(binary)['sha256']
    assert cold['source_sha256'] == '399b8323c3473cc7abab79a7ddb3405c37d954993975787b196b6a04d1cfda71'
    observer_path = Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/original-suite-adapter-v1/repository/tests/f32_mean_original_gradient/owner/owner_observer.py')
    assert pin(observer_path) == {'bytes': 14175, 'sha256': '663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'}
    owner = types.ModuleType('unchanged_original_owner')
    owner.__file__ = str(observer_path)
    exec(compile(observer_path.read_bytes(), str(observer_path), 'exec'), owner.__dict__)
    client_root = root / 'source-v5/candidate/client14'
    sys.path.insert(0, str(client_root))
    import heptatorch as ht
    report = {'schema': 'r47.unchanged-full-owner.capture-profile.v1',
              'scope': 'Diagnostic full eight-table Owner captures after synthetic churn; not the original3043 numerical population or acceptance gate.',
              'harness': pin(Path(__file__)), 'source_index': dict(path=str(index_path), **pin(index_path)),
              'native': dict(path=str(binary), **pin(binary)), 'cold_build': dict(path=str(cold_path), **pin(cold_path)),
              'owner_observer': dict(path=str(observer_path), **pin(observer_path)),
              'owner_client': dict(path=str(observer_path.with_name('owner_client.py')), **pin(observer_path.with_name('owner_client.py'))),
              'observed_rlimit_as': resource.getrlimit(resource.RLIMIT_AS), 'original_limits': cold['limits'],
              'cases': [], 'status': 'RUNNING'}
    def publish():
        (args.output / 'REPORT.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    publish()
    session = ht.TensorSession(binary, expected_sha256=report['native']['sha256'],
                               trace_directory=args.output / 'wire', timeout=30)
    report['native_observed_limits'] = Path('/proc/%s/limits' % session.native.pid).read_text()
    collector = None
    try:
        root_tensor = session.tensor(1.0, dtype=ht.float32)
        collector = owner.Collector(session.native, args.output / 'owners')
        collector.bind_root(root_tensor._handle)
        built = 0
        for churn in [0, 256, 3000]:
            setup = time.perf_counter_ns()
            for _ in range(churn - built):
                temporary = session.tensor([1.0], dtype=ht.float32)
                temporary.release()
            built = churn
            setup_ns = time.perf_counter_ns() - setup
            x = session.tensor([2.0, 3.0], dtype=ht.float32, requires_grad=True)
            y = x * x
            node = y.grad_fn
            assert y.tolist() == [4.0, 9.0] and session.native._graph_probe(node._lease, 2)
            first, first_time = timed(session.native, lambda: collector.capture('churn-%s-fresh' % churn))
            again, again_time = timed(session.native, lambda: collector.capture('churn-%s-cached' % churn))
            profiler = cProfile.Profile()
            profiler.enable()
            profiled, profiled_time = timed(session.native, lambda: collector.capture('churn-%s-profiled' % churn))
            profiler.disable()
            assert first['raw'] == again['raw'] == profiled['raw']
            census = json.loads((collector.directory / first['record']['census']['path']).read_text())
            for result in [again, profiled]:
                other = json.loads((collector.directory / result['record']['census']['path']).read_text())
                assert {k:v for k,v in census.items() if k != 'label'} == {k:v for k,v in other.items() if k != 'label'}
            stats_path = args.output / ('churn-%s.pstats' % churn)
            profiler.dump_stats(str(stats_path))
            stats = pstats.Stats(profiler)
            function_rows = [{'file': key[0], 'line': key[1], 'function': key[2],
                              'primitive_calls': value[0], 'calls': value[1],
                              'own_seconds': value[2], 'cumulative_seconds': value[3]}
                             for key, value in stats.stats.items()]
            function_rows.sort(key=lambda row: row['cumulative_seconds'], reverse=True)
            compression_start = time.perf_counter_ns()
            compressed = lzma.compress(first['raw'], preset=1)
            compression_ns = time.perf_counter_ns() - compression_start
            assert compressed == (collector.directory / first['record']['raw']).read_bytes()
            row = {'churn_constructions': churn, 'setup_ns': setup_ns,
                   'owner_bytes': len(first['raw']), 'compressed_bytes': len(compressed),
                   'slots': census['slots'], 'next_node': census['next_node'],
                   'live_counts': census['live_counts'], 'live_descriptors': len(census['all_live_descriptors84']),
                   'fresh_capture': first_time, 'cached_capture': again_time,
                   'profiled_cached_capture': profiled_time, 'standalone_original_compression_ns': compression_ns,
                   'all_three_full_owner_bytes_equal': True, 'complete_census_equal_except_label': True,
                   'records': [first['record'], again['record'], profiled['record']],
                   'profile_functions': function_rows, 'pstats': pin(stats_path)}
            report['cases'].append(row)
            publish()
            print(json.dumps({k: row[k] for k in ['churn_constructions','owner_bytes','slots','next_node','live_counts','live_descriptors','fresh_capture','cached_capture','standalone_original_compression_ns']}), flush=True)
            y.release()
            assert session.native._graph_probe(node._lease, 2) is False
            del node
            gc.collect()
            x.release()
        root_tensor.release()
        report['owner_finish'] = collector.finish_after_release()
        assert all(pin(Path(path)) == identity for path, identity in input_files.items())
        report['all110_source_client_inputs_unchanged'] = True
        report['status'] = 'PASS_DIAGNOSTIC_FULL_OWNER_PROFILE_ONLY'
    except BaseException as error:
        report['failure'] = {'type': type(error).__name__, 'message': str(error)}
        report['status'] = 'FAIL'
        raise
    finally:
        session.close()
        report['native_exit_code'] = session.native._process.returncode
        report['cleanup_errors'] = session.native.cleanup_errors
        report['completed_frames'] = session.native._completed
        report['wire_files'] = {p.name: pin(p) for p in sorted((args.output/'wire').iterdir()) if p.is_file()}
        if report['native_exit_code'] != 0 or report['cleanup_errors']:
            report['status'] = 'FAIL'
        publish()
    return 0 if report['status'].startswith('PASS') else 1


if __name__ == '__main__':
    raise SystemExit(main())
