"""Frozen finite retained-gradient layout checks; reference identity is separate."""
import argparse, importlib.util, json, struct, sys, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('checks', HERE / 'check_tools.py')
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

CASES = [dict(name=dtype + '-' + layout, dtype=dtype, transpose=layout == 'transpose',
              values=[1, 2, 3, 4, 5, 6], seed=[1, 2, 3, 4, 5, 6],
              output_shape=[3, 2] if layout == 'transpose' else [2, 3],
              gradient_strides=[2, 1] if layout == 'transpose' else [3, 1],
              input_gradient=[1, 3, 5, 2, 4, 6] if layout == 'transpose' else [1, 2, 3, 4, 5, 6])
         for dtype in ['float64', 'float32'] for layout in ['transpose', 'contiguous']]


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--binary', type=Path)
    p.add_argument('--sha256')
    p.add_argument('--bindings', type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--freeze', action='store_true')
    a = p.parse_args()
    if a.freeze:
        with a.output.open('xb') as f:
            f.write(R.encoded(dict(cases=CASES, backward_repetitions=2,
                                  analytic_values=True, actual_torch_report_separate=True)))
        return 0
    assert a.binary and a.bindings and a.sha256
    a.output.mkdir(parents=True, exist_ok=False)
    files = [Path(__file__).resolve(), HERE / 'check_tools.py', a.binary] + sorted((a.bindings / 'heptatorch').glob('*.py'))
    before = {str(f): R.pin(f) for f in files}
    assert before[str(a.binary)]['sha256'] == a.sha256
    sys.path.insert(0, str(a.bindings))
    import heptatorch as ht
    assert Path(ht.__file__).resolve() == (a.bindings / 'heptatorch/__init__.py').resolve()
    (a.output / 'matrix.json').write_bytes(R.encoded(CASES))
    (a.output / 'inputs-before.json').write_bytes(R.encoded(before))
    rows = []
    for case in CASES:
        row = dict(name=case['name'], status='FAIL', checks=[], observations=[], stage='create')
        directory = a.output / case['name']
        fmt = 'd' if case['dtype'] == 'float64' else 'f'
        pack = lambda values: struct.pack('<' + fmt * len(values), *values)
        unpack = lambda raw: list(struct.unpack('<' + fmt * (len(raw) // struct.calcsize(fmt)), raw))
        def check(value, label):
            row['checks'].append(dict(label=label, passed=bool(value)))
        def observe(tensor):
            m = tensor.metadata()
            return dict(shape=list(m.shape), strides=list(m.strides), requires_grad=bool(m.requires_grad),
                        is_leaf=bool(m.is_leaf), dtype=case['dtype'], values=unpack(tensor.to_bytes()))
        try:
            with ht.TensorSession(a.binary, expected_sha256=a.sha256, trace_directory=directory) as session:
                try:
                    x = session.from_bytes(pack(case['values']), (2, 3), dtype=getattr(ht, case['dtype']), requires_grad=True)
                    parent = x.transpose(0, 1) if case['transpose'] else x
                    y = parent.clone()
                    y.retain_grad()
                    seed = session.from_bytes(pack(case['seed']), tuple(case['output_shape']), dtype=getattr(ht, case['dtype']))
                    seed_raw, seed_meta = seed.to_bytes(), seed.metadata()
                    initial_x, initial_y = observe(x), observe(y)
                    row['initial'] = dict(input=initial_x, output=initial_y, seed=observe(seed))
                    for repetition in [1, 2]:
                        row['stage'] = 'backward-' + str(repetition)
                        y.backward(seed, retain_graph=True)
                        gx, gy = x.grad, y.grad
                        assert gx is not None and gy is not None
                        item = dict(repetition=repetition, input_gradient=observe(gx), retained_gradient=observe(gy), seed=observe(seed))
                        row['observations'].append(item)
                        check(item['input_gradient']['values'] == [repetition * v for v in case['input_gradient']], str(repetition) + '/input-gradient-values')
                        check(item['retained_gradient']['values'] == [repetition * v for v in case['seed']], str(repetition) + '/retained-gradient-values')
                        check(item['retained_gradient']['shape'] == case['output_shape'], str(repetition) + '/retained-gradient-shape')
                        check(item['retained_gradient']['strides'] == case['gradient_strides'], str(repetition) + '/retained-gradient-contiguous-strides')
                        check(not item['retained_gradient']['requires_grad'] and item['retained_gradient']['is_leaf'], str(repetition) + '/retained-gradient-flags')
                        check(seed.to_bytes() == seed_raw and seed.metadata() == seed_meta, str(repetition) + '/seed-preserved')
                        check(observe(x) == initial_x and observe(y) == initial_y, str(repetition) + '/forward-preserved')
                        check(session.audit(), str(repetition) + '/audit')
                    row['stage'] = 'complete'
                    row['status'] = 'PASS' if all(c['passed'] for c in row['checks']) else 'FAIL'
                except BaseException:
                    row['error'] = traceback.format_exc()
                    try:
                        row['audit_after_failure'] = session.audit()
                    except BaseException:
                        row['audit_error'] = traceback.format_exc()
        except BaseException:
            row['context_error'] = traceback.format_exc()
        try:
            row['frames'] = R.verify_transport(directory, before[str(a.binary)])
        except BaseException:
            row['transport_error'] = traceback.format_exc()
            row['status'] = 'FAIL'
        rows.append(row)
        with (a.output / 'cases.jsonl').open('ab') as stream:
            stream.write(json.dumps(row, sort_keys=True).encode() + b'\n')
        print(json.dumps(dict(name=row['name'], status=row['status'])), flush=True)
    after = {str(f): R.pin(f) for f in files}
    assert before == after
    report = dict(status='PASS' if all(r['status'] == 'PASS' for r in rows) else 'FAIL',
                  passed=sum(r['status'] == 'PASS' for r in rows), total=len(rows), cases=rows,
                  inputs_before=before, inputs_after=after, all_inputs_unchanged=True,
                  torch_executed=False, source33_qualified=False, original35_qualified=False, default_qualified=False)
    (a.output / 'report.json').write_bytes(R.encoded(report))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
