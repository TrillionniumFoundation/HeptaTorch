#!/usr/bin/env python3
"""Integer-only replay of an existing captured HIA request; no native execution."""
import argparse
import collections
import hashlib
import json
import re
import struct
from pathlib import Path

SOURCE_SHA = '3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b'
OWNER_SHA = '47f16eef35c64b542825540053c574428e91c0a4da6adcf1c6bff79962ddfc96'
LIMIT = 20000000


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def names(raw):
    return [] if not raw else [p.split(':', 1)[0] for p in raw.split(',')]


class Program:
    def __init__(self, raw, expected_count=2934):
        self.raw = raw
        self.functions = {}
        bodies = re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', raw, re.M)
        for match in bodies:
            body = match.group(0).decode('ascii')
            lines = body.splitlines()
            name = match.group(1).decode('ascii')
            header = re.fullmatch(r'fn (\w+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((\w+)\)', lines[0])
            assert header, lines[0]
            blocks = {}
            for line in lines[1:-1]:
                if not line.strip():
                    continue
                if line.startswith('block '):
                    block = re.fullmatch(r'block (\w+)\((.*?)\)', line)
                    assert block, line
                    label = block[1]
                    assert label not in blocks
                    blocks[label] = (names(block[2]), [])
                else:
                    blocks[label][1].append(self.parse(line.strip()))
            self.functions[name] = {'entry': header[5], 'blocks': blocks, 'body': match.group(0)}
        assert len(self.functions) == expected_count, len(self.functions)

    @staticmethod
    def parse(line):
        if line.startswith('branch '):
            m = re.fullmatch(r'branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)', line)
            assert m, line
            return ('branch', m[1], m[2], names(m[3]), m[4], names(m[5]), line)
        if line.startswith('jump '):
            m = re.fullmatch(r'jump (\w+)\((.*?)\)', line)
            assert m, line
            return ('jump', m[1], names(m[2]), line)
        if line.startswith('ret('):
            assert line.endswith(')')
            return ('ret', names(line[4:-1]), line)
        m = re.fullmatch(r'(?:(\w+):([^ ]+)|(_)) = ([A-Za-z0-9_.]+)\((.*?)\)(?: (\{.*\}))?', line)
        assert m, line
        return ('op', m[1] or m[3], m[2], m[4], names(m[5]), json.loads(m[6]) if m[6] else {}, line)


