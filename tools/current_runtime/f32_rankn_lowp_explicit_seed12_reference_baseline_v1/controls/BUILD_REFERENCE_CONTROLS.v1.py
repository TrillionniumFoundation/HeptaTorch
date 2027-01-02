#!/usr/bin/env python3
"""Freeze a distinct lawful Half/BFloat16-seed contract; execute no reference."""
import ast
import hashlib
import json
import math
import os
import resource
import signal
import struct
import time
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD = B / 'precision/f32-nonleaf-seed-cast-v1'
OUT = B / 'precision/f32-lowp-explicit-seed-v1'


def need(v, m):
    if not v:
        raise AssertionError(m)


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(name, b):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        need(f.write(b) == len(b), 'whole create-only artifact')
        f.flush()
        os.fsync(f.fileno())
    need(p.read_bytes() == b, 'whole artifact readback')
    return dict(path=str(p), content=pin(b))


def derive(before, replacements):
    after = before
    edits = []
    for a, b, count in replacements:
        need(after.count(a) == count, 'exact old control occurrence')
        after = after.replace(a, b)
        edits.append(dict(before=a, after=b, occurrences=count))
    back = after
    for e in reversed(edits):
        need(back.count(e['after']) == e['occurrences'], 'exact inverse occurrence')
        back = back.replace(e['after'], e['before'])
    need(back == before, 'whole control inverse')
    ast.parse(after)
    return after, dict(before_raw=before, after_raw=after, edits=edits,
                      complete_forward_and_inverse_equal=True)


