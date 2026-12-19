"""Whole original materializer adapter for the actual, completely admitted I64 image.

The fixed old materializer still restores every one of its 206 source inverses,
221 execution inputs and 2829 validation blobs.  This module binds the entire
already-prepared physical population before producing its new inventory lock.
"""
import argparse
import ast
import copy
import hashlib
import io
import json
import lzma
from pathlib import Path
import sys
import tarfile
import types

HERE = Path(__file__).resolve().parent
PREFIX = 'tools/current_runtime/successor_admission/'
R = Path('/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository')
V = R.parent / 'validation-source'
PREPARED = Path('/tmp/HeptaTorch-I64-full35-consumer-prepared-v7')
CANDIDATE = PREPARED / 'candidate'
ORIGINAL = PREPARED / 'original'
GATE = Path('/tmp/HeptaTorch-I64-full35-original33-source-v2/gates/report.json')
TOOLCHAIN = Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12')
SOURCE = '0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'
NATIVE = 'cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5'
PREP_SHA = 'cb86e60c6e830e8beb9307ff4dad3727260e9f5e005b21c0db873f2a4e26942f'
GATE_SHA = 'a73d30377dc3856b167a5d7fb480302da745993da76aa596980bb33d96bb5530'
CONFIG_SHA = 'c4c1613369687ab504b671c122ab6929beb23b95f127f2ce35183443fdc1c579'
CANONICAL_SHA = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
BASE_PINS = {
    'basis-materialize.py': (30293, '3fb71cb59ba28dcd184249f9d2fe9b2dc6df6040b8b09bce9d74849144bf3bbc'),
    'basis-inputs.json': (186681, '89ca056f731d542ab7e4825d1a810bd4a1bbb212c180554b592b05b8f5c6db56'),
    'basis-original-joint-controller.py': (35320, '24c467afd77445a816c7fd3f25569103f86d233737540dfe4146c904c96f85b4'),
    'basis-prepared-v7-producer.py': (60431, '1b9fcb0afd1f82b75c49693fd3fb091c32cec6d7f0528d9f26d6d93e618090c7'),
    'runtime_admission.py': (4459, 'b1d4446c9d54e6238962f9b050e2596576f24010baf91b51f546e256036baddb'),
    'inputs/fixed-original-inputs.tar.xz': (365624, '13f849f5fba6a3c54faee14a3ec6806eb760133f7370f58102ba75db88d9e548'),
}


