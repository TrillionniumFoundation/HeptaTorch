#!/usr/bin/env python3
"""Append an ExponentialLR protocol object; keep all v6 HIA and old client bodies."""
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import time

W = Path(__file__).resolve().parent
PARENT = W / 'client-scheduler-v3'
OUT = W / 'exponential-lr-v1/client-source-v1'
EXPECTED_MANIFEST = (2891, '243c6c90649b7bb26ab5c3c2b5192a5f2d7a3014ad7c2f066b33439b67f34dad')
EXPECTED_SCHEDULER = (11046, '103914e02e030900bb74e0b1305da52ac535196784a2306c9e9ad86128078ce3')
UPSTREAM = Path('/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/reference-download/site-v2/torch/optim/lr_scheduler.py')
NEW_CLASS = '''class ExponentialLR(LRScheduler):
    """Multiply rates each step through HIA, preserving construction semantics."""
    def __init__(self, optimizer, gamma, last_epoch=-1):
        self.gamma = gamma
        super().__init__(optimizer, last_epoch)

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        # Native periodic mode supplies both operations. The initialization flag
        # selects preservation; every later call selects native multiplication,
        # including calls made when the real last_epoch happens to equal zero.
        operation_epoch = 0 if self._is_initial else 1
        return self._native(0, operation_epoch, 1, self.gamma, pairs)[2]

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native(1, self.last_epoch, 1, self.gamma, pairs)[2]
'''


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())


def enc(v):
    return (json.dumps(v, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        assert f.write(b) == len(b)
    assert p.read_bytes() == b


def top_level_bodies(text):
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    return {n.name: ''.join(lines[n.lineno - 1:n.end_lineno]) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    start, cpu = time.monotonic(), time.process_time()
    assert not OUT.exists()
    mb = (PARENT / 'MANIFEST.json').read_bytes()
    assert (len(mb), pin(mb)['sha256']) == EXPECTED_MANIFEST
    manifest = json.loads(mb)
    assert len(manifest) == 15
    source_root = PARENT / 'client/heptatorch'
    assert {p.relative_to(source_root).as_posix() for p in source_root.rglob('*') if p.is_file()} == set(manifest)
    before = {n: (source_root / n).read_bytes() for n in manifest}
    for n, b in before.items():
        assert pin(b) == manifest[n]
    ub = UPSTREAM.read_bytes()
    assert (len(ub), pin(ub)['sha256']) == (103296, '86de19442f38e8817ee3283853ef4377565d3b6b936a779ce7f5f599f1312849')
    upstream_class = top_level_bodies(ub.decode())['ExponentialLR']
    assert 'if self._is_initial:' in upstream_class and 'base_lr * self.gamma**self.last_epoch' in upstream_class
    old = before['optim/lr_scheduler.py']
    assert (len(old), pin(old)['sha256']) == EXPECTED_SCHEDULER
    export_before = '__all__ = ["LRScheduler", "StepLR"]'
    export_after = '__all__ = ["LRScheduler", "StepLR", "ExponentialLR"]'
    text = old.decode()
    assert text.count(export_before) == 1 and 'class ExponentialLR(' not in text
    after = text.replace(export_before, export_after) + '\n' + NEW_CLASS
    assert after.removesuffix('\n' + NEW_CLASS).replace(export_after, export_before) == text
    originals = top_level_bodies(text)
    candidates = top_level_bodies(after)
    assert set(candidates) == set(originals) | {'ExponentialLR'}
    assert all(candidates[n] == b for n, b in originals.items())
    new_ast = ast.parse(NEW_CLASS)
    assert not any(isinstance(n, ast.BinOp) for n in ast.walk(new_ast))
    assert not any(isinstance(n, ast.Attribute) and n.attr == 'step_size' for n in ast.walk(new_ast))
    candidate = dict(before)
    candidate['optim/lr_scheduler.py'] = after.encode()
    new_manifest = {}
    for name, body in candidate.items():
        ast.parse(body.decode())
        target = OUT / 'client/heptatorch' / name
        put(target, body)
        new_manifest[name] = pin(body)
    assert sum(candidate[n] != before[n] for n in before) == 1
    assert candidate['optim/__init__.py'] == before['optim/__init__.py']
    assert all((source_root / n).read_bytes() == b for n, b in before.items())
    put(OUT / 'MANIFEST.json', enc(new_manifest))
    relation = dict(schema='heptatorch.native-exponential-lr.client.complete-relation.v1', status='PASS_SOURCE_ONLY', upstream=pin(ub), complete_upstream_ExponentialLR=upstream_class, parent_manifest=pin(mb), candidate_manifest=pin(enc(new_manifest)), complete_scheduler_before=text, complete_scheduler_after=after, edits=[dict(before=export_before, after=export_after, occurrences=1), dict(append='\n' + NEW_CLASS)], whole_forward_inverse_equal=True, original_complete_top_level_functions_and_classes_unchanged=list(originals), all_14_other_files_unchanged=True, optim_module_all_five_classes_unchanged=True, StepLR_complete_class_unchanged=True, HIA_source_and_image_unchanged=True, new_class_has_no_Python_numeric_BinOp=True, no_step_size_attribute=True, native_protocol=dict(opcode=61131, version=2, initial_preserve=dict(mode=0, epoch=0, period=1), ordinary_multiply=dict(mode=0, epoch=1, period=1), closed_form=dict(mode=1, epoch='actual last_epoch', period=1), counters='unchanged original HIA modes2/3/4'), actual_Torch_or_native_execution=False, CPU_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-start, limits=dict(CPU=10, alarm=15, AS=268435456))
    assert relation['CPU_seconds'] <= 10 and relation['wall_seconds'] <= 15
    put(OUT / 'COMPLETE_CLIENT_RELATION.json', enc(relation))
    print(json.dumps(dict(status=relation['status'], files=15, changed_files=['optim/lr_scheduler.py'], source=pin(after.encode()), manifest=pin(enc(new_manifest)), CPU_seconds=relation['CPU_seconds'], wall_seconds=relation['wall_seconds']), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
