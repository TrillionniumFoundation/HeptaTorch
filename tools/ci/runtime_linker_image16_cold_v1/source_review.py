"""Independent complete nine-constant inverse and bounded HIA guard review.

This module executes integer guard instructions only. It never invokes an ELF,
reads a link request header, interprets object parsing, or evaluates tensor math.
"""
import hashlib
import json
import re

ORIGINAL = 'b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9'
CANDIDATE = 'e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900'
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
EDITS = (
    ('f0', 'v5', 16777216, 33554432),
    ('f0', 'v29', 8388608, 33554432),
    ('f0', 'v174', 8388608, 16777216),
    ('f0', 'v192', 8388608, 16777216),
    ('f0', 'v522', 3145728, 16777216),
    ('f0', 'v523', 8388608, 16777216),
    ('f1', 'v938', 8388608, 16777216),
    ('f5', 'v555', 3145728, 16777216),
    ('f5', 'v596', 3145728, 16777216),
)
REGIONS = (
    ('header', 0, 256), ('objects', 4096, 64 * 80),
    ('sections', 16384, 4096 * 48), ('symbols', 262144, 32768 * 32),
    ('globals', 1310720, 8192 * 32), ('patches', 1572864, 32768 * 24),
    ('module_contract_pointer', 12582912, 32768 * 8),
    ('module_provider', 12845056, 32768 * 8),
    ('module_edges', 13107200, 64 * 64),
    ('module_processed', 13111296, 64 * 8),
    ('module_metadata', 13111808, 64 * 8),
    ('stack_metadata', 13112320, 64 * 8),
    ('stack_function_cost', 13112832, 64 * 256 * 8),
    ('stack_object_processed', 13243904, 64 * 8),
    ('stack_function_color', 13244416, 256 * 8),
    ('stack_DFS_rows', 13246464, 256 * 24),
    ('machine_call_bitmap', 13252608, 256 * 32),
    ('instruction_bitmap', 13260800, (1 << 20) // 8),
    ('local_function_ordinals', 13391872, 256 * 8),
    ('machine_context', 13393920, 96),
)


def need(ok, message):
    if not ok:
        raise ValueError('independent runtime source review: ' + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode('ascii'): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb'^fn ', raw, re.M)) == 44,
         'all unique 44 original functions')
    return result


def once(raw, old, new):
    need(raw.count(old) == 1, 'one complete literal fragment')
    return raw.replace(old, new, 1)


def instruction(variable, value):
    return ('  ' + variable + ':u64 = const() {"value":' + str(value) + '}\n').encode('ascii')


