"""Observe actual pinned Torch F64 rounding without calling a native candidate."""
import argparse
import hashlib
import math
import os
from pathlib import Path
import platform
import struct
import sys

os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
import torch

WORDS = (0x7ff0000000000001, 0x7ff0000000000123, 0x7ff4000000000000,
         0xfff0000000000001, 0xfff0000000000123, 0x7ff8000000000123,
         0xfff8000000000123, 0x8000000000000000, 0x7ff0000000000000,
         0xfff0000000000000)
SHAPES = ((), *((n,) for n in (1, 2, 3, 4, 7, 8, 16, 17, 31, 32, 33)))


def main():
    import json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--libc", type=Path, default=Path("/lib/x86_64-linux-gnu/libc.so.6"))
    p.add_argument("--libm", type=Path, default=Path("/lib/x86_64-linux-gnu/libm.so.6"))
    a = p.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert not sys.flags.optimize
    assert str(torch.__version__) == "2.15.0+cpu"
    assert torch.backends.cpu.get_cpu_capability() == "AVX2"
    root = Path(torch.__file__).resolve().parent
    components = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                  for path in (root / "__init__.py", root / "lib/libtorch_cpu.so", a.libc, a.libm)}
    assert components[str(root / "__init__.py")] == "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
    assert components[str(root / "lib/libtorch_cpu.so")] == "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"
    rows = []
    for op in ("trunc", "floor", "ceil", "frac"):
        for shape in SHAPES:
            n = math.prod(shape)
            for word in WORDS:
                raw = struct.pack("<Q", word) * n
                source = torch.frombuffer(bytearray(raw), dtype=torch.float64).reshape(shape)
                result = getattr(torch, op)(source)
                observed = bytes(result.untyped_storage())
                assert bytes(source.untyped_storage()) == raw
                assert result.dtype == torch.float64 and tuple(result.shape) == shape
                values = struct.unpack("<" + "Q" * n, observed)
                rows.append(dict(op=op, shape=list(shape), input=f"{word:016x}",
                                 output=sorted({f"{x:016x}" for x in values}), values=n))
    report = dict(schema="heptatorch.f64-rounding-independent-observation.v1", status="OBSERVED",
                  python=sys.version, torch=str(torch.__version__), torch_git=torch.version.git_version,
                  capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
                  glibc=platform.libc_ver()[1], components=components, cases=len(rows), rows=rows)
    assert len(rows) == 480
    with a.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