class Machine:
    def __init__(self, program, buffers):
        self.program = program
        self.buffers = {id(v): k for k, v in buffers.items()}
        self.steps = 0
        self.calls = collections.Counter()
        self.blocks = collections.Counter()
        self.trace = []
        self.stack = []
        self.first_terror = None
        self.writes = []
        self.watched = {'entry', 'command', 'u1542_rankn_adview_command', 'u1542_rankn_adview_lookup',
                        'u1542_rankn_adview_refresh', 'u1542_rankn_adview_public_state_valid',
                        'ua2019_u1542_rankn_adview_public_state_valid',
                        'u1542_rankn_adview_descriptor_valid', 'ua2019_u1542_rankn_adview_descriptor_valid',
                        'u1542_rankn_adview_header_valid', 'u1542_rankn_adview_base_valid',
                        'typedclone2711_leaf_valid', 'typed_autograd217_binding_valid',
                        'rankn_wire_geometry_count', 'rankn_previous_public_node', 'terror'}

    def value(self, x):
        if isinstance(x, (bytes, bytearray, memoryview)):
            return {'buffer': self.buffers.get(id(x), 'derived'), 'bytes': len(x)}
        return x

    def call(self, name, arguments):
        function = self.program.functions[name]
        self.calls[name] += 1
        self.stack.append(name)
        if name == 'terror' and self.first_terror is None:
            self.first_terror = {'stack': self.stack.copy(), 'arguments': [self.value(x) for x in arguments],
                                'errno_before': int.from_bytes(arguments[0][:8], 'little'), 'step': self.steps}
        if name in self.watched:
            self.trace.append({'event': 'call', 'function': name, 'arguments': [self.value(x) for x in arguments], 'step': self.steps})
        label = function['entry']
        while True:
            params, instructions = function['blocks'][label]
            assert len(params) == len(arguments), (name, label, params, arguments)
            values = dict(zip(params, arguments))
            self.blocks[(name, label)] += 1
            for instruction in instructions:
                self.steps += 1
                assert self.steps <= LIMIT, 'step limit'
                kind = instruction[0]
                if kind == 'branch':
                    _, test, yes, ya, no, na, line = instruction
                    condition = values[test]
                    assert type(condition) is bool, (line, condition)
                    if name in self.watched:
                        self.trace.append({'event': 'branch', 'function': name, 'block': label, 'line': line,
                                           'condition': condition, 'values': {k: self.value(v) for k, v in values.items()}, 'step': self.steps})
                    label, selected = (yes, ya) if condition else (no, na)
                    arguments = [values[x] for x in selected]
                    break
                if kind == 'jump':
                    label = instruction[1]
                    arguments = [values[x] for x in instruction[2]]
                    break
                if kind == 'ret':
                    results = [values[x] for x in instruction[1]]
                    assert len(results) == 1
                    result = results[0]
                    if name in self.watched:
                        self.trace.append({'event': 'return', 'function': name, 'result': self.value(result), 'step': self.steps})
                    self.stack.pop()
                    return result
                _, dest, typ, op, refs, attributes, line = instruction
                args = [values[x] for x in refs]
                try:
                    result = self.operation(op, args, attributes, typ)
                except Exception as error:
                    if isinstance(error, ExecutionFailure):
                        raise
                    raise ExecutionFailure({'stack': self.stack.copy(), 'block': label, 'line': line,
                                        'arguments': [self.value(x) for x in args]}) from error
                if dest != '_':
                    if typ and (typ.startswith('u') or typ == 'usize'):
                        assert type(result) is int, (name, line, type(result))
                        width = 64 if typ == 'usize' else int(typ[1:])
                        result &= (1 << width) - 1
                    elif typ == 'bool':
                        assert type(result) is bool, (name, line, type(result))
                    values[dest] = result
            else:
                raise AssertionError(('no terminator', name, label))

    def operation(self, op, a, attributes, typ):
        if op == 'const': return attributes['value']
        if op == 'call': return self.call(attributes['function'], a)
        if op == 'select':
            assert type(a[0]) is bool
            return a[1] if a[0] else a[2]
        if op == 'int.cast':
            assert attributes.get('mode') == 'wrap'
            return int(a[0])
        if op == 'int.add.wrap': return a[0] + a[1]
        if op == 'int.sub.wrap': return a[0] - a[1]
        if op == 'int.mul.wrap': return a[0] * a[1]
        if op == 'int.div.checked':
            assert a[1] != 0
            return a[0] // a[1]
        if op == 'int.rem.checked':
            assert a[1] != 0
            return a[0] % a[1]
        if op == 'int.shl.checked':
            assert 0 <= a[1] < 64
            return a[0] << a[1]
        if op == 'int.shr.checked':
            assert 0 <= a[1] < 64
            return a[0] >> a[1]
        if op == 'bit.and': return a[0] & a[1]
        if op == 'bit.or': return a[0] | a[1]
        if op == 'bit.xor': return a[0] ^ a[1]
        if op.startswith('compare.'):
            k = op.split('.')[1]
            return {'eq': lambda: a[0] == a[1], 'ne': lambda: a[0] != a[1],
                    'lt': lambda: a[0] < a[1], 'le': lambda: a[0] <= a[1],
                    'gt': lambda: a[0] > a[1], 'ge': lambda: a[0] >= a[1]}[k]()
        if op.startswith('bool.'):
            assert all(type(x) is bool for x in a)
            if op == 'bool.and': return a[0] and a[1]
            if op == 'bool.or': return a[0] or a[1]
            if op == 'bool.not': return not a[0]
        if op == 'buffer.len': return len(a[0])
        if op == 'buffer.load':
            assert typ == 'u8' and 0 <= a[1] < len(a[0])
            return a[0][a[1]]
        if op == 'buffer.store':
            assert isinstance(a[0], bytearray) and 0 <= a[1] < len(a[0]) and 0 <= a[2] <= 255
            self.writes.append({'buffer': self.buffers.get(id(a[0]), 'derived'), 'offset': a[1],
                                'before': a[0][a[1]], 'after': a[2], 'stack': self.stack.copy()})
            a[0][a[1]] = a[2]
            return None
        if op == 'buffer.fill_range':
            buf, offset, count, value = a
            assert isinstance(buf, bytearray) and 0 <= offset <= len(buf) and 0 <= count <= len(buf) - offset
            assert 0 <= value <= 255
            before = bytes(buf[offset:offset + count])
            after = bytes([value]) * count
            self.writes.append({'buffer': self.buffers.get(id(buf), 'derived'), 'offset': offset,
                                'before_hex': before.hex(), 'after_hex': after.hex(), 'stack': self.stack.copy()})
            buf[offset:offset + count] = after
            return None
        raise NotImplementedError((op, attributes, typ))


