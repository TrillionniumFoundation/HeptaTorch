#!/usr/bin/env python3
"""Bind actual2077 outputs to the unchanged finite30 gate; retain every failure."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import resource
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
PACKAGE = 'tools/ci/typed_view_chain218_2077_add_v1'
COLD = 'tools/ci/typed_chain2077_add_layout_cold_v1'
WORKFLOW = '.github/workflows/typed-chain2077-add-layout-native.yml'
SOURCE = dict(bytes=6533180, sha256='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8', git_blob_sha1='d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38')
ELF = dict(bytes=7999488, sha256='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56', git_blob_sha1='18327181441916408cfb5fd87723ec398ecd8032')
SLOTS = ('source_actual', 'source_root', 'cold_actual', 'cold_root',
         'qualification_manifest', 'artifact_inventory', 'elf',
         'reference_actual', 'reference_root', 'build_report', 'build_manifest', 'cold_report')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def signature(value):
    return [value.st_dev, value.st_ino, value.st_size, value.st_mode,
        value.st_mtime_ns, value.st_ctime_ns, value.st_nlink]

def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, ('canonical input', str(path)))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, ('ordinary single-link input', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), 'same opened input')
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before), 'stable complete opened input')
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size, 'whole stable input through EOF')
    identity = pin(raw)
    if expected is not None:
        need(identity == expected, ('whole bytes/SHA/Git identity', str(path)))
    return raw, dict(path=str(path), identity=identity, mode=stat.S_IMODE(before.st_mode), physical=signature(before))

def parse(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, ('duplicate JSON key', key)); result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)

def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), 0o600); stream.write(raw); stream.flush()
    actual, row = read(path)
    need(actual == raw and row['mode'] == 0o600, 'entire exclusive output readback')
    return row

def bounded(root, relative):
    part = PurePosixPath(relative)
    need(str(part) == relative and not part.is_absolute() and '..' not in part.parts, 'canonical declared relative path')
    return root.joinpath(*part.parts)

def load(path, expected, name):
    raw, _ = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def check_sources(repository, prior=None):
    lock_raw, lock_row = read(HERE/'source-lock.json')
    lock = parse(lock_raw)
    need(lock['schema'] == 'heptatorch.typed-chain2077.native-ci-source-lock.v1'
         and lock['source'] == SOURCE and lock['elf'] == ELF, 'fixed source and independently observed ELF')
    records = {str(HERE/'source-lock.json'): lock_row}; python_count = 0
    for name, expected in lock['files'].items():
        path = bounded(repository, name); raw, record = read(path, expected); records[str(path)] = record
        if path.suffix == '.py':
            ast.parse(raw, filename=str(path)); compile(raw, str(path), 'exec', dont_inherit=True, optimize=0)
            python_count += 1
    _, workflow = read(repository/WORKFLOW); records[workflow['path']] = workflow
    need(str(Path(__file__).resolve()) in records, 'this complete executable helper is in the source lock')
    if prior is not None:
        need(records == prior, 'all complete original source bytes, modes and physical identities unchanged')
    return lock, records, python_count

def original_modules(repository, lock):
    root = repository/PACKAGE/'native'; sys.path.insert(0, str(root))
    reader = load(root/'reader_support.py', lock['files'][PACKAGE+'/native/reader_support.py'], 'reader_support')
    admit = load(root/'admit.py', lock['files'][PACKAGE+'/native/admit.py'], 'admit')
    records = load(root/'reference_records.py', lock['files'][PACKAGE+'/native/reference_records.py'], 'reference_records')
    return reader, admit, records

def original_pair(repository, root, output, lock):
    module = load(repository/COLD/'pair.py', lock['files'][COLD+'/pair.py'], 'typed_chain2077_original_pair')
    previous = sys.argv
    try:
        sys.argv = [str(repository/COLD/'pair.py'), '--repository', str(repository),
            '--formal-source', str(root/'source'), '--first', str(root/'first'),
            '--second', str(root/'second'), '--output', str(output)]
        need(module.main() == 0, 'original whole formal-SOURCE/two-build reader returned0')
    finally:
        sys.argv = previous
    raw, row = read(output); pair = parse(raw)
    need(pair['status'] == 'PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY'
         and pair['source'] == SOURCE and pair['functions'] == 2077 and pair['units_per_build'] == 38
         and pair['compile_link_processes'] == 78 and pair['equal_complete_artifacts'] == 120
         and pair['native'] == {k: ELF[k] for k in ('bytes','sha256')} and pair['candidate_executed'] is False
         and pair['runtime_qualified'] is False, 'complete independently rechecked fresh pair, no numerical promotion')
    need(len(pair['complete_rechecked_records']) == 431 and len(pair['actual_native_artifact_records']) == 2
         and all(len(r) == 120 for r in pair['actual_native_artifact_records']), 'all431 source/tool rows plus240 native physical files')
    _, actual_elf = read(root/'first/native/heptatorch', ELF)
    need(actual_elf['identity'] == ELF
         and pair['native'] == {k: actual_elf['identity'][k] for k in ('bytes','sha256')},
         'whole actual ELF bytes/SHA/Git and exact two-field pair identity')
    return pair, row

def reference_read(repository, root, lock):
    reader, admit, records = original_modules(repository, lock)
    inputs = reader.Inputs()
    rows, proof = records.read_all(root/'chain-reference', repository, inputs)
    plan = inputs.json(repository/PACKAGE/'reference/fixed-inputs.json')
    need(len(rows) == 30 and len(plan['cases']) == 30
         and [row['case_id'] for row in rows] == [row['case_id'] for row in plan['cases']], 'entire unchanged reference30 order')
    supported = [r for r in rows if r['domain'] == 'candidate-supported-finite']
    need(len(supported) == 26 and all(r['status'] == 'ok' for r in supported), 'all26 actual official supported lifetimes')
    return reader, admit, rows, proof, inputs

def wrapped(path, row):
    return dict(path=str(path), identity=row['identity'])

def before(repository, root):
    lock, records, python_count = check_sources(repository)
    for relative in ('source', 'first', 'second', 'installed-reference', 'private-reference',
                     'chain-reference', 'binding', 'native', 'replay', 'after'):
        target = root/relative
        need(not target.exists() and not target.is_symlink(), ('fresh output absent', str(target)))
    template = parse(read(repository/PACKAGE/'execution-binding-template.json')[0])
    need(template['state'] == 'UNBOUND' and all(template[name] is None for name in SLOTS), 'all12 actual slots genuinely unbound')
    result = dict(schema='heptatorch.typed-chain2077.native-ci-before.v1', status='PASS_WHOLE_SOURCE_PINS_AND_AST_ONLY',
        repository=str(repository), root=str(root), source=SOURCE, expected_elf=ELF,
        complete_sources=records, Python_modules=python_count, input_files=len(lock['files']),
        reference_count=30, supported_lifetimes=26, independent_domain_rows=4, native_control_children=14,
        planned_children=44, product_executed=False, Torch_executed=False)
    dump(root/'ci-before.json', result)
    print(json.dumps({k:result[k] for k in ('status', 'input_files', 'Python_modules', 'planned_children')}, sort_keys=True))

def bind(repository, root):
    prior = parse(read(root/'ci-before.json')[0])
    lock, records, _ = check_sources(repository, prior['complete_sources'])
    folder = root/'binding'; need(not folder.exists(), 'fresh external binding directory'); folder.mkdir(mode=0o700)
    pair, pair_row = original_pair(repository, root, folder/'pair.json', lock)
    reader, admit, reference_rows, reference_proof, inputs = reference_read(repository, root, lock)
    template_raw, _ = read(repository/PACKAGE/'execution-binding-template.json')
    template = parse(template_raw)
    need(template['state'] == 'UNBOUND' and all(template[key] is None for key in SLOTS), 'fill only original12 actual slots')
    source_raw, source_row = read(root/'source/report.json')
    cold_raw, cold_row = read(root/'first/report.json')
    reference_raw, reference_row = read(root/'chain-reference/report.json')
    need(pair['formal_source_report']['sha256'] == source_row['identity']['sha256']
         and pair['original_reports'][0]['sha256'] == cold_row['identity']['sha256'], 'pair binds the original current source/cold reports')
    source_receipt = dict(schema='heptatorch.typed-chain2077.ci-source-full-recheck.v1',
        status='PASS_ORIGINAL_FORMAL_SOURCE_READER', authority_kind='independent CI reader receipt; not a ROOT human-review signature',
        source_report=wrapped(root/'source/report.json', source_row), full_pair=wrapped(folder/'pair.json', pair_row),
        functions=2077, units=38, exact_original_pair_reader=lock['files'][COLD+'/pair.py'], numerical_qualification=False)
    source_root = dump(folder/'source-recheck.json', source_receipt)
    reference_receipt = dict(schema='heptatorch.typed-chain2077.ci-reference-full-recheck.v1',
        status='PASS_ORIGINAL_REFERENCE30_WHOLE_CUSTODY_READER', authority_kind='independent CI reader receipt; not a ROOT human-review signature',
        reference_report=wrapped(root/'chain-reference/report.json', reference_row), proof=reference_proof,
        complete_inputs=inputs.recheck(), exact_original_reader=lock['files'][PACKAGE+'/native/reference_records.py'],
        all30_rows_read=True, official_private_members=12567, actual_fields_per_snapshot=17, normalization=False)
    reference_root = dump(folder/'reference-recheck.json', reference_receipt)
    artifacts = pair['actual_native_artifact_records'][0]
    inventory = []
    for name, original in sorted(artifacts.items()):
        raw, record = read(root/'first/native'/name)
        need(record['identity'] == {k:original[k] for k in ('bytes','sha256','git_blob_sha1')}
             and record['mode'] == original['mode'] and record['physical'] == original['physical'], 'same original physical artifact from pair')
        inventory.append(dict(path=name, identity=record['identity']))
    need(len(inventory) == 120 and len([r for r in inventory if r['path'].endswith('.o')]) == 38, 'all120 whole artifacts and38 fresh objects')
    _, manifest_row = read(repository/PACKAGE/'source-manifest.json')
    _, build_row = read(root/'first/native/build.json')
    _, build_manifest = read(root/'first/native/manifest.json')
    binding = dict(template)
    binding.update(state='BOUND_FOR_EXECUTION',
        source_actual=wrapped(root/'source/report.json', source_row),
        source_root=wrapped(folder/'source-recheck.json', source_root),
        cold_actual=wrapped(root/'first/report.json', cold_row),
        cold_root=wrapped(folder/'pair.json', pair_row),
        qualification_manifest=manifest_row['identity'], artifact_inventory=inventory, elf=ELF,
        reference_actual=wrapped(root/'chain-reference/report.json', reference_row),
        reference_root=wrapped(folder/'reference-recheck.json', reference_root),
        build_report=dict(path='native/build.json',identity=build_row['identity']),
        build_manifest=dict(path='native/manifest.json',identity=build_manifest['identity']),
        cold_report=dict(path='report.json',identity=cold_row['identity']))
    inverse = dict(binding); inverse['state'] = 'UNBOUND'
    for key in SLOTS: inverse[key] = None
    need(inverse == template and set(binding) == set(template), 'sole state plus12-slot complete inverse to original frozen template')
    binding_row = dump(folder/'execution-binding.json', binding)
    verification_inputs = reader.Inputs()
    actual, _, binary = admit.bind(folder/'execution-binding.json', root/'first',
        repository/PACKAGE/'source-manifest.json', repository, verification_inputs)
    need(actual == binding and pin(verification_inputs.read(binary)) == ELF, 'original full admission accepts exact actual binding')
    for key in ('reference_actual','reference_root'): admit.whole(verification_inputs, binding[key])
    verified = verification_inputs.recheck(); check_sources(repository, records)
    result = dict(schema='heptatorch.typed-chain2077.ci-actual-binding.v1', status='PASS_ALL12_ACTUAL_SLOTS_AND_ORIGINAL_ADMISSION',
        binding=wrapped(folder/'execution-binding.json', binding_row), slot_names=list(SLOTS), template=pin(template_raw),
        source=SOURCE, elf=ELF, whole_inputs=verified, reference_counts=reference_proof['counts'],
        full_source_and_two_cold_bound=True, full_original_reference_reader=True,
        product_numeric_gate_executed=False, historical_qualification_transferred=False)
    dump(folder/'report.json', result)
    print(json.dumps({k:result[k] for k in ('status', 'source', 'elf', 'reference_counts')}, sort_keys=True))

def census(root):
    records = {}
    if not root.exists(): return records
    need(root.is_dir() and not root.is_symlink(), 'ordinary actual evidence directory')
    for path in sorted(root.rglob('*')):
        value = path.lstat()
        if stat.S_ISDIR(value.st_mode): continue
        _, row = read(path); records[path.relative_to(root).as_posix()] = row
    return records

def after(repository, root):
    prior = parse(read(root/'ci-before.json')[0])
    lock, records, _ = check_sources(repository, prior['complete_sources'])
    folder = root/'after'; need(not folder.exists(), 'fresh postexecution recheck'); folder.mkdir(mode=0o700)
    pair, pair_row = original_pair(repository, root, folder/'pair.json', lock)
    need(read(folder/'pair.json')[0] == read(root/'binding/pair.json')[0], 'entire431+240 byte/mode/inode/ns original pair unchanged after native')
    reader, admit, rows, proof, inputs = reference_read(repository, root, lock)
    binding_path = root/'binding/execution-binding.json'
    binding, _, binary = admit.bind(binding_path, root/'first', repository/PACKAGE/'source-manifest.json', repository, inputs)
    for key in ('reference_actual','reference_root'): admit.whole(inputs,binding[key])
    old_reference = parse(read(root/'binding/reference-recheck.json')[0])
    need(proof == old_reference['proof'], 'entire original reference proof unchanged')
    for path, expected in old_reference['complete_inputs'].items():
        inputs.read(path, expected)
        need(inputs.rows[str(Path(path).resolve())] == expected, 'whole reference file and exact historical physical identity unchanged')
    native_records, replay_records = census(root/'native'), census(root/'replay')
    need(native_records and ('failure.json' in native_records or 'report.json' in native_records), 'real native evidence or explicit original failure')
    failed = 'failure.json' in native_records
    qualification = None
    if failed:
        failure = parse(read(root/'native/failure.json')[0])
        need(failure['source'] == SOURCE and failure['elf'] == ELF and failure['partial_captures_preserved'] is True
             and failure['automatic_retry'] is False, 'retain original baseline failure without converting it into success')
        need('report.json' not in native_records and 'report.json' not in replay_records, 'failed baseline has no successful qualification or pure claim')
    else:
        original_replay = load(repository/PACKAGE/'native/replay.py', lock['files'][PACKAGE+'/native/replay.py'], 'typed_chain2077_full_original_replay')
        reproduced = original_replay.read_all(root/'native', binding_path, root/'first', root/'chain-reference', repository, inputs)
        stored = parse(read(root/'replay/report.json')[0])
        need({key:stored[key] for key in reproduced} == reproduced and reproduced['counts']['children'] == 44,
             'all44 full original numerical/Owner/rollback/release predicates and17 fields independently replayed')
        qualification = reproduced
    result = dict(schema='heptatorch.typed-chain2077.native-ci-after.v1',
        status='COMPLETE_BASELINE_FAILURE_PRESERVED' if failed else 'PASS_FINITE30_AND44_CHILDREN_WITH_FULL_PURE_REPLAY',
        original_native_failed=failed, source=SOURCE, elf=ELF, complete_pair=wrapped(folder/'pair.json',pair_row),
        native_records=native_records, replay_records=replay_records, full_reference_proof=proof,
        original44_replay=qualification, complete_inputs=inputs.recheck(), complete_sources=records,
        all_original_sources_and_cold_artifacts_unchanged=True, numerical_failure_not_normalized=True,
        general_autograd_qualified=False, product_rerun=False)
    check_sources(repository, records); dump(folder/'report.json', result)
    print(json.dumps({key:result[key] for key in ('status','original_native_failed','source','elf','general_autograd_qualified')},sort_keys=True))
    return 1 if failed else 0

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=('before','bind','after'))
    parser.add_argument('--repository',type=Path,required=True); parser.add_argument('--root',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3,12), 'isolated CPython3.12 with all assertions retained')
    resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(900,900));resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
    repository=Path(os.path.abspath(args.repository));root=Path(os.path.abspath(args.root))
    need(repository.resolve(strict=True)==repository==HERE.parents[2], 'exact canonical checkout')
    need(root.is_dir() and not root.is_symlink() and root.resolve(strict=True)==root and not root.is_relative_to(repository), 'independent existing CI evidence root')
    try:
        if args.phase=='before':before(repository,root);return 0
        if args.phase=='bind':bind(repository,root);return 0
        return after(repository,root)
    except BaseException as error:
        failure=root/('ci-'+args.phase+'-failure.json')
        if not failure.exists():
            dump(failure,dict(schema='heptatorch.typed-chain2077.native-ci-helper-failure.v1',phase=args.phase,
                error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
                original_outputs_preserved=True,automatic_retry=False,numerical_qualification=False))
        raise

if __name__=='__main__':raise SystemExit(main())
