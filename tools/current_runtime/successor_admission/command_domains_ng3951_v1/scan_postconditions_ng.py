"""Whole-body NG scan exclusions over the unchanged original nonfloating domain.

This checks actual HIA. Read-only callees may return arbitrary u64 values;
they are never assigned an invented success/failure. Every branch that remains
undetermined is rejected. The original memory-validity/owner checks remain
mandatory; this is not native execution or a replacement for those checks.
"""
import itertools
import json
import re
from _heptatorch_original_command_v1_common import need, sha
from _heptatorch_original_command_v1_lemmas import readonly_closure

U64 = (1 << 64) - 1

class Word:
    def __init__(self, name, low=0, high=U64):
        need(0 <= low <= high <= U64, 'sound unsigned-word interval')
        self.name, self.low, self.high = name, low, high

class Bool:
    pass

def bounds(x):
    need(type(x) is int or isinstance(x, Word), 'unsigned scalar comparison')
    return (x, x) if type(x) is int else (x.low, x.high)

def comparison(op, left, right):
    lo, hi = bounds(left); rlo, rhi = bounds(right)
    if op in ('eq', 'ne'):
        result = False if hi < rlo or rhi < lo else True if lo == hi == rlo == rhi else Bool()
        return (not result) if op == 'ne' and type(result) is bool else result
    if op == 'lt': return True if hi < rlo else False if lo >= rhi else Bool()
    if op == 'le': return True if hi <= rlo else False if lo > rhi else Bool()
    if op == 'gt': return comparison('lt', right, left)
    if op == 'ge': return comparison('le', right, left)
    raise ValueError('unadmitted comparison: ' + op)

def conjunction(op, args):
    need(len(args) == 2 and all(type(x) is bool or isinstance(x, Bool) for x in args), 'Boolean operands')
    if op == 'bool.and': return False if any(x is False for x in args) else True if all(x is True for x in args) else Bool()
    return True if any(x is True for x in args) else False if all(x is False for x in args) else Bool()

def whole_zero(bodies, G, root, prerequisite, *, known_zero=()):
    """All original dtype/require words, every prerequisite result, arbitrary rest."""
    closures = {}
    name, entry, blocks = G.parse(bodies[root])
    need(name == root and prerequisite in bodies, 'complete actual root/prerequisite')
    first = G.ASSIGN.fullmatch(blocks[entry][1][0])
    need(first is not None and first[3] == 'call' and json.loads(first[5])['function'] in (prerequisite,*known_zero), 'actual first structural or proved-zero call')
    rows = []
    # {0}, {1}, [2,2**64-1] is the entire u64 return domain, even if the
    # structural predicate itself were not Boolean. No outcome is omitted.
    for dtype, requires, partition in itertools.product((1, 2, 3), (0, 1), (0, 1, 2)):
        structural = partition if partition < 2 else Word('all-other-prerequisite-results', 2, U64)
        state = object(); node = Word('node', 1, 65535); pointer = ('descriptor', 0)
        block, incoming, steps = entry, (state, node), 0
        path, reads, calls, instructions = [], [], [], []
        while block is not None:
            params, lines = blocks[block]
            need(len(params) == len(incoming), 'complete block arity')
            env = dict(zip(params, incoming)); path.append(block)
            for position, line in enumerate(lines):
                steps += 1; need(steps <= 4096, 'original 4096-step limit')
                instructions.append(dict(block=block, source=line))
                ret = re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n', line)
                if ret:
                    need(position == len(lines)-1 and type(env[ret[1]]) is int and env[ret[1]] == 0, 'complete zero postcondition: '+root)
                    rows.append(dict(dtype=dtype, requires=requires, prerequisite_result_domain=[partition, partition] if partition < 2 else [2,U64], blocks=path, steps=steps, reads=reads, calls=calls, instructions=instructions, result=0))
                    block = None; break
                edge = G.EDGE.fullmatch(line)
                if edge:
                    need(position == len(lines)-1, 'complete terminator')
                    if edge[1]: target, spelling = edge[1], edge[2]
                    else:
                        condition = env[edge[3]]
                        need(type(condition) is bool, 'no guessed branch: '+root+'/'+block)
                        target, spelling = (edge[4],edge[5]) if condition else (edge[6],edge[7])
                    block, incoming = target, tuple(env[x] for x in spelling.split(',') if x); break
                m = G.ASSIGN.fullmatch(line); need(m is not None, 'complete SSA instruction')
                target, kind, op = m[1], m[2], m[3]
                args = tuple(env[x] for x in m[4].split(',') if x)
                extra = json.loads(m[5]) if m[5] else {}
                if op == 'const': value = extra['value']
                elif op == 'call':
                    callee = extra['function']; need(callee in bodies, 'whole actual callee')
                    if callee not in known_zero and callee not in closures:
                        closures[callee] = readonly_closure(bodies,callee,G)
                    calls.append(dict(function=callee, result_rule='arbitrary read-only u64'))
                    if callee == prerequisite:
                        need(args == (state,node), 'structural arguments'); value = structural
                        calls[-1]['result_rule'] = 'complete prerequisite result partition'
                    elif callee in known_zero:
                        need(args[:2] == (state,node), 'previously proved same-state/node zero postcondition'); value = 0
                        calls[-1]['result_rule'] = 'separately proved complete zero postcondition'
                    elif callee == 'dptr':
                        need(args == (state,node), 'same actual descriptor'); value = pointer
                    elif callee == 'getw':
                        need(args[0] is state, 'same actual state')
                        where = args[1]
                        if type(where) is tuple:
                            need(where[0] == 'descriptor' and where[1] % 8 == 0 and 0 <= where[1] <= 664, 'whole descriptor word')
                            offset = where[1]; reads.append(dict(origin='descriptor', offset=offset))
                            value = dtype if offset == 576 else requires if offset == 32 else Word('rank',0,4) if offset == 0 else Word('arbitrary-field-'+str(offset))
                        else:
                            need(type(where) is int and where in (0,24,3992,4000,4008), 'explicit actual state header read')
                            reads.append(dict(origin='state',offset=where)); value = Word('arbitrary-state-'+str(where))
                    elif callee == 'ranknmmad3128_dtype':
                        need(args == (dtype,), 'exact unchanged dtype argument')
                        vm = G.GuardVM(bodies, inline={callee}); value = vm.run(callee,args)
                        calls[-1].update(result_rule='complete actual finite dtype predicate', evidence=vm.evidence())
                    elif callee in ('native_softmin_protocol_public_count','so_version_live','scanad3845_selected','scanad3845_binding'):
                        if callee == 'native_softmin_protocol_public_count': need(len(args) == 1, 'public-count arity')
                        elif callee in ('scanad3845_selected','scanad3845_binding'): need(args == (state,node), 'same-state/node arbitrary read-only call')
                        else: need(len(args) == 2 and args[0] is state, 'same-state version reader')
                        value = Word('arbitrary-'+callee)
                    else: raise ValueError('undeclared read-only summary: '+callee)
                elif op == 'int.add.wrap':
                    if type(args[0]) is tuple:
                        need(args[0][0] == 'descriptor' and type(args[1]) is int, 'constant descriptor offset')
                        value = ('descriptor',(args[0][1]+args[1]) & U64)
                    else:
                        need(all(type(x) is int for x in args), 'concrete wrapping addition'); value = sum(args) & U64
                elif op.startswith('compare.'):
                    need(len(args) == 2 and not extra, 'pure comparison'); value = comparison(op[8:],*args)
                elif op in ('bool.and','bool.or'): value = conjunction(op,args)
                elif op == 'bit.or':
                    need(len(args) == 2 and all(type(x) is int or isinstance(x,Word) for x in args), 'pure arbitrary-word or')
                    value = args[0] | args[1] if all(type(x) is int for x in args) else Word('arbitrary-bit-or')
                elif op == 'int.shl.checked':
                    need(len(args) == 2 and all(type(x) is int for x in args) and 0 <= args[1] < 64 and args[0] << args[1] <= U64, 'defined concrete checked shift')
                    value = args[0] << args[1]
                elif op == 'select':
                    need(type(args[0]) is bool or isinstance(args[0],Bool), 'sound select condition')
                    if type(args[0]) is bool: value = args[1] if args[0] else args[2]
                    else:
                        need(kind == 'u64', 'arbitrary selected unsigned word'); value = Word('arbitrary-select')
                else: raise ValueError('unadmitted scalar postcondition operation: '+op)
                env[target] = value
            else: raise ValueError('missing whole-body terminator')
        need(len(rows) <= 18, 'exact complete partition denominator')
    need(len(rows) == 18, 'all old dtypes/requires and all structural results')
    return dict(status='PASS_WHOLE_NG_NONFLOATING_ZERO_POSTCONDITION',root=root,actual_sha256=sha(bodies[root]),cases=len(rows),rows=rows,kind_domain='all-u64',all_other_descriptor_words_arbitrary=True,prerequisite=prerequisite,complete_reached_callee_read_only_closures=closures,unreached_callees_not_claimed_read_only=True,actual_owner_memory_and_trap_checks_still_required=True,native_executed=False)