class ExecutionFailure(RuntimeError):
    pass


def frames(path, magic):
    raw = path.read_bytes()
    result = []
    cursor = 0
    while cursor < len(raw):
        assert raw[cursor:cursor + 8] == magic
        length = struct.unpack_from('<Q', raw, cursor + 8)[0]
        body = raw[cursor + 16:cursor + 16 + length]
        assert len(body) == length
        result.append(body)
        cursor += 16 + length
    assert cursor == len(raw)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    assert sha(raw) == SOURCE_SHA
    owner = (args.root / 'attempt-v1/last-owner-before-empty.bin').read_bytes()
    assert sha(owner) == OWNER_SHA
    transport = args.root / 'attempt-v1/originals/bound-native/actual/case-0000/transport'
    requests = frames(transport / 'requests.frames.bin', b'HTOWNR01')
    responses = frames(transport / 'responses.frames.bin', b'HTOWNS01')
    assert len(requests) == len(responses) == 7
    request = requests[-1]
    program = Program(raw)
    args.output.mkdir(parents=True, exist_ok=False)
    report = {'schema': 'heptatorch.empty2934.integer-replay.v1', 'source_sha256': sha(raw),
              'owner_sha256': sha(owner), 'request_sha256': sha(request), 'native_executions': 0,
              'torch_executions': 0, 'scope': 'source interpreter replay of captured inputs, not hardware internal trace'}
    for mode in ('lookup', 'entry'):
        state = bytearray(owner)
        output = bytearray(1048576)
        scratch = bytearray(1048576)
        vm = Machine(program, {'request': request, 'state': state, 'output': output, 'scratch': scratch})
        failure = None
        result = None
        try:
            result = vm.call('u1542_rankn_adview_lookup', [state, 4311744513]) if mode == 'lookup' else vm.call('entry', [request, output, state, scratch])
        except Exception as error:
            import traceback
            failure = {'type': type(error).__name__, 'message': str(error), 'traceback': traceback.format_exc()}
        row = {'mode': mode, 'return': result, 'failure': failure, 'steps': vm.steps,
               'errno': int.from_bytes(state[:8], 'little'), 'first_terror': vm.first_terror,
               'calls': dict(sorted(vm.calls.items())), 'trace': vm.trace, 'byte_writes': vm.writes,
               'executed_function_sources': {n: {'bytes': len(program.functions[n]['body']), 'sha256': sha(program.functions[n]['body'])} for n in sorted(vm.calls)},
               'blocks': [{'function': n, 'block': b, 'count': c} for (n, b), c in sorted(vm.blocks.items())],
               'source_owner_unchanged': sha((args.root / 'attempt-v1/last-owner-before-empty.bin').read_bytes()) == OWNER_SHA}
        if mode == 'entry' and failure is None:
            row['response_hex'] = output[:result].hex()
            row['original_response_hex'] = responses[-1].hex()
            row['response_equal'] = bytes(output[:result]) == responses[-1]
        (args.output / (mode + '.json')).write_text(json.dumps(row, sort_keys=True, indent=2) + '\n')
        report[mode] = {k: v for k, v in row.items() if k not in ('trace', 'byte_writes', 'blocks', 'executed_function_sources', 'calls')}
    report['all_source_inputs_unchanged'] = sha(args.source.read_bytes()) == SOURCE_SHA
    report['status'] = 'PASS_CAPTURED_FAILURE_SOURCE_REPLAY' if all(report[m]['failure'] is None for m in ('lookup', 'entry')) and report['entry']['response_equal'] else 'INCOMPLETE_SOURCE_REPLAY'
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