def capacity_prefix(body, request_bytes, workspace_bytes):
    body = body.decode('ascii')
    signature = re.match(r'^fn f0\([^\n]*\) -> \(u32\) effects\([^\n]*\) entry\((\w+)\)\n', body)
    need(signature is not None, 'original complete f0 signature')
    matches = list(re.finditer(r'^block (\w+)\(([^\n]*)\)\n', body, re.M))
    blocks = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body) - 4
        params = [x.split(':')[0] for x in match[2].split(',')] if match[2] else []
        need(match[1] not in blocks and len(set(params)) == len(params), 'unique block and parameters')
        blocks[match[1]] = (params, [x for x in body[match.end():end].splitlines() if x])
    block, incoming, steps, path = signature[1], [('input', request_bytes), ('output', 33554432),
                                                ('workspace', workspace_bytes)], 0, []
    while True:
        need(block in blocks, 'complete actual block target')
        params, lines = blocks[block]
        need(len(params) == len(incoming), 'whole block arity')
        env, terminal = dict(zip(params, incoming)), False
        path.append(block)

        def values(text):
            keys = text.split(',') if text else []
            need(all(k in env for k in keys), 'defined SSA inputs')
            return [env[k] for k in keys]

        for index, line in enumerate(lines):
            steps += 1
            need(steps <= 128, 'complete bounded prefix')
            ret = re.fullmatch(r'  ret\((\w+)\)', line)
            if ret:
                need(index == len(lines) - 1 and ret[1] in env and type(env[ret[1]]) is int,
                     'one integer return terminator')
                return dict(result=env[ret[1]], blocks=path, steps=steps)
            jump = re.fullmatch(r'  jump (\w+)\(([^)]*)\)', line)
            branch = re.fullmatch(r'  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)', line)
            if jump or branch:
                need(index == len(lines) - 1, 'one branch terminator')
                if jump:
                    block, incoming = jump[1], values(jump[2])
                else:
                    need(branch[1] in env and type(env[branch[1]]) is bool, 'boolean branch')
                    offset = 2 if env[branch[1]] else 4
                    block, incoming = branch[offset], values(branch[offset + 1])
                terminal = True
                break
            match = re.fullmatch(r'  (\w+):(\w+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
            need(match is not None and match[1] not in env, 'whole new SSA instruction')
            target, kind, operation = match[1], match[2], match[3]
            args, attributes = values(match[4]), json.loads(match[5]) if match[5] else {}
            if operation == 'buffer.len':
                need(kind == 'usize' and len(args) == 1 and isinstance(args[0], tuple)
                     and args[0][0] in ('input', 'output', 'workspace'), 'synthetic complete buffer length')
                value = args[0][1]
            elif operation == 'const':
                need(not args and set(attributes) == {'value'} and type(attributes['value']) is int
                     and 0 <= attributes['value'] < 1 << 64, 'complete unsigned constant')
                value = attributes['value']
            elif operation == 'int.cast':
                need(len(args) == 1 and type(args[0]) is int and attributes == {'mode': 'wrap'}
                     and kind in ('u32', 'u64', 'usize'), 'explicit integer cast')
                value = args[0] & ((1 << (32 if kind == 'u32' else 64)) - 1)
            elif operation in ('compare.lt', 'compare.gt', 'compare.eq', 'compare.ne'):
                need(kind == 'bool' and len(args) == 2 and all(type(x) is int for x in args)
                     and not attributes, 'pure integer comparison')
                value = {'compare.lt': args[0] < args[1], 'compare.gt': args[0] > args[1],
                         'compare.eq': args[0] == args[1], 'compare.ne': args[0] != args[1]}[operation]
            elif operation in ('bool.and', 'bool.or'):
                need(kind == 'bool' and len(args) == 2 and all(type(x) is bool for x in args)
                     and not attributes, 'pure boolean combination')
                value = (args[0] and args[1]) if operation == 'bool.and' else (args[0] or args[1])
            elif operation in ('int.add.wrap', 'int.sub.wrap'):
                need(kind == 'u64' and len(args) == 2 and all(type(x) is int for x in args)
                     and not attributes, 'explicit unsigned wrapping operation')
                value = (args[0] + args[1] if operation == 'int.add.wrap' else args[0] - args[1]) & ((1 << 64) - 1)
            elif operation == 'call':
                need(attributes == {'function': 'f12'} and args == [('input', request_bytes), 0, 8],
                     'stop before the actual first header read; no call is interpreted')
                return dict(result='reached_original_header_validation', blocks=path, steps=steps,
                            stopped_before_header_read=True)
            else:
                raise ValueError('unadmitted guard instruction: ' + operation)
            env[target] = value
        need(terminal, 'complete original block terminator')


def verify(original, candidate):
    need(identity(original) == dict(bytes=284507, sha256=ORIGINAL), 'entire original source pin')
    need(identity(candidate) == dict(bytes=284515, sha256=CANDIDATE), 'entire candidate source pin')
    before, after = functions(original), functions(candidate)
    need(list(before) == list(after), 'complete original function order')
    expected_functions = dict(before)
    for name, variable, old, new in EDITS:
        expected_functions[name] = once(expected_functions[name], instruction(variable, old), instruction(variable, new))
    need(expected_functions == after, 'every complete function equals exactly its independent derivation')
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ['f0', 'f1', 'f5'], 'only the three capacity functions differ')
    forward = original
    for name in changed:
        forward = once(forward, before[name], after[name])
    need(forward == candidate, 'complete candidate byte reconstruction')
    inverse_functions = dict(after)
    for name, variable, old, new in reversed(EDITS):
        inverse_functions[name] = once(inverse_functions[name], instruction(variable, new), instruction(variable, old))
    need(inverse_functions == before, 'every full original body recovered')
    inverse = candidate
    for name in changed:
        inverse = once(inverse, after[name], inverse_functions[name])
    need(inverse == original and FUNCTION.sub(b'', candidate) == FUNCTION.sub(b'', original),
         'full original inverse including nonfunction bytes')
    need(before['f6'] == after['f6'], 'entire application startup and ABI unchanged')
    witnesses = []
    for name, body, minimum, maximum in [('original', before['f0'], 16777216, 8388608),
                                       ('candidate', after['f0'], 33554432, 33554432)]:
        for workspace in [16777215, 16777216, 33554431, 33554432, 33554433]:
            for request in [0, 31, 32, 8388608, 8388609, 13605413, 33554432, 33554433]:
                actual = capacity_prefix(body, request, workspace)
                expected = (4294967294 if workspace < minimum else 4294967295
                            if request < 32 or request > maximum else 'reached_original_header_validation')
                need(actual['result'] == expected, 'actual HIA capacity guard boundary')
                witnesses.append(dict(profile=name, workspace_bytes=workspace, request_bytes=request, **actual))
    regions = [dict(name=name, begin=begin, bytes=size, end=begin + size) for name, begin, size in REGIONS]
    need(len(regions) == 20 and regions[-1]['end'] == 13394016, 'complete reviewed metadata high bound')
    need(all(a['end'] <= b['begin'] for a, b in zip(regions, regions[1:])), 'metadata regions disjoint')
    need(all(row['end'] <= 1 << 24 for row in regions), 'all reviewed metadata below relocation bitmap')
    bitmap = []
    for image in [8, 16, (1 << 23) - 1, 1 << 23, (1 << 23) + 1, (1 << 24) - 1, 1 << 24]:
        for width in [4, 8]:
            for offset in [0, image - width]:
                last = (1 << 24) + offset + width - 1
                need(0 <= offset and offset + width <= image <= 1 << 24
                     and (1 << 24) <= last < 1 << 25, 'bounded original relocation width and bitmap endpoint')
                bitmap.append(dict(image_bytes=image, width=width, patch_offset=offset, last_bitmap_byte=last))
    return dict(schema='heptatorch.runtime-image16.independent-source-review.v1',
        status='PASS_COMPLETE_NINE_CONSTANT_INVERSE_AND_BOUNDED_ACTUAL_HIA_CAPACITY_PREFIX_ONLY',
        original=identity(original), candidate=identity(candidate), functions=44,
        changed_functions=changed, unchanged_functions=41, complete_candidate_reconstruction=True,
        complete_original_source_inverse=True, complete_nonfunction_bytes_unchanged=True,
        functions_before_after=[dict(name=name, original=identity(body), candidate=identity(after[name]),
                                    unchanged=body == after[name]) for name, body in before.items()],
        changes=[dict(function=name, variable=variable, original=old, replacement=new)
                 for name, variable, old, new in EDITS], application_startup_f6=identity(before['f6']),
        capacity_prefix_witnesses=witnesses, capacity_prefix_witness_count=len(witnesses),
        metadata_regions=regions, metadata_region_origins='independent full authoring-source review; not a whole-source address proof',
        relocation_bitmap_interval=[1 << 24, 1 << 25], bitmap_arithmetic_witnesses=bitmap,
        bounded_synthetic_lengths_only=True, no_header_or_object_parser_execution=True,
        native_execution=False, Torch_execution=False, runtime_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
