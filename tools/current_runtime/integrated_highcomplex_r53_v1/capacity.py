"""Complete same-unit alpha equivalence; all operations and attributes stay exact."""
import hashlib, json, re
PREFIX = 'source82/tools/current_runtime/source/'
def need(ok, message):
    if not ok: raise ValueError(message)
def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def record(row):
    raw = row['text'].encode()
    need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'whole capacity body identity')
    return raw
def rename(body, target, mapping, uses):
    header = uses.HEADER.match(body)
    need(header is not None, 'complete typed alias definition')
    values, labels = set(), set()
    for line in body.splitlines():
        block = uses.BLOCK.fullmatch(line)
        if block:
            labels.add(block[1]); values.update(n for n, _ in uses.typed(block[2]) if n != b'_')
        elif b' = ' in line:
            lhs = line.strip().split(b' = ', 1)[0]
            if lhs != b'_': values.update(n for n, _ in uses.typed(lhs) if n != b'_')
    need(values.isdisjoint(labels), 'separate value and label namespaces')
    mapped = {k.encode(): v.encode() for k, v in mapping.items()}
    need(set(mapped) == values | labels and len(set(mapped.values())) == len(mapped),
         'complete bijection, with no repeated image')
    def typed(raw):
        parens = raw.startswith(b'(')
        out = b','.join((n if n == b'_' else mapped[n]) + b':' + t for n, t in uses.typed(raw))
        return b'(' + out + b')' if parens else out
    def operands(raw): return b','.join(mapped[n] for n in uses.operands(raw))
    result = [b'fn ' + target.encode() + b'(' + typed(header[2]) + b') -> (' + header[3]
              + b') effects(' + header[4] + b') entry(' + mapped[header[5]] + b')\n']
    for line in body[header.end():].splitlines(keepends=True):
        block = uses.BLOCK.fullmatch(line.rstrip(b'\n'))
        if block:
            result.append(b'block ' + mapped[block[1]] + b'(' + typed(block[2]) + b')\n')
        elif line == b'end\n': result.append(line)
        elif b' = ' in line:
            lhs, rhs = line[2:-1].split(b' = ', 1); operation = uses.INSTRUCTION.fullmatch(rhs)
            need(operation is not None, 'complete operation for exact token mapping')
            attributes = b' ' + operation[3] if operation[3] is not None else b''
            result.append(b'  ' + (lhs if lhs == b'_' else typed(lhs)) + b' = ' + operation[1]
                          + b'(' + operands(operation[2]) + b')' + attributes + b'\n')
        else:
            statement = line[2:-1]
            branch, jump, ret = (uses.BRANCH.fullmatch(statement), uses.JUMP.fullmatch(statement), uses.RETURN.fullmatch(statement))
            if branch:
                result.append(b'  branch ' + mapped[branch[1]] + b' ' + mapped[branch[2]] + b'('
                              + operands(branch[3]) + b') ' + mapped[branch[4]] + b'('
                              + operands(branch[5]) + b')\n')
            elif jump: result.append(b'  jump ' + mapped[jump[1]] + b'(' + operands(jump[2]) + b')\n')
            else:
                need(ret is not None, 'complete terminal for exact token mapping')
                result.append(b'  ret(' + operands(ret[1]) + b')\n')
    return b''.join(result)

def graph(builder, files):
    manifest = json.loads(files[PREFIX+'manifest.json'])
    parsed, exported, definitions = {}, {}, {}
    for row in manifest['units']:
        unit = builder.parse_source(files[PREFIX+row['path']], unit=True)
        parsed[row['path']] = unit
        for name in unit['exports']:
            need(name not in exported, 'one exact exported owner')
            exported[name] = row['path']+'::'+name
        for name, body in unit['definitions'].items(): definitions[row['path']+'::'+name] = body
    result = {}
    for path, unit in parsed.items():
        for name, calls in unit['calls'].items():
            result[path+'::'+name] = sorted(path+'::'+c if c in unit['definitions'] else exported[c] for c in calls)
    need(set(result) == set(definitions) and all(c in result for es in result.values() for c in es),
         'complete physical local/external call graph')
    return result, definitions, parsed

def reachable(graph, start, forbidden):
    active, done = set(), set()
    def visit(name):
        need(name != forbidden and name not in active, 'no alias reentry or reachable call cycle')
        if name in done: return
        need(name in graph, 'complete reachable call target')
        active.add(name)
        for target in graph[name]: visit(target)
        active.remove(name); done.add(name)
    visit(start)
    return sorted(done)