def build_plan():
    patterns = {
        5: [0x3c00, 0xbc00, 0x0000, 0x8000, 0x0001, 0x8001, 0x7bff, 0x0400,
            0x7e01, 0xfe02, 0x7c00, 0xfc00, 0x3800, 0xb800, 0x3555, 0xb555],
        6: [0x3f80, 0xbf80, 0x0000, 0x8000, 0x0001, 0x8001, 0x7f7f, 0x0080,
            0x7fc1, 0xffc2, 0x7f80, 0xff80, 0x3f00, 0xbf00, 0x3eaa, 0xbeaa],
    }
    f32 = [0x3f800000, 0xbf800000, 0x40000000, 0xc0000000,
           0x3e800000, 0xbe800000, 0x00000000, 0x80000000]
    templates = [
        ('leaf_rank5_contiguous', 'detached_highrank_leaf', 5, [2, 4], [4, 1], 0, 8, [4, 1], 0, 8, False, [0, 0]),
        ('leaf_rank6_gapped_target_broadcast_seed', 'detached_highrank_leaf', 6, [2, 3], [7, 2], 1, 15, [0, 1], 1, 5, False, [0, 0]),
        ('leaf_rank64_empty', 'detached_highrank_leaf', 64, [0], [1], 0, 0, [1], 0, 0, False, [0, 0]),
        ('view_rank5_contiguous_retained', 'as_strided_of_leaf', 5, [2, 4], [4, 1], 0, 8, [4, 1], 0, 8, True, [1, 0]),
        ('view_rank17_offset_gapped_transpose_seed', 'as_strided_of_leaf', 17, [2, 3], [8, 2], 2, 16, [1, 2], 1, 8, False, [0, 0]),
        ('view_rank64_broadcast_gapped_seed_retained', 'as_strided_of_leaf', 64, [2, 3], [0, 1], 2, 6, [7, 2], 1, 15, True, [1, 0]),
    ]
    cases = []
    for dtype in (5, 6):
        for label, construction, rank, tail, strides_tail, offset, extent, seed_tail, seed_offset, seed_extent, retain, backward in templates:
            shape = [1] * (rank - len(tail)) + tail
            strides = [max(1, extent)] * (rank - len(tail)) + strides_tail
            seed_strides = [max(1, seed_extent)] * (rank - len(tail)) + seed_tail
            raw = b''.join(struct.pack('<I', f32[i % len(f32)]) for i in range(extent))
            seed_raw = b''.join(struct.pack('<H', patterns[dtype][i % 16]) for i in range(seed_extent))
            count = math.prod(shape)
            need(5 <= rank <= 64 and count <= 8, 'predeclared finite ordinary domain')
            for ss, at, size in ((strides, offset, extent), (seed_strides, seed_offset, seed_extent)):
                need(len(ss) == rank and all(x >= 0 for x in ss), 'complete nonnegative strides')
                need(at <= size and (count == 0 or at + sum((n - 1) * s for n, s in zip(shape, ss)) < size), 'whole initialized storage window')
            cases.append(dict(case=len(cases), name=('half_' if dtype == 5 else 'bfloat16_') + label,
                operation='explicit_lowp_seed_backward', construction=construction,
                dtype=0, seed_dtype=dtype, base_shape=[extent], seed_base_shape=[seed_extent],
                shape=shape, strides=strides, storage_offset=offset,
                seed_strides=seed_strides, seed_storage_offset=seed_offset,
                storage_hex=raw.hex(), storage_pin=pin(raw),
                seed_storage_hex=seed_raw.hex(), seed_storage_pin=pin(seed_raw),
                retain_view_grad=retain, backward_retain=backward))
    return dict(schema='heptatorch.f32-rankn-lowp-explicit-seed-cast.plan12.v1',
        construction='Only ordinary real tensors and lawful as_strided views; all allocated storage bytes are explicit.',
        expected_stages=['initial', 'backward_first', 'backward_second', 'gradient_cleared'],
        bit_comparison='Exact logical and complete storage hexadecimal bytes, types, metadata and versions. No numerical tolerance.',
        cases=cases)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    os.nice(max(0, 19 - os.nice(0)))
    cpu, wall = time.process_time(), time.monotonic()
    source_names = ['CHECK_REFERENCE_NONLEAF_SEED12.v1.py',
                    'RUN_REFERENCE_NONLEAF_SEED12_ONCE.v1.py', 'SUM_COMMON.py']
    original = {n: (OLD / n).read_bytes() for n in source_names}
    expected = [(9262, '057f6f7fe860021e021999f408cebdedca73e149ffb17193ab56e22654d65e35'),
                (4598, '61d86131ae1643cc114efa3844e617cd4816603e9b9c3df18bc3ad76e11abf68'),
                (5118, '262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c')]
    for n, want in zip(source_names, expected):
        need((len(original[n]), hashlib.sha256(original[n]).hexdigest()) == want, 'complete original successful control')
    worker_old = original[source_names[0]].decode()
    worker, wr = derive(worker_old, [
        ('One fixed lawful high-rank as_strided F64 seed reference; no numerical substitute.', 'One fixed lawful high-rank Half/BFloat16 seed reference for leaves and views; no numerical substitute.', 1),
        ("        base = base.reshape(spec['base_shape']).requires_grad_(True)\n        x = base.as_strided(spec['shape'], spec['strides'], spec['storage_offset'])\n",
         "        base = base.reshape(spec['base_shape'])\n        if spec['construction'] == 'as_strided_of_leaf': base.requires_grad_(True)\n        x = base.as_strided(spec['shape'], spec['strides'], spec['storage_offset'])\n        if spec['construction'] == 'detached_highrank_leaf': x = x.detach().requires_grad_(True)\n", 1),
        ("        dtype = torch.float32 if spec['seed_dtype'] == 0 else torch.float64\n", "        dtype = {5: torch.float16, 6: torch.bfloat16}[spec['seed_dtype']]\n", 1),
        ("        C.need(base.is_leaf and base.requires_grad and not x.is_leaf and x.requires_grad and not seed.requires_grad, 'ordinary differentiable leaf base, nonleaf view and untracked real seed')\n",
         "        C.need(base.is_leaf and base.requires_grad == (spec['construction'] == 'as_strided_of_leaf') and x.is_leaf == (spec['construction'] == 'detached_highrank_leaf') and x.requires_grad and not seed.requires_grad, 'exact ordinary differentiable F32 leaf/view and untracked low precision real seed')\n", 1),
        ("        base.grad = None\n        if spec['retain_view_grad']: x.grad = None\n", "        if spec['construction'] == 'as_strided_of_leaf': base.grad = None\n        if spec['construction'] == 'detached_highrank_leaf' or spec['retain_view_grad']: x.grad = None\n", 1),
        ("x['seed_dtype'] in (0, 4)", "x['seed_dtype'] in (5, 6)", 1),
        ("x['operation'] == 'nonleaf_view_backward' and x['construction'] == 'as_strided_of_leaf'", "x['operation'] == 'explicit_lowp_seed_backward' and x['construction'] in ('as_strided_of_leaf', 'detached_highrank_leaf')", 1),
        ('exact F32 high-rank nonleaf view and real same-shape seed domain', 'exact F32 high-rank leaf/view and real low precision same-shape seed domain', 1),
        ('f32-rankn-nonleaf-seed-cast', 'f32-rankn-lowp-explicit-seed-cast', 3),
        ('PASS_COMPLETE_FIXED_TORCH_NONLEAF_SEED12', 'PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12', 2),
    ])
    common, cr = derive(original['SUM_COMMON.py'].decode(), [
        ('m.dtype.value in(0,4)', 'm.dtype.value in(0,4,5,6)', 1),
        ('t.dtype in(torch.float32,torch.float64)', 't.dtype in(torch.float32,torch.float64,torch.float16,torch.bfloat16)', 1),
        ('dtype=0 if t.dtype is torch.float32 else 4', 'dtype={torch.float32:0,torch.float64:4,torch.float16:5,torch.bfloat16:6}[t.dtype]', 1),
    ])
    outer, ar = derive(original[source_names[1]].decode(), [
        ('f32-rankn-nonleaf-seed-cast', 'f32-rankn-lowp-explicit-seed-cast', 1),
    ])
    plan_row = put('PLAN_LOWP_SEED12.v1.json', enc(build_plan()))
    worker_row = put('CHECK_REFERENCE_LOWP_SEED12.v1.py', worker.encode())
    common_row = put('SUM_COMMON.py', common.encode())
    outer_row = put('RUN_REFERENCE_LOWP_SEED12_ONCE.v1.py', outer.encode())
    supervisor = (OLD / 'PROC_EXIT_PIPE_SUPERVISOR.v3.py').read_bytes()
    need((len(supervisor), pin(supervisor)['sha256']) == (15445, '26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'), 'whole original supervisor v3')
    supervisor_row = put('PROC_EXIT_PIPE_SUPERVISOR.v3.py', supervisor)
    old_request_raw = (OLD / 'REQUEST_REFERENCE12.v2.json').read_bytes()
    q = json.loads(old_request_raw)
    q['schema'] = 'heptatorch.f32-rankn-lowp-explicit-seed-cast.reference-request.v1'
    q['expected_worker_status'] = 'PASS_COMPLETE_FIXED_TORCH_LOWP_SEED12'
    q['worker'] = worker_row
    q['plan'] = plan_row
    q['output'] = str(OUT / 'reference12-v1/result')
    q['persistent_report'] = str(OUT / 'original-reports/reference12-v1/REPORT.json')
    q['worker_report_path'] = str(OUT / 'reference12-v1/result/REPORT.json')
    q['control_inputs'] = [common_row, supervisor_row, outer_row, plan_row, q['site_manifest']]
    manifest = Path(q['site_manifest']['path']).read_bytes()
    need(pin(manifest) == q['site_manifest']['content'], 'same complete original fixed site manifest')
    request_raw = enc(q)
    request_row = put('REQUEST_REFERENCE12.v1.json', request_raw)
    inverse = dict(schema='heptatorch.lowp-explicit-seed12.complete-reference-control-inverse.v1',
        worker=wr, common=cr, outer=ar,
        request=dict(before_raw=old_request_raw.decode(), after_raw=request_raw.decode()),
        whole_original_supervisor_unchanged=True, original_limits_unchanged=True,
        original_site_audit_body_unchanged=True, exact_type_and_byte_comparator_unchanged=True,
        new_case_construction_is_original_leaf_or_view_API_sequence=True,
        Torch_executed=False, native_executed=False)
    inverse_row = put('COMPLETE_REFERENCE_CONTROL_INVERSE.json', enc(inverse))
    for n, b in original.items(): need((OLD / n).read_bytes() == b, 'old controls never changed')
    used, elapsed = time.process_time() - cpu, time.monotonic() - wall
    need(used <= 10 and elapsed <= 15, 'original bounded preparation')
    report = dict(status='PASS_FROZEN_LOWP_SEED12_REFERENCE_CONTROLS', CPU_seconds=used,
        wall_seconds=elapsed, limits=dict(CPU_seconds=10, wall_seconds=15, AS_bytes=268435456),
        cases=12, stages=48, new_input_seed_dtypes=[5, 6], output_dtype=0,
        Torch_executed=False, native_executed=False, source_VM_executed=False,
        artifacts=[plan_row, worker_row, common_row, outer_row, supervisor_row, request_row, inverse_row])
    put('PREPARATION_REPORT.json', enc(report))
    print(json.dumps({k: report[k] for k in ('status', 'CPU_seconds', 'wall_seconds', 'cases', 'stages')}), flush=True)


if __name__ == '__main__':
    main()
