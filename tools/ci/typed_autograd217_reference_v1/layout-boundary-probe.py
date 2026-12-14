#!/usr/bin/env python3
"""Capture fixed12 official layout observations under external full custody."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_RELATIVE = Path('tools/current_runtime/typed_autograd217_v1/reference217-v1')
FROZEN = {
    'original/reference_support.py': (5224, '5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f'),
    'original/reference-observer.py': (12583, '496bfcb4bea108c4694be7b0ee4c4ea40390bb41ccd581e33e4f0036b2e6e3d8'),
    'boundary-observer.py': (8424, '1a966320aa84afcbe31204b96f4bf63c4a73d08a6c2839033bdf5b7aae8b8db0'),
    'fixed-layout-boundary-plan.json': (12697, 'c2eadb3c079d77a37f6d4e4688349836daf9820d2eccd366c0eab15706619584'),
}
LOCAL_NAMES = ('layout-boundary-probe.py', 'boundary-observer.py', 'fixed-layout-boundary-plan.json')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def read_exact(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), ('ordinary full source', str(path)))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode,
                        s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(after) and len(raw) == before.st_size,
         ('stable full source', str(path)))
    pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if expected is not None:
        need((pin['bytes'], pin['sha256']) == expected, ('frozen whole source', str(path)))
    return raw, pin

def load_exact(path, name, expected):
    raw, pin = read_exact(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module, pin

def inventory(original):
    local = {name: read_exact(HERE / name, FROZEN.get(name))[1] for name in LOCAL_NAMES}
    reused = {str(ORIGINAL_RELATIVE / name): read_exact(original / name, FROZEN['original/' + name])[1]
              for name in ('reference_support.py', 'reference-observer.py')}
    return local, reused

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and not sys.flags.no_site and sys.version_info[:2] == (3, 12),
         'fresh isolated original dedicated CPython3.12 with its admitted site packages')
    repository = args.repository.resolve(strict=True)
    original = repository / ORIGINAL_RELATIVE
    before, reused_before = inventory(original)
    support, _ = load_exact(original / 'reference_support.py',
        'typed_autograd217_boundary_original_support', FROZEN['original/reference_support.py'])
    frozen, _ = load_exact(original / 'reference-observer.py',
        'typed_autograd217_boundary_original_observer', FROZEN['original/reference-observer.py'])
    observer, _ = load_exact(HERE / 'boundary-observer.py',
        'typed_autograd217_additional_boundary_observer', FROZEN['boundary-observer.py'])
    plan_path = HERE / 'fixed-layout-boundary-plan.json'
    specs = observer.recipes(plan_path)
    import torch
    need(torch.__version__ == '2.15.0+cpu' and torch.version.cuda is None,
         'same fixed official CPU reference; external collector verifies whole installation')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    output = args.output.resolve()
    need(not output.exists() and not output.is_symlink(), 'new independent boundary output')
    observer_returned = False
    try:
        captured = observer.observe_all(torch, frozen, plan_path, output)
        observer_returned = True
        raw = (output / 'observations.jsonl').read_bytes()
        lines = raw.splitlines(keepends=True)
        need(len(lines) == len(captured['rows']) == len(specs) == 12,
             'all twelve original actual outcomes preserved')
        counts = dict(cases=12, captured=0, errors=0, checkpoints=0, snapshots=0, fields=0,
                      successful_backward_calls=0)
        for index, (line, row, recipe) in enumerate(zip(lines, captured['rows'], specs)):
            value = json.loads(line)
            need(line.endswith(b'\n') and len(line) == row['bytes']
                 and hashlib.sha256(line).hexdigest() == row['sha256'], 'whole original JSONL row')
            need(value['case_id'] == row['case_id'] == recipe['case_id'] == index
                 and value['recipe'] == recipe, 'entire fixed actual recipe identity')
            for key in ('dtype', 'layout', 'view_kind', 'status', 'checkpoints', 'snapshots', 'fields'):
                need(value[key] == row[key], ('original row ledger', index, key))
            need(value['status'] in ('captured', 'error'), 'every actual success or exception retained')
            actual_snapshots = sum(len(item['snapshots']) for item in value['timeline'])
            need(value['checkpoints'] == len(value['timeline'])
                 and value['snapshots'] == actual_snapshots
                 and value['fields'] == 17 * actual_snapshots, 'complete original capture counts')
            for item in value['timeline']:
                need(all(set(snapshot) == set(observer.FIELDS) and len(snapshot) == 17
                         for snapshot in item['snapshots'].values()), 'whole original17 Tensor fields')
            counts['captured' if value['status'] == 'captured' else 'errors'] += 1
            for key in ('checkpoints', 'snapshots', 'fields'):
                counts[key] += value[key]
            counts['successful_backward_calls'] += sum(
                item['operation'] in ('first-backward', 'repeat-backward', 'recreate-gradient')
                for item in value['call_returns'])
        after, reused_after = inventory(original)
        need(after == before and reused_after == reused_before,
             'all three local and two unchanged original sources fully re-read')
        result = dict(schema='heptatorch.typed-autograd217.layout-boundary-capture.v1',
            status='CAPTURE_COMPLETE_LAYOUT_BOUNDARY12', counts=counts,
            source_inventory=before, reused_source_inventory=reused_before,
            observations=support.identity(output / 'observations.jsonl'),
            observer_report=support.identity(output / 'observer-report.json'),
            torch_version=torch.__version__, python=str(Path(sys.executable).resolve()),
            no_candidate_executed=True, no_model_expectations_used=True,
            no_detach_or_clone_branch_claim=True, all_original_exceptions_preserved=True,
            original_four_cases_and_sources_unchanged=True,
            qualification_or_equality_claim=False, external_full_custody_required=True)
        support.dump(output / 'report.json', result)
        print(json.dumps(dict(status=result['status'], counts=counts), sort_keys=True))
    except BaseException as error:
        # The existing supervisor retains all original stderr and any partial
        # observer files. Never write into an output whose creation failed.
        if observer_returned:
            support.dump(output / 'failure.json', dict(status='FAIL',
                error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
                automatic_retry=False, partial_observations_preserved=True))
        raise

if __name__ == '__main__':
    main()
