"""Bind the original FE owner path across aggregate and linked-support units.

The two rounding leaves are defined in rng03, not in the aggregate runtime.
They are admitted through their complete original support unit and the actual
cold build's object/link chain.  The complete original97 selection now proves
88 unchanged bodies and nine explicit source domains. This remains source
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


def prove_bodies(source, canonical, support, contract, tombstone, names, *, bind=None):
    repository = HERE.parents[2]
    path = repository / 'tools/current_runtime/training_fma3395_int64_full35_fe_v1/fe_domains_bridge.py'
    raw = bind(path) if bind is not None else path.read_bytes()
    need(len(raw) == 8986 and sha(raw) == '3bc640c76c9286daba74d21e9bf0cef2d355f5a0d16ad6011b7069547a88643b', 'the entire independent I64 FE bridge with unmodified original proof')
    module = types.ModuleType('complete_current_FE97_domains')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module.prove_bodies(source, canonical, support, contract, tombstone, names, bind=bind)


def runtime(bind):
    path = HERE / 'runtime.py'
    raw = bind(path)
    module = types.ModuleType('canonical_current_FE_runtime')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    module.configuration(bind)
    return module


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
    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names, bind=bind)
    need(result['actual_functions'] == profile['functions'] == built['functions']
         and profile['units'] == len(built['units']) == 17
         and [row['name'] for row in built['units']] == profile['object_order']
         and {row['name']: row['object_sha256'] for row in built['units']} == profile['object_sha256'],
         'the actual aggregate and complete17-object build match their explicit profile')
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
            functions=18, complete17_object_build_and_link_admitted=True),
        scope='the original two exact Half/BF16 plus F32 FE packets and their full allocation/retirement path',
        original_numeric_FE_owner_and_tombstone_predicates_must_execute=True,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False,
    )
