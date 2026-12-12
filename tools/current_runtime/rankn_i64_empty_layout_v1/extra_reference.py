#!/usr/bin/env python3
"""Capture fixed Torch normalization at last and adjacent negative stride axes."""
import json
import os
import platform
import sys

if sys.version_info[:2] != (3, 12) or not sys.flags.isolated or not sys.flags.dont_write_bytecode:
    raise RuntimeError("requires isolated CPython 3.12 without bytecode")
for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
import torch
if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
    raise RuntimeError("exact fixed Torch required")
torch.set_num_threads(1)


def observed(value):
    return dict(shape=list(value.shape), strides=list(value.stride()), offset=value.storage_offset(),
                numel=value.numel(), physical_hex=bytes(value.untyped_storage()).hex(),
                storage_bytes=len(bytes(value.untyped_storage())), version=value._version,
                width=value.element_size(), requires_grad=value.requires_grad, is_view=bool(value._is_view()))


rows = []
for label, shape, strides in (
    ("negative-last-axis", [0, 262144, 262144, 262144, 64, 1], [6, 1, 2, 3, 4, 5]),
    ("adjacent-negative-final-axes", [0, 262144, 262144, 262144, 64, 1, 1], [7, 1, 2, 3, 4, 5, 6]),
):
    root = torch.empty(0, dtype=torch.int64)
    left = torch.as_strided(root, shape, strides, 0).detach()
    right = torch.tensor(3, dtype=torch.int64)
    before_left, before_right = observed(left), observed(right)
    row = dict(id=label, input=dict(dtype=2, shape=shape, strides=strides, offset=0,
               storage_elements=0, physical_hex=""), left=before_left, right=before_right, results=[])
    for action, name in enumerate(("add", "sub", "mul"), 1):
        result = getattr(torch, name)(left, right)
        row["results"].append(dict(action=action, name=name, original=observed(result)))
    assert observed(left) == before_left and observed(right) == before_right
    rows.append(row)
print(json.dumps(dict(status="PASS_FIXED_TORCH_EXTRA_EMPTY_CAPTURE", rows=rows,
                      torch_version=torch.__version__, torch_git=torch.version.git_version,
                      source_sha256=sys.argv[1], host=platform.node(), native_executed=False,
                      layout_conversion_used=False), sort_keys=True), flush=True)
