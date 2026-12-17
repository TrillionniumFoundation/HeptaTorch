from pathlib import Path
import collections, fcntl, gzip, hashlib, importlib.util, itertools, json, math, os, shutil, sys, time

ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'actual-torch-v1'

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

pin = load(ROOT / 'tests/rankn_float_unary_v1/reference_identity.py', 'unary_gap_identity')
helper = load(ROOT / 'tests/rankn_float_unary_v1/reference.py', 'unary_gap_snapshot')
paths = [Path(__file__), ROOT / 'tests/rankn_float_unary_v1/reference_identity.py',
         ROOT / 'tests/rankn_float_unary_v1/reference.py', *sorted((HERE / 'upstream').glob('*'))]
pins = {str(p): pin.file_identity(p) for p in paths}
initial_free = shutil.disk_usage('/tmp').free
initial_mem = int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))) * 1024
pin.need(initial_free >= 900_000_000 and initial_mem >= 2_000_000_000, 'fresh small unary probe resources')
pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize, 'isolated unchanged actual oracle')
lock = (ROOT / 'build/strict-oracle.lock').open('a+b')
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
OUT.mkdir(exist_ok=False)
for name in ['OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS']:
    os.environ[name] = '1'
os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
import torch
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
wheel = dict(members={name: dict(bytes=size, sha256=digest) for name, (size, digest) in pin.MEMBERS.items()})
before_members = pin.loaded_members(torch, wheel)
started = time.monotonic()
DTYPES = {0: 'float32', 1: 'bool', 2: 'int64', 4: 'float64', 5: 'float16', 6: 'bfloat16'}
WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
WORDS = {
    0: [0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000, 0x3f800000, 0xbf800000,
        0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
        0x7fc00000, 0xffc00000, 0x7fffffff, 0xffffffff],
    1: list(range(256)),
    2: [0, 1, (1 << 64) - 1, (1 << 63) - 1, 1 << 63, (1 << 53) - 1, 1 << 53, (1 << 53) + 1],
    4: [0, 0x8000000000000000, 1, 0x8000000000000001, 0x000fffffffffffff, 0x0010000000000000,
        0x3ff0000000000000, 0xbff0000000000000, 0x7fefffffffffffff, 0xffefffffffffffff,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff0000000000001, 0xfff0000000000001,
        0x7ff8000000000000, 0xfff8000000000000, 0x7fffffffffffffff, 0xffffffffffffffff],
    5: [0, 0x8000, 1, 0x8001, 0x03ff, 0x0400, 0x3c00, 0xbc00, 0x7bff, 0xfbff,
        0x7c00, 0xfc00, 0x7c01, 0xfc01, 0x7e00, 0xfe00, 0x7fff, 0xffff],
    6: [0, 0x8000, 1, 0x8001, 0x007f, 0x0080, 0x3f80, 0xbf80, 0x7f7f, 0xff7f,
        0x7f80, 0xff80, 0x7f81, 0xff81, 0x7fc0, 0xffc0, 0x7fff, 0xffff],
}
OPERATIONS = ('logical_not', 'isnan', 'isinf', 'isfinite')
fixtures = set()
groups = collections.Counter()
calls = 0
diagnostic_calls = 0
noncanonical = []
logical_not_ne_zero_differences = []
layout_differences = []
element_counts = collections.Counter()
stream = gzip.open(OUT / 'observations.jsonl.gz', 'xt')

def make(dtype, shape, strides, offset=0, words=None):
    width = WIDTHS[dtype]
    values = WORDS[dtype] if words is None else words
    count = math.prod(shape)
    length = max(1, offset + 1 + sum((n - 1) * st for n, st in zip(shape, strides))) if count else max(1, offset)
    raw = bytearray(b''.join(int(values[i % len(values)]).to_bytes(width, 'little') for i in range(length)))
    if count:
        for i, coordinate in enumerate(itertools.product(*(range(n) for n in shape))):
            at = width * (offset + sum(x * st for x, st in zip(coordinate, strides)))
            raw[at:at + width] = int(values[i % len(values)]).to_bytes(width, 'little')
    base = torch.frombuffer(raw, dtype=getattr(torch, DTYPES[dtype]))
    return torch.as_strided(base, shape, strides, offset).detach()

def witness(value):
    return dict(snapshot=helper.snapshot(value, pin), identity=helper.identity(value))

