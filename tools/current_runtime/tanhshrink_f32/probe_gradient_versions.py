#!/usr/bin/env python3
"""Record real composite-edge accumulation versions without native execution."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert args.output.is_absolute() and not args.output.exists()
    with args.oracle_lock.open("a+b") as lock:
        print("WAITING_SHARED_ORACLE_LOCK", flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        assert os.environ["ATEN_CPU_CAPABILITY"] == "avx2"

        def snapshot(t):
            return dict(shape=list(t.shape), strides=list(t.stride()), version=t._version,
                storage_bytes=t.untyped_storage().nbytes(), requires_grad=t.requires_grad,
                words=[hex(x & 0xffffffff) for x in t.detach().contiguous().reshape(-1).view(torch.int32).tolist()])

        rows = []
        for direct in (True, False):
            for shape, strides, extent in (((), (), 1), ((8,), (1,), 8),
                                           ((2, 1, 3), (1, 100, 2), 6),
                                           ((2, 0), (1, 2), 4)):
                if direct:
                    root = torch.full(shape, 0.5, requires_grad=True)
                    view = root
                else:
                    root = torch.full((extent,), 0.5, requires_grad=True)
                    view = torch.as_strided(root, shape, strides, 0)
                view.retain_grad()
                y = torch.nn.functional.tanhshrink(view)
                seed = torch.full_like(y, 2.0)
                before_seed = snapshot(seed)
                rounds = []
                for number in range(2):
                    y.backward(seed, retain_graph=True)
                    rounds.append(dict(round=number+1, root_gradient=snapshot(root.grad),
                        retained_gradient=snapshot(view.grad), seed=snapshot(seed)))
                    assert snapshot(seed) == before_seed
                rows.append(dict(direct_leaf=direct, input=snapshot(view), output=snapshot(y),
                    saved_tanh=snapshot(y.grad_fn.next_functions[1][0]._saved_result), rounds=rounds))
        report = dict(schema="heptatorch.tanhshrink-f32.gradient-version-probe.v1",
            status="REFERENCE_ONLY", torch_version=torch.__version__,
            torch_build_commit=torch.version.git_version, rows=rows,
            native_executed=False, numerical_qualification_transferred=False)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2)
            stream.write("\n")
        print(json.dumps(dict(status=report["status"], rows=[dict(direct_leaf=r["direct_leaf"],
            shape=r["input"]["shape"], root_versions=[x["root_gradient"]["version"] for x in r["rounds"]],
            retained_versions=[x["retained_gradient"]["version"] for x in r["rounds"]]) for r in rows])), flush=True)


if __name__ == "__main__":
    main()
