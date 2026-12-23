"""Complete original FE99 source gate for frozen joint-v6.
All original contracts, packets, fields, guard bounds and negative-control roles
remain.  New actual dispatch and lifetime domains use explicitly derived source
proofs; the old engine and controls remain intact as the reversible basis.
No native or numerical qualification is created by this source gate.
"""
from pathlib import Path
import hashlib
import gzip
import json
import re
import types

HERE = Path(__file__).resolve().parent
SOURCE = (13054963, '5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379')
CANONICAL = (2664217, 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
BASIS_DOMAIN = (17966, '6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72')
BASIS_LOCK = (1753, 'adb996145d25a91e0299275f87b0455378e552eac1d0acace59792b3403880b4')
BASIS_CURRENT = (10049, '6275e64f6d0162d0f02a1de84a83244c7f3b8f598ec65cee7eaddfbe3849de23')
PREVIOUS = (11423800, '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
JOINT_LOCK = (1835, '0c5d5b327980a40eaad25da96e0394a7b0963e3994e57d38f28e1a06cac56e8a')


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
    raw, derivation, P, G, original_engine = S.package(read_once)
    joint_lock_raw = read_once(HERE/'joint-source-lock.json')
    checked(joint_lock_raw, JOINT_LOCK, 'all complete joint source additions')
    joint_lock = json.loads(joint_lock_raw)
    need(joint_lock['schema']=='heptatorch.fe97-joint-source-lock.v1','joint helper lock schema')
    joint_raw = {}
    for relative, expected in joint_lock['files'].items():
        path = Path(relative)
        need(not path.is_absolute() and '..' not in path.parts,'closed joint source path')
        blob=read_once(HERE/path)
        checked(blob,(expected['bytes'],expected['sha256']),'complete joint helper '+relative)
        joint_raw[relative]=blob
    I=module(HERE/'joint_inventory.py',joint_raw['joint_inventory.py'],'joint_FE_complete_inventory')
    E=module(HERE/'joint_engine.py',joint_raw['joint_engine.py'],'joint_FE_complete_domains')
    F=module(HERE/'prestate_source.py',joint_raw['prestate_source.py'],'joint_FE_original_prestate')
    helper_derivation=json.loads(joint_raw['JOINT_DERIVATION.json'])
    for name, previous_name in (('joint_engine.py','engine.py'),
                                ('current_controls.py','corruption_controls.py')):
        I.reconstruct(raw[previous_name],joint_raw[name],helper_derivation['helpers'][name])
    self_raw=read_once(HERE/'current_fe_domains.py')
    basis_current=read_once(HERE/'basis-current-fe-entry.py')
    checked(basis_current,BASIS_CURRENT,'whole frozen previous current entry')
    entry_derivation=json.loads(read_once(HERE/'ENTRY_DERIVATION.json'))
    I.reconstruct(basis_current,self_raw,entry_derivation)
    previous_source=gzip.decompress(joint_raw['previous-runtime.hepta.gz'])
    checked(previous_source,PREVIOUS,'whole separately retained original3632 source basis')
    previous=S.functions(previous_source)
    checked(source, SOURCE, 'whole actual retained800 compiled source')
    checked(canonical, CANONICAL, 'whole separate original800 source')
    actual, old, linked = S.functions(source), S.functions(canonical), S.functions(support)
    need(len(actual) == 3950 and len(old) == 800 and len(linked) == 18,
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
    need(len(aggregate) == 97 and changed == I.CHANGED
         and sorted(n for n in aggregate if previous[n]!=old[n]) == S.CHANGED,
         'original97 retained, all original nine variants separately bound, all18 current variants explicit')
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
    manifest=json.loads(joint_raw['JOINT_CLOSURE.json'])
    edits=manifest['selected_current_body_edits']
    for name in changed:
        I.reconstruct(old[name],actual[name],edits[name])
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
    inventory=I.prove(actual,old,previous,linked,owner,requested,manifest,S)
    subtrees={n:row['current'] for n,row in inventory['pure_constructor_free_closures'].items()}
    complete_closure=set(inventory['current_complete_closure'])
    capture['original_prestate_freshness']=F.prove(actual,old,owner,tombstone,read=read_once)
    E.configure(capture, old, G, P)
    proof = E.run_all()
    controls = module(HERE/'current_controls.py',joint_raw['current_controls.py'],
                      'joint_original_all18_FE_corruption_roles')
    corruption = controls.run(capture,old,P.load_guard,P,joint_raw['joint_engine.py'])
    need(corruption['count'] == 18 and corruption['all_rejected'],
         'all18 original corruption roles still refused on current complete source')
    original_control_names=re.findall(r'reject\("([^"]+)"',raw['corruption_controls.py'].decode())
    need([row['name']for row in corruption['controls']]==original_control_names,
         'exact original18 negative roles in their original order')
    extra=module(HERE/'additional_controls.py',joint_raw['additional_controls.py'],
                 'joint_FE_additional_guard_controls')
    additional_controls=extra.run(capture,old,P.load_guard,P,joint_raw['joint_engine.py'])
    need(additional_controls['count']==8 and additional_controls['all_rejected'],
         'all eight additional joint-only source corruptions rejected')

    for path, original in source_inputs.items():
        need(read(Path(path)) == original, 'entire source helper unchanged through actual proof: ' + path)
    return dict(
        schema='heptatorch.original35.retained800.actual-complete-FE-source-domain.v1',
        status='PASS_COMPLETE_FE99_CURRENT_SOURCE_GATE_ONLY',
        actual_source=identity(source), canonical_source=identity(canonical),
        actual_functions=3950,canonical_functions=800,selected_functions=99,
        aggregate_functions=97,linked_support_functions=2,
        unchanged_actual_body_sha256={n:S.sha(actual[n]) for n in aggregate if n not in changed},
        changed_selected_functions={n:identity(actual[n]) for n in changed},
        changed_body_count=len(changed),whole_body_edits=edits,
        full_original_and_current_closure_inventory=inventory,
        original_prestate_freshness=capture['original_prestate_freshness'],
        source_domain_proof=proof,corruption_controls=corruption,
        additional_joint_corruption_controls=additional_controls,
        actual_linked_support_leaves=leaves,
        actual_pure_subtrees_without_descriptor_constructors=subtrees,
        actual_complete_selected_closure={n:dict(identity(actual[n] if n in actual else linked[n]),
                                                calls=callgraph[n]) for n in sorted(complete_closure)},
        unchanged_abstract_primitive_sha256={n:S.sha(actual[n]) for n in primitives},
        original_guard_derivation=derivation,
        original_engine_basis_unchanged=True,original18_control_basis_unchanged=True,
        actual_proof_engine_explicitly_extended=True,original18_control_roles_preserved=True,
        current_negative_sites_explicitly_adapted=helper_derivation['control_site_rationale'],
        whole_helper_derivation=helper_derivation,whole_entry_derivation=entry_derivation,
        original_full84_descriptor_and_three_constructor_contract_unchanged=True,
        original_bounds=dict(max_steps=4096,max_depth=128,maximum_leaves=64,maximum_attempts=255),
        source_inputs={p:identity(b) for p,b in sorted(source_inputs.items())},
        current_actual_bodies_passed_to_explicitly_derived_complete_engine=True,
        old_capture_used_as_current_source=False,unknown_names_discarded=False,
        changed_bodies_admitted=True,historical_bodies_substituted_for_actual_bodies=False,
        source_admission_only=True,physical_actual_source_and_complete_support_bound=True,
        physical_cold_build_bound=False,original_numeric_predicates_still_required=True,
        native_execution_performed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
