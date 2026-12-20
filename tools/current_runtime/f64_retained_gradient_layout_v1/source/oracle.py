"""New finite Torch observation; no original35 distribution qualification."""
import argparse, hashlib, json, os, stat, sys, time
from pathlib import Path


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def pin(path):
    path = Path(path)
    before = path.stat()
    assert stat.S_ISREG(before.st_mode)
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda s: [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
    assert fields(before) == fields(after)
    return dict(path=str(path), resolved_path=str(path.resolve()), bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(), physical=fields(before))


def observe(tensor):
    return dict(values=tensor.detach().reshape(-1).tolist(), shape=list(tensor.shape),
                strides=list(tensor.stride()), requires_grad=bool(tensor.requires_grad),
                is_leaf=bool(tensor.is_leaf), dtype=str(tensor.dtype).split('.')[-1])


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--matrix', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    import torch
    expected = {
        Path(sys.executable): '56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574',
        Path(torch.__file__): '7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db',
        Path(torch._C.__file__): 'b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0',
        Path(torch.version.__file__): 'a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3'}
    files = list(expected) + [a.matrix, Path(__file__).resolve()]
    before = {str(f): pin(f) for f in files}
    for path, digest in expected.items():
        assert before[str(path)]['sha256'] == digest
    assert torch.__version__ == '2.15.0+cpu'
    assert torch.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    (a.output / 'inputs-before.json').write_bytes(encoded(before))
    matrix = json.loads(a.matrix.read_bytes())
    assert matrix['backward_repetitions'] == 2
    rows = []
    started = time.monotonic()
    for case in matrix['cases']:
        dtype = getattr(torch, case['dtype'])
        x = torch.tensor([case['values'][:3], case['values'][3:]], dtype=dtype, requires_grad=True)
        parent = x.transpose(0, 1) if case['transpose'] else x
        y = parent.clone()
        y.retain_grad()
        seed = torch.tensor(case['seed'], dtype=dtype).reshape(case['output_shape'])
        initial_x, initial_y, initial_seed = observe(x), observe(y), observe(seed)
        row = dict(name=case['name'], initial=dict(input=initial_x, output=initial_y, seed=initial_seed), observations=[], checks=[])
        def check(value, label):
            row['checks'].append(dict(label=label, passed=bool(value)))
        for repetition in [1, 2]:
            y.backward(seed, retain_graph=True)
            item = dict(repetition=repetition, input_gradient=observe(x.grad), retained_gradient=observe(y.grad), seed=observe(seed))
            row['observations'].append(item)
            check(item['input_gradient']['values'] == [repetition * v for v in case['input_gradient']], str(repetition) + '/input-gradient-values')
            check(item['retained_gradient']['values'] == [repetition * v for v in case['seed']], str(repetition) + '/retained-gradient-values')
            check(item['retained_gradient']['shape'] == case['output_shape'], str(repetition) + '/retained-gradient-shape')
            check(item['retained_gradient']['strides'] == case['gradient_strides'], str(repetition) + '/retained-gradient-contiguous-strides')
            check(not item['retained_gradient']['requires_grad'] and item['retained_gradient']['is_leaf'], str(repetition) + '/retained-gradient-flags')
            check(observe(seed) == initial_seed, str(repetition) + '/seed-preserved')
            check(observe(x) == initial_x and observe(y) == initial_y, str(repetition) + '/forward-preserved')
        row['status'] = 'PASS' if all(v['passed'] for v in row['checks']) else 'FAIL'
        rows.append(row)
        print(json.dumps(dict(name=row['name'], status=row['status'])), flush=True)
    after = {str(f): pin(f) for f in files}
    assert before == after
    report = dict(status='PASS' if all(r['status'] == 'PASS' for r in rows) else 'FAIL',
                  total=len(rows), passed=sum(r['status'] == 'PASS' for r in rows), cases=rows,
                  inputs_before=before, inputs_after=after, all_inputs_unchanged=True,
                  torch_version=torch.__version__, torch_git_version=torch.version.git_version,
                  elapsed_seconds=time.monotonic() - started, torch_executed=True, native_executed=False,
                  complete_installed_distribution_qualification=False, source33_qualified=False,
                  original35_qualified=False, default_qualified=False)
    (a.output / 'report.json').write_bytes(encoded(report))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
