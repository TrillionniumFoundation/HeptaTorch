import hashlib
import importlib.util
import json
import os
from pathlib import Path
import torch

path = Path(__file__).resolve().parents[2] / 'tools/current_runtime/opt_in_conv2d_bias_rounding/qualify.py'
spec = importlib.util.spec_from_file_location('rounding', path)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
rows = []
for label, first, last, bias, _, pre, post in r.CASES:
    x = torch.ones((1, 2, 4, 4))
    w = torch.zeros((2, 2, 3, 3))
    w[:, 0, 0, 0] = r.value(first)
    w[:, 1, 2, 2] = r.value(last)
    b = torch.full((2,), r.value(bias))
    with torch.backends.mkldnn.flags(enabled=False):
        result = torch.nn.functional.conv2d(x, w, b)
    raw = r.custody.values(result)
    rows.append(dict(name=label, actual_words=sorted({raw[i:i + 4].hex() for i in range(0, len(raw), 4)}),
                     expected_pre=pre, expected_post=post,
                     match_pre=raw == bytes.fromhex(pre) * result.numel(),
                     match_post=raw == bytes.fromhex(post) * result.numel()))
print(json.dumps(dict(schema='heptatorch.slow-conv-mkl-reference-probe.v1',
                      torch=str(torch.__version__), capability=torch.backends.cpu.get_cpu_capability(),
                      reference_program_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                      env={k: os.environ.get(k) for k in ('MKL_CBWR', 'MKL_ENABLE_INSTRUCTIONS', 'MKL_VERBOSE', 'ATEN_CPU_CAPABILITY')},
                      rows=rows), sort_keys=True))
