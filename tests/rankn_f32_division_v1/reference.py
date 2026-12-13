#!/usr/bin/env python3
"""Actual ordinary Torch F32 true division with independent value expectations."""
import argparse
import collections
import fcntl
import gc
import gzip
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback
import weakref



class Backing(bytearray):
    """Exact raw storage with an independently observable Python lifetime."""


def snapshot(value, pin):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    for coordinate in itertools.product(*(range(size) for size in shape)):
        at = width * (offset + sum(i * step for i, step in zip(coordinate, strides)))
        pin.need(0 <= at <= len(physical) - width, "ordinary actual Tensor address")
        logical.extend(physical[at:at + width])
    pin.need(len(logical) == width * count, "exact logical byte census")
    return dict(dtype=str(value.dtype), shape=shape, strides=strides, offset=offset, numel=count,
                width=width, storage_bytes=len(physical), physical_hex=physical.hex(),
                logical_hex=logical.hex(), version=value._version, is_view=value._is_view())


def identity(value):
    storage = value.untyped_storage()
    return dict(tensor_impl=int(value._cdata), python_object_id=id(value), storage_impl=int(storage._cdata),
                storage_data_ptr=storage.data_ptr(), tensor_data_ptr=value.data_ptr(), version=value._version,
                dtype=str(value.dtype), device=str(value.device), layout=str(value.layout),
                requires_grad=value.requires_grad, grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                is_leaf=value.is_leaf, is_view=value._is_view(), is_conj=value.is_conj(), is_neg=value.is_neg())


def collect_case(torch, pin, fixtures, sample, progress):
    tensors, refs, collected = {}, {}, []

    def watch(name, value):
        refs[name] = weakref.ref(value, lambda unused, name=name: collected.append(name))

    def make_root(name, recipe):
        backing = Backing.fromhex(recipe["physical_hex"])
        watch(name + "_backing", backing)
        base = torch.frombuffer(backing, dtype=torch.float32)
        root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        watch(name, root)
        return root

    tensors["left"] = make_root("left", sample["left"])
    tensors["right"] = tensors["left"] if sample["same_handle"] else make_root("right", sample["right"])
    input_names = tuple(refs)
    initial = {}
    for key in ("left", "right"):
        initial[key] = dict(snapshot=snapshot(tensors[key], pin), identity=identity(tensors[key]))
        pin.need(initial[key]["snapshot"] == fixtures.snapshot(sample[key]), "entire actual input matches fixture")
        pin.need(tensors[key]._base is None and not tensors[key].requires_grad, "ordinary detached input")
    pin.need((initial["left"]["identity"]["tensor_impl"] == initial["right"]["identity"]["tensor_impl"])
             is sample["same_handle"], "declared same-handle relation")
    calls = []
    for action, operation in fixtures.ACTIONS.items():
        progress.update(case=sample["id"], stage=operation)
        name = "out_" + operation
        tensors[name] = getattr(torch, operation)(tensors["left"], tensors["right"])
        watch(name, tensors[name])
        observed, actual = snapshot(tensors[name], pin), identity(tensors[name])
        for field, expected in sample["expected"][str(action)].items():
            pin.need(observed[field] == expected, (sample["id"], operation, field, "independent Cartesian F32 value"))
        pin.need(actual["version"] == 0 and actual["requires_grad"] is False and actual["grad_fn"] is None
                 and actual["is_leaf"] and not actual["is_view"] and tensors[name]._base is None
                 and actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                 and not actual["is_conj"] and not actual["is_neg"], "fresh ordinary noAD output")
        for key in ("left", "right"):
            pin.need(actual["storage_impl"] != initial[key]["identity"]["storage_impl"]
                     and actual["tensor_impl"] != initial[key]["identity"]["tensor_impl"], "output owns independent Storage")
            pin.need(dict(snapshot=snapshot(tensors[key], pin), identity=identity(tensors[key])) == initial[key],
                     "entire input physical bytes, geometry, Version and identity unchanged")
        for previous in calls:
            pin.need(actual["storage_impl"] != previous["identity"]["storage_impl"]
                     and actual["tensor_impl"] != previous["identity"]["tensor_impl"], "the output are distinct")
        calls.append(dict(action=action, operation=operation, snapshot=observed, identity=actual,
                          expected_sha256=fixtures.digest(sample["expected"][str(action)])))
    del tensors["left"], tensors["right"]
    gc.collect()
    after_inputs = {name: ref() is not None for name, ref in refs.items()}
    pin.need(all(not after_inputs[name] for name in input_names), "fresh outputs retain neither input Tensor nor input backing")
    after_release = {}
    for call in calls:
        name = "out_" + call["operation"]
        observed = dict(snapshot=snapshot(tensors[name], pin), identity=identity(tensors[name]))
        pin.need(observed == {key: call[key] for key in ("snapshot", "identity")}, "complete output survives input release")
        after_release[name] = observed
    tensors.clear()
    gc.collect()
    alive = {name: ref() is not None for name, ref in refs.items()}
    pin.need(not any(alive.values()) and collections.Counter(collected) == collections.Counter(refs.keys()),
             "every actual input, backing and output weak reference collected exactly once")
    return dict(input=sample, input_sha256=fixtures.digest(sample), initial=initial, calls=calls,
                after_inputs_released=after_release, weak_alive_after_inputs=after_inputs,
                final_weak_alive=alive, collected_callbacks=collected, complete_lifetime=True,
                actual_binary_calls=1, inputs_unchanged=True)
