"""Actual2077 SOURCE and both complete38-object builds for the independent F64 successor."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = 'tests/f64_view/source-contract2077.json'
PAIR = 'tools/ci/f64_view2077_unknown_suffix_v2/readonly_pair.py'
SOURCE = {'bytes':6533180,'sha256':'faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8','git_blob_sha1':'d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38'}
ELF = {'bytes':7999488,'sha256':'93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56','git_blob_sha1':'18327181441916408cfb5fd87723ec398ecd8032'}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def unique(pairs):
    result = {}
    for key,value in pairs:
        need(key not in result,'duplicate contract member: '+key)
        result[key] = value
    return result

def module(repository, relative, records, inputs, name):
    path = repository/relative
    expected = records[relative]
    raw = inputs.bind(path,expected['sha256'])
    need(pin(raw) == {k:expected[k] for k in ('bytes','sha256','git_blob_sha1')},
         'whole exact module: '+relative)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value

def admit(repository, build, build_sha, inputs):
    repository,build = Path(repository).resolve(strict=True),Path(build).resolve(strict=True)
    need(repository == ROOT and __debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3,12),
         'real isolated CPython3.12 supervisor in its own canonical staged repository')
    expected_contract = inputs.expected_source_contract_sha256
    need(type(expected_contract) is str and len(expected_contract) == 64
         and all(c in '0123456789abcdef' for c in expected_contract),
         'explicit externally fixed whole source-contract SHA')
    raw = inputs.bind(repository/CONTRACT,expected_contract)
    contract = json.loads(raw,object_pairs_hook=unique)
    need(contract['schema'] == 'heptatorch.f64-view2077.source-contract.v1'
         and contract['source'] == SOURCE and contract['elf'] == ELF
         and contract['counts'] == dict(tensor_cases=1124,native_sessions=1175,
             accepted=852,geometry_errors=272,protocol_controls=19,
             protocol_refusals=17,protocol_view_successors=2,owner_controls=44,
             allocation_families=3,metadata_fields=15,raw_metadata_fields=13)
         and CONTRACT not in contract['files']
         and contract['contract_digest_passed_by_actual_cli'] is True,
         'fixed original plan and two explicit view successors; no digest cycle')
    files = contract['files']
    for relative,expected in sorted(files.items()):
        path = repository/relative
        need(not Path(relative).is_absolute() and '..' not in Path(relative).parts
             and path.resolve(strict=True) == path and not path.is_symlink(),
             'canonical source member: '+relative)
        body = inputs.bind(path,expected['sha256'])
        need(pin(body) == {k:expected[k] for k in ('bytes','sha256','git_blob_sha1')}
             and stat.S_IMODE(path.stat().st_mode) == expected['mode'],
             'whole source bytes and exact staged mode: '+relative)
    for folder in ('f64_view','numeric_predicates','half_logical'):
        actual = {path.relative_to(repository).as_posix()
            for path in (repository/'tests'/folder).iterdir() if path.is_file()}
        expected = {path for path in files if Path(path).parent == Path('tests')/folder}
        if folder == 'f64_view':
            expected.add(CONTRACT)
        need(actual == expected,'complete original family directory population: '+folder)
    inputs.bind(Path(sys.executable).resolve(strict=True))
    need(build.name == 'native' and build.parent.name == 'first',
         'the actual first complete cold build native directory')
    cold_root = build.parent.parent
    pair = module(repository,PAIR,files,inputs,'f64_view2077_complete_pair_reader')
    result = pair.verify(repository,cold_root/'source',cold_root/'first',cold_root/'second')
    need(result['status'] == 'PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY'
         and result['source'] == SOURCE and result['functions'] == 2077
         and result['blocks'] == 22721 and result['instructions'] == 89254
         and result['units_per_build'] == 38 and result['compile_link_processes'] == 78
         and result['equal_complete_artifacts'] == 120
         and result['native'] == {k:ELF[k] for k in ('bytes','sha256')}
         and result['complete_external_build_input_custody_rechecked'] is True
         and result['candidate_executed'] is False and result['Torch_executed'] is False
         and result['runtime_qualified'] is False,
         'actual SOURCE, two independent38-object builds and all120 complete-byte comparison')
    native = inputs.bind(build/'heptatorch',ELF['sha256'])
    need(pin(native) == ELF,'entire actual2077 ELF including independent Git identity')
    build_raw = inputs.bind(build/'build.json',build_sha)
    need(type(json.loads(build_raw,object_pairs_hook=unique)) is dict,
         'complete actual first native build report')
    records = dict(result['complete_rechecked_records'])
    for inventory in result['actual_native_artifact_records']:
        for row in inventory.values():
            name = row['path']
            need(name not in records or records[name] == row,'one exact current physical identity')
            records[name] = row
    for name,expected in sorted(records.items()):
        body,current = pair.read(Path(name))
        need(current == expected,'complete original pair physical identity remains fixed: '+name)
        need(inputs.bind(Path(name),expected['sha256']) == body,
             'full original physical file bound by the unchanged F64 input reader')
    ancestry = module(repository,'tests/f64_view/source_bridge2077.py',files,inputs,
                      'f64_view2077_complete_source_bridge')
    lineage = ancestry.verify(repository,inputs,
        {k:files['tests/f64_view/source-lineage2077.json'][k] for k in ('bytes','sha256','git_blob_sha1')})
    transition = module(repository,'tools/current_runtime/public_f64_view_source_transition.py',
                        files,inputs,'f64_view2077_historical800_to797')
    historical = inputs.bind(repository/'tools/current_runtime/source/runtime.hepta',
                             lineage['historical_source']['sha256'])
    parent,historical_proof = transition.restore_source(historical,inputs.bind)
    historical_routes = transition.prove_original_domain(historical,inputs.bind)
    need(historical_proof['source_sha256'] == lineage['historical_source']['sha256']
         and historical_proof['functions'] == 800 and historical_proof['parent_functions'] == 797
         and historical_proof['unchanged_parent_functions'] == 792
         and historical_proof['changed_functions'] == ['bind_alias','so_tensor_live','to_command','to_strided_view','f64_dtype_audit']
         and historical_proof['appended_functions'] == ['public_f64_empty_strided_view','public_f64_empty_descriptor','so_f64_empty_offset_live']
         and historical_proof['whole_source_inverse_exact'] is True
         and historical_proof['whole_round_trip_exact'] is True
         and historical_proof['original_backward_functions_unchanged'] is True
         and hashlib.sha256(parent).hexdigest() == historical_proof['parent_source_sha256'] == transition.PARENT_SOURCE,
         'entire unchanged historical800-to797 proof, distinct from current qualification')
    need(historical_routes['original_domain_dispatcher_guard_unchanged'] is True
         and historical_routes['original_non_f64_constructor_and_all_arguments_retained'] is True
         and historical_routes['original_legal_owner_offsets_never_enter_new_tag_helper'] is True
         and historical_routes['ordinary_owner_byte_limit_span_and_successor_arguments_retained'] is True,
         'full original historical domain proof remains explicit and separate')
    from f64_view import family_native
    inputs.recheck()
    built = dict(source_sha256=SOURCE['sha256'],native_sha256=ELF['sha256'],
                 functions=2077,units=38,actual_build_sha256=build_sha)
    proof = dict(schema='heptatorch.f64-view2077.actual-current-build-admission.v1',
        source_contract=pin(raw),current_complete_source_inverse=lineage,
        historical800_complete_source_inverse=historical_proof,
        historical800_original_domain_source_paths=historical_routes,
        physical_observer_source_relations=family_native.source_relations(),
        current_formal_source_and_two_complete_cold_builds=result,
        current_original_build_report=pin(build_raw),current_whole_elf=ELF,
        historical_qualification_transferred=False,current_numeric_qualification=False)
    return built,proof
