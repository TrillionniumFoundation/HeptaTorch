"""Small rank-five binary64 example for the explicitly paired runtime."""
import json
from pathlib import Path
import struct
import sys

import heptatorch as ht
from heptatorch_runtime import open_session


def main():
    trace = Path(sys.argv[1]).absolute()
    session = open_session(trace_directory=trace)
    owned, failures, result = [], [], None
    try:
        base = session.from_bytes(struct.pack("<3d", 1, 2, 3),
                                  (1, 1, 1, 1, 3), dtype=ht.float64, requires_grad=True)
        owned.append(base)
        view = base.as_strided((1, 1, 1, 2, 3), (6, 6, 6, 0, 1), 0)
        owned.append(view)
        view.retain_grad()
        seed_bytes = struct.pack("<6d", 1 + 2 ** -40, 2 ** -45, -2, 3, 4, 6)
        seed = session.from_bytes(seed_bytes, (1, 1, 1, 2, 3), dtype=ht.float64)
        owned.append(seed)
        view.backward(seed)
        leaf, retained = base.grad, view.grad
        if leaf is None or retained is None:
            raise RuntimeError("rank-five binary64 gradients were not published")
        owned.extend((leaf, retained))
        expected = struct.pack("<3d", 4 + 2 ** -40, 4 + 2 ** -45, 4)
        if leaf.to_bytes() != expected or retained.to_bytes() != seed_bytes:
            raise RuntimeError("rank-five binary64 gradient bytes differ")
        if base.grad is not leaf or view.grad is not retained:
            raise RuntimeError("gradient getter identity differs")
        session.audit()
        result = {"status": "PASS", "dtype": "float64", "rank": 5,
                  "shape": list(view.shape), "leaf_gradient_hex": expected.hex()}
    finally:
        for tensor in reversed(owned):
            try:
                tensor.release()
            except BaseException as error:
                failures.append({"step": "release", "type": type(error).__name__, "message": str(error)})
        try:
            session.audit()
        except BaseException as error:
            failures.append({"step": "audit", "type": type(error).__name__, "message": str(error)})
        try:
            session.close()
        except BaseException as error:
            failures.append({"step": "close", "type": type(error).__name__, "message": str(error)})
        if failures:
            raise RuntimeError("example cleanup failed: " + json.dumps(failures, sort_keys=True))
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
