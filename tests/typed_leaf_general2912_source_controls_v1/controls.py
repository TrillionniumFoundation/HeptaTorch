#!/usr/bin/env python3
"""Interpret complete emitted integer HIA against an independent Cartesian oracle.

The getter, descriptor and allocator contracts are explicit synthetic models.
This does not execute native HIA, Torch, a real Owner or a host transaction.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
import struct
import sys
import time
import types

HERE = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
EXTERNAL = {'getw', 'putw', 'alloc', 'hold_release', 'dptr', 'rankn_shape_base',
            'rankn_stride_base', 'tensor_dtype', 'leaflayout2849_available'}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def module(raw, name, filename):
    value = types.ModuleType(name)
    value.__file__ = str(filename)
    sys.modules[name] = value
    exec(compile(raw, str(filename), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value


def runtime(output, origins):
    raw = (HERE / 'basis-five-axis-source-controls.py').read_bytes()
    need(pin(raw) == {k: origins['source_controls_basis'][k] for k in ('bytes', 'sha256')},
         'complete unchanged original integer interpreter source')
    source = raw.decode('ascii')
    replacements = [
        ("  helpers={'getw','putw','alloc','dptr','rankn_shape_base','rankn_stride_base','tensor_dtype','leaflayout2849_available'}",
         '  helpers=self.external_helpers'),
        ("  allowed={PREFIX+x for x in ['geometry','unique','axis','plan','decode']}|{\n"
         "      'interleaf2876_gcd','interleaf2876_inverse','quadleaf2895_pair_collision','trileaf2885_pair_decode'}",
         '  allowed=self.allowed_functions'),
        ("self.steps<=12000000", "self.steps<=self.step_limit")]
    derived = source
    for old, new in replacements:
        need(derived.count(old) == 1, 'one complete interpreter adaptation')
        derived = derived.replace(old, new, 1)
    restored = derived
    for old, new in reversed(replacements):
        need(restored.count(new) == 1, 'one inverse interpreter adaptation')
        restored = restored.replace(new, old, 1)
    need(restored.encode('ascii') == raw, 'entire interpreter inverse equals original')
    (output / 'derived-interpreter.py').write_text(derived)
    write_json(output / 'interpreter-derivation.json', dict(original=pin(raw),
        derived=pin(derived.encode('ascii')), replacements=[dict(before=a, after=b) for a, b in replacements],
        complete_inverse_matches=True, arithmetic_and_control_flow_bodies_unchanged=True))
    return module(derived, 'general_rank_original_integer_interpreter', output / 'derived-interpreter.py')


def make_vm_type(basis):
    class VM(basis.VM):
        """Bounded synthetic storage, deliberately not the native Owner allocator."""
        external_helpers = EXTERNAL
        step_limit = 30_000_000

        def __init__(self, functions, shape, strides, output_strides=None, available=None,
                     dtype=5, output_dtype=None, allocation_failure=False):
            self.functions = functions
            self.allowed_functions = set(functions)
            self.steps = 0
            self.shape = tuple(shape)
            self.strides = tuple(strides)
            self.count = math.prod(shape)
            self.dtype = dtype
            self.output_dtype = dtype if output_dtype is None else output_dtype
            dense, stride = [], 1
            for size in reversed(shape):
                dense.insert(0, stride)
                stride *= max(size, 1)
            self.output_strides = tuple(dense if output_strides is None else output_strides)
            span = sum((n - 1) * s for n, s in zip(shape, strides))
            self.available = max(1, span + 1) if available is None else available
            self.memory = {0: 0, 80: 17}
            self.descriptors = {1: 0x1000, 2: 0x1400}
            self.shapes = {1: 0x2000, 2: 0x2800}
            self.stride_bases = {1: 0x2400, 2: 0x2c00}
            self.plan = 0x10000
            self.next_plan = self.plan
            self.next_hold = 42
            self.live = {}
            self.allocations = []
            self.releases = []
            self.writes = []
            self.allocation_failure = allocation_failure
            for node in (1, 2):
                base = self.descriptors[node]
                self.memory[base] = len(shape)
                self.memory[base + 8] = self.count
                for i, size in enumerate(shape):
                    self.memory[self.shapes[node] + 8 * i] = size & MASK
                    self.memory[self.stride_bases[node] + 8 * i] = (
                        strides if node == 1 else self.output_strides)[i] & MASK

        def external(self, name, arguments):
            need(arguments[0] == 1, 'one explicitly synthetic state identity')
            if name == 'getw':
                need(len(arguments) == 2 and arguments[1] in self.memory, 'synthetic complete word exists')
                return self.memory[arguments[1]]
            if name == 'putw':
                need(len(arguments) == 3, 'complete word write arguments')
                address, value = arguments[1:]
                inside = address % 8 == 0 and any(
                    p <= address < p + n for p, n in self.live.values())
                need(address == 80 or inside, 'write is state80 or inside one live complete private table')
                self.memory[address] = value
                self.writes.append((address, value))
                return 1
            if name == 'alloc':
                need(arguments == [1, 64 + 16 * self.count], 'exact full count-derived table allocation')
                need(1 <= self.count <= 262144, 'bounded whole allocation')
                row = dict(bytes=arguments[1], failure=self.allocation_failure)
                self.allocations.append(row)
                if self.allocation_failure:
                    need(self.memory[0] == 0, 'allocation begins without a prior error')
                    self.memory[0] = 3
                    return 0
                pointer, hold = self.next_plan, self.next_hold
                self.next_plan += arguments[1] + 16
                self.next_hold += 1
                self.live[hold] = (pointer, arguments[1])
                row.update(pointer=pointer, hold=hold)
                self.memory[80] = hold
                for offset in range(0, arguments[1], 8):
                    self.memory[pointer + offset] = 0
                return pointer
            if name == 'hold_release':
                need(len(arguments) == 2 and arguments[1] in self.live, 'release the exact live synthetic hold')
                hold = arguments[1]
                pointer, size = self.live.pop(hold)
                for offset in range(0, size, 8):
                    del self.memory[pointer + offset]
                self.releases.append(dict(hold=hold, pointer=pointer, bytes=size))
                return 1
            need(len(arguments) == 2 and arguments[1] in (1, 2), 'complete synthetic descriptor')
            node = arguments[1]
            if name == 'dptr':
                return self.descriptors[node]
            if name == 'rankn_shape_base':
                return self.shapes[node]
            if name == 'rankn_stride_base':
                return self.stride_bases[node]
            if name == 'tensor_dtype':
                return self.dtype if node == 1 else self.output_dtype
            if name == 'leaflayout2849_available':
                return self.available if node == 1 else max(1, self.count)
            raise AssertionError('unknown synthetic helper: ' + name)

        def table(self, pointer):
            return struct.pack('<' + 'Q' * (8 + 2 * self.count),
                *(self.memory[pointer + i * 8] for i in range(8 + 2 * self.count)))

    return VM


def replace_function(basis, source, name, transform):
    found = [m[0] for m in basis.FN.finditer(source) if m[1] == name]
    need(len(found) == 1, 'one whole emitted function for semantic mutation')
    old = found[0]
    new = transform(old)
    need(new != old and source.count(old) == 1, 'one nonempty whole-function mutation')
    return source.replace(old, new, 1)


def mutate_line(body, predicate, change):
    lines = body.splitlines(keepends=True)
    selected = [i for i, line in enumerate(lines) if predicate(line)]
    need(len(selected) == 1, 'one exact emitted instruction selected')
    i = selected[0]
    lines[i] = change(lines[i])
    return ''.join(lines)


def run(output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'assertion-enabled isolated Python -I -S -B')
    need(not output.exists(), 'fresh source-control result directory')
    output.mkdir(parents=True)
    started = time.monotonic()
    origins = json.loads((HERE / 'source-origins.json').read_bytes())
    raw = (HERE / 'selected-original-hia.hepta').read_bytes()
    need(pin(raw) == origins['selected_hia'], 'all 29 complete emitted HIA bodies')
    source = raw.decode('ascii')
    basis = runtime(output, origins)
    functions = basis.parse(source)
    need(set(functions) == set(origins['selected_functions']), 'entire original selected function population')
    for hit in basis.FN.finditer(source):
        need(pin(hit[0].encode('ascii')) == origins['selected_functions'][hit[1]], 'whole function SHA')
    oracle_raw = (HERE / 'independent-integer-oracle.py').read_bytes()
    need(pin(oracle_raw) == {k: origins['independent_oracle'][k] for k in ('bytes', 'sha256')},
         'complete independently published integer oracle')
    oracle = module(oracle_raw, 'general_rank_independent_cartesian_oracle', HERE / 'independent-integer-oracle.py')
    VM = make_vm_type(basis)
    cases = [
        dict(name='six-axis-holes', shape=(2,) * 6, strides=(2, 3, 4, 8, 16, 32), available=66),
        dict(name='six-axis-reversed', shape=(2,) * 6, strides=(32, 16, 8, 4, 3, 2)),
        dict(name='six-axis-noncoprime', shape=(2,) * 6, strides=(4, 6, 8, 16, 32, 64)),
        dict(name='unequal', shape=(2, 3, 2, 2, 2, 2), strides=(2, 3, 10, 20, 40, 80)),
        dict(name='source-collision', shape=(2,) * 6, strides=(2, 3, 5, 16, 32, 64)),
        dict(name='equal-positive-source-collision', shape=(2,) * 6, strides=(1,) * 6),
        dict(name='eight-active', shape=(2,) * 8, strides=(2, 3, 4, 8, 16, 32, 64, 128)),
        dict(name='maximum-available-gap', shape=(2,), strides=((1 << 29) - 1,), available=1 << 29),
    ]
    randomizer = random.Random(0x4849413634)
    for rank in range(1, 65):
        active = min(rank, 6)
        shape = (2,) * active + (1,) * (rank - active)
        strides = ((2,) if active == 1 else (2, 3) + tuple(1 << i for i in range(2, active)))
        strides += tuple(0 if i % 2 else (1 << 63) - 1 for i in range(rank - active))
        order = list(range(rank))
        randomizer.shuffle(order)
        cases.append(dict(name='rank-' + str(rank), shape=shape, strides=strides, order=order))
    rows = []
    for number, case in enumerate(cases):
        shape, strides = tuple(case['shape']), tuple(case['strides'])
        order = tuple(case.get('order', reversed(range(len(shape)))))
        target = oracle.dense_strides(shape, order)
        vm = VM(functions, shape, strides, target, available=case.get('available'))
        expected_table = oracle.prepare(shape, strides, target, vm.available)
        expected_injective = expected_table is not None
        before = dict(vm.memory)
        actual = vm.call('leafmap2912_geometry', [1, 1])
        need(actual == int(expected_injective), (case['name'], 'complete emitted geometry'))
        need(vm.memory == before and not vm.live, 'temporary geometry releases all model allocations and restores state80')
        need(len(vm.allocations) == len(vm.releases) == 1, 'one complete temporary model table inspected and freed')
        pointer = vm.call('leafmap2912_build', [1, 1, 2])
        need(bool(pointer) == expected_injective, (case['name'], 'complete emitted plan admission'))
        queries, table_identity = [], None
        if pointer:
            header, table = expected_table
            expected = struct.pack('<8Q', *header) + b''.join(struct.pack('<QQ', *r) for r in table)
            observed = vm.table(pointer)
            need(observed == expected, (case['name'], 'every actual emitted header and sorted table word'))
            (output / (case['name'] + '-complete-table.bin')).write_bytes(observed)
            table_identity = pin(observed)
            addresses = dict(zip(oracle.direct_offsets(shape, strides),
                                 [x + 1 for x in oracle.direct_offsets(shape, target)]))
            keys = range(vm.available + 1) if vm.available <= 512 else sorted(
                {0, 1, vm.available - 2, vm.available - 1, vm.available, *addresses})
            for key in [*keys, MASK]:
                saved = dict(vm.memory)
                actual = vm.call('leafmap2912_decode', [1, pointer, key, vm.count])
                need(actual == addresses.get(key, 0), (case['name'], key, actual, addresses.get(key, 0)))
                need(vm.memory == saved, 'complete actual emitted decoder remains read-only')
                queries.append(dict(offset=key, actual=actual))
            hold = vm.memory[80]
            need(vm.live[hold] == (pointer, 64 + 16 * vm.count), 'returned exact model Hold owns complete table')
            need(vm.call('leafmap2912_discard', [1, hold, 17, 1]) == 1, 'complete emitted release helper succeeds')
        need(vm.memory == before and not vm.live, 'entire synthetic memory returns after release or collision rejection')
        rows.append(dict(case=case, output_strides=target, available=vm.available,
            injective=expected_injective, complete_table=table_identity, decoded_queries=queries,
            complete_integer_instructions=vm.steps, allocations=vm.allocations, releases=vm.releases,
            synthetic_memory_restored=True))
        if number % 8 == 0:
            print(json.dumps(dict(stage='emitted-integer-HIA', completed_cases=number + 1, name=case['name'])), flush=True)
    witness = dict(shape=(2,) * 6, strides=(2, 3, 4, 8, 16, 32), output_strides=(1, 2, 4, 8, 16, 32), available=66)
    refusal_rows = []
    invalid = [
        ('rank-zero', dict(shape=(), strides=(), available=1)),
        ('rank65', dict(shape=(1,) * 65, strides=(0,) * 65, available=1)),
        ('empty', dict(shape=(0,), strides=(1,), available=1)),
        ('count262145', dict(shape=(262145,), strides=(1,), available=262145)),
        ('zero-active-stride', dict(shape=(2, 2), strides=(0, 1), available=2)),
        ('negative-active-stride', dict(shape=(2,), strides=(-1,), available=2)),
        ('negative-singleton-stride', dict(shape=(1,), strides=(-1,), available=1)),
        ('span-outside', dict(shape=(2, 2), strides=(2, 3), available=5)),
        ('capacity-zero', dict(shape=(1,), strides=(0,), available=0)),
        ('capacity-too-large', dict(shape=(1,), strides=(0,), available=(1 << 29) + 1)),
        ('unsupported-dtype', dict(shape=(2,), strides=(1,), available=2, dtype=4)),
        ('output-dtype-mismatch', dict(**witness, output_dtype=6)),
        ('overlapping-output-small-span', dict(witness, output_strides=(1,) * 6)),
        ('overlapping-output-exact-span', dict(witness, output_strides=(1, 1, 2, 4, 8, 47))),
    ]
    for name, kwargs in invalid:
        vm = VM(functions, **kwargs)
        before = dict(vm.memory)
        need(vm.call('leafmap2912_build', [1, 1, 2]) == 0, name)
        need(vm.memory == before and not vm.allocations and not vm.live, name + ' refuses before allocation')
        refusal_rows.append(dict(name=name, case=kwargs, refused_before_allocation=True, instructions=vm.steps))
    for function in ('leafmap2912_geometry', 'leafmap2912_build'):
        vm = VM(functions, **witness, allocation_failure=True)
        before = dict(vm.memory)
        arguments = [1, 1] if function.endswith('geometry') else [1, 1, 2]
        need(vm.call(function, arguments) == 0, 'allocation failure returns zero')
        expected = dict(before, **{})
        expected[0] = 3
        need(vm.memory == expected and not vm.live and not vm.releases,
             'synthetic allocation error3 preserves complete prior memory except first error')
        refusal_rows.append(dict(name=function + '-allocation-error3', complete_synthetic_before=before,
            complete_synthetic_after=vm.memory, allocations=vm.allocations, state80_preserved=True))
        vm = VM(functions, **witness)
        vm.memory[0] = 7
        before = dict(vm.memory)
        need(vm.call(function, arguments) == 0 and vm.memory == before and not vm.allocations,
             'pre-existing first error is preserved before any allocation')
        refusal_rows.append(dict(name=function + '-pre-existing-error7', first_error_preserved=True))
    vm = VM(functions, **witness)
    pointer = vm.call('leafmap2912_build', [1, 1, 2])
    header_controls = []
    for name, index, value in [('marker', 0, 68), ('count-zero', 1, 0), ('count-too-large', 1, 262145),
        ('available-zero', 2, 0), ('available-too-large', 2, (1 << 29) + 1), ('span-outside', 3, 66),
        ('rank-zero', 4, 0), ('rank65', 4, 65), ('record-width', 5, 8), ('unready', 6, 0), ('reserved', 7, 1)]:
        address = pointer + 8 * index
        original = vm.memory[address]
        vm.memory[address] = value
        before = dict(vm.memory)
        need(vm.call('leafmap2912_decode', [1, pointer, 2, 64]) == 0 and vm.memory == before,
             'complete emitted header refusal: ' + name)
        vm.memory[address] = original
        header_controls.append(dict(name=name, index=index, value=value, refused=True))
    need(vm.call('leafmap2912_decode', [1, pointer, 2, 63]) == 0, 'caller count must equal whole table count')
    semantic = []
    def wrong_ordinal(body):
        start = body.index('block map_output(')
        end = body.index('\nblock ', start + 1)
        block = body[start:end]
        block = mutate_line(block, lambda x: '"function":"rankn_checked_linear_offset"' in x,
            lambda x: '  mutant_one:u64 = const() {"value":1}\n' +
                re.sub(r'call\([^)]*\) \{"function":"rankn_checked_linear_offset"\}',
                       'int.add.wrap(map_output_index,mutant_one)', x))
        return body[:start] + block + body[end:]
    ordinal = replace_function(basis, source, 'leafmap2912_fill', wrong_ordinal)
    m = VM(basis.parse(ordinal), **witness)
    p = m.call('leafmap2912_build', [1, 1, 2])
    actual = m.call('leafmap2912_decode', [1, p, 2, 64])
    need(p and actual == 33 and actual != 2, 'ordinal mutant is detected by permuted output offset')
    semantic.append(dict(name='ordinal-instead-of-output-offset', expected=2, actual=actual, rejected=True))
    clipped = replace_function(basis, source, 'leafmap2912_decode', lambda body: mutate_line(body,
        lambda x: 'compare.le(offset,' in x,
        lambda x: re.sub(r'compare.le\(offset,\w+\)', 'compare.lt(offset,elements)', x)))
    m = VM(basis.parse(clipped), **witness)
    p = m.call('leafmap2912_build', [1, 1, 2])
    actual = m.call('leafmap2912_decode', [1, p, 65, 64])
    need(p and actual == 0, 'physical count-clipping mutant loses existing key65')
    semantic.append(dict(name='clip-physical-key-to-logical-count', expected=64, actual=actual, rejected=True))
    aliased = replace_function(basis, source, 'leafmap2912_build', lambda body: mutate_line(body,
        lambda x: '"function":"leafmap2912_previous_geometry"' in x,
        lambda x: re.sub(r'call\([^)]*\) \{"function":"leafmap2912_previous_geometry"\}',
                        'const() {"value":1}', x)))
    m = VM(basis.parse(aliased), **dict(witness, output_strides=(1, 1, 2, 4, 8, 47)))
    p = m.call('leafmap2912_build', [1, 1, 2])
    need(p != 0, 'legacy pure injectivity mutant wrongly admits overlapping output with exact span')
    semantic.append(dict(name='omit-output-injectivity', expected=0, actual=p, rejected=True))
    unrestored = replace_function(basis, source, 'leafmap2912_discard', lambda body: mutate_line(body,
        lambda x: '"function":"putw"' in x,
        lambda x: re.sub(r'call\([^)]*\) \{"function":"putw"\}', 'const() {"value":1}', x)))
    m = VM(basis.parse(unrestored), **witness)
    need(m.call('leafmap2912_geometry', [1, 1]) == 1 and m.memory[80] == 42 and not m.live,
         'state80 mutant still frees Hold but fails to restore prior state80')
    semantic.append(dict(name='free-without-restoring-prior-state80', expected=17, actual=m.memory[80], rejected=True))
    for row, text in zip(semantic, (ordinal, clipped, aliased, unrestored)):
        path = output / (row['name'] + '-mutant.hepta')
        path.write_text(text)
        row['complete_mutant_hia'] = pin(text.encode('ascii'))
    report = dict(schema='heptatorch.general-rank.actual-emitted-integer-source-controls.v1',
        status='PASS_ALL_COMPLETE_EMITTED_INTEGER_PATHS_AND_EXPLICIT_SYNTHETIC_CONTRACTS',
        selected_original_HIA=pin(raw), full_aggregate=origins['aggregate'], original_functions=len(functions),
        cases=rows, case_count=len(rows), source_refusals=refusal_rows, complete_header_refusals=header_controls,
        semantic_negative_controls=semantic, elapsed_seconds=time.monotonic() - started,
        explicit_synthetic_helpers=sorted(EXTERNAL),
        complete_selected_HIA_bodies_interpreted=True, arithmetic_control_flow_interpreter_unchanged=True,
        actual_native_HIA_executed=False, actual_Torch_executed=False, real_Owner_verified=False,
        real_host_transaction_or_allocator_atomicity_verified=False,
        arbitrary_private_plan_corruption_verified=False, full_maximum_count_HIA_interpreted=False,
        original880_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    need((HERE / 'selected-original-hia.hepta').read_bytes() == raw, 'entire emitted HIA remains unchanged')
    write_json(output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'case_count', 'original_functions', 'elapsed_seconds')}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
