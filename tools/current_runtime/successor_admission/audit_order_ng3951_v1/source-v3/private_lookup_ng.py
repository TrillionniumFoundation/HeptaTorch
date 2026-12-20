"""Counter-independent old-rank private lookup, over complete actual SSA.

The extra validators are evaluated as arbitrary *returning* read-only calls.
Their possible results are partitioned over all u64, not guessed as false.
Memory validity and absence of a native trap remain separate prerequisites.
The original GuardVM and its 4096/128 limits are unchanged.
"""
import itertools, json, re
from _heptatorch_original_command_v1_common import need, sha
from _heptatorch_original_command_v1_lemmas import readonly_closure

ROOTS = ('private_tensor', 'rankn_views_base_private',
         'u1542_rankn_adview_private_base', 'rankn_adview_common_private_base')
OPAQUE = ('typedview2765_view_valid', 'strided60015_node_valid',
          'rankn_clone_ad_copy_valid', 'retainedlayout_leaf_valid')
INLINE = set(ROOTS) | {
    'owned_rankn_adam_previous_private_tensor',
    'typedview2765_previous_private_tensor',
    'typedclone2711_previous_private_tensor',
    'rankn_clone_ad_previous_private_tensor',
    'strided60015_previous_private_tensor', 'ua2019_private_tensor',
    'ua_family', 'tmv_previous_views_base_private',
    'strided60015_previous_rankn_adview_common_private_base',
}


def type_closure(a, P, names):
    definitions = {('actual', n): b for n, b in a.items()}
    resolutions = {}
    for n in names:
        for c in re.findall(rb'\{"function":"([^"]+)"\}', a[n]):
            c = c.decode(); need(c in a, 'complete selected callee: '+c)
            resolutions[(('actual', n), c)] = ('actual', c)
    return {n: P.type_proof(('actual', n), a[n], definitions, resolutions)
            for n in sorted(names)}


def prove(a, h, G, P):
    alias = a['rankn_previous_private_tensor']
    normalized = alias.replace(b'fn rankn_previous_private_tensor(',
                               b'fn private_tensor(', 1)
    need(normalized == h['private_tensor'],
         'entire canonical private lookup retained, no omitted byte')
    need(h['private_tensor'].replace(b'fn private_tensor(',
         b'fn rankn_previous_private_tensor(', 1) == alias,
         'entire forward private alias reconstruction')
    closures = {n: readonly_closure(a, n, G) for n in OPAQUE}
    selected = set(INLINE) | {'rankn_previous_private_tensor'}
    for proof in closures.values(): selected.update(proof['complete_functions'])
    types = type_closure(a, P, selected)
    rows = []
    bounds = ((0, 0), (1, 1), (2, G.U64_MAX))
    need(bounds[0][0] == 0 and bounds[-1][1] == G.U64_MAX
         and all(x[1]+1 == y[0] for x,y in zip(bounds,bounds[1:])),
         'all returning u64 validator outcomes, including nonboolean values')
    for root in ROOTS:
        for present in (False, True):
            for parts in itertools.product(range(3), repeat=len(OPAQUE)):
                state = G.Symbol('same-state')
                node = G.Symbol('same-node', minimum=1, maximum=65535)
                inc = G.Symbol('same-incarnation', minimum=1)
                pointer = G.Symbol('same-descriptor', minimum=1)
                inherited = pointer if present else 0
                calls = []
                def core(args):
                    need(args == (state,node,inc), 'same complete lookup inputs')
                    calls.append(('canonical-private', args)); return inherited
                def getw(args):
                    need(args[0] == state, 'same actual state')
                    if args[1] == 4088: return 0
                    need(present and args[1] == pointer,
                         'only original rank or explicit family header read')
                    return G.Symbol('original-rank', minimum=0, maximum=4)
                def oracle(name, part):
                    def call(args):
                        need(args == (state,node), 'exact read-only validator inputs')
                        calls.append((name, args))
                        lo, hi = bounds[part]
                        return lo if lo == hi else G.Symbol(name+'-other', minimum=lo, maximum=hi)
                    return call
                delegates = {n: oracle(n,k) for n,k in zip(OPAQUE,parts)}
                delegates['rankn_previous_private_tensor'] = core
                vm = G.GuardVM(a, inline=INLINE, readers={'getw':getw},
                               delegates=delegates)
                result = vm.run(root, (state,node,inc))
                need(result == inherited, 'every partition returns exact old pointer or zero')
                need(any(n == 'canonical-private' for n,_ in calls),
                     'actual path really invokes original lookup')
                rows.append(dict(root=root, canonical_present=present,
                    validator_domains={n:list(bounds[k]) for n,k in zip(OPAQUE,parts)},
                    returns_exact_canonical=True, evidence=vm.evidence()))
    need(len(rows)==648, 'fixed complete four-root/2/3^4 population')
    return dict(schema='heptatorch.ng-private-lookup-counter-lemma.v1',
        status='PASS_CONDITIONAL_RETURNING_PRIVATE_LOOKUP_LEMMA',
        whole_alias_inverse=dict(actual_sha256=sha(alias),
            canonical_sha256=sha(h['private_tensor']), forward=True, inverse=True),
        whole_typed_ssa=types, arbitrary_read_only_validators=closures,
        complete_outcome_domains=[list(x) for x in bounds], cases=len(rows), rows=rows,
        conclusion=('For rank 0..4 and UA family 0, each of the four actual wrappers '
                    'returns exactly the canonical private pointer or zero. Extra '
                    'read-only validator outcomes may depend arbitrarily on field 616 '
                    'or other state without affecting this returned result.'),
        explicit_prerequisites=[
            'Canonical private lookup repeats with identical arguments and result.',
            'Every accepted canonical descriptor has rank in 0..4; UA family is 0.',
            'Every reached load and checked arithmetic terminates without a native trap.',
            'Descriptor counter and error-word writes do not alias ordinary owner fields.',
            'Ordinary owner-offset source proof establishes canonical so_tensor_live path.',
        ],
        original_guard_limits=dict(max_steps=4096,max_depth=128),
        native_executed=False, source33_qualified=False)