def query(name, group, value, tracked=(), root=None):
    global calls, diagnostic_calls
    pin.need(name not in fixtures, 'unique independent unary fixture')
    fixtures.add(name)
    tracks = []
    for item in (value, *tracked):
        if all(item is not old for old in tracks):
            tracks.append(item)
    original = [witness(x) for x in tracks]
    outputs = []
    rows = []
    for op in OPERATIONS:
        result = getattr(torch, op)(value)
        actual = witness(result)
        ident = actual['identity']
        pin.need(actual['snapshot']['dtype'] == 'torch.bool' and ident['requires_grad'] is False and ident['grad_fn'] is None,
                 'actual fresh Bool output without an autograd edge')
        pin.need(not ident['is_view'] and ident['is_leaf'] and ident['version'] == 0, 'actual independent output root')
        pin.need(all(ident['storage_impl'] != x['identity']['storage_impl'] for x in original), 'output has independent input storage')
        pin.need(all(ident['storage_impl'] != x['identity']['storage_impl'] for x in rows), 'all simultaneous unary outputs independent')
        current = [witness(x) for x in tracks]
        pin.need(current == original and (root is None or root.grad is None), 'every actual input/graph byte, identity and gradient unchanged')
        raw = bytes.fromhex(actual['snapshot']['logical_hex'])
        if not set(raw) <= {0, 1}:
            noncanonical.append(dict(id=name, operation=op, output_byte_values=sorted(set(raw))))
        record = dict(id=name, group=group, operation=op, input=original[0], tracked_before=original,
                      output=actual, tracked_after=current, canonical_output_observed=set(raw) <= {0, 1})
        if value.dtype == torch.bool and op == 'logical_not':
            diagnostic = torch.eq(value, 0)
            diagnostic_calls += 1
            comparison = witness(diagnostic)
            record['actual_eq_zero'] = comparison
            equal = actual['snapshot']['logical_hex'] == comparison['snapshot']['logical_hex']
            record['logical_bytes_equal_actual_eq_zero'] = equal
            if not equal:
                logical_not_ne_zero_differences.append(dict(id=name, input_prefix=original[0]['snapshot']['logical_hex'][:128],
                    logical_not_prefix=actual['snapshot']['logical_hex'][:128], eq_zero_prefix=comparison['snapshot']['logical_hex'][:128]))
        stream.write(json.dumps(record, sort_keys=True, separators=(',', ':')) + '\n')
        outputs.append(result)
        rows.append(actual)
        calls += 1
        groups[group] += 1
        element_counts[op] += actual['snapshot']['numel']
    strides = {op: row['snapshot']['strides'] for op, row in zip(OPERATIONS, rows)}
    if len({tuple(x) for x in strides.values()}) > 1:
        layout_differences.append(dict(id=name, dtype=str(value.dtype), shape=list(value.shape), input_strides=list(value.stride()), output_strides=strides))
    if len(fixtures) % 32 == 0:
        pin.need(shutil.disk_usage('/tmp').free >= 700 * (1 << 20), 'global tmp reserve during small unary probe')
        pin.need(sum(p.stat().st_blocks * 512 for p in OUT.rglob('*') if p.is_file()) <= 20 * (1 << 20), 'small unary probe output budget')

lengths = (0, 1, 2, 3, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129, 255, 256, 257)
for dtype in DTYPES:
    for n in lengths:
        for stride in (1, 2):
            query(f'd{dtype}-length{n}-stride{stride}', 'unary-vector-tail-and-stride', make(dtype, [n], [stride], 2))
    geometries = [
        ('transpose', [3, 5], [1, 3], 2),
        ('gapped-inner', [2, 33], [71, 2], 3),
        ('gapped-outer', [2, 33], [37, 1], 3),
        ('channels-last', [2, 3, 4, 5], [60, 1, 15, 3], 0),
        ('dense-permuted-singletons', [2, 1, 3, 1, 5], [15, 500, 1, 900, 3], 2),
        ('gapped-rank5', [2, 1, 3, 1, 5], [80, 100, 1, 2, 4], 2),
        ('broadcast-outer', [3, 17], [0, 1], 2),
        ('broadcast-inner', [17, 3], [1, 0], 2),
        ('overlapping', [3, 4], [1, 1], 2),
        ('empty-strange', [2, 0, 3, 1, 1], [50, 7, 1, 8, 19], 0),
        ('rank64', [1] * 63 + [33], [1] * 64, 2),
    ]
    for name, shape, strides, offset in geometries:
        query(f'd{dtype}-{name}', 'unary-layouts-rank0-through64', make(dtype, shape, strides, offset))
    scalar_words = WORDS[dtype] if dtype == 1 else WORDS[dtype][:4] + WORDS[dtype][-6:]
    for number, word in enumerate(scalar_words):
        query(f'd{dtype}-scalar{number}-word{word}', 'all256-Bool-scalars' if dtype == 1 else 'unary-nonfinite-scalar-boundaries', make(dtype, [], [], words=[word]))
