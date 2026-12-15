#!/usr/bin/env python3
"""Direct ordinary aten.diagonal_backward observations; never prescribe Version.

This independent diagnostic uses public tensor construction and operators only.
It does not establish a private-environment custody chain or full AD derivative
qualification. All output/gradient Version values and exceptions are observations.
"""
import argparse
import hashlib
import json
import sys
import traceback

DTYPES = ("float32", "bool", "int64", "float64", "float16", "bfloat16")
RECIPES = (
    dict(name="square", sizes=[3, 3], offset=0, dim1=0, dim2=1, grad_shape=[3], noncontiguous=False),
    dict(name="positive-offset", sizes=[3, 5], offset=1, dim1=0, dim2=1, grad_shape=[3], noncontiguous=False),
    dict(name="negative-offset", sizes=[5, 3], offset=-2, dim1=0, dim2=1, grad_shape=[3], noncontiguous=False),
    dict(name="swapped-axes", sizes=[3, 5], offset=1, dim1=1, dim2=0, grad_shape=[2], noncontiguous=False),
    dict(name="negative-axes", sizes=[3, 5], offset=-1, dim1=-1, dim2=-2, grad_shape=[3], noncontiguous=False),
    dict(name="empty-positive", sizes=[3, 5], offset=5, dim1=0, dim2=1, grad_shape=[0], noncontiguous=False),
    dict(name="empty-negative", sizes=[3, 5], offset=-3, dim1=0, dim2=1, grad_shape=[0], noncontiguous=False),
    dict(name="empty-other-axis", sizes=[2, 0, 3], offset=0, dim1=0, dim2=2, grad_shape=[0, 2], noncontiguous=False),
    dict(name="scalar-broadcast", sizes=[3, 5], offset=0, dim1=0, dim2=1, grad_shape=[], noncontiguous=False),
    dict(name="leading-broadcast", sizes=[2, 3, 4], offset=0, dim1=1, dim2=2, grad_shape=[3], noncontiguous=False),
    dict(name="singleton-broadcast", sizes=[2, 3, 4], offset=0, dim1=0, dim2=2, grad_shape=[1, 2], noncontiguous=False),
    dict(name="noncontiguous-gradient", sizes=[2, 3, 4], offset=0, dim1=1, dim2=2, grad_shape=[2, 3], noncontiguous=True),
)

def snapshot(tensor):
    flat = tensor.detach().contiguous().reshape(-1)
    logical_bytes = bytes(flat.view(__import__("torch").uint8).tolist())
    return dict(dtype=str(tensor.dtype), shape=list(tensor.shape), strides=list(tensor.stride()),
                storage_offset=tensor.storage_offset(), numel=tensor.numel(),
                element_size=tensor.element_size(), logical_hex=logical_bytes.hex(),
                version=tensor._version, requires_grad=tensor.requires_grad,
                is_leaf=tensor.is_leaf, grad_fn=None if tensor.grad_fn is None else type(tensor.grad_fn).__name__,
                is_view=tensor._is_view(), device=str(tensor.device), layout=str(tensor.layout),
                contiguous=tensor.is_contiguous())

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    import torch
    rows = []
    for dtype_name in DTYPES:
        dtype = getattr(torch, dtype_name)
        for recipe in RECIPES:
            row = dict(dtype=dtype_name, recipe=recipe, status=None, observations={})
            try:
                with torch.no_grad():
                    if recipe["noncontiguous"]:
                        backing = torch.ones((3, 2), dtype=dtype, device="cpu")
                        gradient = backing.transpose(0, 1)
                    else:
                        gradient = torch.ones(recipe["grad_shape"], dtype=dtype, device="cpu")
                    row["observations"]["gradient_before"] = snapshot(gradient)
                    result = torch.ops.aten.diagonal_backward.default(
                        gradient, recipe["sizes"], recipe["offset"], recipe["dim1"], recipe["dim2"])
                    row["observations"]["result_after_functional_call"] = snapshot(result)
                    row["observations"]["gradient_after_functional_call"] = snapshot(gradient)
                    result.fill_(True if dtype == torch.bool else 2)
                    row["observations"]["result_after_public_fill"] = snapshot(result)
                    row["observations"]["gradient_after_public_fill"] = snapshot(gradient)
                row["status"] = "OBSERVED"
            except BaseException as error:
                row.update(status="OBSERVED_EXCEPTION", error_type=type(error).__name__,
                           error=str(error), traceback=traceback.format_exc())
            rows.append(row)
    report = dict(schema="heptatorch.diagonal60005.direct-public-version-observer.v1",
                  python=sys.version, python_executable=sys.executable, torch_version=torch.__version__,
                  torch_git_version=torch.version.git_version,
                  recipe_count=len(RECIPES), dtype_count=len(DTYPES), rows=rows,
                  expected_output_version=None, private_custody_qualified=False,
                  full_AD_derivative_qualified=False, native_executed=False,
                  no_descriptor_injection=True)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with open(args.output, "xb") as stream:
        stream.write(raw)
    print(json.dumps(dict(output_bytes=len(raw), output_sha256=hashlib.sha256(raw).hexdigest(),
                          rows=len(rows), observed=sum(r["status"] == "OBSERVED" for r in rows),
                          exceptions=sum(r["status"] == "OBSERVED_EXCEPTION" for r in rows)),
                     sort_keys=True))
    return 0 if all(r["status"] == "OBSERVED" for r in rows) else 1

if __name__ == "__main__":
    raise SystemExit(main())
