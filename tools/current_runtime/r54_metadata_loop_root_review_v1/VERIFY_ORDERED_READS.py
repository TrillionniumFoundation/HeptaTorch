"""Independent exact symbolic equivalence of the eight metadata-read regions.

The original g149 block and the two additional loop blocks are interpreted.
Every entry u64 is an arbitrary modular affine variable. Each getw result is
an independent arbitrary u64. getw itself is opaque and may mutate state or
trap; equality of the complete ordered calls proves equality of every prefix.
This is source-region equivalence, not a compiler or native qualification.
"""
import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

MASK = (1 << 64) - 1


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


@dataclass(frozen=True)
class Affine:
    terms: tuple
    constant: int = 0


@dataclass(frozen=True)
class Opaque:
    argument: int
    kind: str


@dataclass(frozen=True)
class Words:
    ordinals: frozenset


@dataclass(frozen=True)
class Zero:
    expression: Words


def wire(value):
    if isinstance(value, Affine):
        return {'modular_affine_u64': list(value.terms), 'constant': value.constant}
    if isinstance(value, Opaque):
        return {'opaque_argument': value.argument, 'kind': value.kind}
    if isinstance(value, Words):
        return {'bitwise_or_of_independent_u64': sorted(value.ordinals)}
    if isinstance(value, Zero):
        return {'equals_zero': wire(value.expression)}
    if isinstance(value, (tuple, list)):
        return [wire(x) for x in value]
    if isinstance(value, dict):
        return {k: wire(v) for k, v in value.items()}
    need(type(value) in (int, bool, str) or value is None, 'unsupported serialized value')
    return value


def affine_add(a, b):
    if type(a) is int and type(b) is int:
        return (a + b) & MASK
    if type(a) is int:
        a, b = b, a
    need(isinstance(a, Affine) and type(b) is int, 'unsupported symbolic arithmetic')
    return Affine(a.terms, (a.constant + b) & MASK)


def or_words(a, b):
    if type(a) is int and type(b) is int:
        return a | b
    if type(a) is int:
        need(a == 0, 'nonzero constant in symbolic OR')
        return b
    if type(b) is int:
        need(b == 0, 'nonzero constant in symbolic OR')
        return a
    need(isinstance(a, Words) and isinstance(b, Words), 'unsupported symbolic OR')
    return Words(a.ordinals | b.ordinals)


BLOCK = re.compile(r'^block (\w+)\(([^\n]*)\)\n', re.M)
ASSIGN = re.compile(r'^  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (\{.*\}))?$')
JUMP = re.compile(r'^  jump (\w+)\(([^()]*)\)$')
BRANCH = re.compile(r'^  branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)$')


def params(text):
    result = []
    for part in text.split(',') if text else []:
        pair = part.split(':')
        need(len(pair) == 2 and pair[0] and pair[1], 'typed block parameter')
        result.append(tuple(pair))
    return result


def parse(text):
    matches = list(BLOCK.finditer(text))
    need(matches and text.endswith('end\n'), 'complete function')
    result = {}
    for i, match in enumerate(matches):
        name = match[1]
        stop = matches[i + 1].start() if i + 1 < len(matches) else len(text) - 4
        need(name not in result, 'duplicate block')
        result[name] = {
            'params': params(match[2]),
            'lines': text[match.end():stop].splitlines(),
            'whole': text[match.start():stop],
        }
    return text[:matches[0].start()], result


