#!/usr/bin/env python3
"""Check binary64 view DAG gradients, ownership, Saved guards and graph limits."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bindings-path", type=Path, default=ROOT / "bindings/python")
    parser.add_argument("--torch-path", type=Path)
    args = parser.parse_args()
    if args.torch_path:
        sys.path.insert(0, str(args.torch_path.resolve()))
    import torch
    if (torch.__version__, torch.version.git_version) != (
            "2.15.0+cpu", "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"):
        raise SystemExit("the exact pinned CPU reference wheel is required")
    sys.path.insert(0, str(args.bindings_path.resolve()))
    import heptatorch as ht
    binary = args.binary.resolve()
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    args.output.mkdir(parents=True, exist_ok=False)
    records, diagnostics = [], []
    bindings = args.bindings_path.resolve() / "heptatorch"
    source = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(bindings.glob("*.py"))}
    sessions = 0

    def compare(name, actual, expected):
        row = {"case": name, "actual": actual, "expected": expected, "passed": actual == expected}
        records.append(row)
        with (args.output / "observations.jsonl").open("a") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")

    def native_session(name):
        nonlocal sessions
        sessions += 1
        return ht.TensorSession(binary, expected_sha256=digest,
                                trace_directory=args.output / "traces" / name)

    def snapshot(tensor, reference=False):
        if tensor is None:
            return None
        if reference:
            dense = tensor.detach().reshape(-1).clone(memory_format=torch.contiguous_format)
            return {"bytes": bytes(dense.view(torch.uint8).tolist()).hex(),
                    "shape": list(tensor.shape), "strides": list(tensor.stride()),
                    "offset": tensor.storage_offset(), "version": tensor._version}
        meta = tensor.metadata()
        return {"bytes": tensor.to_bytes().hex(), "shape": list(meta.shape),
                "strides": list(meta.strides), "offset": tensor.storage_offset(),
                "version": meta.version}

    def grad(tensor):
        result = tensor.grad
        try:
            return snapshot(result)
        finally:
            if result is not None:
                result.release()

    def leaves(session, y_requires=True):
        x = [1., 2., 3., 4., 5., 6.]
        y = [2., 4., 8., 16., 32., 64.]
        return (session.tensor(x, dtype=ht.float64, requires_grad=True),
                session.tensor(y, dtype=ht.float64, requires_grad=y_requires),
                torch.tensor(x, dtype=torch.float64, requires_grad=True),
                torch.tensor(y, dtype=torch.float64, requires_grad=y_requires))

    def failure(name, error):
        compare(name + "-execution", {"error": type(error).__name__, "message": str(error)}, "completed")

    for operation in ("add", "sub", "mul", "div"):
        name = "explicit-" + operation
        with native_session(name) as session:
            hx, hy, tx, ty = leaves(session)
            try:
                hb, tb = getattr(hx, operation)(hy), getattr(tx, operation)(ty)
                hv, tv = hb.tensor_split([2, 4])[1], tb.tensor_split([2, 4])[1]
                hv.retain_grad()
                tv.retain_grad()
                hg = session.tensor([3., 5.], dtype=ht.float64)
                tg = torch.tensor([3., 5.], dtype=torch.float64)
                compare(name + "-forward", snapshot(hv), snapshot(tv, True))
                hb.release()
                del tb
                for label, retain in (("first", True), ("second", False)):
                    hv.backward(hg, retain_graph=retain)
                    tv.backward(tg, retain_graph=retain)
                    for target, ha, ta in (("x", hx, tx), ("y", hy, ty), ("view", hv, tv)):
                        compare(name + "-" + label + "-" + target, grad(ha), snapshot(ta.grad, True))
            except Exception as error:
                failure(name, error)
            session.audit()

    for profile in ("nested", "overlap", "empty", "released-parent"):
        name = "topology-" + profile
        with native_session(name) as session:
            hx, hy, tx, ty = leaves(session)
            try:
                hb, tb = hx * hy, tx * ty
                if profile == "nested":
                    hv = hb.as_strided((3, 2), (2, 1)).narrow(0, 1, 2)
                    tv = tb.as_strided((3, 2), (2, 1)).narrow(0, 1, 2)
                    hp, tp = hv.chunk(2, 1), tv.chunk(2, 1)
                    hl, tl = hp[0].sum() * 3 + hp[1].sum() * 5, tp[0].sum() * 3 + tp[1].sum() * 5
                elif profile == "overlap":
                    hv, tv = hb.as_strided((3, 3), (1, 1)), tb.as_strided((3, 3), (1, 1))
                    hp, tp = hv.tensor_split([1, 2], 1), tv.tensor_split([1, 2], 1)
                    hl = hp[0].sum() * 2 + hp[1].sum() * 3 + hp[2].sum() * 5
                    tl = tp[0].sum() * 2 + tp[1].sum() * 3 + tp[2].sum() * 5
                elif profile == "empty":
                    hv, tv = hb.split([0, 6])[0], tb.split([0, 6])[0]
                    hl, tl = hv.sum(), tv.sum()
                else:
                    hv, tv = hb.chunk(2)[1], tb.chunk(2)[1]
                    hb.release()
                    hl, tl = hv.sum(), tv.sum()
                compare(name + "-forward", snapshot(hv), snapshot(tv, True))
                for label, retain in (("first", True), ("second", False)):
                    hl.backward(retain_graph=retain)
                    tl.backward(retain_graph=retain)
                    compare(name + "-" + label + "-x", grad(hx), snapshot(tx.grad, True))
                    compare(name + "-" + label + "-y", grad(hy), snapshot(ty.grad, True))
            except Exception as error:
                failure(name, error)
            session.audit()

    for profile in ("mutated-saved", "released-saved"):
        name = "guard-" + profile
        with native_session(name) as session:
            hx, hy, tx, ty = leaves(session, y_requires=False)
            try:
                hv, tv = (hx * hy).chunk(2)[1], (tx * ty).chunk(2)[1]
                hl, tl = hv.sum(), tv.sum()
                if profile == "mutated-saved":
                    hy.fill_(7.)
                    ty.fill_(7.)
                else:
                    hl.backward()
                    tl.backward()
                before, expected_before = grad(hx), snapshot(tx.grad, True)
                try:
                    tl.backward()
                    reference_rejected = False
                except RuntimeError:
                    reference_rejected = True
                try:
                    hl.backward()
                    native_rejected = False
                except ht.NativeError as error:
                    native_rejected = True
                    diagnostics.append({"case": name, "status": error.status})
                compare(name + "-rejection", native_rejected, reference_rejected)
                compare(name + "-before", before, expected_before)
                compare(name + "-no-partial-gradient", grad(hx), before)
                compare(name + "-oracle-no-partial-gradient", snapshot(tx.grad, True), expected_before)
            except Exception as error:
                failure(name, error)
            session.audit()

    for length in (15, 16):
        name = "dag-node-limit-" + str(length + 1)
        with native_session(name) as session:
            hx = session.tensor([1., 2., 3., 4.], dtype=ht.float64, requires_grad=True)
            tx = torch.tensor([1., 2., 3., 4.], dtype=torch.float64, requires_grad=True)
            hb, tb = hx, tx
            try:
                for _ in range(length):
                    hb, tb = hb + 1., tb + 1.
                before = snapshot(hb)
                if length == 15:
                    hv, tv = hb.as_strided((4,), (1,)), tb.as_strided((4,), (1,))
                    hg = session.tensor([1., 1., 1., 1.], dtype=ht.float64)
                    tg = torch.ones(4, dtype=torch.float64)
                    hv.backward(hg)
                    tv.backward(tg)
                    compare(name + "-gradient", grad(hx), snapshot(tx.grad, True))
                else:
                    refused = False
                    try:
                        hb.as_strided((4,), (1,))
                    except ht.NativeError as error:
                        refused = True
                        diagnostics.append({"case": name, "status": error.status,
                                            "scope_guard": "existing 16-node native graph limit"})
                    compare(name + "-existing-limit-enforced", refused, True)
                    compare(name + "-parent-unchanged", snapshot(hb), before)
                    compare(name + "-no-leaf-gradient", grad(hx), None)
            except Exception as error:
                failure(name, error)
            session.audit()

    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(bindings.glob("*.py"))}
    result = {"schema": "heptatorch.f64-partition-dag-tests.v1", "binary_sha256": digest,
              "torch_version": torch.__version__, "torch_git": torch.version.git_version,
              "sessions": sessions, "cases": len(records), "passed": sum(r["passed"] for r in records),
              "failures": [r for r in records if not r["passed"]], "diagnostics": diagnostics,
              "source_sha256": source, "source_unchanged": source == after}
    (args.output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(bool(result["failures"]) or source != after)


if __name__ == "__main__":
    raise SystemExit(main())
