"""Execute the complete original and repaired marker bodies over explicit descriptor fixtures.

The preceding dview marker and descriptor-address helpers are declared model boundaries.
This is not execution of the native allocator, Saved engine, or a compiled runtime.
"""
import itertools
import json
import re

MASK = (1 << 64) - 1
OLD_GRAPHS = {44, 66, 70, 69, 62, 71, 72, 73, 74, 75, 76, 79}
UNCHANGED = {
    'ensure_backward_work': '6bc14c91e736f304bb671d8c491e5901a559df45671f1897574ebb1fd0b842b9',
    'incoming_reserve_preserve_storage': 'f9018f7560ff7d047e55f800d7926fed1e87910384b03a1415fce7d00c431436',
    'incoming_construct': 'd146f7ed934c8ba40e7c3b5c392e9522a10fc885b83eb23a4a20f85f2836e77a',
    'dview_trim_preserve': '6e29eddb18e7bf965118415176c0ba5252a80fd395805beef62ba1dcce9a4573',
}


def need(v, message):
    if not v:
        raise ValueError(message)


def parse(body):
    text = body.decode('ascii')
    header = re.fullmatch(r'fn \w+\((.*?)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)', text.splitlines()[0])
    need(header is not None, 'complete actual marker header')
    blocks = {}
    for m in re.finditer(r'^block (\w+)\((.*?)\)\n(.*?)(?=^block |^end$)', text, re.M | re.S):
        need(m[1] not in blocks, 'unique actual block')
        blocks[m[1]] = ([x.split(':')[0] for x in m[2].split(',')] if m[2] else [], m[3].splitlines())
    need(header[2] in blocks, 'actual entry present')
    return header[2], blocks


def execute(parsed, graph, fixture, initial_marker=0):
    delegated, active, marked, nonempty, has_parent, parent_active, parent_marked, parent_nonempty = fixture
    mark = 7
    memory = {
        1024 + 40: 0, 1024 + 304: parent_active, 1024 + 168: mark if parent_marked else mark + 1,
        1024 + 8: 6 if parent_nonempty else 0, 1024 + 544: initial_marker,
        1024 + 552: 0, 1024 + 560: 0, 1024 + 568: 0,
        2048 + 40: graph, 2048 + 304: active, 2048 + 168: mark if marked else mark + 1,
        2048 + 8: 6 if nonempty else 0,
    }
    original = dict(memory)
    entry, blocks = parsed
    label, arguments = entry, [0, 2, mark]
    trace, writes, status = [], [], 0
    steps = 0
    while True:
        names, lines = blocks[label]
        need(len(names) == len(arguments), 'complete executed block arity')
        scope = dict(zip(names, arguments))
        advanced = False
        for line in lines:
            steps += 1
            need(steps < 1000, 'bounded actual marker fixture')
            m = re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\((.*?)\)(?: (\{.*\}))?', line)
            if m:
                name, kind, op, operands, attrs = m.groups()
                vals = [] if not operands else [scope[x] for x in operands.split(',')]
                need(name not in scope, 'actual local SSA uniqueness')
                if op == 'const':
                    value = json.loads(attrs)['value']
                elif op == 'compare.eq':
                    value = vals[0] == vals[1]
                elif op == 'compare.ne':
                    value = vals[0] != vals[1]
                elif op == 'compare.le':
                    value = vals[0] <= vals[1]
                elif op == 'bool.or':
                    value = bool(vals[0] or vals[1])
                elif op == 'int.add.wrap':
                    value = (vals[0] + vals[1]) & MASK
                elif op == 'call':
                    function = json.loads(attrs)['function']
                    trace.append([function, list(vals)])
                    if function == 'dview_previous_mark_preserve_targets':
                        need(vals == [0, 2, mark], 'unchanged preceding marker arguments')
                        value = delegated
                    elif function == 'dptr':
                        need(vals[0] == 0 and vals[1] in (1, 2), 'modeled live descriptor address')
                        value = vals[1] * 1024
                    elif function == 'getw':
                        need(vals[0] == 0 and vals[1] in memory, 'only declared descriptor field read')
                        value = memory[vals[1]]
                    elif function == 'putw':
                        need(vals[0] == 0 and vals[1] in memory, 'only existing descriptor field write')
                        memory[vals[1]] = vals[2]
                        writes.append([vals[1], vals[2]])
                        value = 1
                    elif function == 'gradient_parent_at':
                        need(vals == [0, 2, 0], 'unchanged first gradient-parent lookup')
                        value = 1 if has_parent else 0
                    elif function == 'terror':
                        need(vals[0] == 0, 'same model owner')
                        status = vals[1]
                        value = 0
                    else:
                        raise ValueError('unknown modeled call: ' + function)
                else:
                    raise ValueError('unknown actual instruction: ' + op)
                need(kind in ('u64', 'bool') and (kind != 'bool' or type(value) is bool), 'actual result type')
                scope[name] = value
                continue
            if line.startswith('  branch '):
                m = re.fullmatch(r'  branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)', line)
                need(m is not None and type(scope[m[1]]) is bool, 'actual typed branch')
                label, operands = (m[2], m[3]) if scope[m[1]] else (m[4], m[5])
            elif line.startswith('  jump '):
                m = re.fullmatch(r'  jump (\w+)\((.*?)\)', line)
                need(m is not None, 'actual jump')
                label, operands = m[1], m[2]
            elif line.startswith('  ret('):
                result = scope[line[6:-1]]
                changed = {key: value for key, value in memory.items() if value != original[key]}
                return dict(result=result, status=status, writes=writes, changed=changed, calls=trace)
            else:
                raise ValueError('unparsed complete marker instruction: ' + line)
            arguments = [] if not operands else [scope[x] for x in operands.split(',')]
            advanced = True
            break
        need(advanced, 'every executed block terminates')