def need(value, message):
    if not value:
        raise ValueError('complete actual I64 full35 materialization: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def source_pins():
    data = {}
    for name, pin in BASE_PINS.items():
        raw = (HERE / name).read_bytes()
        need((len(raw), sha(raw)) == pin, 'complete original basis: ' + name)
        data[name] = raw
    return data


def function_texts(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b''.join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def replace_complete(raw, edits, changed):
    effective = raw
    rows = []
    for label, before, after in edits:
        left, right = before.encode(), after.encode()
        need(left and right and left != right and effective.count(left) == 1,
             'one entire original adapter anchor: ' + label)
        effective = effective.replace(left, right, 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    restored = effective
    for row in reversed(rows):
        before, after = row['before'].encode(), row['after'].encode()
        need(restored.count(after) == 1, 'one complete inverse anchor')
        restored = restored.replace(after, before, 1)
    need(restored == raw, 'the complete original file, including all checks and line endings')
    old_functions, new_functions = function_texts(raw), function_texts(effective)
    need(old_functions.keys() == new_functions.keys(), 'no added, removed or omitted original definitions')
    actual = sorted(name for name in old_functions if old_functions[name] != new_functions[name])
    need(actual == sorted(changed), 'the complete explicit definition change set')
    compile(effective, '<whole-original-successor>', 'exec', dont_inherit=True, optimize=0)
    return effective, dict(before_bytes=len(raw), before_sha256=sha(raw), after_bytes=len(effective),
        after_sha256=sha(effective), edits=rows, changed_definitions=actual,
        all_other_definitions_byte_identical=True, whole_original_file_inverse_exact=True)


def controller(raw):
    edits = [
        ('actual copied CPython path, real 3.12.16 check unchanged',
         'TOOLCHAIN = Path("/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3.12")',
         'TOOLCHAIN = Path(' + repr(str(TOOLCHAIN)) + ')'),
        ('actual full current source identity',
         'SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"',
         'SOURCE = ' + repr(SOURCE)),
        ('actual full current image identity',
         'NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"',
         'NATIVE = ' + repr(NATIVE)),
    ]
    return replace_complete(raw, edits, [])


def materializer(raw, lock_raw):
    old_profile = '''    need(type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54
         and profile["source_sha256"] == lock["original_runtime_source_sha256"]
         and profile["native_sha256"] == lock["original_runtime_native_sha256"], "same explicit full2831 source and image")'''
    new_profile = '''    need(type(profile["functions"]) is int and profile["functions"] == 3395
         and type(profile["units"]) is int and profile["units"] == 29
         and profile["source_sha256"] == lock["original_runtime_source_sha256"]
         and profile["native_sha256"] == lock["original_runtime_native_sha256"], "same explicit full3395 source and image")'''
    old_config = '''    config = strict_json(ctx["config_raw"])
    config["original_repository"] = str(original)
'''
    new_config = '''    config = strict_json(ctx["config_raw"])
    need("all33_source_gates_executed" not in config
         and "independently_required_family_observation" not in config,
         "actual V7 input has no transferred execution qualification")
    config["all33_source_gates_executed"] = False
    config["independently_required_family_observation"] = "PENDING"
    config["original_repository"] = str(original)
'''
    edits = [
        ('complete actual current physical population lock',
         'LOCK_SHA = "89ca056f731d542ab7e4825d1a810bd4a1bbb212c180554b592b05b8f5c6db56"',
         'LOCK_SHA = ' + repr(sha(lock_raw))),
        ('actual complete 3395 function, 29 unit profile', old_profile, new_profile),
        ('initialize absent execution gates to pending before the unchanged original guard', old_config, new_config),
    ]
    return replace_complete(raw, edits, ['materialize', 'restore_observers'])


def base_module(data):
    return load(HERE / 'basis-materialize.py', data['basis-materialize.py'], 'full35_complete_original_materializer_basis')


def capsule_files(base, data):
    lock = base.strict_json(data['basis-inputs.json'])
    raw = data['inputs/fixed-original-inputs.tar.xz']
    decoder = lzma.LZMADecompressor()
    decoded = decoder.decompress(raw)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         'original capsule full CRC64 and EOF')
    result = {}
    with tarfile.open(fileobj=io.BytesIO(decoded), mode='r:') as archive:
        for member in archive:
            name = base.relative(member.name)
            need(member.isfile() and name not in result and name in lock['capsule']['files'],
                 'entire declared ordinary original capsule membership')
            content = archive.extractfile(member).read()
            pin = lock['capsule']['files'][name]
            need((len(content), sha(content), member.mode) == (pin['bytes'], pin['sha256'], pin['mode'])
                 and hashlib.sha1(b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest()
                 == pin['git_blob_sha1'], 'every full original capsule byte, mode and Git blob')
            result[name] = content
    need(set(result) == set(lock['capsule']['files']) and len(result) == 55,
         'exact entire original55 capsule')
    return lock, result


def record_options(options, name, pin, origin):
    need(type(name) is str and name and not name.startswith('/') and '..' not in Path(name).parts,
         'relative declared population entry')
    need(type(pin['bytes']) is int and type(pin['mode']) is int and len(pin['sha256']) == 64,
         'complete prior physical record')
    options.setdefault(name, []).append(dict(pin={k:pin[k] for k in ('bytes', 'sha256', 'mode')}, origin=origin))


def actual_lock(base, data, inputs, output):
    original_lock, capsule = capsule_files(base, data)
    prep_raw = inputs.bind(PREPARED / 'preparation.json', PREP_SHA)
    gate_raw = inputs.bind(GATE, GATE_SHA)
    config_raw = inputs.bind(CANDIDATE / (PREFIX + 'run-config.json'), CONFIG_SHA)
    prep, gate, config = map(base.strict_json, (prep_raw, gate_raw, config_raw))
    ctrl_raw, ctrl_inverse = controller(data['basis-original-joint-controller.py'])
    ctrl = load(HERE / 'basis-original-joint-controller.py', ctrl_raw, 'full35_complete_original_controller_adapted')
    ctrl.validate_gate(gate)
    need(gate['repository'] == str(CANDIDATE) and gate['numerical_execution_performed'] is False
         and gate['native_executable_executed'] is False and gate['original35_qualified'] is False,
         'exact actual all33 input proof, with no numerical qualification transfer')
    need(prep['status'] == 'PREPARED_ALL206_SOURCE_INVERSES_ONLY'
         and (prep['functions'], prep['units'], prep['original_groups'], prep['original_cases'],
              prep['additional_f64_cases'], prep['additional_f64_sessions']) == (3395,29,35,16365,1124,1175)
         and prep['source_sha256'] == SOURCE and prep['native_sha256'] == NATIVE
         and prep['physical_profile_replayed'] is True
         and prep['original_files'] == prep['whole_file_inverse_files'] == 206
         and prep['fixed_validation_files'] == 2829 and prep['fixed_validation_bytes'] == 708963896,
         'entire actual V7 preparation and fixed original domains')
    need(config['original_repository'] == str(ORIGINAL)
         and config['whole_pytorch_rewrite_complete'] is False
         and config['native_execution_performed_by_preparation'] is False,
         'literal original V7 directories and source-only status')
    need(set(prep['original_files_sha256']) == set(prep['derived_files_sha256'])
         and len(prep['original_files_sha256']) == 206,
         'entire old/new206 subject ledger')
    profile = base.strict_json(inputs.bind(CANDIDATE / (PREFIX + 'actual-profile.json'), config['actual_profile_sha256']))
    need(profile['source_sha256'] == SOURCE and profile['native_sha256'] == NATIVE
         and profile['functions'] == 3395 and profile['units'] == 29,
         'actual whole-source and physical image profile')
    validation = load(HERE / 'basis-validation_inputs.py', capsule[PREFIX + 'validation_inputs.py'],
                      'full35_unchanged_validation_contract')
    validation_pins = validation.verify_manifest(base.strict_json(capsule[PREFIX + 'frozen-validation-tree.json']))
    need(len(validation_pins) == 2829 and sum(p['size'] for p in validation_pins.values()) == 708963896,
         'complete fixed validation2829 tree and bytes')
    mode_contract = base.strict_json(inputs.bind(R / 'tests/current_runtime_metadata10/source.json',
        'e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18'))
    stride_contract = base.strict_json(inputs.bind(R / 'tests/current_runtime_asstrided/sources.json',
        '28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b'))
    modes = dict(mode_contract['dependencies'])
    for name,pin in stride_contract['repository_files'].items():
        need(name not in modes or modes[name] == pin, 'same original source mode contracts')
        modes[name] = pin
    references = {'validation/tensor-to-original16-recovery/' + name:pin
                  for name,pin in stride_contract['reference_files'].items()}
    need(len(modes) == 30 and len(references) == 11, 'all original30 source and11 reference mode predicates')
    options = {}
    current_inputs = set()
    for label, report in (('actual V7 complete input ledger', prep), ('actual all33 complete input ledger', gate)):
        for path,pin in report['inputs'].items():
            current = Path(path)
            if current.is_relative_to(CANDIDATE):
                name = current.relative_to(CANDIDATE).as_posix()
                record_options(options,name,pin,label + ': ' + path)
                current_inputs.add(name)
            elif current.is_relative_to(R):
                record_options(options,current.relative_to(R).as_posix(),pin,label + ': ' + path)
    generated = {PREFIX + 'run-config.json':CONFIG_SHA,
                 PREFIX + 'actual-profile.json':config['actual_profile_sha256'],
                 PREFIX + 'derivations.json':config['derivations_sha256'],
                 PREFIX + 'source-transition.json':config['source_transition_sha256'],
                 PREFIX + 'delta.hepta':config['delta_sha256']}
    required = set(prep['derived_files_sha256']) | set(config['helper_inputs']) | set(generated) | current_inputs
    expected_digests = dict(prep['derived_files_sha256'])
    for name,digest in dict(config['helper_inputs'], **generated).items():
        need(name not in expected_digests or expected_digests[name] == digest,
             'unambiguous actual fixed generated/helper subject')
        expected_digests[name] = digest
    for name,pin in validation_pins.items():
        key = 'validation/' + name
        source_pin = prep['inputs'].get(str(V / name))
        need(source_pin is not None and source_pin['bytes'] == pin['size'],
             'every original validation source was read by actual V7')
        desired_mode = references.get(key, {}).get('mode', int(pin['mode'], 8) & 0o777)
        record_options(options,key,dict(source_pin,mode=desired_mode),'complete original2829 manifest and actual V7 source')
        required.add(key)
    candidate_paths = base.files(CANDIDATE)
    need(required <= set(candidate_paths), 'no missing previously bound, generated, original206, helper or validation member')
    candidates, attribution = {}, {}
    for name,path in sorted(candidate_paths.items()):
        row = inputs.scan(path)
        pin = {k:row[k] for k in ('bytes','sha256','mode')}
        if name in expected_digests:
            need(row['sha256'] == expected_digests[name], 'full actual original206/helper/generated SHA: ' + name)
        matches = [o['origin'] for o in options.get(name, []) if o['pin'] == pin]
        if name in expected_digests:
            matches.append('actual V7 whole206/helper/generated SHA; current complete byte length and physical mode bound')
        need(matches, 'every candidate member has an existing exact immutable source, not a new unregistered file: ' + name)
        if name in modes or name in references:
            want = (modes if name in modes else references)[name]
            need(row['mode'] == want['mode'], 'same full original mode contract')
        if name.startswith('validation/') and name[len('validation/'):] in validation_pins:
            vp = validation_pins[name[len('validation/'):]]
            raw = inputs.bind(path,row['sha256'])
            need(len(raw) == vp['size'] and validation.git_hash('blob',raw) == vp['sha'],
                 'full independent original validation Git blob verification')
        candidates[name], attribution[name] = pin, matches
    original_paths = base.files(ORIGINAL)
    canonical_name = 'tools/current_runtime/source/runtime.hepta'
    need(set(original_paths) == set(prep['original_files_sha256']) | {canonical_name},
         'entire original206 and canonical800, without additions')
    originals = {}
    for name,path in sorted(original_paths.items()):
        expected = CANONICAL_SHA if name == canonical_name else prep['original_files_sha256'][name]
        row = inputs.scan(path,expected)
        originals[name] = {k:row[k] for k in ('bytes','sha256','mode')}
        if name in modes:
            need(row['mode'] == modes[name]['mode'], 'original source exact fixed mode')
    lock = copy.deepcopy(original_lock)
    patches = [(['original_runtime_source_sha256'],SOURCE),(['original_runtime_native_sha256'],NATIVE),
               (['source33','candidate'],candidates),(['source33','original_repository'],originals),
               (['source33','source_gate_sha256'],GATE_SHA)]
    patch_rows = []
    for keys,value in patches:
        target = lock
        for key in keys[:-1]: target = target[key]
        old = copy.deepcopy(target[keys[-1]])
        target[keys[-1]] = value
        patch_rows.append(dict(path=keys,before=old,after=value))
    restored = copy.deepcopy(lock)
    for patch in reversed(patch_rows):
        target = restored
        for key in patch['path'][:-1]:target=target[key]
        need(target[patch['path'][-1]] == patch['after'],'every whole updated lock field matches')
        target[patch['path'][-1]] = patch['before']
    need(encoded(restored) == data['basis-inputs.json'], 'complete old186681-byte materializer lock inverse')
    lock_raw = encoded(lock)
    effective, inverse = materializer(data['basis-materialize.py'],lock_raw)
    proof = dict(schema='heptatorch.actual-I64-full35-input-lock-derivation.v1',
        status='PASS_COMPLETE_CURRENT_INPUT_SOURCE_PROVENANCE_ONLY',
        actual_source=SOURCE,actual_native=NATIVE,prior_preparation_sha256=sha(prep_raw),
        prior_source33_sha256=sha(gate_raw),prior_config_sha256=sha(config_raw),
        source33_eligibility_transferred=False,actual_candidate_files=len(candidates),
        actual_candidate_bytes=sum(p['bytes'] for p in candidates.values()),original_files=len(originals),
        full_candidate_attribution=attribution,lock_field_edits=patch_rows,
        complete_old_lock_inverse_exact=True,original_capsule_and_validation_contracts_unchanged=True,
        historical_archive_fields_retained_as_old_source_provenance_only=True,
        current_population_claimed_from_old_archive=False,
        original_controller_inverse=ctrl_inverse,original_materializer_inverse=inverse,
        materialization_native_execution=False,Torch_executed=False,new_source33_executed=False,
        original35_qualified=False)
    base.save(output / 'inputs.json',lock_raw)
    base.save(output / 'materialize.py',effective)
    base.save(output / 'controller.py',ctrl_raw)
    base.save(output / 'whole-original-derivation.json',encoded(proof))
    inputs.recheck()
    base.save(output / 'source-admission.json',encoded(dict(
        status=proof['status'],inputs=inputs.records,inputs_rechecked=True,
        complete_current_population_lock_sha256=sha(lock_raw),effective_materializer_sha256=sha(effective),
        complete_derivation_sha256=sha(encoded(proof)),source33_eligibility_transferred=False)))
    return ctrl,proof


def source_check(output):
    output = Path(output).absolute()
    need(not output.exists() and output.resolve() == output, 'new isolated source-only output')
    output.mkdir(parents=True)
    data = source_pins()
    base = base_module(data)
    lock,capsule = capsule_files(base,data)
    ctrl,cp = controller(data['basis-original-joint-controller.py'])
    # The exact actual map is produced only by actual_lock on H.  This source
    # exercise has no physical population and cannot supply an execution lock.
    lock['original_runtime_source_sha256']=SOURCE
    lock['original_runtime_native_sha256']=NATIVE
    effective,mp=materializer(data['basis-materialize.py'],encoded(lock))
    bad=[]
    for label,raw in [('modified original guard',data['basis-materialize.py'].replace(b'== 2831',b'== 2830',1)),
                      ('missing pending anchor',data['basis-materialize.py'].replace(b'    config = strict_json(ctx["config_raw"])',b'    config = {}',1))]:
        try:materializer(raw,encoded(lock))
        except ValueError:bad.append(label)
        else:raise ValueError('corrupt original source was accepted')
    need(len(bad)==2,'both complete-source corruption controls reject')
    result=dict(schema='heptatorch.I64-full35-materializer-source.v1',status='PASS_SOURCE_ONLY',
        original_basis_files={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in data.items()},
        complete_original_capsule_files=len(capsule),controller_inverse=cp,materializer_inverse=mp,
        rejected_corruptions=bad,actual_population_admitted=False,Torch_executed=False,native_executed=False,
        new_source33_executed=False,full35_executed=False)
    base.save(output/'report.json',encoded(result))
    print(json.dumps(dict(status=result['status'],whole_original_definitions_preserved=True,capsule_files=55)))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-check',action='store_true')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all original assertions, -I -S -B')
    if args.source_check:return source_check(args.output)
    raise ValueError('Use the complete observed runner for actual materialization.')


if __name__ == '__main__':
    main()
