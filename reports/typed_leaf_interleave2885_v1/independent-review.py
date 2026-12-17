#!/usr/bin/env python3
"""Independent exact-source review; synthetic integer witnesses are not native tests."""
import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
PARENT = '66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95'
SOURCE = '68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071'
GUARD = '573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6'
PUBLIC = ['leaflayout2849_geometry', 'leaflayout2849_plan', 'leaflayout2849_decode']
HELPERS = ['interleaf2876_gcd', 'interleaf2876_inverse', 'interleaf2876_geometry',
           'interleaf2876_axis', 'interleaf2876_plan', 'interleaf2876_decode']
U64 = (1 << 64) - 1


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    with path.open('w') as stream:
        json.dump(obj, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def bodies(raw, expected):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode('ascii'): m[0] for m in matches}
    need(len(matches) == len(result) == expected, 'entire function census')
    need(len(re.findall(rb'^fn ', raw, re.M)) == expected, 'no ignored function header')
    return result


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def derive_guard(raw, output):
    need(pin(raw) == {'bytes': 12301, 'sha256': GUARD}, 'fixed complete guard interpreter')
    old = '''                    elif op in ("int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or", "int.shl.checked", "int.shr.checked"):
'''
    new = '''                    elif op in ("int.div.checked", "int.rem.checked"):
                        need(kind == "u64" and len(args) == 2 and not extra
                             and all(type(x) is int and 0 <= x <= U64_MAX for x in args)
                             and args[1] != 0, "defined unsigned checked division/remainder")
                        value = args[0] // args[1] if op == "int.div.checked" else args[0] % args[1]
                    elif op in ("int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or", "int.shl.checked", "int.shr.checked"):
'''
    old_observe = '                    values[target] = value\n'
    new_observe = '''                    if op == "int.mul.wrap":
                        self.multiplications.append(dict(function=name, block=block,
                                                         target=target, args=list(args), value=value))
                    values[target] = value
'''
    result = raw
    for a, b in ((old, new), (old_observe, new_observe)):
        need(result.count(a.encode()) == 1, 'unique whole interpreter source substitution')
        result = result.replace(a.encode(), b.encode(), 1)
    inverse = result
    for a, b in reversed(((old, new), (old_observe, new_observe))):
        need(inverse.count(b.encode()) == 1, 'unique interpreter inverse fragment')
        inverse = inverse.replace(b.encode(), a.encode(), 1)
    need(inverse == raw, 'entire interpreter byte inverse')
    (output / 'guard-basis.py').write_bytes(raw)
    (output / 'guard-derived.py').write_bytes(result)
    return load('interleaf_independent_integer_guard', output / 'guard-derived.py'), {
        'basis': pin(raw), 'derived': pin(result), 'whole_basis_inverse': True,
        'changes': ['unsigned checked div/rem with mandatory nonzero divisor',
                    'record executed integer multiplication operands/results'],
        'native_or_tensor_execution': False,
    }


