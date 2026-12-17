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
    seeds=[];external_seeds=[]
    for literal in recipe['seeds']:
        value,storage=custody.make_tensor(torch,literal)
        seeds.append(value);external_seeds.append(storage)
    del value,storage
    leaf.requires_grad_(True)
    clones=[];held=[]
    need(leaf.is_leaf and leaf.grad_fn is None and leaf._base is None,'actual original typed leaf')
    def tensor(value):
        if value is None:return None
        result=custody.snapshot(value,recipe['dtype'],leaf)
        result['identity']=custody.identity(value,leaf)
        result['identity'].update(is_leaf=value.is_leaf,retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result
    def state():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            result=dict(leaf=tensor(leaf),clones=[tensor(x) for x in clones],seeds=[tensor(x) for x in seeds],
                leaf_gradient=tensor(leaf.grad),clone_gradients=[tensor(x.grad) for x in clones],
                held_gradients=[tensor(x) for x in held],external_leaf_hex=bytes(external).hex(),
                external_seed_hex=[bytes(x).hex() for x in external_seeds])
        result['observation_warnings']=[dict(category=w.category.__name__,message=str(w.message),
            filename=w.filename,lineno=w.lineno) for w in caught]
        return result
    constructions=[];retentions=[];backwards=[]
    for index in range(recipe['clone_depth']):
        event=dict(index=index,kind='clone',memory_format='preserve',before=state())
        parent=leaf if index==0 else clones[-1]
        clones.append(parent.clone(memory_format=torch.preserve_format))
        need(clones[-1].requires_grad and not clones[-1].is_leaf and clones[-1]._base is None
             and type(clones[-1].grad_fn).__name__=='CloneBackward0','actual typed chain clone')
        parent=None
        event.update(status='success',after=state());constructions.append(event)
    for index in recipe['retain_indices']:
        for repeat in range(2):
            event=dict(index=index,repeat=repeat,before=state())
            clones[index].retain_grad()
            need(clones[index].retains_grad,'actual retained clone flag')
            event.update(status='success',after=state());retentions.append(event)
    for index,seed_index in enumerate(recipe['backward_seed_indices']):
        event=dict(index=index,seed_index=seed_index,retain_graph=True,create_graph=False,before=state())
        clones[-1].backward(seeds[seed_index],retain_graph=True,create_graph=False)
        event.update(status='success',after=state())
        need(leaf.grad is not None and all(x.grad is not None for x in clones),'all actual typed leaf and retained gradients')
        held.extend([leaf.grad]+[x.grad for x in clones])
        event['after_hold']=state()
        if index in recipe['clear_after']:
            cleared=dict(status='success',before=state())
            for target in [leaf]+clones:
                target.grad=None
            del target
            cleared['after']=state();event['clear_gradients']=cleared
        backwards.append(event)
    final=state()
    need(leaf.grad is None and all(x.grad is None for x in clones),'all actual bound gradients cleared at final normal boundary')
    held_weak=[weakref.ref(x) for x in held]
    held.clear();gc.collect()
    released_held=state()
    need(all(x() is None for x in held_weak),'every distinct saved detached gradient wrapper released')
    leaf_weak=weakref.ref(leaf);clone_weak=[weakref.ref(x) for x in clones];seed_weak=[weakref.ref(x) for x in seeds]
    clones.clear();gc.collect()
    after_clones=dict(leaf=leaf_weak() is not None,clones=[x() is not None for x in clone_weak],seeds=[x() is not None for x in seed_weak])
    leaf=None;seeds.clear();gc.collect()
    after_all=dict(leaf=leaf_weak() is not None,clones=[x() is not None for x in clone_weak],seeds=[x() is not None for x in seed_weak])
    need(after_clones==dict(leaf=True,clones=[False]*recipe['clone_depth'],seeds=[True,True])
        and after_all==dict(leaf=False,clones=[False]*recipe['clone_depth'],seeds=[False,False]),'all actual typed wrappers released')
    return dict(id=recipe['id'],recipe=recipe,actual_torch_executed=True,native_executed=False,
        view_constructions=[],constructions=constructions,retentions=retentions,backward=backwards,
        final=final,released_held_gradients=released_held,releases=dict(after_clones=after_clones,after_all=after_all),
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
    need(len(recipes) == 48 and cases.coverage(recipes)['clone_depths'] == [1,2,3], 'entire fixed typed retained48 input population')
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
        report.update(status='PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_CLONE48', counts=counts,
            sources_after=sources, wheel_after=wheel,
            artifacts={name: pin(args.output / name) for name in ('population.json', 'cases.jsonl.gz',
                'installed-before.json', 'installed-after.json', 'maps-before.txt', 'maps-after.txt')})
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_PINNED_TORCH_TYPED_RETAINED_CLONE48', exception_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - started
        save(args.output / 'report.json', report)
    print(json.dumps(dict(status=report['status'], counts=report['counts']), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
