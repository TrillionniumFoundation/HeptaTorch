"""Pure complete custody of the explicitly new fixed-Torch CI installation."""
import hashlib
import importlib.util
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_custody_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

def verify(config_path, config_sha256):
    config_path = Path(config_path).resolve(strict=True)
    raw = common.read(config_path)
    need(common.bytes_pin(raw)['sha256'] == config_sha256, 'whole explicit new physical environment configuration')
    config = json.loads(raw)
    root = Path(config['root']).resolve(strict=True)
    prefix = Path(config['private_prefix']).resolve(strict=True)
    reference = Path(config['reference_repository']).resolve(strict=True)
    need(config['schema'] == 'heptatorch.fixed215.complete-CI-physical-environment.v2'
         and config_path == root / 'environment.json' and prefix == root / 'private'
         and reference == root / 'reference-repository', 'actual new physical paths without historical aliases')
    pins = common.load_pins(HERE)
    need(config['original_pins'] == common.bytes_pin(common.read(HERE / 'pins.json'))
         and config['private_files'] == 17467 and config['private_bytes'] == 1143467578
         and config['official_installed_members'] == 12567, 'entire original source and complete population')
    producer_inputs = common.source_manifest(HERE, config['source_manifest_sha256'])
    report_raw = common.read(root / 'restoration-report.json', config['restoration_report'])
    report = json.loads(report_raw)
    need(report['status'] == 'PASS_COMPLETE_ORIGINAL17467_AND_OFFICIAL12567_NEW_CI_PREFIX'
         and report['private_prefix'] == str(prefix) and report['reference_repository'] == str(reference)
         and report['new_physical_environment'] is True
         and report['original_desktop_or_cloud_prefix_impersonated'] is False
         and report['all_inputs_unchanged'] is True
         and report['native_executed'] is False and report['Torch_executed'] is False
         and report['old_PASS_transferred'] is False, 'complete actual restoration scope')
    required = {'original-private-members.json', 'official-wheel-members.json',
                'complete-private-manifest.json', 'original-member-extraction-proofs.json',
                'official-artifact-proofs.json', 'original-split-manifest.json'}
    need(set(config['manifests']) == required == set(report['metadata']), 'all six complete restoration metadata files')
    metadata_inputs = {}
    for name, expected in config['manifests'].items():
        path = root / common.safe(name)
        row = common.identity(path)
        need(common.simple(row) == expected and row == report['metadata'][name],
             'each complete restoration metadata file and original physical identity')
        metadata_inputs[str(path)] = row
    installation = json.loads(common.read(root / 'complete-private-manifest.json',
                                         config['manifests']['complete-private-manifest.json']))
    expected_official = json.loads(common.read(root / 'official-wheel-members.json',
                                              config['manifests']['official-wheel-members.json']))
    original_members = json.loads(common.read(root / 'original-private-members.json',
                                             config['manifests']['original-private-members.json']))
    paths = common.physical_files(prefix)
    need(set(paths) == set(installation) == set(original_members)
         and len(paths) == 17467, 'every original installed file, with no additions or omissions')
    actual = {}
    for name, path in paths.items():
        row = common.identity(path)
        wanted = installation[name]
        origin = original_members[name]
        need(row == wanted and row['nlink'] == 1
             and common.simple(row) == common.simple(origin)
             and row['mode'] == ((origin['external_attr'] >> 16) & 0o7777),
             'all original installed bytes, modes and new physical identities remain unchanged')
        actual[name] = row
    need(sum(row['bytes'] for row in actual.values()) == 1143467578
         and common.simple(actual[pins['wheel']['file']]) == common.simple(pins['wheel'])
         and common.simple(actual[pins['python']['path']]) == common.simple(pins['python']),
         'entire complete private population, official wheel and actual interpreter')
    mapping = {row['wheel_member']: row for row in expected_official}
    need(len(mapping) == len(expected_official) == 12567, 'every independently recorded official installed member')
    comparisons = {}
    with zipfile.ZipFile(prefix / pins['wheel']['file']) as wheel:
        all_members = wheel.infolist()
        members = [row for row in all_members if not row.is_dir()]
        need(len(all_members) == 13337 and len(members) == 12568
             and len({row.filename for row in all_members}) == 13337
             and {row.filename for row in members} == set(mapping) | {pins['wheel']['record_member']},
             'whole exact official wheel member census')
        for member in members:
            if member.filename == pins['wheel']['record_member']:
                raw_record = wheel.read(member)
                wanted_record = report['official_wheel_RECORD']
                need(common.bytes_pin(raw_record) == common.simple(wanted_record)
                     and '%08x' % member.CRC == wanted_record['crc32']
                     and wanted_record['equals_original_installed_RECORD_claimed'] is False,
                     'original wheel RECORD remains separate from real original installer RECORD')
                continue
            expected = mapping[member.filename]
            path = prefix / common.safe(expected['path'])
            need(expected['path'] == 'lib/python3.12/site-packages/' + member.filename
                 and actual[expected['path']]['mode'] == expected['installed_original_CI_mode']
                 and ((member.external_attr >> 16) & 0o7777) == expected['wheel_mode'],
                 'original installed and wheel modes retained separately without equating them')
            h = hashlib.sha256()
            size = 0
            with wheel.open(member) as source, path.open('rb') as installed:
                while block := source.read(common.CHUNK):
                    need(installed.read(len(block)) == block, 'every official member byte equals the installed bytes')
                    size += len(block)
                    h.update(block)
                need(not installed.read(1), 'complete installed and wheel EOF')
            need(size == member.file_size == expected['bytes']
                 and h.hexdigest() == expected['sha256']
                 and '%08x' % member.CRC == expected['wheel_crc32'],
                 'complete member size, SHA256 and official CRC')
            comparisons[member.filename] = dict(bytes=size, sha256=h.hexdigest(),
                wheel_mode=expected['wheel_mode'], installed_original_CI_mode=expected['installed_original_CI_mode'])
    common.unchanged(report['complete_source_inputs'])
    common.unchanged(producer_inputs)
    common.unchanged(metadata_inputs)
    common.unchanged({str(paths[name]): row for name, row in actual.items()})
    need(common.read(config_path) == common.encode(config), 'whole configuration unchanged through full custody')
    need(common.read(root / 'restoration-report.json', config['restoration_report']) == report_raw,
         'whole actual restoration report unchanged through full custody')
    return dict(schema='heptatorch.fixed215.complete-CI-custody.v2',
        status='PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX',
        config_path=str(config_path), config_sha256=config_sha256,
        private_prefix=str(prefix), reference_repository=str(reference),
        files=17467, logical_bytes=1143467578, official_members=12567,
        whole_private_installation=actual, whole_official_member_comparisons=comparisons,
        whole_source_inputs=report['complete_source_inputs'],
        original_restoration_report=config['restoration_report'],
        original_metadata=config['manifests'],
        original_file_modes_and_all_single_links_checked=True,
        all_complete_inputs_unchanged=True, new_physical_environment=True,
        historical_physical_prefix_impersonated=False,
        native_executed=False, Torch_executed=False, processes_started=0)
