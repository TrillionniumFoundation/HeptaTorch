"""Actual HIA guards for the original AsStrided and resource request domains.

This is source admission, not an interpreter for tensor computation.  It follows
only read-only dispatch prefixes, checks every declared delegation argument, and
requires complete-body equality outside the explicitly proved new branches.
The separate canonical800 proof is always labelled historical.  The original
native recipes, owners, error ordering, allocation bounds and EOF checks remain
required; no result from an earlier executable is transferred here.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import types

HERE = Path(__file__).resolve().parent
CANONICAL_SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
U64_MAX = (1 << 64) - 1
ASSIGN = re.compile(r'  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?\n')


def need(value, label):
    if not value:
        raise ValueError('actual command route: ' + label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(result) == len(rows) and result, 'unique complete HIA functions')
    return result


def blocks(body):
    text = body.decode()
    rows = list(re.finditer(r'^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)\n', text, re.M))
    result = {}
    for i, row in enumerate(rows):
        end = rows[i + 1].start() if i + 1 < len(rows) else text.rindex('end\n')
        need(row[1] not in result, 'unique block labels')
        result[row[1]] = dict(params=[p.split(':')[0] for p in row[2].split(',') if p],
                             lines=text[row.end():end].splitlines(keepends=True),
                             raw=text[row.start():end].encode())
    need(rows and text.count('\nblock ') == len(rows), 'complete block inventory')
    entry = re.search(r' entry\(([A-Za-z_][A-Za-z0-9_]*)\)\n', text.split('\n', 1)[0] + '\n')
    need(entry is not None and entry[1] in result, 'declared entry block')
    return entry[1], result


def instruction(line):
    m = ASSIGN.fullmatch(line)
    need(m is not None, 'only explicitly parsed SSA in a checked guard: ' + line.strip())
    return m[1], m[2], m[3], [a for a in m[4].split(',') if a], json.loads(m[5]) if m[5] else {}


def pure(lines, initial):
    """Evaluate a finite boolean guard; calls, arithmetic and writes are rejected."""
    values = dict(initial)
    constants = []
    for line in lines:
        name, kind, op, args, extra = instruction(line)
        need(name not in values, 'one definition per guard SSA name')
        if op == 'const':
            need(not args and kind == 'u64' and set(extra) == {'value'}
                 and type(extra['value']) is int and 0 <= extra['value'] <= U64_MAX,
                 'literal unsigned64 comparison bound')
            value = extra['value']; constants.append(value)
        elif op.startswith('compare.'):
            need(kind == 'bool' and len(args) == 2 and not extra, 'pure binary comparison')
            a, b = (values[arg] for arg in args)
            name_op = op.split('.')[1]
            need(name_op in ('eq', 'ne', 'lt', 'le', 'gt', 'ge'), 'known comparison')
            value = {'eq': a == b, 'ne': a != b, 'lt': a < b, 'le': a <= b,
                     'gt': a > b, 'ge': a >= b}[name_op]
        elif op in ('bool.and', 'bool.or'):
            need(kind == 'bool' and len(args) == 2 and not extra, 'pure boolean combination')
            a, b = (values[arg] for arg in args)
            need(type(a) is bool and type(b) is bool, 'boolean SSA operand types')
            value = (a and b) if op == 'bool.and' else (a or b)
        else:
            raise ValueError('actual command route: guard has an undeclared operation: ' + op)
        values[name] = value
    return values, constants


def partition_guard(lines, variable, result, expected):
    """Prove a u64 comparison guard on all intervals cut by its literal bounds."""
    _, literals = pure(lines, {variable: 0})
    # Reject comparisons of derived booleans/numbers: each comparison must be a
    # literal bound against the original u64 word. Thus the listed partition is
    # complete, including high-word encodings and UINT64_MAX.
    literal_names = set()
    for line in lines:
        name, kind, op, args, extra = instruction(line)
        if op == 'const':
            literal_names.add(name)
        elif op.startswith('compare.'):
            need(len(args) == 2 and ((args[0] == variable and args[1] in literal_names)
                 or (args[1] == variable and args[0] in literal_names)),
                 'comparison partition must use the original unsigned64 request word')
    cuts = {0, U64_MAX}
    for value in literals:
        cuts.update(v for v in (value - 1, value, value + 1) if 0 <= v <= U64_MAX)
    points = sorted(cuts)
    need(all(pure(lines, {variable: value})[0][result] is bool(expected(value)) for value in points),
         'exact accepted opcode set over the complete comparison partition')
    return dict(method='all u64 intervals induced by literal comparisons',
                comparison_partition_representatives=points,
                no_request_word_truncation=True, writes_or_allocations_before_guard=False)


def add(a, b):
    if type(a) is int and type(b) is int:
        return (a + b) & U64_MAX
    if type(a) is int:
        a, b = b, a
    need(type(b) is int, 'only a constant offset may be added to a symbolic argument')
    if isinstance(a, tuple) and a and a[0] == 'offset':
        return ('offset', a[1], (a[2] + b) & U64_MAX)
    return a if b == 0 else ('offset', a, b)


def trace(body, arguments, reader):
    """Follow one read-only dispatch path until its immediately returned call.

    Symbolic buffer/offset arguments are preserved without choosing concrete
    addresses. A reader may supply only declared read-only lookups; any other
    call must be the single terminal delegation, with no subsequent operation.
    """
    entry, parsed = blocks(body)
    block, incoming, visited, reads = entry, tuple(arguments), [], []
    for _ in range(128):
        row = parsed[block]
        need(len(row['params']) == len(incoming), 'block parameter arity')
        values = dict(zip(row['params'], incoming)); visited.append(block)
        for pos, line in enumerate(row['lines']):
            edge = re.fullmatch(r'  (?:jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)|branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\))\n', line)
            if edge:
                need(pos == len(row['lines']) - 1, 'one terminal block edge')
                if edge[1]:
                    target, spelling = edge[1], edge[2]
                else:
                    condition = values[edge[3]]
                    need(type(condition) is bool, 'decidable dispatch branch')
                    target, spelling = (edge[4], edge[5]) if condition else (edge[6], edge[7])
                need(target in parsed, 'actual target block exists')
                incoming = tuple(values[x] for x in spelling.split(',') if x)
                block = target
                break
            name, kind, op, args, extra = instruction(line)
            operands = tuple(values[x] for x in args)
            if op == 'call':
                need(set(extra) == {'function'}, 'one explicit native call target')
                target = extra['function']
                handled, value = reader(target, operands)
                if handled:
                    reads.append(dict(function=target, arguments=repr(operands)))
                else:
                    need(row['lines'][pos + 1:] == ['  ret(' + name + ')\n'],
                         'delegation result must be returned directly without writes or transformations')
                    return target, operands, dict(blocks=visited, reads=reads)
            elif op == 'int.add.wrap':
                need(len(operands) == 2 and not extra, 'unsigned byte-offset addition')
                value = add(*operands)
            elif op == 'const':
                need(not operands and set(extra) == {'value'}, 'literal route constant')
                value = extra['value']
            elif op.startswith('compare.'):
                need(len(operands) == 2 and not extra, 'binary route comparison')
                a, b = operands
                cmp = op.split('.')[1]
                if cmp in ('eq', 'ne'):
                    value = (a == b) if cmp == 'eq' else (a != b)
                else:
                    need(type(a) is int and type(b) is int, 'ordered comparison of known words')
                    value = {'lt': a < b, 'le': a <= b, 'gt': a > b, 'ge': a >= b}[cmp]
            elif op in ('bool.and', 'bool.or'):
                need(len(operands) == 2 and all(type(v) is bool for v in operands) and not extra,
                     'boolean route condition')
                value = all(operands) if op == 'bool.and' else any(operands)
            else:
                raise ValueError('actual command route: non-read-only guard operation: ' + op)
            need(name not in values, 'single assignment along an actual guard block')
            values[name] = value
        else:
            raise ValueError('actual command route: dispatch block has no terminal edge')
    raise ValueError('actual command route: a dispatch prefix did not terminate')


def entry_guard(actual, canonical):
    start = b'  v140:u64 = const() {"value":108}\n'
    stop = b'  branch predicate_entry_admitted '
    def region(body):
        need(body.count(start) == body.count(stop) == 1, 'one original entry predicate guard')
        a = body.index(start); b = body.index(stop, a)
        return body[a:b]
    new, old = region(actual), region(canonical)
    need(actual.replace(new, old, 1) == canonical,
         'all actual entry bytes outside the declared predicate guard remain canonical800')
    proof = partition_guard(new.decode().splitlines(keepends=True), 'v139', 'predicate_entry_admitted',
                            lambda op: 108 <= op <= 124 or op in (126,129,130,131,132,136,138,139))
    proof.update(accepted_closed_range=[108,124], additional_accepted_opcodes=[126,129,130,131,132,136,138,139],
                 original108_through119_use_predicate_route=True,
                 original_nonpredicate_entry_blocks_byte_exact=True,
                 canonical_entry_sha256=sha(canonical), actual_entry_sha256=sha(actual))
    return proof


def command_guard(actual, canonical):
    _, new = blocks(actual); _, old = blocks(canonical)
    extras = {'b135','b132','b142','b143','b140','b141','b137','b138','b139'}
    need(set(new) == set(old) | extras, 'complete newly registered command block set')
    opening = '  v6:u64 = call(v0,v3) {"function":"getr"}\n'
    need(new['b0']['lines'][0] == old['b0']['lines'][0] == opening,
         'the actual full64 opcode is read at the original request address')
    need(new['b0']['lines'][-1] == '  branch new_bias b132(v0,v1,v2,v3,v4,v6) b135(v0,v1,v2,v3,v4,v5,v6)\n',
         'old branch preserves every request, reply, state and extent argument')
    guard = partition_guard(new['b0']['lines'][1:-1], 'v6', 'new_bias', lambda op: op in (125,127,128,133))
    prior = ''.join(new['b135']['lines'])
    prior = re.sub(r'\bv([0-6])b\b', lambda m: 'v' + m[1], prior)
    need(prior == ''.join(old['b0']['lines'][1:]), 'complete original command guard after new-op exclusion')
    replacement = (b'  v476:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}\n',
                   b'  v476:u64 = call(v469,v474,v475) {"function":"unary"}\n')
    # The actual line number is also checked by exact complete-body inversion.
    actual_unary = re.findall(rb'^  [A-Za-z_][A-Za-z0-9_]*:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"native_parameterized_elu_unary"\}\n', new['b27']['raw'], re.M)
    need(len(actual_unary) == 1, 'one actual binary64-parameter unary entry')
    old_unary = actual_unary[0].replace(b'call(v467,v469,v470,v474,v475)', b'call(v469,v474,v475)').replace(b'"native_parameterized_elu_unary"', b'"unary"')
    for label in old:
        if label == 'b0':
            continue
        body = new[label]['raw']
        if label == 'b27':
            need(body.count(actual_unary[0]) == 1, 'one declared unary call replacement')
            body = body.replace(actual_unary[0], old_unary, 1)
        need(body == old[label]['raw'], 'original command block byte identity: ' + label)
    guard.update(new_registered_opcodes=[125,127,128,133],
                 original_request_domain_excludes_unary_opcode=3,
                 original_request_domain_max_opcode=119,
                 original_nonunary_command_blocks_byte_exact=True,
                 opcode125_is_registered_and_is_not_claimed_unregistered=True,
                 new_request_error_semantics_require_separate_successor_witnesses=True,
                 unary3_parameterized_call=actual_unary[0].decode().strip())
    return guard


def predicate_routes(actual):
    args = tuple(('argument', i) for i in range(6))
    routes = []
    for opcode in range(108, 120):
        name, visited = 'predicate_command', []
        def reader(target, operands):
            if target != 'getr':
                return False, None
            need(operands == (args[0], args[3]), 'predicate guard reads only original getr(request,at)')
            return True, opcode
        while name != 'to_command':
            need(name in actual and name not in [r['function'] for r in visited] and len(visited) < 24,
                 'finite actual predicate delegation chain')
            target, operands, path = trace(actual[name], args, reader)
            need(operands == args, 'all six original predicate delegation arguments retain order')
            visited.append(dict(function=name, actual_body_sha256=sha(actual[name]), target=target, path=path))
            name = target
        routes.append(dict(opcode=opcode, chain=visited, terminal='to_command', argument_count=6))
    return routes


def to_command_routes(actual, canonical):
    after = (b'  rejected_half:bool = bool.and(v84,other_f64_command)\n'
             b'  v85:bool = bool.or(rejected_f64,rejected_half)\n')
    before = b'  v85:bool = bool.or(rejected_f64,v84)\n'
    need(actual.count(after) == 1 and actual.replace(after, before, 1) == canonical,
         'complete to_command body differs only by the Half/BF16 as_strided allowance')
    args = tuple(('argument', i) for i in range(6))
    node = ('resolved-original-node',)
    facts = []
    for opcode, dtype, resolved, target_dtype in itertools.product(range(108,120), range(4), (False,True), (0,1)):
        def reader(target, operands):
            if target == 'getr':
                need(operands[0] == args[0], 'read original request buffer')
                fields = {args[3]:opcode, add(args[3],8):('original-token',), add(args[3],40):target_dtype}
                need(operands[1] in fields, 'only declared request fields before to_command delegation')
                return True, fields[operands[1]]
            if target == 'scalar_peek_public':
                need(operands == (args[2],('original-token',)), 'original token lookup argument order')
                return True, node if resolved else 0
            if target == 'tensor_dtype':
                need(resolved and operands == (args[2],node), 'only the resolved original input dtype is inspected')
                return True, dtype
            return False, None
        target, operands, path = trace(actual, args, reader)
        need(target == 'f64_previous_to_command' and operands == args,
             'old dtype0/1/2/3 and unresolved-token routes delegate every original argument')
        facts.append(dict(opcode=opcode,dtype=dtype,resolved=resolved,target_dtype_equals1=bool(target_dtype),blocks=path['blocks']))
    return dict(cases=len(facts), facts=facts, parameter_count=6, argument_order_preserved=True,
                original_dtype_domain=[0,1,2,3], unresolved_tokens_delegate=True,
                target_dtype_partition='equals1 versus all other u64 values',
                additional_writes_or_allocations=False,
                new_half_as_strided_route_is_outside_original_resource_domain=True)


def logical_previous_route(actual, canonical):
    new = actual['f64_previous_to_command']; old = canonical['f64_previous_to_command']
    first_after = (b'  count_prior_excluded:bool = bool.and(v1004,v1005)\n'
        b'  count_opcode:u64 = const() {"value":138}\n'
        b'  count_excluded:bool = compare.ne(v39,count_opcode)\n'
        b'  v42:bool = bool.and(count_prior_excluded,count_excluded)\n')
    first_before = b'  v42:bool = bool.and(v1004,v1005)\n'
    second_after = (b'  count_previous_bad:bool = bool.or(v654,v1008)\n'
        b'  count_guard_opcode:u64 = const() {"value":138}\n'
        b'  count_guard_selected:bool = compare.eq(v174,count_guard_opcode)\n'
        b'  count_guard_other:bool = compare.ne(v174,count_guard_opcode)\n'
        b'  count_regular_bad:bool = bool.and(count_guard_other,count_previous_bad)\n'
        b'  count_keep_bad:bool = compare.ne(v179,v181)\n'
        b'  count_options_bad:bool = bool.or(v184,count_keep_bad)\n'
        b'  count_selected_bad:bool = bool.and(count_guard_selected,count_options_bad)\n'
        b'  v1009:bool = bool.or(count_regular_bad,count_selected_bad)\n')
    second_before = b'  v1009:bool = bool.or(v654,v1008)\n'
    new_call = b'  v631:u64 = call(v614,v629,v621,v630,v623,v624,v630,v618) {"function":"opt_in_count_nonzero_dispatch"}\n'
    old_call = new_call.replace(b'opt_in_count_nonzero_dispatch',b'logical_dispatch')
    restored = new
    for after, before in ((first_after,first_before),(second_after,second_before),(new_call,old_call)):
        need(restored.count(after) == 1, 'one exact count_nonzero extension in retained logical dispatcher')
        restored = restored.replace(after,before,1)
    need(restored == old, 'all retained logical dispatcher bytes outside the three declared changes')
    for opcode in range(108,120):
        for a,b in itertools.product((False,True),repeat=2):
            need(pure(first_after.decode().splitlines(True),{'v39':opcode,'v1004':a,'v1005':b})[0]['v42'] == (a and b),
                 'new count opcode cannot change the original logical dispatch condition')
        for a,b,c,d,e in itertools.product((False,True),repeat=5):
            values={'v174':opcode,'v654':a,'v1008':b,'v184':c,'v179':int(d),'v181':int(e)}
            need(pure(second_after.decode().splitlines(True),values)[0]['v1009'] == (a or b),
                 'new count option validation cannot change any original condition')
        args=tuple(('argument',i) for i in range(7))+(opcode,)
        target, operands, path=trace(actual['opt_in_count_nonzero_dispatch'],args,lambda target,operands:(False,None))
        need(target=='logical_dispatch' and operands==args, 'count wrapper delegates all eight old logical arguments')
    for name in ('logical_dispatch','sd_previous_to_command'):
        need(actual[name] == canonical[name], 'complete retained logical body: '+name)
    return dict(actual_retained_dispatcher_sha256=sha(new),canonical_dispatcher_sha256=sha(old),
                complete_three_edit_inverse_exact=True, count_opcode=138,
                original_opcodes=list(range(108,120)), all_boolean_option_partitions_checked=True,
                wrapper_argument_count=8, wrapper_arguments_unchanged=True,
                unchanged_actual_bodies={n:sha(actual[n]) for n in ('logical_dispatch','sd_previous_to_command')})


def runtime(bind):
    path=HERE/'runtime.py'
    raw=bind(path)
    module=types.ModuleType('canonical_current_route_runtime')
    module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    module.configuration(bind)
    return module


def prove_routes(source, canonical, group):
    need(group in ('asstrided16','resource7'), 'explicit original route domain')
    need(sha(canonical)==CANONICAL_SOURCE, 'the separately labelled complete canonical800 source')
    actual, historical=functions(source),functions(canonical)
    unchanged=('getr','getw','dptr','scalar_peek_public','scalar_peek_resolved','so_uget',
               'tensor_dtype','valid','command_argument','typed_command','typed_fill')
    need(all(actual[n]==historical[n] for n in unchanged), 'actual old lookup and typed-command helpers are byte exact')
    entry=entry_guard(actual['entry'],historical['entry'])
    command=command_guard(actual['command'],historical['command'])
    predicates=predicate_routes(actual)
    to_routes=to_command_routes(actual['to_command'],historical['to_command'])
    retained=logical_previous_route(actual,historical)
    return dict(schema='heptatorch.canonical-current.actual-original-command-route.v1',
                domain=group,source_sha256=sha(source),functions=len(actual),
                canonical_source_sha256=sha(canonical),actual_entry_sha256=sha(actual['entry']),
                actual_command_sha256=sha(actual['command']),actual_to_command_sha256=sha(actual['to_command']),
                actual_predicate_command_sha256=sha(actual['predicate_command']),
                entry_guard=entry, command_guard=command, predicate_delegations=predicates,
                to_command_delegations=to_routes, retained_logical_dispatch=retained,
                unchanged_actual_helper_bodies={n:sha(actual[n]) for n in unchanged},
                all_declared_guards_and_delegations_verified=True,
                historical_body_substituted_for_actual_body=False,
                original_numeric_resource_and_owner_recipes_must_execute=True,
                native_execution_performed=False,Torch_executed=False,runtime_qualification_transferred=False)


def original_command_route(bind, group):
    rt=runtime(bind)
    source=rt.actual_source(bind)
    canonical,inverse=rt.restore_canonical(source,bind)
    result=prove_routes(source,canonical,group)
    result['actual_current_source_inverse']=inverse
    return result


def original_owner_offset_path(actual, canonical):
    _, new=blocks(actual['so_tensor_live']);_, old=blocks(canonical['so_tensor_live'])
    extras={'encoded_f64','encoded_f32_valid','large_f32_offset'}
    need(set(new)==set(old)|extras,'complete empty-offset owner extension block set')
    for label in old:
        if label not in ('encoded_empty','ordinary_byte_guard'):
            need(new[label]['raw']==old[label]['raw'],'unchanged ordinary owner block: '+label)
    expected=(b'  v50:u64 = const() {"value":1073741824}\n'
              b'  v51:bool = compare.gt(ob_offset,v50)\n'
              b'  branch v51 large_f32_offset(ob_s,ob_row,ob_storage,ob_offset,ob_span) b8(ob_s,ob_row,ob_storage,ob_offset,ob_span)\n')
    need(''.join(new['ordinary_byte_guard']['lines']).encode()==expected,
         'only byte offsets above the original owner ceiling can enter the new helper')
    need(old['ordinary_byte_guard']['lines']==expected.decode().replace(
        'large_f32_offset(ob_s,ob_row,ob_storage,ob_offset,ob_span)','b7(ob_s)').splitlines(True),
        'complete original byte-limit condition and successful arguments retained')
    return dict(actual_so_tensor_live_sha256=sha(actual['so_tensor_live']),
                canonical_so_tensor_live_sha256=sha(canonical['so_tensor_live']),
                original_owner_byte_offset_domain=[0,1073741824],
                original_ordinary_offset_checks_and_all_success_arguments_unchanged=True,
                encoded_and_large_empty_offsets_are_outside_this_original_domain=True)


def resource_binary_path(actual, canonical):
    _, new=blocks(actual['binary']);_, old=blocks(canonical['binary'])
    extras={'unified_copysign','unified_copysign_dtype','unified_copysign_mixed','unified_copysign_same','unified_copysign32','unified_copysign64'}
    need(set(new)==set(old)|extras,'complete binary copysign extension block inventory')
    for label in old:
        raw=new[label]['raw']
        if raw!=old[label]['raw']:
            raw=raw.replace(b'failure() unified_copysign(s2,o2,l2,r2)',b'failure() route(s2,o2,l2,r2)',1)
        need(raw==old[label]['raw'],'all original binary blocks after guarded copysign extension: '+label)
    guard=new['unified_copysign']['lines']
    need(guard[-1]=='  branch uc_iscopy unified_copysign_dtype(uc_sc,uc_lc,uc_rc) route(uc_sc,uc_oc,uc_lc,uc_rc)\n',
         'all original binary arguments reach the retained route')
    proof=partition_guard(guard[:-1],'uc_oc','uc_iscopy',lambda op:op==16)
    need(actual['public_f64_binary']==canonical['public_f64_binary'], 'complete original mixed arithmetic route remains exact')
    proof.update(actual_binary_sha256=sha(actual['binary']),original_binary_operations=[1,2,3,4],
                 original_dtype_domain=[0,1,2,3],new_operation16_outcomes_require_separate_execution=True,
                 retained_mixed_route_sha256=sha(actual['public_f64_binary']))
    return proof


def resource_half_audit_path(actual, canonical, rt, bind):
    for name in ('dtype_audit','f64_dtype_audit','scalar_previous_dtype_audit','so_storage_live'):
        need(actual[name]==canonical[name], 'unchanged original audit/lookup body: '+name)
    path=HERE.parent/'half_view_owner_audit/geometry_v2/audit.hepta'
    template=rt.read(path,bind=bind)
    need(actual['half_dtype_audit']==functions(template)['half_dtype_audit'],
         'the actual Half audit is the explicitly bound complete geometry_v2 implementation')
    _, rows=blocks(actual['half_dtype_audit'])
    need(rows['start']['lines']==[
        '  prior:u64 = call(s) {"function":"f64_dtype_audit"}\n',
        '  zero:u64 = const() {"value":0}\n',
        '  failed:bool = compare.ne(prior,zero)\n',
        '  branch failed done(prior) begin(s)\n'], 'original complete F64 audit is called first and its error is preserved')
    lines=rows['inspect']['lines']; begin=lines.index('  half4:u64 = const() {"value":5}\n')
    need(lines[-1]=='  branch admitted4 no_ad(s4,index4,node4) next(s4,index4)\n',
         'the new Half checks have one explicit guarded entry')
    for dtype,live in itertools.product(range(4),(0,1,U64_MAX)):
        need(pure(lines[begin:-1],{'dtype4':dtype,'live4':live})[0]['admitted4'] is False,
             'none of the original dtype0/1/2/3 owner rows can enter new Half validation')
    need(rows['next']['lines']==[
        '  one7:u64 = const() {"value":1}\n',
        '  next7:u64 = int.add.wrap(index7,one7)\n',
        '  jump loop(s7,next7)\n'], 'the excluded old owner row advances without mutation')
    need(rows['success']['lines']==['  zero3:u64 = const() {"value":0}\n','  ret(zero3)\n'],
         'the additional scan succeeds after every original-domain row')
    return dict(actual_half_dtype_audit_sha256=sha(actual['half_dtype_audit']),
                reviewed_implementation_path=str(path),reviewed_implementation_sha256=sha(template),
                original_f64_audit_called_first=True,original_failure_returned_unchanged=True,
                new_owner_checks_require_live_dtype=[5,6],original_dtype_domain=[0,1,2,3],
                original_domain_rows_only_read_and_advance=True,
                complete_Half_BF16_owner_semantics_require_independent140_actual_witnesses=True)


def resource_original_domain(bind):
    rt=runtime(bind)
    source=rt.actual_source(bind)
    canonical,inverse=rt.restore_canonical(source,bind)
    actual,historical=functions(source),functions(canonical)
    path=HERE.parent/'fusion_resource_transition.py'
    raw=rt.read(path,bind=bind)
    helper=types.ModuleType('canonical800_historical_resource_paths')
    helper.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),helper.__dict__)
    historical_proof=helper.prove(canonical,bind)
    route=prove_routes(source,canonical,'resource7')
    owner=original_owner_offset_path(actual,historical)
    binary=resource_binary_path(actual,historical)
    audit=resource_half_audit_path(actual,historical,rt,bind)
    changed=('command_argument','dtype_audit','to_command','typed_command','typed_fill')
    need(tuple(historical_proof['changed_R4_obligations'])==changed,'all five original R4 source obligations retained')
    obligations={}
    for name in changed:
        old=historical_proof['obligations'][name]
        if name!='to_command':
            need(actual[name]==historical[name], 'complete actual original R4 wrapper remains byte exact: '+name)
        obligations[name]=dict(name=name,original_sha256=old['original_sha256'],
            actual_sha256=sha(actual[name]),actual_bytes=len(actual[name]),conditional_dtype_domain=[0,1,2,3],
            canonical800_historical_obligation=old, canonical800_body_sha256=sha(historical[name]),
            relation='actual body and separately verified original-domain delegation; historical proof nested explicitly',
            historical_body_substituted_for_actual_body=False)
    return dict(schema='heptatorch.canonical-current.actual-resource7-source-paths.v1',
        source_sha256=sha(source),functions=len(actual),
        actual_current_source_inverse=inverse,canonical800_source_paths=historical_proof,
        actual_original_command_route=route,actual_owner_offset_route=owner,
        actual_binary_original_domain_route=binary,actual_dtype_audit_original_domain=audit,
        changed_R4_obligations=list(changed),obligations=obligations,
        original_dtype_domain=[0,1,2,3],original_resource_requests_must_exclude_unary_opcode=3,
        original_numeric_or_resource_assertions_modified=False,
        historical_bodies_substituted_for_actual_bodies=False,
        native_executed=False,Torch_executed=False,runtime_qualification_transferred=False)


# Explicit successor entry points. The entire original helper above is preserved.
_complete_original_command_route = original_command_route
_complete_original_resource_original_domain = resource_original_domain

def _current_command_domain_implementation(bind):
    rt=runtime(bind)
    path=HERE/'command_domains_v1/api.py'
    raw=rt.read(path,bind=bind)
    module=types.ModuleType('_heptatorch_complete_original_command_api_v1')
    module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module

def _current_complete_original_command_route(bind,group):
    return _current_command_domain_implementation(bind).original_command_route(bind,Path(__file__).resolve(),group)

def _current_complete_original_resource_domain(bind):
    return _current_command_domain_implementation(bind).resource_original_domain(bind,Path(__file__).resolve())

original_command_route = _current_complete_original_command_route
resource_original_domain = _current_complete_original_resource_domain
