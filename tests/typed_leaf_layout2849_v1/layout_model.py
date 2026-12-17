#!/usr/bin/env python3
"""Integer-only layout/address proof and boundary controls; no Torch or HIA execution."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random

U64 = (1 << 64) - 1
COUNT_LIMIT = 262144
STORAGE_ELEMENTS = 536870912
CASES_SHA256 = '3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022'


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def nonoverlap_sorted(shape, strides):
    """Independent pinned FunctionsManual.cpp ordered-overlap predicate."""
    if math.prod(shape) == 0:
        return True
    axes = sorted((axis for axis, size in enumerate(shape) if size != 1), key=lambda axis: strides[axis])
    maximum = 0
    for axis in axes:
        if strides[axis] <= maximum:
            return False
        maximum += strides[axis] * (shape[axis] - 1)
    return True


def nonoverlap_pairwise(shape, strides):
    """The original HIA pairwise source predicate, with its new physical bound."""
    if math.prod(shape) == 0:
        return True
    for axis, size in enumerate(shape):
        if size <= 1:
            continue
        stride = strides[axis]
        if stride == 0:
            return False
        maximum = 0
        for other, other_size in enumerate(shape):
            if other == axis or other_size <= 1:
                continue
            other_stride = strides[other]
            if other_stride == stride:
                return False
            if other_stride < stride:
                extent = other_size - 1
                if other_stride > (STORAGE_ELEMENTS - maximum) // extent:
                    return False
                maximum += extent * other_stride
        if stride <= maximum:
            return False
    return True


def canonical(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def dense_sorted(shape, strides):
    if math.prod(shape) == 0:
        return True
    expected = 1
    for axis in sorted((axis for axis, size in enumerate(shape) if size > 1), key=lambda axis: strides[axis]):
        if strides[axis] != expected:
            return False
        expected *= shape[axis]
    return True


def geometry(shape, strides):
    return (len(shape) == len(strides) <= 64 and math.prod(shape) <= COUNT_LIMIT
            and all(isinstance(size, int) and 0 <= size <= COUNT_LIMIT for size in shape)
            and all(isinstance(stride, int) and 0 <= stride <= U64 for stride in strides)
            and nonoverlap_pairwise(shape, strides))


def dense_span(shape, strides):
    if not geometry(shape, strides):
        return False
    count = math.prod(shape)
    if count == 0:
        return True
    span = 1
    for size, stride in zip(shape, strides):
        if size <= 1:
            continue
        extent = size - 1
        if stride > (count - span) // extent:
            return False
        span += extent * stride
    return span == count


def gradient_strides(shape, strides):
    need(geometry(shape, strides), 'admitted leaf geometry')
    need(dense_span(shape, strides) == dense_sorted(shape, strides), 'independent density algorithms')
    return list(strides) if dense_sorted(shape, strides) else canonical(shape)


def build_plan(shape, strides, gradient):
    """Integer counterpart of source plan; no allocations or Owner claims."""
    plan = []
    previous = U64
    while True:
        candidate = None
        best = 0
        for axis, (size, stride) in enumerate(zip(shape, strides)):
            if size > 1 and stride < previous and stride > best:
                candidate = (stride, size, gradient[axis])
                best = stride
        if candidate is None:
            break
        plan.append(candidate)
        previous = best
    need(len(plan) <= min(len(shape), 18), 'bounded active non-singleton axis count')
    return plan


def decode(plan, offset, elements):
    if not (0 <= offset <= U64 and 0 < elements <= COUNT_LIMIT and len(plan) <= 64):
        return None
    remainder, target = offset, 0
    for stride, size, output_stride in plan:
        if stride <= 0 or size <= 1 or output_stride <= 0:
            return None
        coordinate, remainder = divmod(remainder, stride)
        if coordinate >= size:
            return None
        if coordinate:
            room = elements - 1 - target
            if output_stride > room // coordinate:
                return None
            target += coordinate * output_stride
    return target if remainder == 0 else None


def coordinates(shape):
    return itertools.product(*(range(size) for size in shape))


def visible_oracle(shape, strides, grad):
    """Direct coordinate enumeration independent of the decoder and plan."""
    result = {}
    for coordinate in coordinates(shape):
        physical = sum(index * stride for index, stride in zip(coordinate, strides))
        target = sum(index * stride for index, stride in zip(coordinate, grad))
        need(physical not in result, 'oracle leaf addresses unique')
        result[physical] = target
    return result


def small_case(shape, strides):
    need(nonoverlap_pairwise(shape, strides) == nonoverlap_sorted(shape, strides), 'whole overlap-predicate equivalence on population')
    if not geometry(shape, strides):
        return 0
    grad = gradient_strides(shape, strides)
    count = math.prod(shape)
    if not count:
        need(grad == list(strides), 'empty retains all source strides')
        need(list(coordinates(shape)) == [], 'no empty element coordinate')
        return 0
    plan = build_plan(shape, strides, grad)
    oracle = visible_oracle(shape, strides, grad)
    tested = 0
    for physical in range(max(oracle) + 3):
        need(decode(plan, physical, count) == oracle.get(physical), 'complete visible and hole-address inverse')
        tested += 1
    need(set(oracle.values()) == set(range(count)), 'all output gradient storage used exactly once')
    return tested


def original_cases(rows):
    results = []
    for case in rows:
        shape, strides, offset = case['shape'], case['strides'], case['offset']
        count = math.prod(shape)
        grad = gradient_strides(shape, strides)
        need(grad == case['fresh_leaf_grad_strides'], 'fixed mathematical grad strides: ' + case['name'])
        if count == 0:
            need(case['fresh_view_grad_physical_values'] == [], 'empty known mathematical view grad')
            results.append(dict(name=case['name'], logical_count=0, grad_strides=grad, element_accesses=0))
            continue
        plan = build_plan(shape, strides, grad)
        oracle = visible_oracle(shape, strides, grad)
        actual = [0] * count
        # These fixed six seeds have exact integer sums in Half and BF16; this
        # statement makes no claim about general floating reduction order.
        for physical, value in zip(case['view_offsets_in_logical_order'], case['view_seed_in_logical_order']):
            relative = physical - offset
            target = decode(plan, relative, count)
            need(target is not None and target == oracle[relative], 'fixed view physical-to-logical mapping')
            actual[target] += value
        need(actual == case['fresh_view_grad_physical_values'], 'fixed exact integer physical grad: ' + case['name'])
        identity = [0] * count
        for coordinate, value in zip(coordinates(shape), case['identity_clone_grad_logical_values']):
            destination = sum(index * stride for index, stride in zip(coordinate, grad))
            identity[destination] = value
        need(identity == case['identity_clone_grad_physical_values'], 'identity copy has the required physical order')
        results.append(dict(name=case['name'], logical_count=count, grad_strides=grad, view_physical_values=actual,
                            identity_physical_values=identity, complete_address_checks=small_case(shape, strides)))
    return results


def run_model(cases):
    report = dict(original_cases=original_cases(cases['cases']))
    populations, address_checks, rejected = 0, 0, 0
    for rank in range(1, 4):
        for shape in itertools.product((1, 2, 3), repeat=rank):
            for strides in itertools.product(range(7), repeat=rank):
                populations += 1
                if geometry(shape, strides):
                    address_checks += small_case(shape, strides)
                else:
                    need(nonoverlap_pairwise(shape, strides) == nonoverlap_sorted(shape, strides), 'rejected overlap predicate also agrees')
                    rejected += 1
    randomizer = random.Random(2849)
    for _ in range(512):
        rank = randomizer.randrange(1, 7)
        shape = [randomizer.randrange(1, 4) for _ in range(rank)]
        order = list(range(rank)); randomizer.shuffle(order)
        strides, extent = [0] * rank, 1
        for axis in order:
            stride = extent + randomizer.randrange(4)
            strides[axis] = stride
            extent += (shape[axis] - 1) * stride
        populations += 1
        address_checks += small_case(shape, strides)
    boundary = []
    for count in (262143, 262144):
        shape, strides = [count], [2]
        need(geometry(shape, strides), 'logical cap accepts declared noncontiguous endpoint')
        grad = gradient_strides(shape, strides); plan = build_plan(shape, strides, grad)
        for index in (0, 1, count // 2, count - 1):
            need(decode(plan, 2*index, count) == index, 'endpoint logical address')
            need(decode(plan, 2*index+1, count) is None, 'endpoint hole address')
        boundary.append(dict(shape=shape, strides=strides, grad_strides=grad, count=count,
                             full_leaf_storage_elements=count*2-1, admitted=True, source_only=True))
    need(not geometry([262145], [1]), '262145 remains rejected')
    need(not geometry([1]*65, [1]*65), 'rank65 remains rejected')
    for rank in (18, 64):
        shape = [2]*18 + [1]*(rank-18)
        strides = canonical(shape)
        for axis in range(len(strides)):
            strides[axis] *= 2
        grad = gradient_strides(shape, strides); plan = build_plan(shape, strides, grad)
        need(len(plan) == 18 and 8+24*rank <= 1544, 'maximal plan and logical count boundary')
        for index in (0, 1, 15, 16, 65535, 131071, 262143):
            need(decode(plan, index*2, COUNT_LIMIT) == index, 'rank64 exact endpoint mapping')
        boundary.append(dict(rank=rank, count=COUNT_LIMIT, active_axes=18, plan_payload_bytes=8+24*rank,
                             source_only=True))
    for shape in ([0, 3], [2, 0, 3], [1]*63+[0]):
        strides = [U64-i for i in range(len(shape))]
        need(geometry(shape, strides) and gradient_strides(shape, strides) == strides, 'empty bypasses all span arithmetic')
        boundary.append(dict(rank=len(shape), count=0, strides_may_be_u64_max=True, element_accesses=0, source_only=True))
    # Controls for the exact original bugs and the explicit remaining domain.
    need([1,2,3,4,5,6] != [1,4,2,5,3,6], 'dense physical flattening counterexample')
    need((2-1)*8+(3-1)*2 >= 6, 'holes preserved strides would exceed count-only storage')
    need(not geometry([2,2], [1,1]), 'overlapping positive leaf rejected')
    need(not geometry([2,3], [0,1]), 'broadcast input leaf rejected')
    interleaved = {(i*2+j*3) for i in range(3) for j in range(2)}
    need(len(interleaved) == 6 and not geometry([3,2], [2,3]), 'explicit injective maybe-overlap exclusion')
    report.update(status='PASS_INTEGER_LAYOUT_ADDRESS_MODELS_ONLY', generated_small_geometries=populations,
                  complete_physical_address_checks=address_checks, rejected_small_geometries=rejected,
                  boundary_models=boundary, controls=['dense physical flattening differs', 'hole span exceeds count',
                  'overlapping positive leaf refused', 'expanded input leaf refused', 'injective maybe-overlap scope retained',
                  '262145 refused', 'rank65 refused'],
                  native_executed=False, Torch_executed=False, floating_point_reduction_qualification=False,
                  runtime_qualified=False)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--cases', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    raw = args.cases.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CASES_SHA256, 'entire published integer-case artifact')
    result = run_model(json.loads(raw))
    result['original_cases_identity'] = identity(raw)
    need(args.cases.read_bytes() == raw, 'complete original mathematical input unchanged')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'report.json').write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps({key: result[key] for key in ['status', 'generated_small_geometries', 'complete_physical_address_checks',
                    'rejected_small_geometries']}, sort_keys=True))


if __name__ == '__main__':
    main()
