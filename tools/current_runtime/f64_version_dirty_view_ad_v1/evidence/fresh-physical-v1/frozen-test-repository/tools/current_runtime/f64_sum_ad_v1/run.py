"""Actual native F64 scalar-sum and first-order gradient/lifetime matrix.

Every case uses the supplied, hash-pinned HIA image. Expected values are fixed
analytic examples, not a claim of executed upstream PyTorch comparison or of
universal reduction-order equivalence. Whole transport files are read back by
the separately pinned native-Python acceptance reader.
"""
from dataclasses import asdict
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import math
import struct
import sys
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--bindings', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    bindings = (args.bindings or root / 'bindings/python').resolve()
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    from heptatorch._native import reference
    reader_path = root / 'tests/native_python_nn_v1/run.py'
    reader_raw = reader_path.read_bytes()
    reader = importlib.util.module_from_spec(importlib.util.spec_from_file_location('native_sum_readback', reader_path))
    exec(compile(reader_raw, str(reader_path), 'exec'), reader.__dict__)
    binary = args.binary.resolve(strict=True)
    native = pin(binary.read_bytes())
    need(native['sha256'] == args.sha256, 'explicit complete native image identity')
    args.output.mkdir(parents=True, exist_ok=False)
    source_paths = [bindings / 'heptatorch' / name for name in
                    ('__init__.py','_native.py','_rankn.py','_tensor.py','optim.py','nn.py')]
    source_paths += [Path(__file__).resolve(), reader_path]
    source_inputs = {str(path): path.read_bytes() for path in source_paths}
    source_copies = []
    for index, (name, raw) in enumerate(source_inputs.items()):
        path = args.output / 'source-snapshot' / (str(index).zfill(2) + '-' + Path(name).name)
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
        source_copies.append(dict(original=name, path=str(path.relative_to(args.output)), identity=pin(raw)))
    cases = []

    def case(name):
        def register(function):
            cases.append((name,function))
            return function
        return register

    def tensor(session, values, shape=None, *, tracked=True, dtype=None):
        dtype = ht.float64 if dtype is None else dtype
        shape = (len(values),) if shape is None else shape
        raw = struct.pack('<' + str(len(values)) + dtype.format, *values)
        return session.from_bytes(raw, shape, dtype=dtype, requires_grad=tracked)

    def refuses(status, function):
        try:
            function()
        except ht.NativeError as error:
            need(error.status == status, 'exact native refusal status ' + str(status) + ', observed ' + str(error.status))
            return
        raise AssertionError('native operation unexpectedly accepted')

    def snapshot(value):
        meta = asdict(value.metadata())
        meta['dtype'] = meta['dtype'].name
        return dict(metadata=meta, values_hex=value.to_bytes().hex())

    def fill(value, word):
        bits = int.from_bytes(struct.pack('<d', word), 'little')
        row = value._session.native.command(100,value._handle,bits,1)
        need(row.value == 1 and not row.payload, 'complete real native mutation')

    for name, shape, values, expected in [
        ('scalar',(),[3.25],3.25),
        ('vector',(2,),[2.,3.],5.),
        ('matrix',(2,3),[1.,-2.,3.,4.,-5.,6.],7.),
        ('rank3',(2,2,2),[1.,2.,3.,4.,5.,6.,7.,8.],36.),
        ('rank4',(1,2,1,2),[1.,2.,4.,8.],15.),
        ('empty_vector',(0,),[],0.),
        ('empty_rank3',(2,0,3),[],0.),
    ]:
        def forward(session, shape=shape, values=values, expected=expected):
            source = tensor(session,values,shape)
            output = source.sum()
            need(output.dtype is ht.float64 and output.shape == () and output.requires_grad and not output.is_leaf,
                 'F64 owning scalar sum descriptor')
            need(output.item() == expected, 'fixed analytic forward value')
            before, after = source.metadata(), output.metadata()
            need(before.storage_id != after.storage_id and before.version_id != after.version_id,
                 'sum owns distinct native Storage and Version')
            output.backward()
            need(source.grad.shape == shape and source.grad.to_bytes() == struct.pack('<' + str(len(values)) + 'd', *([1.] * len(values))),
                 'implicit scalar unit seed broadcasts to exact source shape')
            return dict(shape=list(shape), value=expected, elements=len(values))
        cases.append(('forward_backward_' + name,forward))

    @case('untracked_scalar_sum')
    def untracked(session):
        source = tensor(session,[1.,2.,4.],tracked=False)
        output = source.sum()
        need(output.item() == 7. and output.dtype is ht.float64 and output.is_leaf and not output.requires_grad,
             'untracked forward produces native F64 leaf')
        before = snapshot(source)
        refuses(5,output.backward)
        need(snapshot(source) == before and source.grad is None, 'untracked backward refusal preserves state')

    @case('explicit_seed_and_repeated_accumulation')
    def repeated(session):
        source = tensor(session,[2.,3.])
        output = source.sum()
        seed = tensor(session,[2.5],(),tracked=False)
        output.backward(seed,retain_graph=True)
        need(source.grad.tolist() == [2.5,2.5], 'explicit scalar seed')
        output.backward(seed,retain_graph=True)
        need(source.grad.tolist() == [5.,5.], 'repeated gradients accumulate natively')

    @case('preexisting_gradient_accumulates')
    def preexisting(session):
        source = tensor(session,[2.,3.])
        source.grad = tensor(session,[10.,20.],tracked=False)
        output = source.sum()
        output.backward()
        need(source.grad.tolist() == [11.,21.], 'existing native leaf gradient receives the contribution')

    @case('binary_two_leaves')
    def binary_parents(session):
        left,right = tensor(session,[2.,3.]),tensor(session,[5.,7.])
        intermediate = left * right
        output = intermediate.sum()
        need(output.item() == 31., 'sum over native F64 multiplication')
        output.backward()
        need(left.grad.tolist() == [5.,7.] and right.grad.tolist() == [2.,3.], 'independent binary parent gradients')

    @case('shared_binary_leaf_and_retain')
    def shared(session):
        source = tensor(session,[2.,3.])
        intermediate = source * source
        output = intermediate.sum()
        output.retain_grad()
        seed = tensor(session,[2.],(),tracked=False)
        output.backward(seed,retain_graph=True)
        need(source.grad.tolist() == [8.,12.] and output.grad.item() == 2., 'shared leaf contributions and retained scalar grad')
        output.backward(seed,retain_graph=True)
        need(source.grad.tolist() == [16.,24.] and output.grad.item() == 4., 'both retained and leaf gradients accumulate')

    @case('source_intermediate_handle_release')
    def source_release(session):
        left,right = tensor(session,[2.,3.]),tensor(session,[5.,7.])
        intermediate = left * right
        output = intermediate.sum()
        intermediate.release()
        output.backward()
        need(left.grad.tolist() == [5.,7.] and right.grad.tolist() == [2.,3.], 'sum retains released native source graph')

    @case('all_source_handles_release')
    def all_release(session):
        left,right = tensor(session,[2.,3.]),tensor(session,[5.,7.])
        intermediate = left * right
        output = intermediate.sum()
        output.retain_grad()
        intermediate.release(); left.release(); right.release()
        output.backward()
        need(output.item() == 31. and output.grad.item() == 1., 'sum retains complete internal graph after public source release')
        output.release()

    @case('sum_node_release_while_nested')
    def sum_release(session):
        source = tensor(session,[2.,3.])
        inner = source.sum()
        output = inner.sum()
        inner.release()
        output.backward()
        need(source.grad.tolist() == [1.,1.], 'nested sum owns its released scalar parent')

    @case('bounded_nested_sum_chain')
    def nested(session):
        source = tensor(session,[2.,3.])
        output = source
        for _ in range(24):
            output = output.sum()
        need(output.item() == 5., 'bounded repeated sum forward')
        output.backward()
        need(source.grad.tolist() == [1.,1.], 'block-loop backward traverses every sum')

    @case('noncontiguous_transpose_detached_leaf')
    def transpose(session):
        base = tensor(session,[1.,2.,3.,4.,5.,6.],(2,3),tracked=False)
        view = base.transpose(0,1)
        source = view.detach().requires_grad_(True)
        need(source.stride() == (1,3), 'actual transposed geometry')
        output = source.sum()
        need(output.item() == 21., 'logical noncontiguous element read order')
        output.backward()
        need(source.grad.shape == (3,2) and source.grad.to_bytes() == struct.pack('<6d',*([1.]*6)), 'noncontiguous leaf gradient')
        need(base.grad is None, 'detached source owns an independent gradient')

    @case('noncontiguous_offset_stride_leaf')
    def offset(session):
        base = tensor(session,[1.,2.,3.,4.,5.,6.],tracked=False)
        view = base.as_strided((2,),(2,),1)
        source = view.detach().requires_grad_(True)
        need(source.tolist() == [2.,4.] and source.metadata().storage_offset_bytes == 8, 'offset stride descriptor')
        output = source.sum()
        need(output.item() == 6., 'logical strided F64 sum')
        output.backward(tensor(session,[3.],(),tracked=False))
        need(source.grad.tolist() == [3.,3.], 'strided source explicit seed broadcast')

    @case('leaf_value_mutation_needs_no_saved_value')
    def plain_mutation(session):
        source = tensor(session,[2.,3.])
        output = source.sum()
        old_version = source.metadata().version
        fill(source,9.)
        need(source.metadata().version == old_version + 1 and output.item() == 5., 'native value mutation leaves previous reduction value')
        output.backward()
        need(source.grad.tolist() == [1.,1.], 'linear sum uses shape, not stale source data')

    @case('saved_mutation_refusal_preserves_gradients')
    def saved_mutation(session):
        source = tensor(session,[2.,3.])
        source.grad = tensor(session,[7.,11.],tracked=False)
        intermediate = source * source
        output = intermediate.sum()
        output.retain_grad()
        fill(source,9.)
        before = snapshot(source), snapshot(source.grad), snapshot(output)
        refuses(6,lambda: output.backward(retain_graph=True))
        need((snapshot(source),snapshot(source.grad),snapshot(output)) == before and output.grad is None,
             'native Saved refusal rolls back provisional retained and leaf gradients')

    @case('released_saved_second_backward_refusal')
    def released_saved(session):
        source = tensor(session,[2.,3.])
        output = (source * source).sum()
        output.backward()
        before = snapshot(source.grad)
        refuses(5,output.backward)
        need(snapshot(source.grad) == before, 'second backward over freed Saved data is atomic')

    @case('seed_dtype_rank_and_size_refusals')
    def bad_seed(session):
        source = tensor(session,[2.,3.])
        source.grad = tensor(session,[7.,11.],tracked=False)
        output = source.sum()
        seeds = [tensor(session,[1.],(),tracked=False,dtype=ht.float32),
                 tensor(session,[1],(),tracked=False,dtype=ht.int64),
                 tensor(session,[1.],(1,),tracked=False),
                 tensor(session,[1.,2.],(2,),tracked=False)]
        before = snapshot(source),snapshot(source.grad),snapshot(output)
        for seed in seeds:
            refuses(2,lambda seed=seed: output.backward(seed))
            need((snapshot(source),snapshot(source.grad),snapshot(output)) == before, 'invalid seed preserves complete state')
        output.backward(tensor(session,[2.],(),tracked=False))
        need(source.grad.tolist() == [9.,13.], 'valid command still succeeds after refusals')

    @case('nonscalar_implicit_seed_refusal_control')
    def no_seed(session):
        source = tensor(session,[2.,3.])
        before = snapshot(source)
        refuses(2,source.backward)
        need(snapshot(source) == before and source.grad is None, 'non-scalar F64 still requires explicit gradient')

    @case('stale_handles_and_invalid_flags')
    def stale(session):
        source = tensor(session,[2.,3.])
        output = source.sum()
        seed = tensor(session,[2.],(),tracked=False)
        stale_handle = seed._handle
        seed.release()
        before = snapshot(source),snapshot(output)
        refuses(1,lambda: session.native.command(57,output._handle,stale_handle,0))
        refuses(7,lambda: session.native.command(57,output._handle,0,2))
        need((snapshot(source),snapshot(output)) == before and source.grad is None, 'stale seed and invalid retain flag refuse atomically')
        handle = output._handle
        output.release()
        refuses(1,lambda: session.native.command(57,handle,0,0))

    @case('unsupported_dtype_rank_and_mean')
    def unsupported(session):
        f64 = tensor(session,[2.,3.])
        f64_rank5 = tensor(session,[2.,3.],(1,1,1,1,2))
        integral = tensor(session,[2,3],tracked=False,dtype=ht.int64)
        boolean = tensor(session,[True,False],tracked=False,dtype=ht.bool)
        for source in (f64_rank5,integral,boolean):
            before = snapshot(source)
            refuses(7,source.sum)
            need(snapshot(source) == before, 'unimplemented sum route remains a native refusal')
        before = snapshot(f64)
        refuses(7,f64.mean)
        need(snapshot(f64) == before and f64.grad is None, 'F64 mean is not silently promoted')

    @case('atomic_mutation_then_unsupported_sum_frame')
    def mutation_atomic(session):
        source = tensor(session,[2.,3.])
        before = snapshot(source)
        bits = int.from_bytes(struct.pack('<d',9.),'little')
        refuses(7,lambda: session.native.request([(100,source._handle,bits,1),(4,8,source._handle)]))
        need(snapshot(source) == before and source.grad is None, 'refused mixed frame restores data and Version')

    @case('atomic_backward_then_unsupported_frame')
    def backward_atomic(session):
        source = tensor(session,[2.,3.])
        output = source.sum()
        output.retain_grad()
        before = snapshot(source),snapshot(output)
        refuses(7,lambda: session.native.request([(57,output._handle,0,1),(4,8,source._handle)]))
        need((snapshot(source),snapshot(output)) == before and source.grad is None and output.grad is None,
             'refused frame restores complete gradient bindings')
        output.backward()
        need(source.grad.tolist() == [1.,1.] and output.grad.item() == 1., 'later valid backward proves cleanup')

    @case('same_frame_sum_then_backward_reference')
    def frame_reference(session):
        source = tensor(session,[2.,3.])
        rows = session.native.request([(4,7,source._handle),(57,reference(1),0,0)])
        output = session._wrap(rows[0])
        need(output.item() == 5. and source.grad.tolist() == [1.,1.], 'same-frame native reference resolves the sum result')

    @case('f32_sum_and_mean_regression')
    def f32_control(session):
        source = tensor(session,[2.,4.],dtype=ht.float32)
        total,mean = source.sum(),source.mean()
        need(total.item() == 6. and mean.item() == 3., 'existing F32 forward paths')
        total.backward(retain_graph=True)
        mean.backward()
        need(source.grad.tolist() == [1.5,1.5], 'existing F32 reduction gradients')

    @case('f64_special_value_forward')
    def specials(session):
        for values, expected in [([float('inf'),2.],float('inf')),
                                 ([float('-inf'),-2.],float('-inf')),
                                 ([float('inf'),float('-inf')],float('nan')),
                                 ([float('nan'),1.],float('nan')),
                                 ([-0.,-0.],0.)]:
            source = tensor(session,values,tracked=False)
            actual = source.sum().item()
            need(math.isnan(actual) if math.isnan(expected) else actual == expected,
                 'native F64 fixed IEEE special-value example')
            if expected == 0.:
                need(struct.pack('<d',actual) == b'\x00'*8, 'sum starts from positive zero')

    rows = []
    for name,function in cases:
        row = dict(case=name,status='FAIL')
        try:
            with ht.TensorSession(binary,expected_sha256=args.sha256,trace_directory=args.output/name) as session:
                result = function(session)
                need(session.audit(),'complete native ownership and graph audit')
            row.update(reader.readback(args.output/name,native))
            row.update(status='PASS',result=result)
        except BaseException:
            row['error'] = traceback.format_exc()
        rows.append(row)
        print(json.dumps(dict(case=name,status=row['status'])),flush=True)
    need(all(Path(path).read_bytes() == raw for path,raw in source_inputs.items()), 'all executed source inputs remain unchanged')
    report = dict(schema='heptatorch.native.f64-sum-ad.actual.v1',
                  status='PASS' if all(row['status']=='PASS' for row in rows) else 'FAIL',
                  native=native,cases=rows,total=len(rows),passed=sum(row['status']=='PASS' for row in rows),
                  total_frames=sum(row.get('frames',0) for row in rows),
                  sources={name:pin(raw) for name,raw in source_inputs.items()},source_copies=source_copies,
                  numerical_work_in_hia=True,executed_pytorch_reference=False,
                  reduction_order_qualification='fixed analytic cases only; no universal PyTorch numerical equivalence claim',
                  full_pytorch_rewrite_complete=False)
    (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({key:report[key] for key in ('status','total','passed','total_frames')}),flush=True)
    return 0 if report['status']=='PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
