"""Re-execute the complete frozen FE proof on the actual retained800 source.

The historical capture is not substituted for current source. The complete
original proof package remains frozen, including every assertion and control.
This entry validates all 3632 current declarations before passing those exact
bodies to the original engine. This is a source gate, not numerical credit.
"""
from pathlib import Path
import hashlib
import json
import re
import types

HERE = Path(__file__).resolve().parent
SOURCE = (11423800, '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
CANONICAL = (2664217, 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
BASIS_DOMAIN = (17966, '6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72')
BASIS_LOCK = (1753, 'adb996145d25a91e0299275f87b0455378e552eac1d0acace59792b3403880b4')


def need(value, message):
    if not value:
        raise ValueError('actual retained800 FE source domains: ' + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def checked(raw, expected, label):
    need(type(raw) is bytes and identity(raw) == dict(bytes=expected[0], sha256=expected[1]), label)
    return raw


def module(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def prove_bodies(source, canonical, support, owner, tombstone, names, *, bind=None):
    need(__debug__, 'all original and current source assertions enabled')
    read = bind if bind is not None else lambda p: Path(p).read_bytes()
    source_inputs = {}

    def read_once(path):
        path = Path(path)
        raw = read(path)
        if str(path) in source_inputs:
            need(source_inputs[str(path)] == raw, 'same complete helper on repeated read')
        source_inputs[str(path)] = raw
        return raw

    basis = HERE / 'basis-fe97'
    lock = read_once(basis / 'source-lock.json')
    checked(lock, BASIS_LOCK, 'the complete unchanged original proof source lock')
    raw_domain = read_once(basis / 'source_domains.py')
    checked(raw_domain, BASIS_DOMAIN, 'the complete unchanged original proof entry')
    S = module(basis / 'source_domains.py', raw_domain, 'retained800_original_complete_FE_domains')
    raw, derivation, P, G, E = S.package(read_once)
    checked(source, SOURCE, 'whole actual retained800 compiled source')
    checked(canonical, CANONICAL, 'whole separate original800 source')
    actual, old, linked = S.functions(source), S.functions(canonical), S.functions(support)
    need(len(actual) == 3632 and len(old) == 800 and len(linked) == 18,
         'complete current, historical and linked inventories remain separate')
    need(owner == json.loads(raw['owner-contract.json'])
         and tombstone == json.loads(raw['tombstone-contract.json']),
         'both whole original allocation and retirement contracts')
    capture = dict(actual={n:dict(body=b.decode('ascii'), bytes=len(b), sha256=S.sha(b), calls=S.calls(b))
                           for n,b in actual.items()},
                   fe_names=S.selected_names(owner,tombstone), fe_contract=owner,
                   tombstone_contract=tombstone, actual_source=identity(source))
    requested = S.original_contracts(capture, owner, tombstone, names)
    need(set(requested) - set(old) == S.LEAVES
         and set(requested) - set(actual) == S.LEAVES
         and not (S.LEAVES & set(actual)) and not (S.LEAVES & set(old)),
         'only the original two rounding leaves are linked outside either aggregate')
    aggregate = sorted(set(requested) - S.LEAVES)
    changed = sorted(n for n in aggregate if actual[n] != old[n])
    need(len(aggregate) == 97 and changed == S.CHANGED,
         'all88 exact original bodies and precisely the original nine explicit variants')
    for name, expected in owner['function_identities'].items():
        b = old[name]
        need(expected == dict(bytes=len(b),sha256=S.sha(b),calls=S.calls(b)),
             'complete original allocation/publication/cleanup identity: ' + name)
    for name, expected in tombstone['functions'].items():
        b = old[name]
        need(expected['bytes'] == len(b) and expected['sha256'] == S.sha(b)
             and expected['calls'] == sorted(set(S.calls(b))),
             'complete original descriptor retirement identity: ' + name)
    primitives = ('dptr','getw','so_uget','object_address','so_slot_lookup','so_slot_at',
                  'so_handle','so_slot_new','descriptor_page','scalar_previous_typed_descriptor','alloc')
    for name in primitives:
        need(actual[name] == old[name], 'whole original reader/allocation primitive: ' + name)
    edits = {n:S.whole_edits(old[n],actual[n]) for n in
             ('retained_publish_original','scalar_previous_typed_from_wire','to_view_base_release')}
    need({n:len(v['edits']) for n,v in edits.items()} == {
        'retained_publish_original':2,'scalar_previous_typed_from_wire':1,'to_view_base_release':1},
         'the whole original2+1+1 body changes and complete inverses')
    unit = owner['support_unit']
    need(unit['path'] == 'tools/current_runtime/source/units/rng03.hepta'
         and len(support) == unit['bytes'] and S.sha(support) == unit['sha256']
         and set(owner['support_function_identities']) == S.LEAVES,
         'the entire original18-function linked unit')
    callgraph = {n:S.calls(b) for n,b in actual.items()}
    leaves = {}
    for name in sorted(S.LEAVES):
        b = linked[name]
        operations = sorted({o.decode() for o in re.findall(
            rb'^\s+\w+:\w+\s*=\s*([A-Za-z0-9_.]+)\(',b,re.M)})
        row = dict(bytes=len(b),sha256=S.sha(b),calls=S.calls(b),
                   signature=b.splitlines()[0].decode(),operations=operations)
        need(row == owner['support_function_identities'][name] and not row['calls']
             and set(operations) <= S.LEAF_OPERATIONS,
             'complete scalar-only original linked leaf: ' + name)
        leaves[name] = row
        callgraph[name] = row['calls']
    subtrees = {}
    for root, original in owner['pure_subtrees_without_descriptor_constructors'].items():
        expected = set(original) | ({'rankn_previous_valid'} if 'valid' in original else set())
        todo, visited = [root], set()
        while todo:
            name = todo.pop()
            if name in visited:
                continue
            need(name in callgraph and name in expected,
                 'complete actual pure subtree without discarded callees: ' + name)
            visited.add(name)
            todo.extend(callgraph[name])
        need(visited == expected and not visited & {
            'typed_descriptor','scalar_previous_typed_descriptor','typed_from_wire','scalar_previous_typed_from_wire'},
             'whole original pure subtree and the exact proved valid alias')
        subtrees[root] = sorted(visited)
    complete_closure, todo = set(), list(requested)
    while todo:
        name = todo.pop()
        if name in complete_closure:
            continue
        need(name in callgraph, 'all selected-function callees are physically defined: ' + name)
        complete_closure.add(name)
        todo.extend(callgraph[name])
    need(len(complete_closure) == 459, 'whole actual transitive selected-function closure')
    E.configure(capture, old, G, P)
    proof = E.run_all()
    controls = module(basis/'corruption_controls.py',raw['corruption_controls.py'],
                      'retained800_original_all18_FE_corruption_controls')
    corruption = controls.run(capture,old,P.load_guard,P,raw['engine.py'])
    need(corruption['count'] == 18 and corruption['all_rejected'],
         'all18 original corruptions still refused on current complete source')
    for path, original in source_inputs.items():
        need(read(Path(path)) == original, 'entire source helper unchanged through actual proof: ' + path)
    return dict(
        schema='heptatorch.original35.retained800.actual-complete-FE-source-domain.v1',
        status='PASS_COMPLETE_FE99_CURRENT_SOURCE_GATE_ONLY',
        actual_source=identity(source), canonical_source=identity(canonical),
        actual_functions=3632,canonical_functions=800,selected_functions=99,
        aggregate_functions=97,linked_support_functions=2,
        unchanged_actual_body_sha256={n:S.sha(actual[n]) for n in aggregate if n not in changed},
        changed_selected_functions={n:identity(actual[n]) for n in changed},
        changed_body_count=9,whole_body_edits=edits,
        source_domain_proof=proof,corruption_controls=corruption,
        actual_linked_support_leaves=leaves,
        actual_pure_subtrees_without_descriptor_constructors=subtrees,
        actual_complete_selected_closure={n:dict(identity(actual[n] if n in actual else linked[n]),
                                                calls=callgraph[n]) for n in sorted(complete_closure)},
        unchanged_abstract_primitive_sha256={n:S.sha(actual[n]) for n in primitives},
        original_guard_derivation=derivation,
        entire_original_engine_unchanged=True,entire_original18_controls_unchanged=True,
        original_full84_descriptor_and_three_constructor_contract_unchanged=True,
        original_bounds=dict(max_steps=4096,max_depth=128,maximum_leaves=64,maximum_attempts=255),
        source_inputs={p:identity(b) for p,b in sorted(source_inputs.items())},
        current_actual_bodies_passed_to_original_engine=True,
        old_capture_used_as_current_source=False,unknown_names_discarded=False,
        changed_bodies_admitted=True,historical_bodies_substituted_for_actual_bodies=False,
        source_admission_only=True,physical_actual_source_and_complete_support_bound=True,
        physical_cold_build_bound=False,original_numeric_predicates_still_required=True,
        native_execution_performed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
