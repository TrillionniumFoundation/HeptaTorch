#!/usr/bin/env python3
"""Freeze complete standalone observation producers before the first Torch call."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def item(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def main():
    need(sys.flags.isolated and sys.flags.dont_write_bytecode, 'isolated bytecode-free source check')
    target = HERE / 'source-preflight.json'
    need(not target.exists(), 'fresh source proof')
    derivation = json.loads((HERE / 'resource-derivation.json').read_bytes())
    original = (ROOT / 'tests/rankn_inplace_not_v1/discovery_resource.py').read_text()
    derived = (HERE / 'resource.py').read_text()
    need(original == derivation['original'], 'entire physical original resource wrapper')
    need(derived == derivation['derived'], 'entire explicit derived wrapper')
    restored = derived
    for previous, replacement in reversed(derivation['edits']):
        need(restored.count(replacement) == 1, 'one exact resource substitution')
        restored = restored.replace(replacement, previous, 1)
    need(restored == original, 'complete resource wrapper inverse')
    constants = {
        'startup_disk_bytes': 640 << 20, 'disk_reserve_bytes': 512 << 20,
        'startup_memory_bytes': 1 << 30, 'memory_reserve_bytes': 512 << 20,
        'group_output_cap_bytes': 64 << 20, 'stop_before_group_bytes': 56 << 20,
        'sample_interval_seconds': 0.25, 'timeout_seconds': 300,
    }
    parsed = ast.parse(derived)
    actual = {}
    for node in ast.walk(parsed):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'dict':
            for keyword in node.keywords:
                if keyword.arg in constants:
                    actual[keyword.arg] = eval(compile(ast.Expression(keyword.value), '<fixed numeric literal>', 'eval'), {'__builtins__': {}})
    need(actual == constants, 'all original numeric resource limits')
    module_path = HERE / 'producer.py'
    spec = importlib.util.spec_from_file_location('fresh_float_actual_observation', module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows = module.cases()
    need('torch' not in sys.modules, 'no Torch import or execution during source preflight')
    need(len(rows) == len({row['id'] for row in rows}) == 226, 'entire fixed recipe population')
    need(sum(len(row['operators']) for row in rows) == 238, 'entire operator-row population')
    need(sum(row['mode'] == 'noad' for row in rows) == 194, 'entire separate noAD population')
    need(sum(row['shape'] == [65536] for row in rows) == 2, 'both entire sixteen-bit raw populations')
    need({row['dtype'] for row in rows} == {0, 4, 5, 6}, 'actual HIA dtype map')
    for row in rows:
        width = row['width']
        physical = bytes.fromhex(row['physical_hex'])
        need(len(physical) % width == 0 and len(row['shape']) == len(row['strides']) <= 64, 'complete raw recipe geometry')
        need(all(size >= 0 for size in row['shape']) and all(stride >= 0 for stride in row['strides']), 'nonnegative recipe geometry')
        if all(row['shape']):
            last = row['offset'] + sum((size - 1) * stride for size, stride in zip(row['shape'], row['strides']))
            need(last < len(physical) // width, 'every generated physical view within storage')
    paths = [HERE / 'producer.py', HERE / 'resource.py', HERE / 'resource-derivation.json',
             Path(__file__), module.ORIGINAL,
             ROOT / 'tests/rankn_inplace_not_v1/discovery_resource.py',
             ROOT / 'tools/ci/common2699_original_groups_v1/resource.py',
             ROOT / 'tests/current_runtime_process.py']
    sources = [item(path) for path in paths]
    for path in paths:
        if path.suffix == '.py':
            compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0)
    report = {'schema': 'heptatorch.inplace-float-not.source-preflight.v1',
              'status': 'PASS_COMPLETE_FRESH_SOURCE_FREEZE', 'sources': sources,
              'complete_original_resource_inverse': True, 'all_original_resource_limits': actual,
              'entire_original_observation_helpers_unchanged': True,
              'cases': 226, 'noad_cases': 194, 'operator_rows': 238, 'planned_calls': 476,
              'full_sixteen_bit_populations': 2, 'actual_Torch_calls': 0, 'native_executed': False,
              'cases_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()}
    target.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'sources': len(sources), 'cases': 226,
                      'planned_calls': 476, 'report': item(target)}, sort_keys=True))


if __name__ == '__main__':
    main()
