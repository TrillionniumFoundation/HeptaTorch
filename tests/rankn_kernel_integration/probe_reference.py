#!/usr/bin/env python3
"""Collect literal pinned-Torch Bool copy-route and output-layout observations."""
import argparse
import fcntl
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import platform
import sys
import time


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def snapshot(tensor):
    raw = bytes(tensor.untyped_storage())
    shape, strides = list(tensor.shape), list(tensor.stride())
    width, offset = tensor.element_size(), tensor.storage_offset()
    logical = bytearray()
    for coordinate in itertools.product(*(range(size) for size in shape)):
        address = (offset + sum(i * s for i, s in zip(coordinate, strides))) * width
        logical.extend(raw[address:address + width])
    return dict(dtype=str(tensor.dtype), shape=shape, strides=strides, offset=offset,
                physical_hex=raw.hex(), logical_hex=logical.hex())


def package_files(torch):
    root = Path(torch.__file__).parent
    files = [root / '__init__.py', next(root.glob('_C*.so')), root / 'lib/libtorch_cpu.so']
    return {str(path): dict(bytes=path.stat().st_size, sha256=digest(path.read_bytes())) for path in files}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lock', type=Path, required=True)
    args = parser.parse_args()
    lock = args.lock.open('rb')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    import torch
    assert torch.__version__ == '2.15.0+cpu'
    assert torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    started = time.time()
    args.output.mkdir(parents=True, exist_ok=False)
    before = package_files(torch)
    rows = []
    bits = bytes([0, 2, 255, 128, 1, 3])
    for size in (1, 2, 7, 31, 32, 33, 64):
        for shape in ([size], [2, size], [size, 2]):
            rank = len(shape)
            dense = [1] if rank == 1 else [shape[1], 1]
            layouts = {'dense': dense, 'gap': [s * 2 for s in dense], 'broadcast': [0] * rank}
            if rank == 2:
                layouts['transpose'] = [1, shape[0]]
            for layout, strides in layouts.items():
                extent = 1 + sum((d - 1) * s for d, s in zip(shape, strides))
                sources = []
                for phase in (0, 2):
                    raw = bytearray(bits[(i + phase) % len(bits)] for i in range(extent))
                    sources.append(torch.frombuffer(raw, dtype=torch.bool).as_strided(shape, strides))
                for operation in ('cat', 'stack'):
                    for axis in sorted({0, rank - 1 if operation == 'cat' else rank}):
                        result = getattr(torch, operation)(sources, dim=axis)
                        rows.append(dict(size=size, layout=layout, operation=operation, axis=axis,
                                         sources=[snapshot(x) for x in sources], result=snapshot(result)))
    for dtype in (torch.float32, torch.bool):
        for layouts in (('channels_last', 'channels_last'), ('channels_last', 'contiguous'), ('contiguous', 'contiguous')):
            sources = []
            for index, layout in enumerate(layouts):
                value = torch.arange(2 * 3 * 4 * 5, dtype=torch.float32).reshape(2, 3, 4, 5).to(dtype)
                if layout == 'channels_last':
                    value = value.contiguous(memory_format=torch.channels_last)
                sources.append(value)
            for operation in ('cat', 'stack'):
                for axis in range(4 if operation == 'cat' else 5):
                    result = getattr(torch, operation)(sources, dim=axis)
                    rows.append(dict(layout=list(layouts), operation=operation, axis=axis,
                                     sources=[snapshot(x) for x in sources], result=snapshot(result)))
    after = package_files(torch)
    assert before == after
    raw = gzip.compress(b''.join(json.dumps(row, sort_keys=True).encode() + b'\n' for row in rows), mtime=0)
    (args.output / 'observations.jsonl.gz').write_bytes(raw)
    report = dict(status='PASS_PINNED_TORCH_JOIN_BOOL_LAYOUT_PROBE', cases=len(rows),
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), python=sys.executable,
                  host=platform.node(), package_files_before=before, package_files_after=after,
                  source_sha256=digest(Path(__file__).read_bytes()), observations_sha256=digest(raw),
                  observation_bytes=len(raw), elapsed_seconds=time.time() - started)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
