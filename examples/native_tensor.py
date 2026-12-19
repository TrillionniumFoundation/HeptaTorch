"""Compute and train through Python Tensor objects backed by the HIA process."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bindings/python"))
from heptatorch import TensorSession


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    with TensorSession(args.binary, expected_sha256=args.expected_sha256,
                       trace_directory=args.trace) as session:
        x = session.tensor([2.0, 3.0], requires_grad=True)
        loss = (x * x).sum()
        loss.backward()
        result = dict(loss=loss.item(), gradient=x.grad.tolist())
        x.sgd_(0.125)
        result["after_sgd"] = x.tolist()
        result["native_object_audit"] = session.audit()
        print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
