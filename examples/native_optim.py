"""Train a native parameter through the public SGD optimizer object."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bindings/python"))
from heptatorch import TensorSession, optim


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    with TensorSession(args.binary, expected_sha256=args.expected_sha256, trace_directory=args.trace) as session:
        parameter = session.tensor([4.0], requires_grad=True)
        optimizer = optim.SGD([parameter], lr=0.25)
        losses = []
        for _ in range(4):
            optimizer.zero_grad()
            loss = (parameter * parameter).sum()
            losses.append(loss.item())
            loss.backward()
            optimizer.step()
        print(json.dumps({"losses": losses, "parameter": parameter.tolist(), "optimizer": optimizer.state_dict(), "native_object_audit": session.audit()}, sort_keys=True))


if __name__ == "__main__":
    main()