class Fixture:
    """Explicit synthetic descriptor words and private-plan bytes, never an Owner."""
    def __init__(self, shape, strides, available, dtype=5, count=None):
        need(len(shape) == len(strides), 'fixture shape/stride rank')
        self.shape, self.strides, self.available, self.dtype = shape, strides, available, dtype
        self.count = math.prod(shape) if count is None else count
        self.state, self.base, self.output = 91, 1, 2
        self.memory = {0: 0, 80: 0}
        self.pointers = {1: 0x1000, 2: 0x2000}
        self.shapes = {1: 0x3000, 2: 0x4000}
        self.steps = {1: 0x5000, 2: 0x6000}
        target = [1] * len(shape)
        for i in range(len(shape) - 2, -1, -1):
            target[i] = target[i + 1] * max(shape[i + 1], 1)
        self.target = target
        for node in (1, 2):
            self.memory[self.pointers[node]] = len(shape)
            self.memory[self.pointers[node] + 8] = self.count
            self.memory[self.pointers[node] + 216] = 77
            self.memory[self.pointers[node] + 232] = 0
            for i, size in enumerate(shape):
                self.memory[self.shapes[node] + 8 * i] = size
                self.memory[self.steps[node] + 8 * i] = (strides if node == 1 else target)[i]
        self.memory[0x9000 + 24] = available * 2
        self.plan = (1 << 63) + 0x100000
        self.allocations, self.writes = [], []
        self.refuse_allocation = False

    def state_arg(self, args):
        need(args and args[0] == self.state, 'exact synthetic state argument')

    def read(self, args):
        self.state_arg(args)
        need(len(args) == 2 and args[1] in self.memory, 'complete declared synthetic word read')
        return self.memory[args[1]]

    def readers(self):
        def node_reader(table):
            def result(args):
                self.state_arg(args)
                need(len(args) == 2 and args[1] in table, 'declared synthetic node')
                return table[args[1]]
            return result
        def dtype(args):
            self.state_arg(args)
            need(args[1] in self.pointers, 'fixture dtype node')
            return self.dtype
        def storage(args):
            self.state_arg(args)
            need(args == (self.state, 77), 'fixture live Storage reference')
            return 0x9000
        return {'getw': self.read, 'so_uget': self.read,
                'tensor_dtype': dtype, 'dptr': node_reader(self.pointers),
                'rankn_shape_base': node_reader(self.shapes),
                'rankn_stride_base': node_reader(self.steps), 'so_storage_live': storage,
                'u1555_rankn_typed_view_vjp_base_contiguous': lambda args: 0}

    def synthetic_allocate(self, args):
        self.state_arg(args)
        need(args[1] in (8 + 24 * len(self.shape), 96), 'only exact original/new plan sizes')
        self.allocations.append(args[1])
        if self.refuse_allocation:
            self.memory[0] = 9
            return 0
        need(len(self.allocations) == 1, 'one private plan allocation')
        self.memory[80] = 123
        for offset in range(0, args[1], 8):
            self.memory[self.plan + offset] = 0
        return self.plan

    def synthetic_write(self, args):
        self.state_arg(args)
        need(len(self.allocations) == 1 and not self.refuse_allocation,
             'private synthetic allocation precedes writes')
        address, word = args[1:]
        need(self.plan <= address <= self.plan + self.allocations[0] - 8
             and (address - self.plan) % 8 == 0 and type(word) is int and 0 <= word <= U64,
             'all plan stores confined to allocated private region')
        self.memory[address] = word
        self.writes.append({'offset': address - self.plan, 'word': word})
        return 1


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--production-root', type=Path, required=True)
    parser.add_argument('--guard', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    root = args.production_root.resolve()
    production = root / 'repo/tools/current_runtime/typed_leaf_interleave2876_v1'
    paths = [root / 'parent2876.hepta', root / 'source-v3/aggregate.hepta',
             root / 'source-v3/source-admission.json', root / 'production-manifest-v1.json',
             *[production / name for name in ('compose.py', 'kernels.hepta', 'build.py', 'basis-source-checker.py')],
             args.guard.resolve(), Path(__file__).resolve()]
    before = {str(p): pin(p.read_bytes()) for p in paths}
    save(out / 'inputs-before.json', before)
    raw_parent, raw_source = paths[0].read_bytes(), paths[1].read_bytes()
    need(pin(raw_parent) == {'bytes': 9389554, 'sha256': PARENT}, 'exact entire parent')
    need(pin(raw_source) == {'bytes': 9417336, 'sha256': SOURCE}, 'exact entire successor')
    for row in json.loads(paths[3].read_bytes()):
        raw = Path(row['path']).read_bytes()
        need(pin(raw) == {'bytes': row['bytes'], 'sha256': row['sha256']}, 'whole production manifest pin')
        need(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['git_sha1'],
             'complete Git identity of production input')
    parent, source = bodies(raw_parent, 2876), bodies(raw_source, 2885)
    changed = sorted(n for n in parent if parent[n] != source[n])
    need(changed == sorted(PUBLIC), 'independent exact changed function population')
    aliases = {n: 'interleaf2876_previous_' + n.removeprefix('leaflayout2849_') for n in PUBLIC}
    need(set(source) - set(parent) == set(HELPERS) | set(aliases.values()), 'independent exact added population')
    inverse = raw_source
    for n in HELPERS + list(aliases.values()):
        need(inverse.count(source[n]) == 1, 'one complete added function')
        inverse = inverse.replace(source[n], b'', 1)
    for n in PUBLIC:
        preserved = source[aliases[n]].replace(('fn ' + aliases[n] + '(').encode(), ('fn ' + n + '(').encode(), 1)
        need(preserved == parent[n], 'whole exact original public alias')
        need(inverse.count(source[n]) == 1, 'one complete changed function')
        inverse = inverse.replace(source[n], preserved, 1)
    need(inverse == raw_parent and FUNCTION.sub(b'', raw_source) == FUNCTION.sub(b'', raw_parent),
         'independent complete source and nonfunction inverse')
    composer = load('independent_actual_interleaf_composer', production / 'compose.py')
    recomposed, recomputed = composer.compose(paths[0])
    need(recomposed == raw_source and recomputed == json.loads(paths[2].read_bytes()),
         'fresh complete source composition/SSA/DAG/admission equality')
    guard, inverse_guard = derive_guard(args.guard.read_bytes(), out)

    class IntegerSourceWitness(guard.GuardVM):
        def __init__(self, fixture):
            inline = HELPERS + PUBLIC + list(aliases.values()) + [
                'leaflayout2849_available', 'leaflayout2849_nonoverlap', 'leaflayout2849_dense']
            super().__init__({n: source[n] for n in inline}, readers=fixture.readers(),
                             inline=inline, max_steps=200000)
            self.fixture = fixture
            self.multiplications = []
        def call(self, name, arguments):
            if name in ('alloc', 'putw'):
                self.calls.append({'function': name, 'arguments': tuple(arguments),
                                   'explicit_synthetic_plan_memory_only': True})
                return (self.fixture.synthetic_allocate if name == 'alloc'
                        else self.fixture.synthetic_write)(tuple(arguments))
            return super().call(name, arguments)

    records, full_paths = [], []
    def run(fixture, name, arguments, evidence=False):
        vm = IntegerSourceWitness(fixture)
        result = vm.run(name, arguments)
        if evidence:
            full_paths.append({'name': name, 'arguments': list(arguments), 'result': result,
                               'proof': vm.evidence(), 'multiplications': vm.multiplications})
        return result, vm

    shape_cases = [
        ('interleave', [3, 3], [2, 3]),
        ('orientation_swap', [3, 2], [3, 2]),
        ('noncoprime', [3, 3], [4, 6]),
        ('collision', [4, 3], [2, 3]),
        ('equal_strides', [2, 2], [3, 3]),
        ('old_dense', [2, 3], [3, 1]),
        ('old_positive_holes', [2, 3], [9, 2]),
        ('three_active', [2, 2, 2], [2, 3, 4]),
        ('single_active', [1, 5, 1], [U64, 3, 0]),
        ('all_singletons', [1, 1], [U64, U64]),
        ('empty', [0, 3], [U64, 1]),
        ('rank64_singletons', [1] * 31 + [3, 3] + [1] * 31,
         [U64] * 31 + [2, 3] + [0] * 31),
        ('rank65_rejected', [1] * 63 + [3, 3], [0] * 63 + [2, 3]),
        ('zero_active_stride', [3, 3], [0, 2]),
        ('large_eager_product_hole', [3, 3], [67108863, 67108865]),
        ('near_available_limit', [2, 2], [268435454, 268435457]),
    ]
    decode_count, accepted_count, hole_count, swapped = 0, 0, 0, 0
    for label, shape, strides in shape_cases:
        span = sum((size - 1) * stride for size, stride in zip(shape, strides) if size > 1)
        available = max(1, span + 1)
        fixture = Fixture(shape, strides, available)
        active = [(size, stride) for size, stride in zip(shape, strides) if size > 1]
        addresses = {}
        if len(shape) <= 64 and math.prod(shape) <= 100 and all(shape):
            import itertools
            for coords in itertools.product(*(range(x) for x in shape)):
                address = sum(c * stride for c, stride in zip(coords, strides))
                addresses.setdefault(address, []).append(sum(c * stride for c, stride in zip(coords, fixture.target)))
        expected = bool(fixture.dtype in (5, 6) and len(shape) <= 64 and 0 < fixture.count <= 262144
                        and available <= 536870912 and all(shape) and len(active) == 2
                        and all(stride > 0 for _, stride in active)
                        and len(addresses) == fixture.count)
        actual, vm = run(fixture, 'interleaf2876_geometry', (fixture.state, 1), True)
        need(actual == int(expected), 'actual complete HIA guard versus independent address uniqueness: ' + label)
        row = {'case': label, 'rank': len(shape), 'shape': shape, 'strides': strides,
               'available': available, 'count': fixture.count, 'new_geometry': actual}
        if expected:
            before_memory = dict(fixture.memory)
            plan, pvm = run(fixture, 'interleaf2876_plan', (fixture.state, 1, 2), True)
            need(plan == fixture.plan and fixture.allocations == [96] and len(fixture.writes) == 12,
                 'actual HIA plan allocates one 96-byte region and writes exactly all twelve words')
            need(all(fixture.memory[k] == v for k, v in before_memory.items() if k != 80),
                 'synthetic original descriptor/storage words untouched')
            words = [fixture.memory[plan + 8 * i] for i in range(12)]
            (m, a), (n, b) = active
            g = math.gcd(a, b)
            active_axes = [i for i, size in enumerate(shape) if size > 1]
            u, v = (fixture.target[i] for i in active_axes)
            if m > b // g:
                m, n, a, b, u, v = n, m, b, a, v, u
                swapped += 1
            expected_words = [65, a, m, u, b, n, v, g, b // g, pow(a // g, -1, b // g), available, fixture.count]
            need(words == expected_words, 'whole twelve-word field order and orientation')
            row['plan_words'] = words
            offsets = sorted(set(addresses) | {0, 1, span, span + 1, U64})
            if available < 200:
                offsets = sorted(set(offsets) | set(range(available + 1)))
            results = []
            frozen = dict(fixture.memory)
            for offset in offsets:
                answer, dvm = run(fixture, 'leaflayout2849_decode', (fixture.state, plan, offset, fixture.count),
                                 label == 'large_eager_product_hole' and offset == 1)
                oracle = addresses.get(offset, [])
                need(len(oracle) <= 1 and answer == (oracle[0] + 1 if oracle else 0),
                     'actual complete decoder matches unique coordinate or refuses hole: ' + label)
                need(fixture.memory == frozen, 'entire synthetic memory unchanged by decode')
                decode_count += 1
                accepted_count += bool(answer)
                hole_count += not bool(answer)
                results.append({'offset': offset, 'mapped_plus_one': answer})
                if label == 'large_eager_product_hole' and offset == 1:
                    products = [x for x in dvm.multiplications if x['function'] == 'interleaf2876_decode' and x['target'] == 'v131']
                    need(len(products) == 1 and products[0]['value'] == 2251799780130816
                         and (1 << 47) <= products[0]['value'] < (1 << 58) and answer == 0,
                         'precise pre-guard product bound and actual hole refusal')
                    row['pre_guard_product_counterexample'] = products[0]
            row['all_selected_offsets'] = results
        records.append(row)

    # Both dtype selectors, wrong element counts, impossible spans and over-capacity products.
    refusal_rows = []
    for label, shape, strides, available, dtype, count, expected in [
        ('bf16', [3, 3], [2, 3], 11, 6, 9, 1),
        ('f32_not_new_domain', [3, 3], [2, 3], 11, 0, 9, 0),
        ('mismatched_count', [3, 3], [2, 3], 11, 5, 8, 0),
        ('span_one_short', [3, 3], [2, 3], 10, 5, 9, 0),
        ('storage_too_large', [3, 3], [2, 3], 536870913, 5, 9, 0),
        ('count_over_cap', [512, 513], [513, 1], 262656, 5, 262656, 0),
        ('empty_storage', [3, 3], [2, 3], 0, 5, 9, 0),
    ]:
        f = Fixture(shape, strides, available, dtype, count)
        result, vm = run(f, 'interleaf2876_geometry', (f.state, 1), True)
        need(result == expected, 'complete actual input-domain guard: ' + label)
        refusal_rows.append({'case': label, 'result': result})
    f = Fixture([3, 3], [2, 3], 11)
    f.refuse_allocation = True
    value, vm = run(f, 'interleaf2876_plan', (f.state, 1, 2), True)
    need(value == 0 and f.writes == [] and f.allocations == [96] and f.memory[0] == 9,
         'actual new plan refusal does not store into invalid allocation')
    refusal_rows.append({'case': 'synthetic_allocator_refusal', 'result': value})

    inverse_rows = []
    for a, mod in [(1, 2), (3, 2), (2, 3), (6, 9), (1, 536870912),
                   (536870911, 536870912), (267914296, 433494437), (0, 3), (3, 1),
                   (536870913, 5), (3, 536870913), (0, 0)]:
        f = Fixture([3, 3], [2, 3], 11)
        result, vm = run(f, 'interleaf2876_inverse', (a, mod), True)
        admitted = 0 < a <= 536870912 and 1 < mod <= 536870912 and math.gcd(a, mod) == 1
        expected = pow(a, -1, mod) if admitted else 0
        need(result == expected, 'actual HIA modular inverse with domain guards')
        need(all(x['args'][0] * x['args'][1] < (1 << 58) for x in vm.multiplications),
             'actual modular inverse multiplication witness bound')
        inverse_rows.append({'a': a, 'mod': mod, 'result': result, 'steps': vm.steps})

    # Directly challenge the derived interpreter's new checked arithmetic and old write prohibition.
    negative_controls = []
    for op in ('int.div.checked', 'int.rem.checked'):
        b = ('fn bad(a:u64,b:u64) -> (u64) effects(read,write,trap) entry(start)\n'
             'block start(a:u64,b:u64)\n  c:u64 = ' + op + '(a,b)\n  ret(c)\nend\n').encode()
        vm = guard.GuardVM({'bad': b}); vm.multiplications = []
        try:
            vm.run('bad', (3, 0))
        except ValueError:
            negative_controls.append(op + '_zero_rejected')
        else:
            raise ValueError('undefined division was admitted')
    try:
        guard.GuardVM({}, readers={'putw': lambda args: 1})
    except ValueError:
        negative_controls.append('original_putw_as_reader_refusal_preserved')
    else:
        raise ValueError('shared read-only guard barrier weakened')

    protected = [n for n in parent if n not in PUBLIC]
    need(all(parent[n] == source[n] for n in protected), 'all 2873 complete unchanged parent bodies')
    lifecycle = ['leaflayout2849_tensor', 'leaflayout2849_allocate', 'leaflayout2849_dense',
                 'leaflayout2849_scatter', 'hold_release', 'alloc', 'tvjp216_command',
                 'typed_autograd217_backward', 'rankn_created_result', 'finish_command',
                 'typedclone2711_identity_gradient', 'leafversion2873_initial', 'tensor_row_release']
    report = {
        'schema': 'heptatorch.typed-leaf-interleave2885.independent-source-review.v1',
        'status': 'PASS_INDEPENDENT_SOURCE_REVIEW_WITH_BOUND_METADATA_CORRECTION',
        'parent': pin(raw_parent), 'source': pin(raw_source), 'functions': 2885,
        'changed_functions': changed, 'added_functions': sorted(set(source) - set(parent)),
        'unchanged_parent_functions': len(protected), 'entire_parent_inverse': True,
        'exact_composer_admission_recomputed': True,
        'source_integer_witnesses': {'geometry_cases': len(records), 'decoder_offsets': decode_count,
            'accepted_offsets': accepted_count, 'refused_offsets': hole_count, 'orientation_swaps': swapped,
            'domain_and_allocator_cases': refusal_rows, 'modular_inverse_cases': inverse_rows,
            'all_selected_cases': records, 'guard_derivation': inverse_guard,
            'interpreter_negative_controls': negative_controls},
        'mathematical_reasoning': {
            'injectivity': 'A collision has delta_i=k*(b/g), delta_j=-k*(a/g). A nonzero k fits both finite axes iff m>b/g and n>a/g. Thus injective iff m<=b/g or n<=a/g.',
            'orientation': 'Swap both source axis triples (size,stride,target_stride) when needed. The first oriented size m is <=mod=b/g, and m>=2 makes mod>=2.',
            'inverse': 'g divides both strides. Their quotients are coprime. The explicit Euclidean coefficient update retains coefficients in [0,mod), with final inverse nonzero and below mod.',
            'decode': 'For a physical offset divisible by g, x=((offset/g)*inverse(a/g)) mod (b/g) is the unique possible first coordinate because m<=b/g. Require x<m and x*a<=offset; then (offset-x*a)/b must be an integer below n. Return the corresponding output-stride sum only if below output count.',
            'span': 'At each admitted active axis, accumulated span remains <=available-1; active extent is positive. The checked-divisor bound prevents span/product overflow. Singleton strides are unused because their coordinate is zero.',
            'dense_output': 'For an injective leaf, dense iff physical span plus one equals count. The unchanged allocator preserves dense strides or creates canonical strides; all shapes/counts are copied from the leaf.',
        },
        'integer_bounds': {
            'available_le': 1 << 29, 'active_strides_lt': 1 << 29,
            'modular_multiplication_lt': 1 << 58,
            'pre_guard_coordinate_times_stride_lt': 1 << 58,
            'accepted_coordinate_times_stride_lt': 1 << 47,
            'target_individual_products_lt': 1 << 36, 'target_sum_lt': 1 << 37,
            'metadata_correction_required': 'Original coordinate_stride_products<2^47 is only valid after x<m. The eager pre-guard product uses the safe <2^58 bound; see the exact actual-HIA hole witness.'},
        'lifecycle_and_owner_scope': {
            'whole_original_bodies': {n: pin(source[n]) for n in lifecycle},
            'new_plan_writes': 'Exactly twelve words within the new allocated 96-byte Hold/Storage extent. Allocation retains the original state[80] scratch-slot update.',
            'success': 'The unchanged leaflayout2849_tensor captures the plan Hold immediately after plan creation and releases that captured Hold after scatter, even when multizero intermediates overwrite state[80].',
            'failure': 'The unchanged error branches return with terror/status; no new local error cleanup is added. Failure rollback depends on the existing native host transaction and requires actual complete Owner refusal tests.',
            'decode': 'No direct write or allocator call. Synthetic exact-source witnesses preserve every synthetic memory word. Actual valid memory read primitives and full Owner admission remain required.',
            'no_whole_owner_unchanged_claim': True,
            'empty_and_singleton': 'Public wrappers try the complete original geometry first; old plan/decode bodies are whole aliases, with old tag<=64 disjoint from new tag65.',
        },
        'source_only': True, 'synthetic_memory_is_owner': False,
        'native_executed_by_this_review': False, 'Torch_executed_by_this_review': False,
        'original_numeric_or_owner_population_run_by_this_review': False,
        'runtime_qualified': False, 'full_pytorch_rewrite_complete': False,
    }
    after = {str(p): pin(p.read_bytes()) for p in paths}
    need(after == before, 'all complete read-only input bytes unchanged')
    save(out / 'inputs-after.json', after)
    save(out / 'actual-integer-paths.json', full_paths)
    save(out / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'source', 'unchanged_parent_functions', 'source_only')}))
    print(json.dumps({'geometry_cases': len(records), 'decoder_offsets': decode_count,
                      'accepted_offsets': accepted_count, 'refused_offsets': hole_count,
                      'negative_controls': len(negative_controls)}))


if __name__ == '__main__':
    main()
