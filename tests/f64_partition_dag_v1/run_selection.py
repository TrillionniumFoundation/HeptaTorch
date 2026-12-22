#!/usr/bin/env python3
"""Differential F64 logical selection VJPs, retained gradients and ownership."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--bindings-path", type=Path, required=True)
    parser.add_argument("--torch-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--selection-opcode", type=int, choices=(60134, 61134), default=60134)
    args = parser.parse_args()
    sys.path.insert(0, str(args.torch_path.resolve()))
    import torch
    assert (torch.__version__, torch.version.git_version) == (
        "2.15.0+cpu", "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e")
    sys.path.insert(0, str(args.bindings_path.resolve()))
    import heptatorch as ht
    binary = args.binary.resolve(strict=True)
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    args.output.mkdir(parents=True, exist_ok=False)
    observations, diagnostics = [], []
    sessions = 0

    def sources():
        return {str(path.relative_to(args.bindings_path)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted((args.bindings_path / "heptatorch").rglob("*.py"))}

    before_sources = sources()

    def compare(case, actual, expected):
        row = {"case": case, "actual": actual, "expected": expected, "passed": actual == expected}
        observations.append(row)
        with (args.output / "observations.jsonl").open("a") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")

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
        gradient = tensor.grad
        try:
            return snapshot(gradient)
        finally:
            if gradient is not None:
                gradient.release()

    def leaves(session):
        data = [1., 2., 3., 4., 5., 6.]
        return session.tensor(data, dtype=ht.float64, requires_grad=True), torch.tensor(
            data, dtype=torch.float64, requires_grad=True)

    def run(name, action):
        nonlocal sessions
        sessions += 1
        try:
            with ht.TensorSession(binary, expected_sha256=digest,
                                  trace_directory=args.output / "traces" / name) as session:
                try:
                    action(session, name)
                except Exception as error:
                    compare(name + "-execution", {"type": type(error).__name__, "message": str(error)}, "completed")
                try:
                    session.audit()
                    compare(name + "-audit", True, True)
                except Exception as error:
                    compare(name + "-audit", {"type": type(error).__name__, "message": str(error)}, True)
        except Exception as error:
            compare(name + "-session", {"type": type(error).__name__, "message": str(error)}, "clean")

    def pair(name, actual, expected):
        compare(name, snapshot(actual), snapshot(expected, True))

    def backward(name, output, reference, targets, seed=None):
        for index, retain in enumerate((True, False)):
            output.backward(None if seed is None else seed[0], retain_graph=retain)
            reference.backward(None if seed is None else seed[1], retain_graph=retain)
            for label, actual, expected in targets:
                compare(f"{name}-backward{index + 1}-{label}", grad(actual), snapshot(expected.grad, True))

    # This is a numerical counterexample to replacing logical selection by an
    # arbitrary storage view, even when the ultimate leaf gradient is correct.
    for operation in ("narrow", "select"):
        def retained_overlap(session, name, operation=operation):
            hx, tx = leaves(session)
            hq, tq = (hx * 2).as_strided((2, 2), (1, 1)), (tx * 2).as_strided((2, 2), (1, 1))
            hq.retain_grad()
            tq.retain_grad()
            if operation == "narrow":
                hv, tv = hq.narrow(1, 0, 1), tq.narrow(1, 0, 1)
            else:
                hv, tv = hq.select(1, 0), tq.select(1, 0)
            hv.retain_grad()
            tv.retain_grad()
            pair(name + "-forward", hv, tv)
            backward(name, hv.sum(), tv.sum(), (("leaf", hx, tx), ("parent", hq, tq), ("view", hv, tv)))
        run("retained-overlap-" + operation, retained_overlap)

    for family in ("split", "chunk", "tensor_split"):
        def shared_parent(session, name, family=family):
            hx, tx = leaves(session)
            hy = session.tensor([2., 3., 5., 7., 11., 13.], dtype=ht.float64, requires_grad=True)
            ty = torch.tensor([2., 3., 5., 7., 11., 13.], dtype=torch.float64, requires_grad=True)
            hb, tb = hx + hy, tx + ty
            hb.retain_grad()
            tb.retain_grad()
            args = {"split": (2,), "chunk": (3,), "tensor_split": ([2, 4],)}[family]
            hp, tp = getattr(hb, family)(*args), getattr(tb, family)(*args)
            hp[0].retain_grad()
            hp[2].retain_grad()
            tp[0].retain_grad()
            tp[2].retain_grad()
            hl, tl = hp[0].sum() * 3 + hp[2].sum() * 5, tp[0].sum() * 3 + tp[2].sum() * 5
            pair(name + "-first", hp[0], tp[0])
            pair(name + "-third", hp[2], tp[2])
            backward(name, hl, tl, (("x", hx, tx), ("y", hy, ty), ("parent", hb, tb),
                                    ("first", hp[0], tp[0]), ("third", hp[2], tp[2])))
        run("shared-parent-" + family, shared_parent)

    def distinct_groups(session, name):
        hx, tx = leaves(session)
        hy = session.tensor([2.] * 6, dtype=ht.float64, requires_grad=True)
        ty = torch.tensor([2.] * 6, dtype=torch.float64, requires_grad=True)
        hb, tb = hx + hy, tx + ty
        hb.retain_grad()
        tb.retain_grad()
        hp, tp = hb.split(3), tb.split(3)
        hq, tq = hb.chunk(2), tb.chunk(2)
        hl, tl = hp[0].sum() * 3 + hq[1].sum() * 5, tp[0].sum() * 3 + tq[1].sum() * 5
        backward(name, hl, tl, (("x", hx, tx), ("y", hy, ty), ("parent", hb, tb)))
    run("two-distinct-partition-groups", distinct_groups)

    for family in ("split", "chunk"):
        def signed_zero(session, name, family=family):
            hx, tx = leaves(session)
            hp, tp = getattr(hx, family)(2 if family == "split" else 3), getattr(tx, family)(2 if family == "split" else 3)
            hterms = [(part * -0.0).sum() for part in hp]
            tterms = [(part * -0.0).sum() for part in tp]
            hl, tl = hterms[0] + hterms[1] + hterms[2], tterms[0] + tterms[1] + tterms[2]
            backward(name, hl, tl, (("leaf", hx, tx),))
        run("partition-negative-zero-" + family, signed_zero)

    def aggregation_guard(session, name):
        hx, tx = leaves(session)
        row = session.native.command(args.selection_opcode, 1, 3, session._handle(hx), 0, 0, 0, 0)
        group = session._wrap(row)
        first = group.narrow(0, 0, 2)
        before = snapshot(hx)
        try:
            group.narrow(0, 1, 2)
            overlap_rejected = False
        except ht.NativeError as error:
            overlap_rejected = error.status == 7
        compare(name + "-overlapping-interval-refused", overlap_rejected, True)
        compare(name + "-parent-unchanged-after-refusal", snapshot(hx), before)
        loss = first.sum()
        try:
            loss.backward(retain_graph=True)
            incomplete_rejected = False
        except RuntimeError as error:
            incomplete_rejected = True
            diagnostics.append({"case": name, "incomplete_group_error": str(error)})
        compare(name + "-incomplete-group-refused", incomplete_rejected, True)
        compare(name + "-incomplete-group-no-leaf-gradient", grad(hx), None)
        second = group.narrow(0, 2, 4)
        group.release()
        tp = tx.split([2, 4])
        backward(name, first.sum() * 3 + second.sum() * 5, tp[0].sum() * 3 + tp[1].sum() * 5,
                 (("leaf", hx, tx),))
    run("native-aggregation-transaction-guards", aggregation_guard)

    for family, additions, accepted in (("narrow", 15, True), ("narrow", 16, False),
                                         ("split", 14, True), ("split", 15, False)):
        def graph_capacity(session, name, family=family, additions=additions, accepted=accepted):
            hx, tx = leaves(session)
            hb, tb = hx, tx
            for _ in range(additions):
                hb, tb = hb + 1., tb + 1.
            before = snapshot(hb)
            try:
                hv = hb.narrow(0, 0, 6) if family == "narrow" else hb.split(6)[0]
                admitted = True
            except ht.NativeError as error:
                admitted = False
                diagnostics.append({"case": name, "native_status": error.status,
                                    "scope_guard": "existing 16-node F64 native DAG capacity"})
            compare(name + "-bounded-admission", admitted, accepted)
            if accepted and admitted:
                tv = tb.narrow(0, 0, 6) if family == "narrow" else tb.split(6)[0]
                hg = session.tensor([1.] * 6, dtype=ht.float64)
                tg = torch.ones(6, dtype=torch.float64)
                backward(name, hv, tv, (("leaf", hx, tx),), (hg, tg))
            elif not admitted:
                compare(name + "-parent-unchanged", snapshot(hb), before)
                compare(name + "-no-partial-gradient", grad(hx), None)
        run(f"native-dag-limit-{family}-{additions}", graph_capacity)

    for profile in ("leaf", "computed", "transpose", "overlap", "zero-stride", "offset", "empty"):
        for operation in ("narrow", "select"):
            if profile == "empty" and operation == "select":
                continue
            def geometry(session, name, profile=profile, operation=operation):
                hx, tx = leaves(session)
                if profile == "leaf":
                    hq, tq = hx, tx
                    axis, start = 0, -2
                elif profile == "computed":
                    hq, tq = hx * 2, tx * 2
                    axis, start = 0, 2
                elif profile == "transpose":
                    hq, tq = (hx * 2).as_strided((3, 2), (1, 3)), (tx * 2).as_strided((3, 2), (1, 3))
                    axis, start = -1, -1
                elif profile == "overlap":
                    hq, tq = (hx * 2).as_strided((3, 3), (1, 1)), (tx * 2).as_strided((3, 3), (1, 1))
                    axis, start = 1, 1
                elif profile == "zero-stride":
                    hq, tq = (hx * 2).as_strided((3, 2), (0, 1)), (tx * 2).as_strided((3, 2), (0, 1))
                    axis, start = 0, 1
                elif profile == "offset":
                    hq, tq = (hx * 2).as_strided((2, 2), (2, 1), 1), (tx * 2).as_strided((2, 2), (2, 1), 1)
                    axis, start = 0, 1
                else:
                    hq, tq = hx * 2, tx * 2
                    axis, start = 0, 6
                if hq is not hx:
                    hq.retain_grad()
                    tq.retain_grad()
                if operation == "narrow":
                    length = 0 if profile == "empty" else 1
                    hv, tv = hq.narrow(axis, start, length), tq.narrow(axis, start, length)
                else:
                    hv, tv = hq.select(axis, start), tq.select(axis, start)
                hv.retain_grad()
                tv.retain_grad()
                pair(name + "-forward", hv, tv)
                values = [float(index + 1) for index in range(tv.numel())]
                tg = torch.tensor(values, dtype=torch.float64).reshape(tv.shape)
                # Construct the explicit seed directly in the required shape.
                # The older F64 seed gate independently rejects untracked
                # reshape aliases, which is outside selection VJP admission.
                hg = session.tensor(tg.tolist(), dtype=ht.float64)
                backward(name, hv, tv, (("leaf", hx, tx), ("parent", hq, tq), ("view", hv, tv)), (hg, tg))
            run("geometry-" + profile + "-" + operation, geometry)

    def generic_strided(session, name):
        hx, tx = leaves(session)
        hv, tv = hx.as_strided((2, 2), (1, 1)), tx.as_strided((2, 2), (1, 1))
        hg, tg = session.tensor([[2., 3.], [5., 7.]], dtype=ht.float64), torch.tensor([[2., 3.], [5., 7.]], dtype=torch.float64)
        backward(name, hv, tv, (("leaf", hx, tx),), (hg, tg))
    run("generic-as-strided-version-preserved", generic_strided)

    for operation in ("add", "sub", "mul", "div"):
        def release_parent(session, name, operation=operation):
            hx, tx = leaves(session)
            hy = session.tensor([2., 4., 8., 16., 32., 64.], dtype=ht.float64, requires_grad=True)
            ty = torch.tensor([2., 4., 8., 16., 32., 64.], dtype=torch.float64, requires_grad=True)
            hb, tb = getattr(hx, operation)(hy), getattr(tx, operation)(ty)
            hv, tv = hb.narrow(0, 2, 2), tb.narrow(0, 2, 2)
            hb.release()
            del tb
            hv.retain_grad()
            tv.retain_grad()
            hg = session.tensor([3., 5.], dtype=ht.float64)
            tg = torch.tensor([3., 5.], dtype=torch.float64)
            backward(name, hv, tv, (("x", hx, tx), ("y", hy, ty), ("view", hv, tv)), (hg, tg))
        run("released-binary-parent-" + operation, release_parent)

    for profile in ("mutated-saved", "freed-saved"):
        def saved_guard(session, name, profile=profile):
            hx, tx = leaves(session)
            hy = session.tensor([2.] * 6, dtype=ht.float64)
            ty = torch.tensor([2.] * 6, dtype=torch.float64)
            hv, tv = (hx * hy).narrow(0, 2, 2), (tx * ty).narrow(0, 2, 2)
            hl, tl = hv.sum(), tv.sum()
            if profile == "mutated-saved":
                hy.fill_(7.)
                ty.fill_(7.)
            else:
                hl.backward()
                tl.backward()
            before, expected = grad(hx), snapshot(tx.grad, True)
            try:
                tl.backward()
                oracle_rejected = False
            except RuntimeError:
                oracle_rejected = True
            try:
                hl.backward()
                native_rejected = False
            except RuntimeError as error:
                native_rejected = True
                diagnostics.append({"case": name, "native_status": getattr(error, "status", None),
                                    "public_exception": type(error).__name__, "message": str(error)})
            compare(name + "-rejected", native_rejected, oracle_rejected)
            compare(name + "-before", before, expected)
            compare(name + "-no-partial-gradient", grad(hx), before)
        run("guard-" + profile, saved_guard)

    result = {"schema": "heptatorch.f64-logical-selection-tests.v1", "binary_sha256": digest,
              "selection_opcode": args.selection_opcode,
              "torch_version": torch.__version__, "torch_git": torch.version.git_version,
              "sessions": sessions, "observations": len(observations),
              "passed": sum(row["passed"] for row in observations),
              "failures": [row for row in observations if not row["passed"]],
              "diagnostics": diagnostics, "bindings_sha256": before_sources,
              "source_unchanged": before_sources == sources()}
    (args.output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(bool(result["failures"]) or not result["source_unchanged"])


if __name__ == "__main__":
    raise SystemExit(main())
