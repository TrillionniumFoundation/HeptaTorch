#!/usr/bin/env python3
"""Check bounded F64 L1 rejection, input preservation and session recovery."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import NATIVE_SHA256


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--bindings", type=Path,
                        default=Path(__file__).resolve().parents[2] / "bindings/python")
    parser.add_argument("--expected-binary-sha256", default=NATIVE_SHA256)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output must be a new directory")
    args.output.mkdir(parents=True)
    sys.path.insert(0, str(args.bindings.resolve()))
    import heptatorch as ht
    from heptatorch.nn import functional as F

    rows = []
    cases = (
        ("input257", (257,), (257,), False),
        ("target257", (1,), (257,), False),
        ("broadcast289", (17, 1), (1, 17), False),
        ("rank5", (1, 1, 1, 1, 1), (1, 1, 1, 1, 1), False),
        ("weighted257", (257,), (257,), True),
        ("weighted_broadcast289", (17, 1), (1, 17), True),
    )
    for index, (label, ishape, tshape, weighted) in enumerate(cases):
        with ht.TensorSession(args.binary, expected_sha256=args.expected_binary_sha256,
                              trace_directory=args.output / "traces" / str(index)) as session:
            input = session.full(ishape, 2.0, dtype=ht.float64)
            target = session.full(tshape, 1.0, dtype=ht.float64)
            weight = session.full(ishape, 1.0, dtype=ht.float64) if weighted else None
            before = [input.to_bytes(), target.to_bytes()]
            versions = [input.metadata().version, target.metadata().version]
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    F.l1_loss(input, target, weight=weight)
            except NotImplementedError as error:
                rejected = {"type": type(error).__name__, "message": str(error)}
            else:
                raise AssertionError(label + " should reject its unsupported native extent")
            assert before == [input.to_bytes(), target.to_bytes()]
            assert versions == [input.metadata().version, target.metadata().version]
            a = session.tensor([2.0], dtype=ht.float64)
            b = session.tensor([1.0], dtype=ht.float64)
            output = F.l1_loss(a, b)
            assert output.item() == 1.0
            assert session.audit()
            output.release(); a.release(); b.release()
            input.release(); target.release()
            if weight is not None:
                weight.release()
            assert session.audit()
            rows.append({"id": label, "passed": True, "rejection": rejected,
                         "unchanged_input_bytes_and_versions": True,
                         "native_recovery_and_owner_audit": True})

    with ht.TensorSession(args.binary, expected_sha256=args.expected_binary_sha256,
                          trace_directory=args.output / "traces/cross-a") as a_session:
        with ht.TensorSession(args.binary, expected_sha256=args.expected_binary_sha256,
                              trace_directory=args.output / "traces/cross-b") as b_session:
            a = a_session.tensor([2.0], dtype=ht.float64)
            b = b_session.tensor([1.0], dtype=ht.float64)
            try:
                F.l1_loss(a, b)
            except ValueError as error:
                assert str(error) == "all Tensor operands must belong to this TensorSession"
            else:
                raise AssertionError("cross-session L1 must be refused")
            assert a.item() == 2.0 and b.item() == 1.0
            a.release(); b.release()
            assert a_session.audit() and b_session.audit()
            rows.append({"id": "cross_session", "passed": True,
                         "both_native_sessions_recover": True})

    report = {"schema": "heptatorch.l1-f64.boundaries.v1", "checks": len(rows),
              "passed": len(rows), "rows": rows,
              "native_sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest()}
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"checks": len(rows), "passed": len(rows)}))


if __name__ == "__main__":
    main()
