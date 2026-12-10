#!/usr/bin/env python3
"""Execute unchanged CELU HIA through the frozen integer interpreter, never libm."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
AUDIT = BASE / 'activation-gap-audit-v1'
DRAFT = BASE / 'celu-native-draft-v1/source-v2'
SOURCE = DRAFT / 'model-aggregate.hepta'
SOURCE_SHA = '0791bee67ff0704d17132c57454c9c79afc89620e72dcf3ea79270546f438b2a'
PARENT = BASE / 'integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta'
PARENT_SHA = 'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214'
INTERPRETER = BASE / 'nan-to-num-source-model-recovered-v2/phase_model.py'
INTERPRETER_SHA = '6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9'
REACHABLE_SHA = 'f34c263ec9baf33c0d9ca92e6c3820cdf4cfb4e4da3a908a45c43dcd19ce9b4a'
STUDIES = (
    ('original1360', 'celu-reference-execution-v1', 1360,
     '369b2f26102f7f19659296fcfe78bb459d7631e1d74b66821e97e27c88095782',
     'f3b5ea6eb27f9c8f75b0662f73eadd25d43cd02a8c09fb6b5c74928174cec96b',
     '03abdbd1ac5b81e38374b754398a2d5be7aeddec23c7b1c03111d5d0c2e5809f'),
    ('scalar_empty128', 'celu-empty-reference-execution-v1', 128,
     '574987ef9cbf9a6a7616269b37a00159e2a31c348ecd1276ce49646a8d64c713',
     'c51786e8899607939f8d9fd1a08a1f21ca3be109500d2fbd5ced9376175fb714',
     '075d5d047239c96422da7915baf6537b24e872c118aa4e04682c16579106ccea'),
    ('reciprocal112', 'celu-reciprocal-reference-execution-v1', 112,
     '06fdb65d540bc35497edfaacbee15d9971b341606a216d2fd56e51c4d21993ed',
     '39f653d2d42291ec8c5fbbdb054f50359f5b57002d3692b3d78b33bea796a5db',
     'a0f34b6c53fe5a23cebc992f84a0da96377c3f2b0b7e1c5ab15c4029ec375b7d'),
)
PRIMITIVES = {'dptr', 'getw', 'putw'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1, str(path)
    raw = path.read_bytes()
    after = path.lstat()
    assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == (
        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns), str(path)
    if expected is not None:
        assert sha(raw) == expected, (str(path), sha(raw), expected)
    return raw


def product(values):
    result = 1
    for value in values:
        result *= value
    return result


def cstrides(shape):
    strides = [0] * len(shape)
    value = 1
    for axis in reversed(range(len(shape))):
        strides[axis] = value
        value *= max(shape[axis], 1)
    return strides


def physical_index(index, shape, strides, offset):
    position = offset
    for axis in reversed(range(len(shape))):
        assert shape[axis] > 0
        position += (index % shape[axis]) * strides[axis]
        index //= shape[axis]
    assert index == 0
    return position


def reference_inventory():
    inventory = {}
    for _, directory, _, _, _, _ in STUDIES:
        root = AUDIT / directory
        for path in sorted(root.rglob('*')):
            if path.is_dir():
                assert not path.is_symlink()
                continue
            raw = read(path)
            inventory[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
        manifest = json.loads(read(root / 'source-input-manifest.json'))
        for original, item in manifest.items():
            rel = PurePosixPath(item['snapshot'])
            assert not rel.is_absolute() and '..' not in rel.parts
            captured = read(root / str(rel), item['sha256'])
            assert len(captured) == item['bytes']
            actual = read(original, item['sha256'])
            assert actual == captured
            inventory[original] = dict(bytes=len(actual), sha256=sha(actual), mode=stat.S_IMODE(Path(original).stat().st_mode))
    for path in (SOURCE, PARENT, INTERPRETER, BASE / 'celu-native-model-v2-reachable.json', Path(__file__)):
        raw = read(path)
        inventory[str(path)] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
    return inventory


def main(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    assert Path.cwd() == ROOT
    read(__file__, args.expected_checker_sha256)
    output = BASE / 'celu-native-model-v2'
    output.mkdir(exist_ok=False)
    (output / 'executed-checker.py').write_bytes(read(__file__))
    start = time.monotonic()
    try:
        raw = read(SOURCE, SOURCE_SHA)
        parent = read(PARENT, PARENT_SHA)
        all_bodies = {m[1]: m[0] for m in re.finditer(r'^fn (\w+)\(.*?^end\n', raw.decode(), re.M | re.S)}
        parent_bodies = {m[1]: m[0] for m in re.finditer(r'^fn (\w+)\(.*?^end\n', parent.decode(), re.M | re.S)}
        assert len(all_bodies) == 1093 and len(parent_bodies) == 1083
        assert all(all_bodies[name] == body for name, body in parent_bodies.items())
        assert len(set(all_bodies) - set(parent_bodies)) == 10
        reachable_raw = read(BASE / 'celu-native-model-v2-reachable.json', REACHABLE_SHA)
        reachable = json.loads(reachable_raw)
        bodies = {}

        def include(name):
            if name in PRIMITIVES or name in bodies:
                return
            body = all_bodies[name]
            bodies[name] = body
            for callee in re.findall(r'"function":"(\w+)"', body):
                include(callee)

        for root in reachable['roots']:
            include(root)
        assert len(bodies) == 65 and set(bodies) == set(reachable['functions'])
        for name, body in bodies.items():
            assert sha(body.encode()) == reachable['functions'][name]['sha256']
            assert len(body.encode()) == reachable['functions'][name]['bytes']
        callees = {name: set(re.findall(r'"function":"(\w+)"', body)) for name, body in bodies.items()}
        pure = set(bodies)
        while True:
            previous = pure.copy()
            pure = {name for name in pure if callees[name] <= pure}
            if pure == previous:
                break
        assert all(not callees[name] & PRIMITIVES for name in pure)
        # The only additional tensor-entry execution is the actual alpha +/-0 path.
        bodies['native_f32_celu'] = all_bodies['native_f32_celu']
        functions = {}
        for name, body in bodies.items():
            entry = re.search(r'entry\((\w+)\)', body)[1]
            blocks = {}
            for match in re.finditer(r'^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)', body, re.M | re.S):
                blocks[match[1]] = ([v.split(':')[0] for v in match[2].split(',')] if match[2] else [],
                    [line.strip() for line in match[3].splitlines() if line.strip()])
            functions[name] = (entry, blocks)
        interpreter = read(INTERPRETER, INTERPRETER_SHA)
        parsed = ast.parse(interpreter)
        node = next(item for item in parsed.body if isinstance(item, ast.FunctionDef) and item.name == 'run')
        original_run_source = ast.get_source_segment(interpreter.decode(), node)
        namespace = dict(re=re, json=json, MASK=(1 << 64) - 1, FUNCTIONS=functions)
        exec(compile(ast.Module(body=[node], type_ignores=[]), 'frozen-phase_model.py:run', 'exec'), namespace)
        original_run = namespace['run']
        cache = {}
        executed = Counter()
        hits = Counter()
        primitive_calls = Counter()

        def run(name, values, memory):
            assert isinstance(values, (tuple, list))
            values = tuple(values)
            if name in PRIMITIVES:
                primitive_calls[name] += 1
            if name == 'dptr':
                return memory['pointers'][values[1]]
            if name == 'putw':
                assert values[1] in memory, ('write outside initialized Owner fixture', values)
                memory[values[1]] = values[2]
                return 1
            if name in pure:
                key = name, values
                if key in cache:
                    hits[name] += 1
                    return cache[key]
                executed[name] += 1
                value = original_run(name, values, memory)
                cache[key] = value
                return value
            assert name in functions or name == 'getw', ('unmodelled call; no arithmetic primitive replacement', name)
            executed[name] += 1
            return original_run(name, values, memory)

        namespace['run'] = run
        dump(output / 'interpreter-admission.json', dict(source_sha256=SOURCE_SHA, functions=1093,
            unchanged_parent_functions=1083, new_functions=10, reachable_functions=65,
            complete_body_sha256={name: sha(body.encode()) for name, body in sorted(bodies.items())},
            interpreter_sha256=INTERPRETER_SHA, run_function_source_sha256=sha(original_run_source.encode()),
            original_run_AST_compiled_without_modification=True,
            pure_memoized_functions=sorted(pure),
            complete_transitive_call_graph={name: sorted(items) for name, items in sorted(callees.items())},
            only_memory_primitives=sorted(PRIMITIVES), host_float_or_libm_replacements=False,
            additional_tensor_entry_scope='native_f32_celu alpha +/-0 entry and terror path only'))
        before = reference_inventory()
        dump(output / 'all-source-reference-provenance-before.json', before)
        failures = []
        diagnostics = []
        counters = Counter()
        phase_counts = Counter()
        study_reports = []

        def descriptors(spec):
            shape = spec['shape']
            rank = len(shape)
            xp, yp, destination = 8192, 16384, 32768
            memory = {0: 0, 'pointers': {1: xp, 2: yp}}
            for pointer in (xp, yp):
                memory.update({pointer + offset: 0 for offset in range(0, 672, 8)})
                memory[pointer] = rank
                memory[pointer + 8] = product(shape)
                memory[pointer + 32] = 1
            memory[yp + 48] = 1
            canonical = cstrides(shape)
            for axis in range(4):
                size = shape[axis] if axis < rank else 1
                xs = spec['strides'][axis] if axis < rank else 1
                gs = spec['seed_strides'][axis] if axis < rank else 1
                cs = canonical[axis] if axis < rank else 1
                memory[xp + 96 + axis * 8] = memory[yp + 96 + axis * 8] = size
                memory[xp + 128 + axis * 8] = xs
                memory[yp + 128 + axis * 8] = cs
                memory[yp + 496 + axis * 8] = gs
                memory[destination + axis * 8] = cs
            return memory, xp, yp, destination

        for label, directory, count, report_sha, cases_sha, observations_sha in STUDIES:
            study_start = time.monotonic()
            refroot = AUDIT / directory
            report = json.loads(read(refroot / 'report.json', report_sha))
            cases = json.loads(read(refroot / 'cases.json', cases_sha))
            references = json.loads(read(refroot / 'observations.json', observations_sha))
            assert report['cases'] == len(cases) == len(references) == count
            assert report['cases_sha256'] == cases_sha and report['observations_sha256'] == observations_sha
            assert report['native_executed'] is False and report['numerical_native_qualification'] is False
            custody = report['oracle_custody']
            assert custody['installed_before_members'] == custody['installed_after_members'] == 12567
            assert len(custody['original_eleven_checks']) == 11 and all(custody['original_eleven_checks'].values())
            local_counts = Counter()
            failure_start = len(failures)
            results = []
            for index, (spec, observed) in enumerate(zip(cases, references)):
                assert observed['specification'] == spec
                count_words = product(spec['shape'])
                for name, strides, offset, pattern in (
                    ('input', spec['strides'], spec['offset'], spec['input_words']),
                    ('seed', spec['seed_strides'], spec['seed_offset'], spec['seed_words']),
                ):
                    captured = observed[name]
                    assert captured['metadata']['shape'] == spec['shape']
                    assert captured['metadata']['strides'] == strides and captured['metadata']['offset'] == offset
                    assert captured['metadata']['dtype'] == 'torch.float32'
                    assert len(captured['words']) == count_words
                    expected = [pattern[physical_index(i, spec['shape'], strides, offset) % len(pattern)] for i in range(count_words)]
                    assert captured['words'] == expected, (label, index, name, 'complete original raw input provenance')
                expected_phase = observed.get('error', {}).get('phase', 'complete')
                assert expected_phase in ('forward', 'backward', 'complete')
                context = dict(study=label, index=index, alpha_raw64_hex='0x%016x' % spec['alpha_word'],
                    shape=spec['shape'], input_stride=spec['strides'], seed_stride=spec['seed_strides'],
                    input_offset=spec['offset'], seed_offset=spec['seed_offset'], expected_phase=expected_phase)
                result = dict(context, expected=observed)
                case_start_failures = len(failures)

                def compare(kind, actual, expected, word_index=None):
                    local_counts[kind + '_comparisons'] += 1
                    counters[kind + '_comparisons'] += 1
                    if actual != expected:
                        row = dict(context, kind=kind, actual=actual, expected=expected)
                        if word_index is not None:
                            row.update(word_index=word_index,
                                input_word_hex='0x%08x' % observed['input']['words'][word_index],
                                seed_word_hex='0x%08x' % observed['seed']['words'][word_index],
                                actual_hex='0x%08x' % actual, expected_hex='0x%08x' % expected)
                        failures.append(row)

                try:
                    memory, xp, yp, dest = descriptors(spec)
                    alpha_raw = spec['alpha_word']
                    zero_alpha = (alpha_raw & ((1 << 63) - 1)) == 0
                    if zero_alpha:
                        zero_result = run('native_f32_celu', (0, 1, alpha_raw), memory)
                        assert zero_result == 0 and memory[0] == 1
                        result.update(actual_phase='forward', actual_errno=memory[0], zero_entry_return=zero_result)
                        compare('parameter_refusal_phase', 'forward', expected_phase)
                    else:
                        alpha = run('native_hardtanh_bound_convert', (0, alpha_raw), memory)
                        forward_inverse = run('native_celu_forward_inverse', (0, alpha_raw), memory)
                        forward_raw = run('div64', (0x3ff0000000000000, alpha_raw), memory)
                        result.update(alpha_f32_hex='0x%08x' % alpha, forward_inverse_f32_hex='0x%08x' % forward_inverse,
                            actual_forward_reciprocal_raw64_hex='0x%016x' % forward_raw)
                        if forward_raw != observed['forward_reciprocal_raw64']:
                            diagnostics.append(dict(context, kind='forward_reciprocal_raw64',
                                actual_hex='0x%016x' % forward_raw, expected_hex='0x%016x' % observed['forward_reciprocal_raw64']))
                        if memory[0]:
                            assert memory[0] == 1
                            result.update(actual_phase='forward', actual_errno=memory[0])
                            compare('parameter_refusal_phase', 'forward', expected_phase)
                        else:
                            assert run('integer_pointwise_layout', (0, 2, 1, 1), memory) == 1
                            output_layout = [memory[yp + 128 + axis * 8] for axis in range(len(spec['shape']))]
                            forward_phases = [run('native_parameterized_leaky_phase', (0, xp, i, xp + 128, xp + 128), memory) for i in range(count_words)]
                            assert set(forward_phases) <= {0, 1, 2}
                            for phase in forward_phases:
                                phase_counts['forward_%d' % phase] += 1
                            forward_words = [run('native_celu_forward_word', (x, alpha, forward_inverse, phase), memory)
                                for x, phase in zip(observed['input']['words'], forward_phases)]
                            result.update(actual_output_words=forward_words, actual_output_stride=output_layout,
                                forward_phases=forward_phases)
                            if 'output' in observed:
                                compare('forward_layout', output_layout, observed['output']['metadata']['strides'])
                                assert len(forward_words) == len(observed['output']['words'])
                                for position, (actual, expected) in enumerate(zip(forward_words, observed['output']['words'])):
                                    compare('forward_word', actual, expected, position)
                            else:
                                compare('unexpected_forward_acceptance', True, False)
                            assert memory[0] == 0
                            alpha_again = run('native_hardtanh_bound_convert', (0, alpha_raw), memory)
                            backward_inverse = run('native_celu_backward_inverse', (0, alpha_again), memory)
                            alpha_wide = run('widen32', (alpha_again,), memory)
                            backward_raw = run('div64', (0x3ff0000000000000, alpha_wide), memory)
                            result.update(backward_inverse_f32_hex='0x%08x' % backward_inverse,
                                alpha_widened_raw64_hex='0x%016x' % alpha_wide,
                                actual_backward_reciprocal_raw64_hex='0x%016x' % backward_raw)
                            if backward_raw != observed['backward_reciprocal_raw64']:
                                diagnostics.append(dict(context, kind='backward_reciprocal_raw64',
                                    actual_hex='0x%016x' % backward_raw, expected_hex='0x%016x' % observed['backward_reciprocal_raw64']))
                            if memory[0]:
                                assert memory[0] == 1
                                result.update(actual_phase='backward', actual_errno=memory[0])
                                compare('parameter_refusal_phase', 'backward', expected_phase)
                            else:
                                assert run('native_parameterized_elu_incoming_layout', (0, 2, dest), memory) == 1
                                gradient_layout = [memory[dest + axis * 8] for axis in range(len(spec['shape']))]
                                backward_phases = [run('native_parameterized_leaky_phase', (0, yp, i, yp + 496, xp + 128), memory) for i in range(count_words)]
                                assert set(backward_phases) <= {0, 1, 2}
                                for phase in backward_phases:
                                    phase_counts['backward_%d' % phase] += 1
                                gradient_words = [run('native_celu_backward_word', (x, g, alpha_again, backward_inverse, phase), memory)
                                    for x, g, phase in zip(observed['input']['words'], observed['seed']['words'], backward_phases)]
                                result.update(actual_phase='complete', actual_errno=memory[0],
                                    actual_direct_gradient_words=gradient_words, actual_direct_gradient_stride=gradient_layout,
                                    backward_phases=backward_phases)
                                compare('parameter_refusal_phase', 'complete', expected_phase)
                                if 'direct_gradient' in observed:
                                    compare('gradient_layout', gradient_layout, observed['direct_gradient']['metadata']['strides'])
                                    assert len(gradient_words) == len(observed['direct_gradient']['words'])
                                    for position, (actual, expected) in enumerate(zip(gradient_words, observed['direct_gradient']['words'])):
                                        compare('gradient_word', actual, expected, position)
                                else:
                                    compare('unexpected_backward_acceptance', True, False)
                    local_counts['cases'] += 1
                    counters['cases'] += 1
                except BaseException:
                    failure = dict(context, kind='model_exception', traceback=traceback.format_exc())
                    failures.append(failure)
                    result['model_exception'] = failure['traceback']
                    local_counts['model_exception_cases'] += 1
                    counters['model_exception_cases'] += 1
                result['case_all_required_comparisons_pass'] = len(failures) == case_start_failures
                local_counts['passing_cases' if result['case_all_required_comparisons_pass'] else 'failing_cases'] += 1
                results.append(result)
                if (index + 1) % 128 == 0:
                    print(json.dumps(dict(stage='actual-HIA-source-interpretation', study=label, completed=index + 1,
                        total=count, failures=len(failures), seconds=time.monotonic() - start)), flush=True)
            dump(output / (label + '-complete-comparisons.json'), results)
            summary = dict(study=label, counts=dict(local_counts), failures=len(failures) - failure_start,
                seconds=time.monotonic() - study_start,
                complete_comparisons_sha256=sha(read(output / (label + '-complete-comparisons.json'))),
                cases_sha256=cases_sha, observations_sha256=observations_sha, report_sha256=report_sha)
            study_reports.append(summary)
            print(json.dumps(summary, sort_keys=True), flush=True)
        after = reference_inventory()
        dump(output / 'all-source-reference-provenance-after.json', after)
        assert before == after, 'any actual source/reference/provenance change invalidates the run'
        assert 'torch' not in sys.modules
        dump(output / 'all-failures.json', failures)
        dump(output / 'all-reciprocal-raw64-diagnostics.json', diagnostics)
        dump(output / 'memoization-execution.json', dict(only_closed_memory_free_functions_memoized=True,
            cached_entries=len(cache), actual_HIA_evaluations=dict(executed), cache_hits=dict(hits),
            actual_memory_primitive_calls=dict(primitive_calls)))
        final = dict(status='PASS_ACTUAL_CELU_HIA_SOURCE_MODEL_ONLY' if not failures else 'FAIL_ACTUAL_CELU_HIA_SOURCE_MODEL',
            source_sha256=SOURCE_SHA, functions=1093, parent_source_sha256=PARENT_SHA,
            studies=study_reports, total_reference_cases=1600, counters=dict(counters), phase_counts=dict(phase_counts),
            failures=len(failures), failure_kinds=dict(Counter(row['kind'] for row in failures)),
            full_failures_sha256=sha(read(output / 'all-failures.json')),
            reciprocal_raw64_diagnostic_differences=len(diagnostics),
            all_source_reference_provenance_bytes_unchanged_before_after=True,
            checked_source_and_reference_files=len(before), checker_sha256=args.expected_checker_sha256,
            interpreter_sha256=INTERPRETER_SHA, original_interpreter_run_AST_unchanged=True,
            strict_all_F32_word_equality_including_NaN_payload_and_sign=True,
            full_forward_and_direct_gradient_layout_equality=True,
            floating_point_arithmetic='actual original HIA integer arithmetic bodies, no host float/libm substitute',
            memory_primitives=sorted(PRIMITIVES), seconds=time.monotonic() - start,
            native_executed=False, compiler_executed=False, Torch_executed=False,
            full_tensor_allocation_saved_version_owner_and_dispatch_paths_executed=False,
            native_qualification_transferred=False)
        dump(output / 'report.json', final)
        print(json.dumps(final, sort_keys=True), flush=True)
        if failures:
            print(json.dumps(dict(first_failure=failures[0]), sort_keys=True), flush=True)
            return 1
        return 0
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL_MODEL_HARNESS_OR_PROVENANCE', traceback=traceback.format_exc(),
            source_sha256=SOURCE_SHA, native_executed=False, automatic_retry=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-checker-sha256', required=True)
    raise SystemExit(main(parser.parse_args()))
