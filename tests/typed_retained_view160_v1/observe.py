#!/usr/bin/env python3
"""Observe actual typed view-own gradients and normal clone chains through fixed Torch only."""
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
    clones=[];held=[];view=None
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
            result=dict(leaf=tensor(leaf),view=tensor(view),clones=[tensor(x) for x in clones],seeds=[tensor(x) for x in seeds],
                leaf_gradient=tensor(leaf.grad),view_gradient=None if view is None else tensor(view.grad),
                clone_gradients=[tensor(x.grad) for x in clones],
                held_gradients=[tensor(x) for x in held],external_leaf_hex=bytes(external).hex(),
                external_seed_hex=[bytes(x).hex() for x in external_seeds])
        result['observation_warnings']=[dict(category=w.category.__name__,message=str(w.message),
            filename=w.filename,lineno=w.lineno) for w in caught]
        return result
    constructions=[];retentions=[];view_retentions=[];backwards=[]
    view_event=dict(index=0,kind='as_strided',before=state(),geometry=recipe['view'])
    view=torch.as_strided(leaf,size=tuple(recipe['view']['shape']),
        stride=tuple(recipe['view']['strides']),storage_offset=recipe['view']['offset'])
    need(view.requires_grad and not view.is_leaf and view._base is leaf
        and view._is_view() and not view.retains_grad
        and type(view.grad_fn).__name__=='AsStridedBackward0','actual direct differentiable leaf view')
    view_event.update(status='success',after=state())
    view_weak=weakref.ref(view)
    view_impl_weak=torch._C._WeakTensorRef(view)
    need(view_impl_weak.expired() is False,'actual public view owns a live TensorImpl')
    for repeat in range(recipe['view_retain_repeats']):
        event=dict(repeat=repeat,before=state())
        view.retain_grad()
        need(view.retains_grad,'actual repeated view retain_grad flag')
        event.update(status='success',after=state());view_retentions.append(event)
    for index in range(recipe['clone_depth']):
        event=dict(index=index,kind='clone',memory_format='preserve',before=state())
        parent=view if index==0 else clones[-1]
        clones.append(parent.clone(memory_format=torch.preserve_format))
        need(clones[-1].requires_grad and not clones[-1].is_leaf and clones[-1]._base is None
             and type(clones[-1].grad_fn).__name__=='CloneBackward0','actual typed chain clone')
        parent=None
        event.update(status='success',after=state());constructions.append(event)
    view_release=None
    def release_view(phase):
        nonlocal view
        need(view is not None and bool(clones),'normal public release has a surviving clone root')
        event=dict(phase=phase,before=state(),tensor_impl_expired_before=view_impl_weak.expired())
        view=None;gc.collect()
        event.update(status='success',after=state(),python_wrapper_alive=view_weak() is not None,
            tensor_impl_expired_after=view_impl_weak.expired())
        return event
    if recipe['release_view_phase']=='before-first':
        view_release=release_view('before-first')
    for index in recipe['retain_indices']:
        for repeat in range(2):
            event=dict(index=index,repeat=repeat,before=state())
            clones[index].retain_grad()
            need(clones[index].retains_grad,'actual retained clone flag')
            event.update(status='success',after=state());retentions.append(event)
    for index,seed_index in enumerate(recipe['backward_seed_indices']):
        event=dict(index=index,seed_index=seed_index,retain_graph=True,create_graph=False,before=state(),
            backward_root=recipe['backward_root'])
        (clones[-1] if clones else view).backward(seeds[seed_index],retain_graph=True,create_graph=False)
        event.update(status='success',after=state(),view_tensor_impl_expired=view_impl_weak.expired())
        need(leaf.grad is not None and all(x.grad is not None for x in clones)
            and (view is None or view.grad is not None),'all actual typed leaf, retained view and retained clone gradients')
        held.extend([leaf.grad]+([] if view is None else [view.grad])+[x.grad for x in clones])
        event['after_hold']=state()
        if index==0 and recipe['release_view_phase']=='after-first':
            view_release=release_view('after-first')
            event['public_view_release']=view_release
        if index in recipe['clear_after']:
            cleared=dict(status='success',before=state())
            for target in [leaf]+([] if view is None else [view])+clones:
                target.grad=None
            del target
            cleared['after']=state();event['clear_gradients']=cleared
        backwards.append(event)
    final=state()
    need(leaf.grad is None and all(x.grad is None for x in clones) and final['view_gradient'] is None,
        'all actual bound leaf, view and clone gradients cleared at final normal boundary')
    held_weak=[weakref.ref(x) for x in held]
    held.clear();gc.collect()
    released_held=state()
    need(all(x() is None for x in held_weak),'every distinct saved detached gradient wrapper released')
    leaf_weak=weakref.ref(leaf);clone_weak=[weakref.ref(x) for x in clones];seed_weak=[weakref.ref(x) for x in seeds]
    clones.clear();gc.collect()
    after_clones=dict(leaf=leaf_weak() is not None,view=view_weak() is not None,
        clones=[x() is not None for x in clone_weak],seeds=[x() is not None for x in seed_weak])
    impl_after_clones=view_impl_weak.expired()
    view=None;gc.collect()
    after_view=dict(leaf=leaf_weak() is not None,view=view_weak() is not None,
        clones=[x() is not None for x in clone_weak],seeds=[x() is not None for x in seed_weak])
    impl_after_view=view_impl_weak.expired()
    leaf=None;seeds.clear();gc.collect()
    after_all=dict(leaf=leaf_weak() is not None,view=view_weak() is not None,
        clones=[x() is not None for x in clone_weak],seeds=[x() is not None for x in seed_weak])
    impl_after_all=view_impl_weak.expired()
    need({key:after_clones[key] for key in ('leaf','clones','seeds')}==
             dict(leaf=True,clones=[False]*recipe['clone_depth'],seeds=[True,True])
        and after_view==dict(leaf=True,view=False,clones=[False]*recipe['clone_depth'],seeds=[True,True])
        and after_all==dict(leaf=False,view=False,clones=[False]*recipe['clone_depth'],seeds=[False,False]),
        'all original typed leaf/clone/seed wrappers and the additional direct view released')
    need(impl_after_all is True,'actual view TensorImpl has no surviving final strong reference')
    return dict(id=recipe['id'],recipe=recipe,actual_torch_executed=True,native_executed=False,
        view_constructions=[view_event],view_retentions=view_retentions,view_public_release=view_release,
        constructions=constructions,retentions=retentions,backward=backwards,
        final=final,released_held_gradients=released_held,
        releases=dict(after_clones=after_clones,after_view=after_view,after_all=after_all),
        view_tensor_impl_lifetime=dict(observer='torch._C._WeakTensorRef',
            after_clones_expired=impl_after_clones,after_view_expired=impl_after_view,
            after_all_expired=impl_after_all),
        expected_gradient_arithmetic_computed=False,
        native_owner_release_census_is_separate_from_python_wrapper_lifetimes=True)

def main():
    raise RuntimeError('Use the explicitly bound fixed-reference collector; this module only supplies observe.')

if __name__ == '__main__':
    main()
