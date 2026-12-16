#!/usr/bin/env python3
"""Record the complete fixed clone-chain population in the fixed private CPU Torch installation."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback
import warnings
import gc
import weakref

HERE = Path(__file__).resolve().parent
ORIGINAL_ROOT = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source')
HELPER = ORIGINAL_ROOT / 'tests/rankn_expand_v1/reference.py'
HELPER_SHA = '37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def observe(torch, custody, recipe):
    leaf, external = custody.make_tensor(torch, recipe['leaf'])
    leaf.requires_grad_(True)
    need(leaf.is_leaf and leaf.grad_fn is None and leaf._base is None, 'actual direct leaf')
    seeds = [custody.make_tensor(torch, value) for value in recipe['seeds']]
    views, clones = [], []

    def tensor(value):
        if value is None:
            return None
        result = custody.snapshot(value, 0, leaf)
        result['identity'] = custody.identity(value, leaf)
        result['identity'].update(is_leaf=value.is_leaf, retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result

    def state(seed=None):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            tensors = [leaf, *views, *clones]
            value = dict(tensors=[tensor(item) for item in tensors], gradients=[tensor(item.grad) for item in tensors],
                seed=tensor(seed), external_leaf_hex=bytes(external).hex(),
                external_seeds_hex=[bytes(raw).hex() for _, raw in seeds])
        value['observation_warnings'] = [dict(category=w.category.__name__, message=str(w.message),
            filename=w.filename, lineno=w.lineno) for w in caught]
        return value

    view_constructions = []
    for index, geometry in enumerate(recipe['views']):
        entry = dict(index=index, before=state())
        source = views[-1] if views else leaf
        try:
            views.append(source.as_strided(geometry['shape'], geometry['strides'], geometry['offset']))
        except (RuntimeError, ValueError, TypeError, IndexError, OverflowError) as error:
            entry.update(status='error', exception_type=type(error).__name__, message=str(error))
        else:
            entry['status'] = 'success'
        entry['after'] = state()
        view_constructions.append(entry)
        if entry['status'] == 'error':
            break
    need(len(views) == len(recipe['views']), 'every fixed actual view prefix constructed')
    constructions = []
    for index in range(recipe['clone_depth']):
        entry = dict(index=index, before=state())
        source = clones[-1] if clones else views[-1] if views else leaf
        try:
            clones.append(source.clone(memory_format=getattr(torch, recipe['memory_format'])))
        except (RuntimeError, ValueError, TypeError, IndexError, OverflowError) as error:
            entry.update(status='error', exception_type=type(error).__name__, message=str(error))
        else:
            entry['status'] = 'success'
        entry['after'] = state()
        constructions.append(entry)
        if entry['status'] == 'error':
            break
    retention, backward = [], []
    if len(clones) == recipe['clone_depth']:
        for index, value in enumerate([leaf, *views, *clones]):
            before = state()
            returned = value.retain_grad()
            retention.append(dict(index=index, status='success', return_is_none=returned is None,
                                  before=before, after=state()))
        for index, ((seed, _), retain_graph) in enumerate(zip(seeds, recipe['retain_graph'])):
            entry = dict(index=index, retain_graph=retain_graph, create_graph=recipe['create_graph'], before=state(seed))
            try:
                clones[-1].backward(seed, retain_graph=retain_graph, create_graph=recipe['create_graph'])
            except (RuntimeError, ValueError, TypeError, IndexError, OverflowError) as error:
                entry.update(status='error', exception_type=type(error).__name__, message=str(error))
            else:
                entry['status'] = 'success'
            entry['after'] = state(seed)
            if index == recipe['clear_gradients_after_backward']:
                cleared_before = state(seed)
                for cleared in [leaf, *views, *clones]:
                    cleared.grad = None
                cleared = None
                entry['clear_gradient'] = dict(status='success', before=cleared_before, after=state(seed))
            backward.append(entry)
    final = state()
    weak = [weakref.ref(item) for item in [leaf, *views, *clones]]
    source = value = None
    order = list(range(len(weak)))
    if recipe['release_order'] == 'output-first':
        order.reverse()
    releases = []
    for index in order:
        before = [ref() is not None for ref in weak]
        if index == 0:
            leaf = None
        elif index <= len(views):
            views[index - 1] = None
        else:
            clones[index - 1 - len(views)] = None
        gc.collect()
        releases.append(dict(index=index, python_wrappers_before=before,
                             python_wrappers_after=[ref() is not None for ref in weak]))
    return dict(id=recipe['id'], recipe=recipe, actual_torch_executed=True, native_executed=False,
        view_constructions=view_constructions, constructions=constructions, retention=retention,
        backward=backward, final=final, releases=releases,
        native_owner_release_census_is_separate_from_python_wrapper_lifetimes=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--wheel', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12) and platform.python_implementation() == 'CPython'
         and sys.platform == 'linux' and platform.machine() == 'x86_64', 'fixed isolated reference process')
    need(pin(HELPER)['sha256'] == HELPER_SHA, 'entire original official-wheel and raw-storage helper')
    custody = load(HELPER, 'clone_chain_probe_complete_original_custody')
    cases = load(HERE / 'cases.py', 'clone_chain_probe_cases')
    recipes = cases.cases()
    need(len(recipes) == 168 and cases.coverage(recipes)['clone_depths'] == [2, 3, 9], 'entire fixed chain168 input population')
    paths = [path for path in sorted(HERE.iterdir()) if path.is_file()] + [HELPER, cases.ORIGINAL,
        ORIGINAL_ROOT / 'compatibility/pytorch-oracle-lock.json',
        ORIGINAL_ROOT / 'compatibility/pytorch-official-wheel-members.json']
    sources = {str(path): pin(path) for path in paths}
    wheel = pin(args.wheel)
    need(wheel == custody.WHEEL, 'entire original official CPU wheel')
    anchor_path = ORIGINAL_ROOT / 'compatibility/pytorch-official-wheel-members.json'
    need(pin(anchor_path)['sha256'] == custody.ANCHOR, 'whole original official member anchor')
    anchor = json.loads(anchor_path.read_bytes())
    need(anchor['wheel']['sha256'] == custody.WHEEL['sha256'] and len(anchor['members']) == 13337,
         'full original wheel member census')
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output / 'population.json', recipes)
    started = time.monotonic()
    report = dict(status='RUNNING', population_sha256=cases.digest(recipes), sources_before=sources,
        wheel_before=wheel, actual_torch_executed=False, native_executed=False,
        full_pytorch_rewrite_complete=False, runtime_numerical_qualified=False)
    try:
        for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
            os.environ[key] = '1'
        os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
        need('torch' not in sys.modules, 'actual Torch import follows complete input admission')
        import torch
        need(str(torch.__version__) == custody.VERSION and torch.version.git_version == custody.GIT
             and all(getattr(torch.version, key, None) is None for key in ('cuda', 'hip', 'xpu')),
             'exact fixed CPU-only Torch version and source commit')
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == 'AVX2', 'actual fixed AVX2 dispatch')
        before = custody.installed_members(torch, anchor)
        save(args.output / 'installed-before.json', before)
        library = str(Path(before['root']) / 'torch/lib/libtorch_cpu.so')
        maps = Path('/proc/self/maps').read_text()
        need(library in maps, 'complete verified libtorch_cpu actually mapped')
        (args.output / 'maps-before.txt').write_text(maps)
        report['process'] = dict(pid=os.getpid(), argv=sys.orig_argv, executable=str(Path(sys.executable).resolve()),
            python=pin(sys.executable), python_version=sys.version, sys_path=list(sys.path), prefix=sys.prefix,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability())
        counts = dict(cases=0, view_success=0, view_error=0, construction_success=0, construction_error=0, backward_success=0, backward_error=0)
        with gzip.open(args.output / 'cases.jsonl.gz', 'xb') as stream:
            with torch.enable_grad():
                for recipe in recipes:
                    report['actual_torch_executed'] = True
                    row = observe(torch, custody, recipe)
                    stream.write(cases.canonical(row) + b'\n')
                    counts['cases'] += 1
                    for event in row['view_constructions']:
                        counts['view_' + event['status']] += 1
                    for event in row['constructions']:
                        counts['construction_' + event['status']] += 1
                    for event in row['backward']:
                        counts['backward_' + event['status']] += 1
        after = custody.installed_members(torch, anchor)
        save(args.output / 'installed-after.json', after)
        maps_after = Path('/proc/self/maps').read_text()
        need(before == after and library in maps_after, 'whole official installation unchanged and same library mapped')
        (args.output / 'maps-after.txt').write_text(maps_after)
        need({path: pin(path) for path in sources} == sources and pin(args.wheel) == wheel,
             'every original source, private wheel and observation producer unchanged')
        report.update(status='PASS_ACTUAL_PINNED_TORCH_CLONE_CHAIN_GATE', counts=counts,
            sources_after=sources, wheel_after=wheel,
            artifacts={name: pin(args.output / name) for name in ('population.json', 'cases.jsonl.gz',
                'installed-before.json', 'installed-after.json', 'maps-before.txt', 'maps-after.txt')})
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_PINNED_TORCH_CLONE_CHAIN_GATE', exception_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - started
        save(args.output / 'report.json', report)
    print(json.dumps(dict(status=report['status'], counts=report['counts']), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
