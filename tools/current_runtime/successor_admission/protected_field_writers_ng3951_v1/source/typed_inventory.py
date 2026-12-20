"""Whole linked SSA type and value-equation inventory, without path pruning."""
import collections
import json

UNSIGNED = {'u8': 8, 'u16': 16, 'u32': 32, 'u64': 64, 'usize': 64}
BUFFERS = {'buffer', 'mutbuf', 'readbuf'}
TYPES = set(UNSIGNED) | BUFFERS | {'bool'}
NUMERIC = {'int.add.wrap', 'int.sub.wrap', 'int.mul.wrap', 'int.add.checked',
           'int.mul.checked', 'int.div.checked', 'int.rem.checked',
           'int.shl.checked', 'int.shr.checked', 'bit.and', 'bit.or', 'bit.xor'}
WRITES = {'buffer.store', 'buffer.fill_range', 'buffer.copy_range', 'buffer.move_within'}
LIFETIME = {'buffer.try_new', 'owner.drop', 'borrow.mut', 'borrow.read', 'loan.end'}
OPERATIONS = NUMERIC | WRITES | LIFETIME | {
    'const', 'call', 'int.cast', 'buffer.len', 'buffer.load', 'select',
    'bool.and', 'bool.or', 'bool.not',
    'compare.eq', 'compare.ne', 'compare.lt', 'compare.le', 'compare.gt', 'compare.ge'}


def require(value, message):
    if not value:
        raise ValueError(message)


def signature(P, raw):
    m = P.HEADER.fullmatch(raw.decode().splitlines(keepends=True)[0])
    require(m is not None, 'complete declaration')
    return (tuple(t for _, t in P.params(m[2])), P.words(m[3]), tuple(sorted(P.words(m[4]))))