def prove(bodies, previous, G):
    need(bodies['ranknmmad3128_dtype'] == previous['ranknmmad3128_dtype'], 'whole original nonfloating dtype predicate retained')
    reports = {
        'scanad3845_basic': whole_zero(bodies,G,'scanad3845_basic','scanad3845_geometry'),
        'scanad3845_view_state': whole_zero(bodies,G,'scanad3845_view_state','u1542_rankn_adview_geometry_valid'),
    }
    def derived(root):
        state = G.Symbol('original-state'); node = G.Symbol('original-node',minimum=1,maximum=65535)
        delegates = {}
        for name in reports:
            def zero(args, name=name):
                need(args[:2] == (state,node), 'same old nonfloating descriptor in '+name)
                need(len(args) == (3 if name == 'scanad3845_gradient' else 2), 'complete zero-lemma argument arity')
                if len(args) == 3: need(args[2] == 0, 'zero scratch for gradient lemma')
                return 0
            delegates[name] = zero
        vm = G.GuardVM(bodies,delegates=delegates,inline=set(bodies)-set(delegates))
        args = (state,node,0) if root == 'scanad3845_gradient' else (state,node)
        result = vm.run(root,args)
        need(result == 0, 'complete derived nonfloating zero postcondition: '+root)
        reports[root] = dict(status='PASS_WHOLE_NG_DERIVED_NONFLOATING_ZERO_POSTCONDITION',root=root,actual_sha256=sha(bodies[root]),dependencies=list(delegates),evidence=vm.evidence(),dtype_domain=[1,2,3],requires_domain=[0,1],kind_domain='all-u64',native_executed=False)
    for root in ('scanad3845_leaf_body','scanad3845_plain_body','scanad3845_leaf_strict','scanad3845_plain','scanad3845_gradient','scanad3845_node_local'):
        derived(root)
    # The leaf's old descriptor-validity predicate may return any u64. Its
    # actual dtype conjunction still excludes all original nonfloating types.
    # A scan-kind route calls the inherited descriptor-validity function. It
    # contains reachable error writers in its full graph and is not given a
    # read-only summary here. Scan-kind population remains a separate gate.
    return reports
