"""Separate hosted budgets around the unchanged complete original process reader."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'tests/current_runtime_process.py'
ORIGINAL_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
GIB = 1 << 30
MIB = 1 << 20


def need(value, message):
    if not value:
        raise ValueError(message)


def profile(group):
    need(group in ('integral24', 'f32', 'original76', 'sum32'), 'one complete original group')
    cap = (384 if group in ('integral24', 'f32') else 1024) * MIB
    margin = (32 if group in ('integral24', 'f32') else 64) * MIB
    return dict(schema='heptatorch.common2699.original-groups.hosted-resource.v1',
                group=group, startup_disk_bytes=6*GIB, disk_reserve_bytes=2*GIB,
                startup_memory_bytes=3*GIB, memory_reserve_bytes=2*GIB,
                group_output_cap_bytes=cap, stop_before_group_bytes=cap-margin,
                sample_interval_seconds=2, timeout_seconds=5400,
                whole_original_process_cleanup_and_stream_predicates_unchanged=True,
                original_local_resource_profiles_modified=False,
                native_numeric_Owner_or_rollback_predicates_modified=False)


def observation(root, group_output):
    memory = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                      if line.startswith('MemAvailable:'))) * 1024
    logical = allocated = files = 0
    if group_output.exists():
        for path in group_output.rglob('*'):
            need(not path.is_symlink(), 'no output accounting escape')
            try:
                if path.is_file():
                    row = path.stat()
                    logical += row.st_size
                    allocated += row.st_blocks * 512
                    files += 1
            except FileNotFoundError:
                continue
    return dict(disk_free_bytes=shutil.disk_usage(root).free, memory_available_bytes=memory,
                group_logical_bytes=logical, group_allocated_bytes=allocated, group_files=files)


def violation(row, limits, startup=False):
    checks = [
        (row['disk_free_bytes'] >= limits['startup_disk_bytes' if startup else 'disk_reserve_bytes'], 'HOSTED_DISK_RESERVE'),
        (row['memory_available_bytes'] >= limits['startup_memory_bytes' if startup else 'memory_reserve_bytes'], 'HOSTED_MEMORY_RESERVE'),
        (max(row['group_logical_bytes'], row['group_allocated_bytes']) < limits['stop_before_group_bytes'], 'HOSTED_GROUP_OUTPUT_BOUND'),
    ]
    return next((name for passed, name in checks if not passed), None)


def derived_process():
    raw = ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA, 'entire original process supervisor')
    before = b'                tree.track()\n                if time.monotonic() >= deadline:'
    after = b'''                tree.track()
                if not receipt.get('resource_violation'):
                    resource_reason = RESOURCE_OBSERVER(tree)
                    if resource_reason is not None:
                        receipt['resource_violation'] = resource_reason
                        stop()
                        deadline = time.monotonic() + 10
                if time.monotonic() >= deadline:'''
    need(raw.count(before) == 1 and after not in raw, 'one process resource-observation insertion')
    body = raw.replace(before, after)
    need(body.replace(after, before) == raw, 'complete original process file restores byte for byte')
    original_nodes = {n.name: ast.get_source_segment(raw.decode(), n) for n in ast.parse(raw).body
                      if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    current_nodes = {n.name: ast.get_source_segment(body.decode(), n) for n in ast.parse(body).body
                     if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(set(original_nodes) == set(current_nodes)
         and [name for name in original_nodes if original_nodes[name] != current_nodes[name]] == ['execute'],
         'all original exact-PID cleanup definitions remain unchanged')
    return body, dict(schema='heptatorch.common2699.hosted-resource.whole-process-inverse.v1',
        original_sha256=ORIGINAL_SHA, original_bytes=len(raw), derived_bytes=len(body),
        derived_sha256=hashlib.sha256(body).hexdigest(), complete_original_file_inverse=True,
        insertion=dict(before=before.decode(), after=after.decode(), occurrences=1),
        original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged=True)


def execute(argv, directory, timeout, root, group_output, limits):
    directory.mkdir(parents=True, exist_ok=False)
    body, inverse = derived_process()
    (directory / 'complete-process-derived.py').write_bytes(body)
    (directory / 'complete-process-inverse.json').write_text(json.dumps(inverse, sort_keys=True, indent=2) + '\n')
    initial = observation(root, group_output)
    need(violation(initial, limits) is None, 'hosted resource reserve before the complete group')
    last = 0.0
    samples = 0
    minima = dict(disk_free_bytes=initial['disk_free_bytes'], memory_available_bytes=initial['memory_available_bytes'])
    peaks = dict(group_logical_bytes=initial['group_logical_bytes'], group_allocated_bytes=initial['group_allocated_bytes'],
                 group_files=initial['group_files'], sampled_owned_RSS_bytes=0)

    def observe(tree):
        nonlocal last, samples
        now = time.monotonic()
        if now-last < limits['sample_interval_seconds']:
            return None
        last, samples = now, samples+1
        row = observation(root, group_output)
        rss = 0
        for pid, known in tree.running().items():
            try:
                status = (Path('/proc') / str(pid) / 'status').read_text().splitlines()
                value = int(next((line.split()[1] for line in status if line.startswith('VmRSS:')), '0')) * 1024
                current = module.process_row(pid)
                if current['start_ticks'] == known['start_ticks']:
                    rss += value
            except (FileNotFoundError, ProcessLookupError):
                pass
        peaks['sampled_owned_RSS_bytes'] = max(peaks['sampled_owned_RSS_bytes'], rss)
        for name in minima:
            minima[name] = min(minima[name], row[name])
        for name in ('group_logical_bytes', 'group_allocated_bytes', 'group_files'):
            peaks[name] = max(peaks[name], row[name])
        return violation(row, limits)

    module = types.ModuleType('common2699_hosted_original_process_with_resource_observer')
    module.__file__ = str(ORIGINAL)
    module.RESOURCE_OBSERVER = observe
    exec(compile(body, str(directory / 'complete-process-derived.py'), 'exec', dont_inherit=True), module.__dict__)
    receipt = None
    try:
        receipt = module.execute(argv, directory, timeout, cwd=ROOT)
        return receipt
    finally:
        final = observation(root, group_output)
        result = dict(schema='heptatorch.common2699.hosted-original-group.resources.v1',
                      profile=limits, initial=initial, final=final, sample_count=samples,
                      minima=minima, peaks=peaks, final_resource_violation=violation(final, limits),
                      actual_process_resource_violation=receipt.get('resource_violation') if receipt else None,
                      complete_original_process_inverse=inverse, numerical_qualification_granted=False)
        (directory / 'resource-report.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