def verify(builder, uses, base, after, recipe):
    need(recipe['schema'] == 'heptatorch.highcomplex.capacity-increment.r53.v1'
         and {n:pin(v) for n,v in base.items()} == recipe['base_files'], 'complete pre-capacity110 identity')
    old = builder.parse_source(base[PREFIX+'runtime.hepta'])
    new = builder.parse_source(after[PREFIX+'runtime.hepta'])
    old_graph, old_defs, old_units = graph(builder, base)
    new_graph, new_defs, new_units = graph(builder, after)
    rows, aliases = [], set()
    recovered = dict(after)
    for item in recipe['candidates']:
        alias, target = item['alias'], item['canonical']
        need(alias not in aliases, 'unique capacity alias'); aliases.add(alias)
        before, canonical, wrapper = record(item['before']), record(item['canonical_before']), record(item['after_proposal'])
        need(old['definitions'][alias] == before and old['definitions'][target] == canonical
             and new['definitions'][alias] == wrapper and new['definitions'][target] == canonical,
             'entire current alias, canonical, and wrapper identities')
        need(rename(before,target,item['name_bijection'],uses) == canonical,
             'exact canonical whole bytes under positional typed name bijection')
        need(old['signatures'][alias] == old['signatures'][target] == new['signatures'][alias],
             'identical argument/result/effect ABI')
        header = uses.HEADER.match(before)
        first = before.splitlines(keepends=True)[:2]
        args = b','.join(n for n,_ in uses.typed(header[2]))
        expected = b''.join(first)+b'  r53_exact_forward_result:u64 = call('+args+b') {"function":"'+target.encode()+b'"}\n  ret(r53_exact_forward_result)\nend\n'
        need(wrapper == expected, 'one exact identity-order forwarding call and return')
        unit = 'units/'+item['physical_unit']
        akey, ckey = unit+'::'+alias, unit+'::'+target
        need(old_defs[akey] == before and old_defs[ckey] == canonical and new_defs[akey] == wrapper,
             'same physical owner for alias and canonical')
        path_before = reachable(old_graph,ckey,akey); path_after = reachable(new_graph,ckey,akey)
        for name in (PREFIX+'runtime.hepta',PREFIX+unit):
            need(recovered[name].count(wrapper) == 1, 'one whole wrapper to invert')
            recovered[name] = recovered[name].replace(wrapper,before,1)
        rows.append({'alias':alias,'canonical':target,'physical_unit':unit,'before':pin(before),
                     'after':pin(wrapper),'canonical_body':pin(canonical),'explicit_bijection':item['name_bijection'],
                     'entire_bytes_equal_after_typed_renaming':True,'before_reachable':path_before,
                     'after_reachable':path_after,'no_reentry_or_cycle':True})
    need(len(rows) == 18 and set(n for n in old['definitions'] if old['definitions'][n] != new['definitions'][n]) == aliases,
         'only eighteen complete alias definitions changed in capacity increment')
    recovered[PREFIX+'manifest.json'] = base[PREFIX+'manifest.json']
    need(recovered == base, 'capacity increment complete110 byte inverse')
    need(old['instructions']-new['instructions'] == 317 and old['blocks']-new['blocks'] == 94,
         'exact source instruction/block reduction')
    item = recipe['candidates'][0]; before = record(item['before']); canonical = record(item['canonical_before'])
    controls = []
    constant = re.search(rb'\{"value":(\d+)\}',before)
    need(constant is not None, 'constant negative control anchor')
    mutants = [('constant',before[:constant.start(1)]+str(int(constant[1])+1).encode()+before[constant.end(1):]),
               ('operation',before.replace(b'bit.and(',b'bit.or(',1)),
               ('literal_callee',before.replace(b'{"function":"',b'{"function":"mutated_',1))]
    for name, mutant in mutants:
        need(mutant != before and rename(mutant,item['canonical'],item['name_bijection'],uses) != canonical,
             'capacity equivalence negative control: '+name)
        controls.append({'mutation':name,'source':pin(mutant),'rejected':True})
    return {'schema':'heptatorch.highcomplex.capacity-proof.r53.v1','status':'PASS_COMPLETE_ALPHA_EQUIVALENCE',
            'complete110_inverse':True,'original_physical_functions':len(old_graph),
            'successor_physical_functions':len(new_graph),'unit_count':len(new_units),
            'forwarders':rows,'negative_controls':controls,'source_instructions_saved':317,
            'source_blocks_saved':94,'call_graph_before':old_graph,'call_graph_after':new_graph,
            'native_image_bytes_saved':None,'native_executed':False,'runtime_qualified':False}
