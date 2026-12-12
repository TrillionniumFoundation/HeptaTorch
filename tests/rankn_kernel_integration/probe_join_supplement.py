#!/usr/bin/env python3
"""Check Bool join copy routes when a one-dimensional empty is skipped."""
import fcntl
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys


def main():
    lock_path, output = map(Path, sys.argv[1:])
    lock = lock_path.open('rb')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    import torch
    assert torch.__version__ == '2.15.0+cpu'
    assert torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    helper = Path('/home/qq/heptatorch-work/20261212-d637-join-probe.py')
    assert hashlib.sha256(helper.read_bytes()).hexdigest() == '7876fe53ec1df918ddfc63e4ef327c5c248d9b16ce847896ebaa10a4c401ec6c'
    spec = importlib.util.spec_from_file_location('literal_storage_snapshot', helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    before = module.package_files(torch)
    rows = []
    for shape in ([6], [2, 3], [2, 1, 3]):
        x = torch.frombuffer(bytearray([0, 2, 255, 128, 1, 3]), dtype=torch.bool).reshape(shape)
        empty = torch.empty(0, dtype=torch.bool)
        for inputs in ([x], [x, x], [empty, x], [x, empty], [empty, x, empty], [x, empty, x]):
            for axis in range(len(shape)):
                result = torch.cat(inputs, dim=axis)
                rows.append(dict(operation='cat', axis=axis, inputs=[module.snapshot(t) for t in inputs],
                                 result=module.snapshot(result)))
    for shape in ([], [1], [1, 1], [1, 1, 1]):
        x = torch.frombuffer(bytearray([255]), dtype=torch.bool).reshape(shape)
        for inputs in ([x], [x, x]):
            for axis in range(len(shape) + 1):
                result = torch.stack(inputs, dim=axis)
                rows.append(dict(operation='stack', axis=axis, inputs=[module.snapshot(t) for t in inputs],
                                 result=module.snapshot(result)))
    after = module.package_files(torch)
    assert before == after
    raw = gzip.compress(b''.join(json.dumps(row, sort_keys=True).encode() + b'\n' for row in rows), mtime=0)
    output.mkdir(exist_ok=False)
    (output / 'observations.jsonl.gz').write_bytes(raw)
    report = dict(status='PASS_PINNED_TORCH_BOOL_JOIN_SUPPLEMENT', cases=len(rows),
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  cpu_capability=torch.backends.cpu.get_cpu_capability(),
                  package_files_before=before, package_files_after=after,
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  helper_sha256=hashlib.sha256(helper.read_bytes()).hexdigest(),
                  observations_sha256=hashlib.sha256(raw).hexdigest())
    (output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
