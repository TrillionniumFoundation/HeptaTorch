#!/usr/bin/env python3
"""Pure integer proof model; no HIA, native, Torch or Owner qualification."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys
import time
import types

ORIGINAL_SHA = '7f64597b2b16f2b80b37f73e817e205ef6b4c5f15793b785630983925e94a26b'


def pair_collision(target, a, m, b, n, gcd, modulus, inverse):
    """Interval/congruence equivalent of the existing HIA pair solver."""
    assert 0 <= target < 1 << 29
    assert 2 <= m <= 262144 and 2 <= n <= 262144
    assert gcd > 0 and a % gcd == b % gcd == 0
    assert modulus == b // gcd >= 2 and 0 < inverse < modulus
    assert ((a // gcd) * inverse) % modulus == 1
    if target % gcd:
        return False
    lower = max(0, (target - 2 * (n - 1) * b + a - 1) // a)
    upper = min(2 * (m - 1), target // a)
    if lower > upper:
        return False
    residue = ((target // gcd) * inverse) % modulus
    return lower + (residue - lower) % modulus <= upper


def injective(shape, strides, *, mutation=None):
    """Assume the unchanged positive nonempty domain has passed.

    Python tuples represent fixed scalar HIA values, not allocation behavior.
    No address table, allocator, sorting buffer or mutable Owner is consulted.
    """
    axes = sorted((i for i, d in enumerate(shape) if d > 1),
                  key=lambda i: (-shape[i], i))
    if len(axes) < 2:
        return True, 0, 1
    first, second = axes[:2]
    m, a, n, b = shape[first], strides[first], shape[second], strides[second]
    gcd = math.gcd(a, b)
    if m > b // gcd and n > a // gcd:
        return (mutation == 'omit_pair_self_collision'), 0, 1
    if m > b // gcd:
        m, a, n, b = n, b, m, a
    modulus = b // gcd
    inverse = pow(a // gcd, -1, modulus)
    rest = tuple(i for i in range(len(shape)) if shape[i] > 1 and i not in (first, second))
    combinations = math.prod(2 * shape[i] - 1 for i in rest)
    assert combinations <= 43046721 and combinations % 2 == 1
    zero = (combinations - 1) // 2
    pair_span = (m - 1) * a + (n - 1) * b
    rest_span = sum((shape[i] - 1) * strides[i] for i in rest)
    start = zero if mutation == 'include_zero_difference' else zero + 1
    stop = combinations - 1 if mutation == 'omit_last_difference' else combinations
    queries = 0
    for index in range(start, stop):
        quotient, weighted = index, 0
        for axis in rest:
            quotient, digit = divmod(quotient, 2 * shape[axis] - 1)
            weighted += digit * strides[axis]
        assert quotient == 0
        signed = weighted - rest_span
        if mutation == 'discard_negative_weighted_difference' and signed < 0:
            continue
        target = pair_span + abs(signed)
        queries += 1
        if pair_collision(target, a, m, b, n, gcd, modulus, inverse):
            return False, queries, combinations
    return True, queries, combinations


def load_original(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA
    module = types.ModuleType('independent_cartesian_definition')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module, raw


def run(original_path, output):
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not output.exists()
    output.mkdir(parents=True)
    original, raw = load_original(original_path)
    (output / 'original-integer-oracle.py').write_bytes(raw)
    (output / 'readonly_geometry_oracle.py').write_bytes(Path(__file__).read_bytes())
    started = time.monotonic()
    census = dict(cases=0, injective=0, colliding=0, logical_points=0, pair_queries=0,
                  maximum_difference_combinations=0)
    groups = []
    mutations = ('omit_pair_self_collision', 'include_zero_difference',
                 'omit_last_difference', 'discard_negative_weighted_difference')
    witnesses = {}

    def check(shape, strides, name=None, mutation_search=True):
        available = sum((d - 1) * s for d, s in zip(shape, strides)) + 1
        count, span = original.validate(shape, strides, available)
        offsets = original.direct_offsets(shape, strides)
        expected = len(set(offsets)) == count
        actual, queries, combinations = injective(shape, strides)
        assert actual is expected, (shape, strides, expected, actual)
        census['cases'] += 1
        census['injective' if actual else 'colliding'] += 1
        census['logical_points'] += count
        census['pair_queries'] += queries
        census['maximum_difference_combinations'] = max(census['maximum_difference_combinations'], combinations)
        if mutation_search:
            for mutant in mutations:
                if mutant not in witnesses:
                    got, _, _ = injective(shape, strides, mutation=mutant)
                    if got is not expected:
                        witnesses[mutant] = dict(shape=shape, strides=strides, available=available,
                            expected_injective=expected, mutant_injective=got, complete_cartesian_offsets=offsets)
        if name:
            return dict(name=name, shape=shape, strides=strides, count=count, span=span,
                        injective=actual, pair_queries=queries, difference_combinations=combinations)

    for rank in range(1, 7):
        before = dict(census)
        for strides in itertools.product((1, 2, 3, 4, 8, 16), repeat=rank):
            check((2,) * rank, strides)
        groups.append(dict(name='all_binary_stride_choices_rank_' + str(rank),
                           cases=census['cases'] - before['cases'],
                           logical_points=census['logical_points'] - before['logical_points']))
    before = dict(census)
    for strides in itertools.product((1, 2, 3, 8), repeat=6):
        check((2, 3, 2, 3, 2, 3), strides)
    groups.append(dict(name='all_mixed_unequal_dimension_stride_choices',
                       cases=census['cases'] - before['cases'],
                       logical_points=census['logical_points'] - before['logical_points']))
    ranks = []
    for rank in range(1, 65):
        active = min(rank, 8)
        shape = (2,) * active + (1,) * (rank - active)
        strides = (((1,) if active == 1 else (2, 3) + tuple(1 << i for i in range(2, active)))
                   + tuple(0 if i % 2 else (1 << 63) - 1 for i in range(rank - active)))
        ranks.append(check(shape, strides, 'rank' + str(rank)))
    randomizer = random.Random(0x524541444F4E4C59)
    for _ in range(2048):
        active = randomizer.randrange(2, 9)
        shape = tuple(randomizer.randrange(2, 5) for _ in range(active))
        strides = tuple(randomizer.randrange(1, 257) for _ in range(active))
        check(shape, strides)
    maximum_count = check((65536, 2, 2) + (1,) * 61,
                          (2, 131071, 262143) + ((1 << 63) - 1,) * 61,
                          'full_rank64_count262144', mutation_search=False)
    assert maximum_count['count'] == 262144
    boundary = check((2, 2), ((1 << 29) - 3, 2), 'maximum_physical_window', mutation_search=False)
    assert boundary['span'] == (1 << 29) - 1
    pair_checks = 0
    for m, n, a, b in itertools.product(range(2, 5), range(2, 5), range(1, 10), range(1, 10)):
        gcd = math.gcd(a, b)
        if m > b // gcd and n > a // gcd:
            continue
        if m > b // gcd:
            m, a, n, b = n, b, m, a
        modulus, inverse = b // gcd, pow(a // gcd, -1, b // gcd)
        expected = {x * a + y * b for x in range(2 * m - 1) for y in range(2 * n - 1)}
        for target in range(2 * ((m - 1) * a + (n - 1) * b) + 3):
            assert pair_collision(target, a, m, b, n, gcd, modulus, inverse) is (target in expected)
            pair_checks += 1
    assert set(witnesses) == set(mutations), set(mutations) - set(witnesses)
    report = dict(status='PASS_READONLY_BOUNDED_DIFFERENCE_INTEGER_MODEL',
        original_oracle_sha256=ORIGINAL_SHA, model_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        elapsed_seconds=time.monotonic() - started, census=census, complete_groups=groups,
        every_rank_1_through_64=ranks, maximum_count=maximum_count, maximum_physical_window=boundary,
        pair_solver_direct_checks=pair_checks, four_actual_mutant_counterexamples=witnesses,
        theorem_max_active_axes=18, theorem_max_difference_combinations=43046721,
        theorem_max_halfspace_candidates=21523360, full_18_active_axis_worst_case_executed=False,
        HIA_executed=False, native_executed=False, Torch_executed=False, actual_Owner_qualification=False)
    (output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'elapsed_seconds', 'census', 'pair_solver_direct_checks',
                                            'HIA_executed', 'native_executed', 'actual_Owner_qualification')}, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--original-oracle', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.original_oracle, args.output)
