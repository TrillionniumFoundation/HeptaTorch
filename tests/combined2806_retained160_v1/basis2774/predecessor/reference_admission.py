"""Admit complete new fixed-Torch references without importing Torch or starting a child."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

COMMON_PIN = dict(bytes=4977, sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
CUSTODY_PIN = dict(bytes=8581, sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189')
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
FAMILIES = {
    'retained48': dict(count=48,
        outer='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_CLONE48',
        combined='PASS_ORIGINAL48_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN',
        actual='PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_CLONE48',
        pure='PASS_COMPLETE_ACTUAL_TYPED_RETAINED_CLONE48_READBACK'),
    'directview96': dict(count=96,
        outer='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_DIRECT_VIEW_CLONE96',
        combined='PASS_NEW_DIRECT_VIEW_CLONE96_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN',
        actual='PASS_ACTUAL_PINNED_TORCH_TYPED_DIRECT_VIEW_CLONE96',
        pure='PASS_COMPLETE_ACTUAL_TYPED_DIRECT_VIEW_CLONE96_READBACK'),
    'retainedview160': dict(count=160,
        outer='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160',
        combined='PASS_NEW_RETAINED_VIEW160_ACTUAL_FIXED_CI_WITH_ORIGINAL_ELEVEN',
        actual='PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_VIEW160',
        pure='PASS_COMPLETE_ACTUAL_TYPED_RETAINED_VIEW160_READBACK'),
}

def need(value, message):
    if not value:
        raise ValueError(message)

def module(path, name, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected,
         'entire fixed pure admission module')
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(Path(value.__file__).resolve(strict=True) == path, 'real physical module source path')
    return value

def reference(binding, profile, output, family):
    need(family in FAMILIES, 'one explicit complete reference family')
    expected = FAMILIES[family]
    common = module(profile.FIXED_CODE / 'common.py', 'typed2743_native_reference_common', COMMON_PIN)
    fixed_inputs = common.source_manifest(profile.FIXED_CODE, FIXED_MANIFEST)
    root = profile.ACTUAL.resolve(strict=True)
    raw_report = common.read(root / 'report.json')
    document = json.loads(raw_report)
    need(document['status'] == expected['outer']
         and document['actual_torch_executed'] is True
         and document['native_executed'] is False
         and document['installation_files'] == 17467 and document['wheel_members'] == 12567
         and document['entire_before_after_custody_equal'] is True
         and document['new_native_numerical_qualification'] is False
         and document['old_actual_or_native_PASS_transferred'] is False
         and document['complete_source_inputs_unchanged'] is True,
         'complete distinct new physical actual reference outcome and scope')
    common.unchanged(document['source_inputs'])
    for name, key in (('complete-private-before.json', 'complete_private_before'),
                      ('complete-private-after.json', 'complete_private_after')):
        need(common.identity(root / name) == document[key],
             'whole original reference custody file and physical identity')
    before_path = root / 'complete-private-before.json'
    after_path = root / 'complete-private-after.json'
    with before_path.open('rb') as before, after_path.open('rb') as after:
        while True:
            left, right = before.read(common.CHUNK), after.read(common.CHUNK)
            need(left == right, 'entire before and after original custody bytes agree')
            if not left:
                break
    custody_record = json.loads(common.read(before_path))
    need(custody_record['status'] == 'PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX'
         and custody_record['files'] == 17467 and custody_record['official_members'] == 12567
         and custody_record['logical_bytes'] == 1143467578
         and custody_record['processes_started'] == 0 and not custody_record['Torch_executed']
         and custody_record['all_complete_inputs_unchanged']
         and custody_record['original_file_modes_and_all_single_links_checked'],
         'complete original reference custody population')
    environment_path = Path(document['environment_path']).resolve(strict=True)
    environment_raw = common.read(environment_path, document['environment'])
    environment = json.loads(environment_raw)
    need(environment['source_manifest_sha256'] == FIXED_MANIFEST,
         'fixed whole environment restoration source')
    custody = module(profile.FIXED_CODE / 'custody.py', 'typed2743_native_reference_custody', CUSTODY_PIN)
    current = custody.verify(environment_path, document['environment']['sha256'])
    need(current == custody_record, 'all17467 files, all12567 official members, modes and physical identities unchanged')
    del current, custody_record
    actual_path = root / 'actual' / family / 'report.json'
    combined_path = root / 'actual' / (family + '-report.json')
    provenance_path = root / 'actual/report.json'
    for path, key in ((actual_path, 'actual_reference_report'),
                      (combined_path, 'actual_collector_report'),
                      (provenance_path, 'original_eleven_report')):
        need(common.simple(common.identity(path)) == document[key],
             'every complete current reference report agrees with its actual supervisor')
    actual = json.loads(common.read(actual_path))
    combined = json.loads(common.read(combined_path))
    provenance = json.loads(common.read(provenance_path))
    pins = common.load_pins(profile.FIXED_CODE)
    prefix = Path(environment['private_prefix']).resolve(strict=True)
    reference_repository = Path(environment['reference_repository']).resolve(strict=True)
    actual_command = [str(prefix / pins['python']['path']), '-B', str(root / 'source/entry.py'),
        '--environment', str(environment_path), '--environment-sha256', document['environment']['sha256'],
        '--output', str(root / 'actual')]
    pure_command = document['processes']['pure-process']['argv']
    need(len(pure_command) == 9 and pure_command[1:4] == ['-I', '-S', '-B']
         and pure_command[4:] == [str(root / 'source/pure-entry.py'), '--actual',
            str(root / 'actual' / family), '--output', str(root / 'reference-readback.json')],
         'original explicit pure reference reader command')
    for label, command in (('actual-process', actual_command), ('pure-process', pure_command)):
        receipt = document['processes'][label]
        directory = root / label
        need(common.complete_receipt(receipt, command)
             and json.loads(common.read(directory / 'runner.json')) == receipt
             and json.loads(common.read(directory / 'request-intent.json')) ==
                dict(argv=command, cwd=str(reference_repository if label == 'actual-process' else root),
                     timeout_seconds=1200),
             'original complete request, real child terminal, both EOF and no cleanup')
        for channel in ('stdout', 'stderr'):
            need(common.simple(common.identity(directory / ('runner.' + channel))) ==
                 dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                 'whole original actual and pure streams through EOF')
    receipt = document['processes']['actual-process']
    need(combined['status'] == expected['combined']
         and provenance['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and provenance['actual_process']['pid'] == receipt['pid']
         and provenance['actual_process']['argv'] == actual_command
         and provenance['actual_process']['cwd'] == str(reference_repository)
         and provenance['actual_process']['flags'] ==
             dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0)
         and provenance['actual_process']['python'] == common.identity(prefix / pins['python']['path'])
         and combined['original_eleven_report'] == common.simple(common.identity(provenance_path))
         and combined['actual_process'] == provenance['actual_process']
         and actual['process']['pid'] == receipt['pid'] and actual['process']['argv'] == actual_command
         and combined['audit'] == combined['actual_original_eleven_audit'] ==
             provenance['audit'] == dict(process_attempts=0),
         'actual numerical observations and all unchanged original eleven predicates belong to the same real child')
    common.unchanged(combined['source_inputs'])
    common.unchanged(provenance['inputs'])
    reader_path = root / 'source/read_actual.py'
    reader = binding.load(reader_path, 'typed2743_complete_actual_' + family + '_reader',
        profile.ACTUAL_READER_SHA)
    original_argv = sys.argv
    try:
        sys.argv = [str(reader_path), '--actual', str(root / 'actual' / family), '--output', str(output)]
        reader.main()
    finally:
        sys.argv = original_argv
    pure = json.loads(common.read(output))
    need(actual == document['actual_reference'] and pure == document['complete_reference_readback']
         and pure == json.loads(common.read(root / 'reference-readback.json'))
         and actual['status'] == expected['actual'] and pure['status'] == expected['pure']
         and actual['counts'] == pure['counts'] == combined['counts']
         and actual['population_sha256'] == pure['population_sha256'] == combined['population_sha256']
             == document['population_sha256']
         and actual['actual_torch_executed'] is True and actual['native_executed'] is False
         and pure['actual_torch_executed'] is False and pure['native_executed'] is False,
         'every complete current numerical row and original pure-reader predicate agrees')
    with gzip.open(root / 'actual' / family / 'cases.jsonl.gz', 'rb') as stream:
        rows = [json.loads(line) for line in stream]
        need(stream.read() == b'', 'entire actual row stream reaches gzip CRC and EOF')
    need(len(rows) == expected['count'] and len({row['id'] for row in rows}) == expected['count'],
         'complete unique actual normal reference population')
    common.unchanged(document['source_inputs'])
    common.unchanged(fixed_inputs)
    need(common.read(root / 'report.json') == raw_report, 'complete actual supervisor report unchanged')
    return rows, dict(root=str(root), files=binding.inventory(root),
        report=binding.identity(root / 'report.json'), family=family,
        physical_reference_files=17467, official_wheel_members=12567,
        all_original_eleven_predicates=True, complete_actual_and_pure_EOF=True,
        current_complete_custody_equal_to_original_before_after=True,
        processes_started_by_this_admission=0, Torch_imported_by_this_admission=False)
