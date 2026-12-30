"""Bind the independent GC review to complete current sources and prior checks.

This only reads source and existing local evidence. The closure inventory is
not an execution proof or an automatic proof that arbitrary Owner states are
valid. No HIA, native program, project import, or model is executed here.
"""
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

HERE = Path(__file__).resolve().parent
BASE = Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1')
PACKAGE = Path('/workspace/scratch/d5c0a953b5f8/type54-static/SOURCE.tar.xz')


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def take(path, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        assert pin(raw) == expected, str(path)
    return raw


def main():
    package_raw = take(PACKAGE, dict(bytes=2585348, sha256='4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9'))
    runtime = take(BASE / 'runtime.hepta', dict(bytes=15712633, sha256='8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395'))
    original = take(BASE / 'matching_tensor.py', dict(bytes=196346, sha256='48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8'))
    native = take(BASE / 'matching_native.py')
    package_rows = []
    selected = {}
    with tarfile.open(fileobj=io.BytesIO(package_raw), mode='r:xz') as archive:
        names = set()
        for member in archive.getmembers():
            assert member.isfile() and member.name not in names
            assert not member.name.startswith('/') and '..' not in member.name.split('/')
            names.add(member.name)
            data = archive.extractfile(member).read()
            assert len(data) == member.size
            package_rows.append(dict(path=member.name, **pin(data)))
            if member.name in ('source82/tools/current_runtime/source/runtime.hepta',
                               'client14/heptatorch/_tensor.py', 'client14/heptatorch/_native.py'):
                selected[member.name] = data
    assert len(package_rows) == 110
    assert selected['source82/tools/current_runtime/source/runtime.hepta'] == runtime
    assert selected['client14/heptatorch/_tensor.py'] == original
    assert selected['client14/heptatorch/_native.py'] == native

    loc_raw = take(BASE / 'HIA_FUNCTION_LOCATORS.json')
    loc = json.loads(loc_raw)
    starts = list(re.finditer(rb'(?m)^fn ([A-Za-z0-9_]+)\(', runtime))
    assert len(starts) == len(loc) == 4470
    functions, rows, calls = {}, {}, {}
    for i, match in enumerate(starts):
        name = match.group(1).decode('ascii')
        start, end = match.start(), starts[i + 1].start() if i + 1 < len(starts) else len(runtime)
        assert loc[name] == dict(start=start, end=end)
        raw = runtime[start:end]
        assert raw.rstrip().endswith(b'\nend') and name not in functions
        functions[name] = raw
        calls[name] = sorted(set(re.findall(rb'\{"function":"([^"]+)"\}', raw)))
        calls[name] = [n.decode('ascii') for n in calls[name]]
        rows[name] = dict(name=name, start=start, end=end, **pin(raw))

    def closure(roots):
        seen, todo = set(), list(roots)
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            assert name in functions, name
            seen.add(name)
            todo.extend(calls[name])
        return sorted(seen)

    gc = closure(['graph_collect_since'])
    sync = closure(['to_view_sync_requires'])
    combined = closure(['graph_collect_since', 'to_view_sync_requires'])
    assert (len(gc), len(sync), len(combined)) == (586, 205, 588)
    direct_writes = []
    for name in combined:
        for line in functions[name].decode('ascii').splitlines():
            primitive = re.search(r' = (buffer\.store|buffer\.fill_range)\(', line)
            called = re.search(r'\{"function":"(putw|so_uput|memory_fill|so_fill_range)"\}', line)
            if primitive or called:
                direct_writes.append(dict(function=name, line=line,
                                         primitive=primitive.group(1) if primitive else None,
                                         memory_helper=called.group(1) if called else None))
    assert direct_writes

    source_artifacts = []
    for filename, expected in [
        ('QUEUE_ENTRY_AND_SYNC.json', dict(bytes=26591, sha256='5244456b3361078d1417c9c78ac90a06381aecc150a65fffe0acc9beace92d35')),
        ('QUEUE_SYNC_BASE.json', dict(bytes=5473, sha256='3ca825bf61de751160a547088b3b382228a33dd38468cf396e196e7c77155443')),
        ('QUEUE_WRITE_CLOSURE_BODIES.json', dict(bytes=154630, sha256='ce8c1e6619dfd081a199bf01f143976de50febe6b34d0ff85f567dc9fc8934ce')),
    ]:
        raw = take(HERE / filename, expected)
        obj = json.loads(raw)
        if filename == 'QUEUE_ENTRY_AND_SYNC.json':
            extracted = [dict(row, name=name) for name, row in obj.items()]
        elif filename == 'QUEUE_SYNC_BASE.json':
            extracted = [obj]
        else:
            extracted = obj['functions']
            assert obj['missing'] == [] and obj['reachable_functions'] == 588
        for row in extracted:
            name = row.get('name', row.get('function'))
            body = row['whole_utf8'].encode('utf-8')
            assert body == functions[name]
            assert pin(body) == {k: row[k] for k in ('bytes', 'sha256')}
            assert row['offset'] == rows[name]['start']
        source_artifacts.append(dict(filename=filename, complete_function_rows=len(extracted), **pin(raw)))

    result_rows = []
    for filename, expected, count in [
        ('INDEPENDENT_CLIENT_LIFETIME_ACTUAL.json', dict(bytes=6314, sha256='429a3c535bc88fd16ea47fb3edb0718037edc6d95e628d99f9f0fb5e1bca0809'), 10),
        ('INDEPENDENT_HIA_QUEUE_ACTUAL.json', dict(bytes=110313, sha256='8cbcd083f93220b791d51e96f3f2ea937a0596eaa64a6dd4d40be036e18187f4'), 9),
    ]:
        raw = take(HERE / filename, expected)
        obj = json.loads(raw)
        assert obj['checks'] == count and len(obj['results']) == count
        assert obj['native_executed'] is False
        assert obj['original3043_qualification'] is None and obj['full_SOURCE_qualification'] is None
        if filename.startswith('INDEPENDENT_HIA'):
            assert obj['full_HIA_closure_executed'] is False
            assert obj['public_reachability_of_synthetic_states_proven'] is False
            for row in obj['all_actual_executed_function_bodies']:
                name = row['name']
                assert row['whole_utf8'].encode() == functions[name]
        else:
            assert obj['HIA_executed'] is False and obj['backend_liveness_is_synthetic'] is True
            assert obj['NoEffects_events'] == []
        result_rows.append(dict(filename=filename, checks=count, **pin(raw)))

    result = dict(
        schema='r54.inspection.independent-current-source-binding.v1',
        status='PASS_EXACT_SOURCE_AND_EXISTING_EVIDENCE_BINDING_ONLY',
        source_package=pin(package_raw), all110=package_rows, runtime=pin(runtime),
        original_tensor=pin(original), original_native=pin(native), locators=pin(loc_raw),
        all4470_function_locations_matched=True,
        gc_closure=[rows[n] for n in gc], sync_closure=[rows[n] for n in sync],
        combined_closure_count=len(combined), direct_memory_write_inventory=direct_writes,
        full_source_artifacts=source_artifacts, independent_results=result_rows,
        native_executed=False, HIA_executed=False,
        valid_owner_layout_assumed_for_memory_alias_reasoning=True,
        arbitrary_failed_frame_rollback_proved=False,
        automatic_liveness_preservation_proof=False,
        original3043_qualification=None, full_SOURCE_qualification=None)
    raw = enc(result)
    output = HERE / 'INDEPENDENT_CURRENT_GC_SOURCE_BINDING.json'
    with output.open('xb') as stream:
        stream.write(raw)
    assert output.read_bytes() == raw
    print(json.dumps(dict(status=result['status'], output=pin(raw),
                          all110=len(package_rows), gc586=len(gc), sync205=len(sync),
                          direct_write_rows=len(direct_writes)), sort_keys=True))


if __name__ == '__main__':
    main()
