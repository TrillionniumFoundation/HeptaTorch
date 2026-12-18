"""Bind the original FE owner path across aggregate and linked-support units.

The two rounding leaves are defined in rng03, not in the aggregate runtime.
They are admitted through their complete original support unit and the actual
cold build's object/link chain. The historical exact-body proof remains intact;
the actual 3397 wrappers require a separate complete FE domain. This is source/build
admission only; the original
FE allocation, complete owner tables, tombstones and numerical recipe must
still be exercised against the actual executable.
"""
import hashlib
import json
from pathlib import Path
import re
import types

HERE = Path(__file__).resolve().parent
OWNER_CONTRACT = '1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54'
TOMBSTONE_CONTRACT = '5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262'
CANONICAL_SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
SUPPORT_PATH = 'tools/current_runtime/source/units/rng03.hepta'
SUPPORT_LEAVES = {'round_f16', 'round_bf16'}
LEAF_OPERATIONS = {
    'const', 'bit.and', 'bit.or', 'bool.and', 'bool.or', 'compare.eq',
    'compare.ne', 'compare.ge', 'compare.gt', 'compare.lt', 'int.add.wrap',
    'int.sub.wrap', 'int.shl.checked', 'int.shr.checked', 'select',
}


def need(value, message):
    if not value:
        raise ValueError('actual FE owner paths: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(re.finditer(
        rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {match[1].decode('ascii'): match[0] for match in matches}
    need(result and len(result) == len(matches), 'unique complete HIA function bodies')
    return result


def calls(raw):
    return [name.decode('ascii') for name in re.findall(
        rb'call\([^\n]*\)\s+\{"function":"([^"]+)"\}', raw)]


def selected_names(contract, tombstone):
    return sorted(set([
        *contract['function_identities'], *tombstone['functions'], 'half_mul_cast',
        *[name for names in contract['pure_subtrees_without_descriptor_constructors'].values()
          for name in names],
    ]))


def prove_bodies(source, canonical, support, contract, tombstone, names):
    """Check all requested bodies without filtering missing or changed names."""
    need(sha(canonical) == CANONICAL_SOURCE == contract['source_sha256']
         == tombstone['source']['sha256'], 'the separately identified complete canonical800 source')
    need(contract['schema'] == 'heptatorch.half-addsub.exact-fe-allocation-path.v2'
         and tombstone['schema'] == 'heptatorch.current800-half-FE-owner-source-contract.v1',
         'the exact original allocation and tombstone source contracts')
    requested = sorted(set(names))
    need(requested == selected_names(contract, tombstone) and len(requested) == 99,
         'all and only the complete99 contract-selected FE functions are required')
    old, actual, linked = functions(canonical), functions(source), functions(support)
    need(len(old) == tombstone['source']['functions'] == 800,
         'the historical source has its original800 complete functions')
    unit = contract['support_unit']
    need(unit['path'] == SUPPORT_PATH and len(support) == unit['bytes']
         and sha(support) == unit['sha256'] and len(linked) == 18
         and set(contract['support_function_identities']) == SUPPORT_LEAVES,
         'the exact complete original18-function rounding support unit')
    external = set(requested) - set(old)
    need(external == SUPPORT_LEAVES and set(requested) - set(actual) == external,
         'only the two declared linked leaves may be absent from either aggregate')
    need(not (SUPPORT_LEAVES & set(actual)) and not (SUPPORT_LEAVES & set(old)),
         'the two admitted rounding leaves are defined only by the linked support unit')
    aggregate = sorted(set(requested) - external)
    need(len(aggregate) == 97
         and all(actual[name] == old[name] for name in aggregate),
         'all97 selected actual aggregate bodies remain byte exact, with no substitution')

    actual_calls = {name: calls(raw) for name, raw in actual.items()}
    for name, expected in contract['function_identities'].items():
        raw = actual[name]
        need(expected == dict(bytes=len(raw), sha256=sha(raw), calls=actual_calls[name]),
             'actual allocation/publication/cleanup complete body and ordered calls: ' + name)
    for name, expected in tombstone['functions'].items():
        raw = actual[name]
        need(expected['bytes'] == len(raw) and expected['sha256'] == sha(raw)
             and expected['calls'] == sorted(set(actual_calls[name])),
             'actual constructor and retirement complete body and calls: ' + name)

    linked_report = {}
    for name in sorted(external):
        raw = linked[name]
        operations = sorted({op.decode('ascii') for op in re.findall(
            rb'^\s+\w+:\w+\s*=\s*([A-Za-z0-9_.]+)\(', raw, re.M)})
        identity = dict(bytes=len(raw), sha256=sha(raw), calls=calls(raw),
                        signature=raw.splitlines()[0].decode('ascii'), operations=operations)
        need(identity == contract['support_function_identities'][name]
             and not identity['calls'] and set(operations) <= LEAF_OPERATIONS,
             'the actual linked leaf has the exact original body and no owner/allocation calls: ' + name)
        actual_calls[name] = identity['calls']
        linked_report[name] = identity
    pure_subtrees = {}
    for root, expected in contract['pure_subtrees_without_descriptor_constructors'].items():
        pending, visited = [root], set()
        while pending:
            name = pending.pop()
            if name in visited:
                continue
            need(name in actual_calls and name in requested,
                 'all called FE subtree functions are explicitly admitted: ' + name)
            visited.add(name)
            pending.extend(actual_calls[name])
        need(sorted(visited) == expected and not visited.intersection({
            'typed_descriptor', 'scalar_previous_typed_descriptor',
            'typed_from_wire', 'scalar_previous_typed_from_wire'}),
            'the complete actual layout/copy/element subtree has no descriptor constructor: ' + root)
        pure_subtrees[root] = sorted(visited)
    return dict(
        selected_functions=99, aggregate_functions=97, linked_support_functions=2,
        actual_functions=len(actual), canonical_functions=len(old),
        unchanged_actual_body_sha256={name: sha(actual[name]) for name in aggregate},
        actual_linked_support_leaves=linked_report,
        actual_pure_subtrees_without_descriptor_constructors=pure_subtrees,
        unknown_names_discarded=False, changed_bodies_admitted=False,
        historical_bodies_substituted_for_actual_bodies=False,
    )


def runtime(bind):
    path = HERE / 'runtime.py'
    raw = bind(path)
    module = types.ModuleType('canonical_current_FE_runtime')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    module.configuration(bind)
    return module


def actual3397_fe_domain(source, canonical, support, contract, tombstone, names, bind):
    """Bind the complete passing wrapper proof while preserving the old FE reader."""
    expected = {"fe_domain.py":{"bytes":47469,"sha256":"ab052f1a16a66bb1327fc5a11a663d7917a12e8c5676fb40cc9adcb441226e5f"},"fe_domain_basis.py":{"bytes":30519,"sha256":"f4d033b5c1ee52746d9206deb2e3c474f88d7452fbe1b8d52669ce76afa1bf70"},"fe-domain-inverse.json":{"bytes":34941,"sha256":"50caa1ebe5af7dbc04b94e93b64868779de24371bfdae9b746beed900c07a328"},"fe_routes_basis.py":{"bytes":10401,"sha256":"82deed4509ad86400edb7bd4b8b6d843080b0d57c363d69409ca540604a732ac"},"fe_partition.py":{"bytes":5380,"sha256":"d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"},"bounded_guard.py":{"bytes":12301,"sha256":"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"}}
    raw = {}
    for name, pin in expected.items():
        value = bind(HERE / name, pin["sha256"])
        need(len(value) == pin["bytes"], "complete current FE domain dependency: " + name)
        raw[name] = value
    inverse = json.loads(raw["fe-domain-inverse.json"])
    need(dict(bytes=len(raw["fe_domain.py"]), sha256=sha(raw["fe_domain.py"])) == inverse["derived"]
         and dict(bytes=len(raw["fe_domain_basis.py"]), sha256=sha(raw["fe_domain_basis.py"])) == inverse["original"],
         "complete derived and original FE proof identities")
    restored = raw["fe_domain.py"].decode()
    for edit in reversed(inverse["edits"]):
        offset = edit["offset"]
        need(restored[offset:offset + len(edit["after"])] == edit["after"], "entire FE inverse stage")
        restored = restored[:offset] + edit["before"] + restored[offset + len(edit["after"]):]
    need(restored.encode() == raw["fe_domain_basis.py"], "whole original FE proof source restored")
    module = types.ModuleType("actual3397_original99_fe_domain")
    module.__file__ = str(HERE / "fe_domain.py")
    exec(compile(raw["fe_domain.py"], module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    result = module.prove_bodies(source, canonical, support, contract, tombstone, names)
    need(result["selected_functions"] == 99 and result["aggregate_functions"] == 97
         and result["linked_support_functions"] == 2 and result["actual_functions"] == 3397
         and not result["unknown_names_discarded"] and not result["historical_bodies_substituted_for_actual_bodies"]
         and result["actual_FE_domain"]["unfinished_branches"] == 0
         and result["actual_FE_domain"]["discarded_branches"] == 0,
         "complete original FE population and every actual wrapper branch")
    for name, value in raw.items():
        need(bind(HERE / name, expected[name]["sha256"]) == value, "complete FE dependency unchanged")
    result["whole_original_FE_proof_source_inverse_exact"] = True
    return result


def actual_fe_owner_paths(names, bind):
    rt = runtime(bind)
    repository = HERE.parents[2]
    contract = json.loads(rt.read(repository / 'tools/current_runtime/half_addsub_fe_owner_contract.json',
                                  OWNER_CONTRACT, bind))
    tombstone = json.loads(rt.read(repository / 'tools/current_runtime/half_addsub_fe_tombstone_contract.json',
                                   TOMBSTONE_CONTRACT, bind))
    profile = rt.profile(bind)
    directory = Path(profile['build_directory'])
    # Reuse the complete original cold-build reader, with only its explicitly
    # derived current manifest/image/object identities.  This checks every17
    # object and compiler process, exact linker request, output ELF and EOFs.
    built, canonical, inverse = rt.bind_actual_build(directory, types.SimpleNamespace(bind=bind))
    source = rt.read(directory / 'runtime.hepta', profile['source_sha256'], bind)
    unit = contract['support_unit']
    support = rt.read(repository / unit['path'], unit['sha256'], bind)
    actual_support = rt.read(directory / 'rng03.hepta', unit['sha256'], bind)
    need(actual_support == support, 'the actual linked rounding source is the entire original unit')
    result = actual3397_fe_domain(source, canonical, actual_support, contract, tombstone, names, bind)
    need(result['actual_functions'] == profile['functions'] == built['functions']
         and profile['units'] == len(built['units']) == 29
         and [row['name'] for row in built['units']] == profile['object_order']
         and {row['name']: row['object_sha256'] for row in built['units']} == profile['object_sha256'],
         'the actual aggregate and complete29-object build match their explicit profile')
    rows = [row for row in built['units'] if row['name'] == 'rng03']
    need(len(rows) == 1, 'exactly one actually linked rng03 object')
    linked = rows[0]
    obj = rt.read(directory / 'rng03.o', profile['object_sha256']['rng03'], bind)
    need(linked['source_sha256'] == unit['sha256']
         and linked['object_sha256'] == sha(obj) and linked['object_bytes'] == len(obj),
         'the declared rounding unit is bound to its actual compiled and linked object')
    return dict(result,
        schema='heptatorch.canonical-current.actual-FE-owner-paths.v1',
        actual_current_source_inverse=inverse,
        actual_source_sha256=sha(source), canonical_source_sha256=sha(canonical),
        native_sha256=profile['native_sha256'], build_sha256=profile['build_sha256'],
        owner_contract_sha256=OWNER_CONTRACT, tombstone_contract_sha256=TOMBSTONE_CONTRACT,
        support_unit_binding=dict(name='rng03', historical_path=unit['path'],
            actual_source_path=str(directory / 'rng03.hepta'), source_bytes=len(actual_support),
            source_sha256=sha(actual_support), object_bytes=len(obj), object_sha256=sha(obj),
            functions=18, complete_current_build_and_link_admitted=True, actual_object_count=29),
        scope='the original two exact Half/BF16 plus F32 FE packets and their full allocation/retirement path',
        original_numeric_FE_owner_and_tombstone_predicates_must_execute=True,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False,
    )
