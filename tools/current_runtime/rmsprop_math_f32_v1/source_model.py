"""Bounded source interpreter for mathematical checks, never a production runtime.

The model executes the authored HIA plus unchanged integer-only F32/F64
arithmetic dependencies from the exact parent. No floating arithmetic call is
replaced with a Python optimizer or a precomputed output. All memory is one
explicit bytearray supplied by the test; no process-memory reads exist here.
"""
import collections
import json
import re

FUNCTION = re.compile(r'^fn (\w+)\([^\n]*\n.*?^end\n', re.M | re.S)
CALL = re.compile(r'"function"\s*:\s*"(\w+)"')
MASK = (1 << 64) - 1
WIDTH = {'u8': 8, 'u16': 16, 'u32': 32, 'u64': 64, 'usize': 64}


def functions(source):
    matches = list(FUNCTION.finditer(source))
    result = {match[1]: match[0] for match in matches}
    if len(result) != len(matches) or len(matches) != len(re.findall(r'^fn ', source, re.M)):
        raise ValueError('unique, whole named HIA functions required')
    return result


def closure(all_functions, roots):
    pending = list(roots)
    selected = {}
    while pending:
        name = pending.pop()
        if name in selected:
            continue
        if name not in all_functions:
            raise ValueError('unresolved direct function: ' + name)
        selected[name] = all_functions[name]
        pending.extend(CALL.findall(selected[name]))
    return selected


class Model:
    def __init__(self, bodies, max_operations=100_000_000):
        self.definitions = {}
        self.calls = collections.Counter()
        self.operations = 0
        self.max_operations = max_operations
        self.memory = bytearray()
        for name, source in bodies.items():
            entry = re.search(r' entry\((\w+)\)', source)[1]
            blocks = {}
            for match in re.finditer(r'^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end\n)', source, re.M | re.S):
                params = [tuple(value.split(':')) for value in match[2].split(',') if value]
                operations = []
                for raw in match[3].splitlines():
                    line = raw.strip()
                    if not line:
                        continue
                    op = re.fullmatch(r'(?:(\w+):(\w+)|(_)) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
                    if op:
                        output, kind, unused, opcode, argstring, attrs = op.groups()
                        operations.append(('operation', output, kind, opcode,
                                           argstring.split(',') if argstring else [],
                                           json.loads(attrs) if attrs else {}))
                    elif line.startswith('ret('):
                        operations.append(('return', line[4:-1]))
                    elif line.startswith(('jump ', 'branch ')):
                        targets = [(m[0], m[1].split(',') if m[1] else [])
                                   for m in re.findall(r'(\w+)\(([^)]*)\)', line)]
                        operations.append(('jump', None, targets) if line.startswith('jump ')
                                          else ('branch', line.split()[1], targets))
                    else:
                        raise ValueError((name, line, 'unsupported source syntax'))
                blocks[match[1]] = (params, operations)
            self.definitions[name] = (entry, blocks)

    def invoke(self, name, args):
        self.calls[name] += 1
        label, blocks = self.definitions[name]
        while True:
            params, operations = blocks[label]
            if len(params) != len(args):
                raise ValueError((name, label, 'block arity'))
            local = {param[0]: value for param, value in zip(params, args)}
            kinds = {param[0]: param[1] for param in params}
            for operation in operations:
                self.operations += 1
                if self.operations > self.max_operations:
                    raise ValueError('bounded source-model instruction budget exceeded')
                if operation[0] == 'return':
                    return local[operation[1]]
                if operation[0] in ('jump', 'branch'):
                    index = 0 if operation[0] == 'jump' or local[operation[1]] else 1
                    label, names = operation[2][index]
                    args = [local[item] for item in names]
                    break
                _, output, kind, opcode, names, attrs = operation
                a = [local[item] for item in names]
                value = self.primitive(opcode, a, attrs, kind, names, kinds)
                if output:
                    local[output] = value
                    kinds[output] = kind
            else:
                raise ValueError((name, label, 'missing terminator'))

    def primitive(self, op, a, attrs, kind, names, kinds):
        if op == 'const':
            return attrs['value']
        if op == 'call':
            return self.invoke(attrs['function'], a)
        if op == 'select':
            return a[1] if a[0] else a[2]
        if op == 'int.cast':
            if attrs != {'mode': 'wrap'}:
                raise ValueError('only explicit integer wrapping casts')
            return a[0] & ((1 << WIDTH[kind]) - 1)
        if op in ('buffer.load', 'buffer.store'):
            if a[0] != 1:
                raise ValueError('only the test-owned bytearray is admitted')
            width = WIDTH[kind if op == 'buffer.load' else kinds[names[2]]] // 8
            offset = a[1]
            if not 0 <= offset <= len(self.memory) - width:
                raise ValueError('source-model bytearray bounds')
            if op == 'buffer.load':
                return int.from_bytes(self.memory[offset:offset + width], 'little')
            self.memory[offset:offset + width] = a[2].to_bytes(width, 'little')
            return None
        if op == 'bit.and': return a[0] & a[1]
        if op == 'bit.or': return a[0] | a[1]
        if op == 'bit.xor': return a[0] ^ a[1]
        if op == 'bool.and': return bool(a[0] and a[1])
        if op == 'bool.or': return bool(a[0] or a[1])
        if op == 'bool.not': return not a[0]
        if op == 'compare.eq': return a[0] == a[1]
        if op == 'compare.ne': return a[0] != a[1]
        if op == 'compare.lt': return a[0] < a[1]
        if op == 'compare.le': return a[0] <= a[1]
        if op == 'compare.gt': return a[0] > a[1]
        if op == 'compare.ge': return a[0] >= a[1]
        if op.startswith('int.'):
            _, operator, mode = op.split('.')
            if operator in ('shl', 'shr') and not 0 <= a[1] < WIDTH[kind]:
                raise ValueError('checked shift range')
            if operator in ('div', 'rem') and a[1] == 0:
                raise ValueError('checked zero divisor')
            if operator == 'add': value = a[0] + a[1]
            elif operator == 'sub': value = a[0] - a[1]
            elif operator == 'mul': value = a[0] * a[1]
            elif operator == 'div': value = a[0] // a[1]
            elif operator == 'rem': value = a[0] % a[1]
            elif operator == 'shl': value = a[0] << a[1]
            elif operator == 'shr': value = a[0] >> a[1]
            else: raise ValueError('unsupported integer opcode: ' + op)
            mask = (1 << WIDTH[kind]) - 1
            if mode == 'checked' and operator not in ('shl', 'shr') and not 0 <= value <= mask:
                raise ValueError('checked arithmetic range')
            return value & mask
        raise ValueError('unsupported primitive: ' + op)