def check(p, candidate, compact=False):
    parent = p.recover_parent(candidate) if p.sha(candidate) == p.contract()['source_sha256'] else None
    if parent is None:
        # Mutated models still use the independently fixed complete original marker.
        original_body = p.read(p.HERE / 'before' / (p.TARGET + '.hepta'),
                               p.contract()['local_inputs']['before/' + p.TARGET + '.hepta'])
    else:
        original_body = p.bodies(parent)[p.TARGET]
    original = parse(original_body)
    rows = p.bodies(candidate)
    repaired = parse(rows[p.TARGET])
    for name, digest in UNCHANGED.items():
        p.need(p.sha(rows[name]) == digest, 'entire allocator/constructor refusal body unchanged: ' + name)
    graphs = list(range(96)) + [MASK] if not compact else [0, 3, 4, 44, 66, 76, 79, 80, 81, 82, 83, MASK]
    fixtures = list(itertools.product((0, 1), repeat=8))
    cases = added = identical = refusals = 0
    for graph in graphs:
        for fixture in fixtures:
            old = execute(original, graph, fixture)
            actual = execute(repaired, graph, fixture)
            if graph != 82:
                p.need(actual == old, 'every pre-existing graph and complete trace remains unchanged')
                identical += 1
            else:
                expected = execute(original, 79, fixture)
                p.need(actual == expected, 'graph82 uses the entire existing preserve path and all guards')
                delegated, active, marked, nonempty, has_parent, pa, pm, pn = fixture
                enters = bool(delegated and active and marked and nonempty and has_parent)
                should_refuse = enters and not (pa and pm)
                should_mark = enters and pa and pm and pn
                p.need(actual['status'] == (9 if should_refuse else 0)
                       and actual['result'] == (0 if not delegated or should_refuse else 1)
                       and actual['writes'] == ([[1568, 1]] if should_mark else []),
                       'exact active/mark/nonempty/parent admission and preserve544 write')
                p.need(old['writes'] == [] and old['status'] == 0,
                       'frozen parent omits graph82 allocation marking')
                added += int(should_mark)
                refusals += int(should_refuse)
            cases += 1
    # Real first-failure admission geometry: one six-element graph82 first edge.
    fixture = (1, 1, 1, 1, 1, 1, 1, 1)
    old = execute(original, 82, fixture)
    actual = execute(repaired, 82, fixture)
    p.need(old['writes'] == [] and actual['writes'] == [[1568, 1]],
           'old missing marker and repaired first-parent reserve request')
    for existing in (1, 0x100000):
        p.need(execute(repaired, 82, fixture, existing) == execute(original, 79, fixture, existing),
               'existing descriptor marker follows unchanged established path')
    return dict(
        status='PASS_COMPLETE_MARKER_HIA_MODEL_ONLY',
        complete_body_cases=cases, unchanged_existing_graph_cases=identical,
        graph82_mark_cases=added, graph82_error9_cases=refusals,
        original_graphs_preserved=sorted(OLD_GRAPHS),
        full_changed_function_body_interpreted=True,
        unchanged_allocator_and_refusal_body_sha256=UNCHANGED,
        model_boundaries=['preceding dview marker result',
                          'declared descriptor memory and gradient parent lookup'],
        native_allocator_executed=False, native_runtime_executed=False,
        intermediate_trial_state_claimed=False, numerical_qualification_transferred=False)