def run(blocks, active):
    original_params = blocks['g149']['params']
    need([kind for _, kind in original_params] == ['mutbuf', 'u64', 'u64', 'u64'], 'four exact region parameters')
    args = [Opaque(0, 'mutbuf')] + [Affine(((i, 1),)) for i in range(1, 4)]
    current = 'g149'
    reads, shifts, path = [], [], []
    instructions = 0
    while True:
        need(current in active, 'unexpected internal block')
        block = blocks[current]
        need(len(args) == len(block['params']), 'edge arity')
        env = dict(zip((n for n, _ in block['params']), args))
        need(len(env) == len(args), 'duplicate parameter')
        path.append(current)

        def values(raw):
            names = raw.split(',') if raw else []
            need(all(name in env for name in names), 'undeclared SSA argument')
            return [env[name] for name in names]

        transferred = False
        for line_at, line in enumerate(block['lines']):
            instructions += 1
            need(instructions <= 20000, 'bounded exact enumeration')
            assignment = ASSIGN.fullmatch(line)
            if assignment:
                name, kind, op, raw_args, raw_attr = assignment.groups()
                need(name not in env, 'duplicate SSA assignment')
                a = values(raw_args)
                attr = json.loads(raw_attr) if raw_attr else {}
                need(kind in ('u64', 'bool'), 'unexpected result type')
                if op == 'const':
                    need(not a and set(attr) == {'value'}, 'constant schema')
                    value = attr['value']
                    need(type(value) is int and 0 <= value <= MASK, 'u64 constant range')
                elif op == 'call':
                    need(kind == 'u64' and attr == {'function': 'getw'} and len(a) == 2, 'only opaque getw calls')
                    need(a[0] == Opaque(0, 'mutbuf') and isinstance(a[1], Affine), 'getw exact state and affine address')
                    need(len(reads) < 51, 'extra getw call')
                    reads.append(tuple(a))
                    value = Words(frozenset([len(reads) - 1]))
                else:
                    need(not attr, 'unexpected operation attributes')
                    if op == 'int.add.wrap':
                        need(len(a) == 2, 'add arity')
                        value = affine_add(*a)
                    elif op == 'int.mul.wrap':
                        need(len(a) == 2 and all(type(x) is int for x in a), 'constant multiplication only')
                        value = (a[0] * a[1]) & MASK
                    elif op == 'bit.or':
                        need(len(a) == 2, 'OR arity')
                        value = or_words(*a)
                    elif op == 'bit.and':
                        need(len(a) == 2 and all(type(x) is int for x in a), 'constant AND only')
                        value = a[0] & a[1]
                    elif op == 'int.shr.checked':
                        need(len(a) == 2 and all(type(x) is int for x in a) and 0 <= a[1] < 64, 'checked shift trap')
                        shifts.append(a[1])
                        value = a[0] >> a[1]
                    elif op == 'select':
                        need(len(a) == 3 and type(a[0]) is bool, 'selection must be independent of getw and arbitrary input')
                        value = a[1] if a[0] else a[2]
                    elif op.startswith('compare.'):
                        need(len(a) == 2, 'comparison arity')
                        if isinstance(a[0], Words):
                            need(op == 'compare.eq' and a[1] == 0, 'only final symbolic zero predicate')
                            value = Zero(a[0])
                        else:
                            need(all(type(x) is int for x in a), 'loop control must be independent of arbitrary input')
                            comparators = {'compare.lt': lambda x, y: x < y, 'compare.ne': lambda x, y: x != y, 'compare.eq': lambda x, y: x == y}
                            need(op in comparators, 'unsupported compare')
                            value = comparators[op](*a)
                    else:
                        raise ValueError('unsupported operation: ' + op)
                need((kind == 'bool') == isinstance(value, (bool, Zero)), 'result sort')
                env[name] = value
                continue
            jump = JUMP.fullmatch(line)
            branch = BRANCH.fullmatch(line)
            need(line_at == len(block['lines']) - 1 and (jump or branch), 'one final terminator')
            if jump:
                target, args = jump[1], values(jump[2])
                decision = None
            else:
                need(branch[1] in env, 'branch condition defined')
                decision = env[branch[1]]
                yes, no = (branch[2], values(branch[3])), (branch[4], values(branch[5]))
                if isinstance(decision, Zero):
                    need(yes[0] not in active and no[0] not in active, 'symbolic branch only exits region')
                    need(len(reads) == 51, 'exact original read population')
                    return {'calls': reads, 'exit': (decision, yes, no), 'instructions': instructions, 'checked_shift_amounts': shifts, 'block_visits': path}
                need(type(decision) is bool, 'known loop condition')
                target, args = yes if decision else no
            need(target in active, 'premature region exit')
            current = target
            transferred = True
        need(transferred, 'missing control transfer')