def function(P, key, raw, definitions, resolutions):
    name, entry, arguments, blocks = P.body_parse(raw)
    signature_types = signature(P, raw)
    require(all(t in TYPES for t in signature_types[0] + signature_types[1]), 'supported signature types')
    require(blocks[entry][0] == arguments, 'entry binds full signature')
    nodes = {}
    instructions = []
    edges = []
    op_counts = collections.Counter()
    for block, (parameters, lines) in blocks.items():
        require(all(t in TYPES for _, t in parameters), 'supported block types')
        env = dict(parameters)
        for index, (var, typ) in enumerate(parameters):
            nodes[block + ':' + var] = dict(kind='entry' if block == entry else 'phi',
                                          type=typ, block=block, name=var,
                                          parameter_index=index, incoming=[])
        for position, line in enumerate(lines):
            m = P.ASSIGN.fullmatch(line)
            if m:
                op = m[2]
                require(op in OPERATIONS, 'unsupported complete SSA operation ' + op)
                args = P.words(m[3])
                require(all(var in env for var in args), 'all instruction operands defined in block')
                ins = tuple(env[var] for var in args)
                outputs = P.params(m[1]) if m[1] != '_' else ()
                outs = tuple(typ for _, typ in outputs)
                require(all(typ in TYPES for typ in outs), 'supported result types')
                extra = json.loads(m[4]) if m[4] else {}
                target = None
                if op == 'const':
                    require(not ins and len(outs) == 1 and set(extra) == {'value'}, 'exact constant form')
                    value = extra['value']
                    if outs[0] == 'bool':
                        require(type(value) is bool, 'boolean constant')
                    else:
                        require(outs[0] in UNSIGNED and type(value) is int,
                                'unsigned integer constant')
                        require(0 <= value < (1 << UNSIGNED[outs[0]]), 'in-range typed constant')
                elif op in NUMERIC:
                    require(len(ins) == 2 and ins[0] in UNSIGNED and ins[0] == ins[1]
                            and outs == (ins[0],), 'same-width unsigned arithmetic')
                elif op.startswith('compare.'):
                    require(len(ins) == 2 and ins[0] == ins[1]
                            and ins[0] in set(UNSIGNED) | {'bool'} and outs == ('bool',),
                            'same-width integer or Boolean comparison')
                    require(ins[0] != 'bool' or op in ('compare.eq', 'compare.ne'),
                            'Boolean comparison is equality only')
                elif op in ('bool.and', 'bool.or'):
                    require(ins == ('bool', 'bool') and outs == ('bool',), 'Boolean binary types')
                elif op == 'bool.not':
                    require(ins == ('bool',) and outs == ('bool',), 'Boolean unary types')
                elif op == 'select':
                    require(len(ins) == 3 and ins[0] == 'bool' and ins[1] == ins[2]
                            and outs == (ins[1],), 'same-type select arms')
                elif op == 'int.cast':
                    require(len(ins) == len(outs) == 1 and ins[0] in UNSIGNED
                            and outs[0] in UNSIGNED and extra == {'mode': 'wrap'},
                            'explicit unsigned wrapping cast')
                elif op == 'call':
                    require(set(extra) == {'function'}, 'explicit direct call')
                    target = resolutions[(key, extra['function'])]
                    actual = signature(P, definitions[target])
                    require(ins == actual[0] and outs == actual[1], 'complete resolved call types')
                elif op == 'buffer.len':
                    require(len(ins) == 1 and ins[0] in BUFFERS and outs == ('usize',), 'buffer length types')
                elif op == 'buffer.load':
                    require(len(ins) == 2 and ins[0] in {'mutbuf', 'readbuf'}
                            and ins[1] == 'usize' and outs == ('u8',), 'byte load types')
                elif op == 'buffer.store':
                    require(ins == ('mutbuf', 'usize', 'u8') and not outs, 'byte store types')
                elif op == 'buffer.fill_range':
                    require(ins == ('mutbuf', 'usize', 'usize', 'u8') and not outs, 'byte fill types')
                elif op == 'buffer.copy_range':
                    require(ins == ('mutbuf', 'readbuf', 'usize', 'usize', 'usize') and not outs,
                            'byte copy types')
                elif op == 'buffer.move_within':
                    require(ins == ('mutbuf', 'usize', 'usize', 'usize') and not outs, 'byte move types')
                elif op == 'buffer.try_new':
                    require(ins == ('usize',) and outs == ('buffer', 'bool'), 'allocation types')
                elif op == 'borrow.mut':
                    require(ins == ('buffer',) and outs == ('mutbuf',), 'mutable borrow types')
                elif op == 'borrow.read':
                    require(ins in (('buffer',), ('mutbuf',)) and outs == ('readbuf',), 'read borrow types')
                elif op == 'loan.end':
                    require(ins in (('mutbuf',), ('readbuf',)) and not outs, 'loan end types')
                elif op == 'owner.drop':
                    require(ins == ('buffer',) and not outs, 'owner drop types')
                if op not in ('const', 'call', 'int.cast'):
                    require(not extra, 'no ignored primitive attributes')
                row = dict(block=block, position=position, operation=op,
                           arguments=[block + ':' + var for var in args],
                           argument_types=ins, outputs=[block + ':' + var for var, _ in outputs],
                           output_types=outs, attributes=extra, instruction=line)
                if target is not None:
                    row['resolved_target'] = list(target)
                instructions.append(row)
                op_counts[op] += 1
                for index, (var, typ) in enumerate(outputs):
                    require(var not in env, 'unique SSA assignment')
                    env[var] = typ
                    nodes[block + ':' + var] = dict(kind='instruction', type=typ, block=block,
                                                   name=var, position=position,
                                                   result_index=index, instruction_index=len(instructions) - 1)
            else:
                jump = P.JUMP.fullmatch(line)
                branch = P.BRANCH.fullmatch(line)
                ret = P.RET.fullmatch(line)
                branches = []
                if jump:
                    branches.append((jump[1], P.words(jump[2]), 'jump', None))
                elif branch:
                    require(env.get(branch[1]) == 'bool', 'Boolean branch condition')
                    branches += [(branch[2], P.words(branch[3]), 'true', block + ':' + branch[1]),
                                 (branch[4], P.words(branch[5]), 'false', block + ':' + branch[1])]
                else:
                    require(ret is not None, 'complete SSA terminator')
                    require(all(x in env for x in P.words(ret[1])), 'return values defined')
                    require(tuple(env[x] for x in P.words(ret[1])) == signature_types[1], 'complete return types')
                for target, args, side, condition in branches:
                    require(target in blocks and all(x in env for x in args), 'complete CFG edge')
                    require(tuple(env[x] for x in args) == tuple(t for _, t in blocks[target][0]),
                            'complete CFG edge types')
                    edges.append(dict(source=block, target=target, branch=side, condition=condition,
                                      arguments=[block + ':' + var for var in args]))
    for edge in edges:
        for source, (target, _) in zip(edge['arguments'], blocks[edge['target']][0]):
            nodes[edge['target'] + ':' + target]['incoming'].append(
                dict(source=source, predecessor=edge['source'], branch=edge['branch'], condition=edge['condition']))
    return dict(unit=key[0], function=name, body=P.pin(raw), entry=entry,
                signature=dict(arguments=arguments, results=signature_types[1], effects=signature_types[2]),
                blocks=len(blocks), nodes=nodes, instructions=instructions, edges=edges,
                operations=dict(sorted(op_counts.items())), all_blocks_checked=True,
                unreachable_blocks_excluded=False, address_separation_proved=False)


def external_types(P, units, definitions, exports):
    rows = []
    for unit, raw in sorted(units.items()):
        _, external, _, _ = P.unit_parse(raw)
        for name, declaration in sorted(external.items()):
            require(name in exports, 'every external has an export')
            target = exports[name]
            require(signature(P, declaration) == signature(P, definitions[target]),
                    'full external declaration matches unique linked definition')
            rows.append(dict(unit=unit, name=name, target=list(target), declaration=P.pin(declaration),
                             target_body=P.pin(definitions[target])))
    return rows
