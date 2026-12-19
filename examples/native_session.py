"""Run a small differentiation graph through the HIA public session."""
from pathlib import Path
import argparse
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bindings/python"))
from heptatorch import NativeSession, Payload, reference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    with NativeSession(args.binary, trace_directory=args.trace,
                       expected_sha256=args.expected_sha256) as session:
        rows = session.request([
            (1, 1, 1, 2, 0, 0, 0, Payload(struct.pack("<2f", 2, 3), 4)),
            (2, 3, reference(1), reference(1)),
            (4, 7, reference(2)),
            (7, reference(3)),
            (11, reference(1)),
            (10, reference(3)),
            (53,),
        ])
        print(json.dumps({
            "sum_of_squares": struct.unpack("<f", rows[5].payload)[0],
            "gradient": list(struct.unpack("<2f", rows[4].payload)),
            "native_object_audit": rows[6].value,
        }, sort_keys=True))


if __name__ == "__main__":
    main()