def compare(before, after):
    old_header, old = parse(before)
    new_header, new = parse(after)
    need(old_header == new_header, 'whole signature and effects unchanged')
    need(set(old) <= set(new), 'existing blocks retained')
    added = set(new) - set(old)
    need(len(added) == 2, 'exactly two additional blocks')
    need([x for x in new if x in old] == list(old), 'original block ordering')
    need(all(old[k]['whole'] == new[k]['whole'] for k in old if k != 'g149'), 'all other whole blocks unchanged')
    need(old['g149']['params'] == new['g149']['params'], 'exact region entry')
    x = run(old, {'g149'})
    y = run(new, {'g149'} | added)
    need(x['calls'] == y['calls'], 'ordered call effects and all trap prefixes differ')
    need(x['exit'] == y['exit'], 'arbitrary-word predicate or successor arguments differ')
    return {'whole_before': pin(before.encode()), 'whole_after': pin(after.encode()), 'complete_ordered_calls': wire(x['calls']), 'complete_symbolic_exit': wire(x['exit']), 'original_instructions': x['instructions'], 'candidate_instructions': y['instructions'], 'candidate_block_visits': y['block_visits'], 'checked_shift_amounts': y['checked_shift_amounts'], 'all_51_trap_prefixes_equal': True, 'quantification': 'all entry u64 values and 51 independent arbitrary u64 getw results; getw may mutate state or trap'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--patch', required=True)
    parser.add_argument('--before-root', required=True)
    parser.add_argument('--after-root', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    patch_raw = Path(args.patch).read_bytes()
    patch = json.loads(patch_raw)
    need(len(patch['functions']) == 8, 'exact eight complete functions')
    results = {}
    for name, item in patch['functions'].items():
        for side in ('before', 'after'):
            need(pin(item[side + '_utf8'].encode()) == item[side], 'complete function pin')
        results[name] = compare(item['before_utf8'], item['after_utf8'])
    containers = {}
    for name, item in patch['files'].items():
        original = (Path(args.before_root) / name).read_bytes()
        candidate = (Path(args.after_root) / name).read_bytes()
        need(pin(original) == item['before'] and pin(candidate) == item['after'], 'complete container pins')
        value = original
        edits = item.get('edits', [])
        for edit in edits:
            function = patch['functions'][edit['function']]
            a, b = function['before_utf8'].encode(), function['after_utf8'].encode()
            offset = edit['offset']
            need(pin(value) == edit['whole_before'] and value.count(a) == 1 and value[offset:offset + len(a)] == a, 'complete container edit input')
            value = value[:offset] + b + value[offset + len(a):]
            need(pin(value) == edit['whole_after'], 'complete container edit output')
        if edits:
            need(value == candidate, 'exact whole container reconstruction')
            for edit in reversed(edits):
                function = patch['functions'][edit['function']]
                a, b = function['before_utf8'].encode(), function['after_utf8'].encode()
                offset = edit['offset']
                need(value[offset:offset + len(b)] == b, 'inverse preimage')
                value = value[:offset] + a + value[offset + len(b):]
            need(value == original, 'full inverse reconstruction')
        else:
            need(name.endswith('/manifest.json'), 'unexplained container change')
            need(item['before_utf8'].encode() == original and item['after_utf8'].encode() == candidate, 'manifest exact endpoints')
        containers[name] = {'before': pin(original), 'after': pin(candidate), 'whole_function_edits': len(edits)}
    negatives = []
    first = next(iter(patch['functions'].values()))
    mutants = [('address', 'om_first:u64 = const() {"value":24}', 'om_first:u64 = const() {"value":32}'), ('short_population', 'om_last:u64 = const() {"value":50}', 'om_last:u64 = const() {"value":49}'), ('extra_population', 'om_last:u64 = const() {"value":50}', 'om_last:u64 = const() {"value":51}'), ('read_value', 'select(om_allowed,om_word,om_zero)', 'select(om_allowed,om_zero,om_zero)'), ('loop_counter', 'int.add.wrap(index_om,om_one)', 'int.add.wrap(index_om,om_four)'), ('shift', 'int.shr.checked(om_allow_mask,index_om)', 'int.shr.checked(om_allow_mask,om_next_index)')]
    for label, a, b in mutants:
        need(first['after_utf8'].count(a) == 1, 'unique negative mutation')
        changed = first['after_utf8'].replace(a, b, 1)
        try:
            compare(first['before_utf8'], changed)
        except ValueError as error:
            negatives.append({'label': label, 'rejection': str(error), 'whole_mutant': pin(changed.encode())})
        else:
            raise ValueError('negative accepted: ' + label)
    result = {'schema': 'r54.root.independent-ordered-u64-region-equivalence.v1', 'status': 'PASS', 'checker': pin(Path(__file__).read_bytes()), 'patch': pin(patch_raw), 'functions': results, 'whole_containers': containers, 'negative_controls': negatives, 'native_executed': False, 'compiler_correctness_proven': False, 'whole_pytorch_qualification': None}
    Path(args.output).write_bytes(encode(result))
    print(json.dumps({'status': 'PASS', 'functions': len(results), 'complete_ordered_calls': sum(len(x['complete_ordered_calls']) for x in results.values()), 'all_entry_u64_and_independent_getw_words': True, 'negative_controls': len(negatives), 'output': pin(encode(result))}, sort_keys=True))


if __name__ == '__main__':
    main()