for dtype in (5, 6):
    query(f'd{dtype}-all65536-words', 'every16bit-pattern', make(dtype, [65536], [1], words=list(range(65536))))
for rank in (0, 4, 5, 64):
    shape = [] if rank == 0 else [1] * (rank - 1) + [33]
    strides = [33] * (rank - 1) + [1] if rank else []
    root = make(0, shape, strides).requires_grad_()
    query(f'f32-ad-rank{rank}-leaf', 'F32-gradient-inputs', root, root=root)
    if rank:
        view = torch.as_strided(root, [1] * (rank - 1) + [17], [33] * (rank - 1) + [2], 0)
        query(f'f32-ad-rank{rank}-view', 'F32-gradient-inputs', view, tracked=[root], root=root)
        clone = view.clone(memory_format=torch.preserve_format)
        query(f'f32-ad-rank{rank}-view-clone', 'F32-gradient-inputs', clone, tracked=[root, view], root=root)
stream.close()
after_members = pin.loaded_members(torch, wheel)
pin.need(after_members == before_members, 'fixed official loaded reference members unchanged')
pin.need(pins == {str(p): pin.file_identity(p) for p in paths}, 'all exploratory producer and upstream source bytes unchanged')
read_rows = 0
read_ids = collections.Counter()
with gzip.open(OUT / 'observations.jsonl.gz', 'rt') as f:
    for line in f:
        row = json.loads(line)
        pin.need(row['tracked_before'] == row['tracked_after'], 'whole stored input/graph witnesses unchanged')
        read_rows += 1
        read_ids[row['id']] += 1
pin.need(read_rows == calls == 4 * len(fixtures) and set(read_ids) == fixtures and set(read_ids.values()) == {4}, 'complete unary recipe/action census and gzip EOF')
for p in paths:
    name = 'probe.py' if p == Path(__file__) else str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else 'upstream/' + p.name
    target = OUT / 'producer' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(p.read_bytes())
report = dict(schema='heptatorch.unary-gap.actual-exploratory-reference.v1', status='PASS_ACTUAL_UNARY_EXPLORATORY_REFERENCE',
    fixtures=len(fixtures), primary_calls=calls, additional_actual_eq_zero_calls=diagnostic_calls, total_actual_operator_calls=calls + diagnostic_calls,
    groups=dict(groups), compared_elements_per_operation=dict(element_counts), torch_version=str(torch.__version__), torch_git=torch.version.git_version,
    cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
    loaded_members_before=before_members, loaded_members_after=after_members, sources=pins, observations=pin.file_identity(OUT / 'observations.jsonl.gz'),
    noncanonical_outputs=noncanonical, logical_not_different_from_actual_eq_zero=logical_not_ne_zero_differences,
    operation_layout_differences=layout_differences, initial_tmp_free_bytes=initial_free, initial_mem_available_bytes=initial_mem,
    final_tmp_free_bytes=shutil.disk_usage('/tmp').free, output_allocated_bytes=sum(p.stat().st_blocks * 512 for p in OUT.rglob('*') if p.is_file()),
    elapsed_seconds=time.monotonic() - started, native_executed=False, source_implemented=False, protocol_reserved=False, qualification_transferred=False)
pin.need(report['output_allocated_bytes'] <= 20 * (1 << 20), 'final exploratory output budget')
(OUT / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
print(json.dumps({k:report[k] for k in ['status','fixtures','primary_calls','additional_actual_eq_zero_calls','total_actual_operator_calls','groups','elapsed_seconds','output_allocated_bytes']}, sort_keys=True), flush=True)
print(json.dumps(dict(noncanonical_outputs=len(noncanonical), logical_not_eq_zero_differences=len(logical_not_ne_zero_differences), layout_differences=len(layout_differences))), flush=True)
lock.close()
