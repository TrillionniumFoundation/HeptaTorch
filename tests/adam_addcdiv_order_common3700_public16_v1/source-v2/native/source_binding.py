#!/usr/bin/env python3
"""Bind the successor to its exact cold request and all complete source ancestors."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

SOURCE = {'bytes': 11900931, 'sha256': '3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc'}
MANIFEST = {'bytes': 2442, 'sha256': 'd83a060b928cae9179c8576061d77e4b603ec1d9c805f5e6b30e6bba14835a2c'}
ADMISSION = {'bytes': 15220, 'sha256': '27d8b25cd4af9c1d87a84fb28cdc1b6a933c5bc9a3691553f5ce2caae2b3a85f'}
VERIFIER = {'bytes': 11728, 'sha256': '1d72100e2a927205b9b4b9030f919b292730234d45c5bd09fdb99e0dba8d805f'}
BASE_ADMISSION = {'bytes': 17601, 'sha256': 'faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852'}
PARENT_PROOF = {'bytes': 691935, 'sha256': '4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870'}
ADAM_MANIFEST = {'bytes': 4401, 'sha256': '152a07f6c0b01542712d074440d78dca8b3bb502dab3761c885a8efaec07c177'}
SOURCE_FLAGS = ('--parent', '--basis-package', '--actual-parent', '--adam-package', '--mse-package',
                '--common-package', '--patch-package', '--actual-common', '--output')
SOURCE_COUNTS = {'focused': 5, 'common_native': 16, 'basis_native': 364, 'Adam': 12, 'MSE': 25, 'patch': 9}
PREDICATES = ('original1200s_phase_implementation_unchanged', 'original3600s_resource_profile_unchanged',
              'whole_original_supervisor_and_resource_unchanged', 'all_original_limits_and_terminal_predicates_unchanged',
              'original3675_builder_gate_still_required', 'all_inputs_unchanged', 'all_source_modes_preserved')

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def module(path, label):
    spec = importlib.util.spec_from_file_location(label, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def closed(root, manifest_name, wanted, count, capture):
    root = Path(root)
    raw = capture(root / manifest_name, wanted)
    manifest = json.loads(raw)
    files = {**manifest['files'], manifest_name: pin(raw)}
    paths = list(root.rglob('*'))
    need(len(files) == count and all(not p.is_symlink() for p in paths) and
         {p.relative_to(root).as_posix() for p in paths if p.is_file()} == set(files), 'entire explicit source population')
    for name, identity in files.items():
        relative = Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts and relative.as_posix() == name,
             'one canonical relative frozen source member')
        capture(root / relative, identity)
        need(stat.S_IMODE((root / relative).stat().st_mode) == 0o644, 'every complete frozen source retains mode0644')
    return manifest

def arguments(build_root, production_root, config, capture):
    build_root, production_root = Path(build_root), Path(production_root)
    need(build_root.is_absolute() and build_root.resolve() == build_root and
         production_root.is_absolute() and production_root.resolve() == production_root,
         'exact absolute actual cold and package roots')
    need(config['production_root'] == str(production_root) and config['build_root'] == str(build_root),
         'complete frozen actual cold output and source roots')
    manifest = closed(production_root, 'native-source-manifest.json', MANIFEST, 15, capture)
    need(manifest['source'] == SOURCE and manifest['functions'] == 3700 and manifest['source_input_count'] == 5,
         'same actual full3700 source and five source components')
    capture(production_root / 'source_admission.py', ADMISSION)
    capture(production_root / 'verify_build.py', VERIFIER)
    request = json.loads(capture(build_root / 'build/processes/source/request.json'))
    argv = request['argv']
    need(type(argv) is list and len(argv) == 23 and all(type(x) is str for x in argv) and
         argv[1:4] == ['-I', '-S', '-B'] and Path(argv[0]).resolve() == Path(sys.executable).resolve() and
         argv[4] == str(production_root / 'source-package/compose.py') and tuple(argv[5::2]) == SOURCE_FLAGS and
         request['cwd'] == str(build_root / 'build') and request['timeout_seconds'] == 1200,
         'entire original1200 source phase with nine exact successor arguments')
    parsed = {name: Path(text) for name, text in zip(argv[5::2], argv[6::2])}
    need(all(p.is_absolute() and p.resolve() == p for p in parsed.values()) and
         parsed['--output'] == build_root / 'build/source' and
         {name: str(p) for name, p in parsed.items()} == config['source_arguments'],
         'every declared source argument equals its whole frozen actual cold request')
    need(config['basis_native'] == str(parsed['--basis-package']) and
         config['actual_parent'] == str(parsed['--actual-parent']), 'entire original basis and parent physical bindings')
    closed(Path(config['adam_native']), 'native-source-manifest.json', ADAM_MANIFEST, 22, capture)
    return parsed

def check_proof(document, production_root, arguments, capture):
    production_root = Path(production_root)
    capture(production_root / 'source_admission.py', ADMISSION)
    current = module(production_root / 'source_admission.py', 'adam_order_current_complete_source_reader')
    current.admit_basis(arguments['--basis-package'], capture, arguments['--common-package'])
    original = current.legacy(arguments['--common-package'], capture)
    capture(arguments['--basis-package'] / 'source_admission.py', BASE_ADMISSION)
    base = module(arguments['--basis-package'] / 'source_admission.py', 'adam_order_original_complete3692_reader')
    old_adam = original.legacy(capture)
    common = current.validate(document, original, base, old_adam)
    parent = document['complete_original_common3700_source_proof']['complete_Adam_source_proof']['complete_original_common3692_source_proof']
    need(pin(encoded(parent)) == PARENT_PROOF and parent['source'] == current.PARENT and parent['functions'] == 3692,
         'entire original691935-byte parent proof unchanged')
    need(common['source'] == current.COMMON and common['functions'] == 3675,
         'unchanged whole original3675 source gate remains mandatory')
    return common

def admit_source(source, production_root, arguments, capture):
    production_root = Path(production_root)
    capture(production_root / 'source_admission.py', ADMISSION)
    current = module(production_root / 'source_admission.py', 'adam_order_complete_actual_physical_reader')
    common, physical = current.admit(source, production_root / 'source-package', arguments['--basis-package'],
        arguments['--common-package'], arguments['--adam-package'], arguments['--mse-package'], arguments['--patch-package'],
        capture, saved_parent=arguments['--parent'], actual_parent=arguments['--actual-parent'], actual_common=arguments['--actual-common'])
    need(common['source'] == current.COMMON and common['functions'] == 3675 and
         physical['status'] == 'PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN' and
         physical['source'] == SOURCE and physical['source_population_counts'] == SOURCE_COUNTS and
         physical['all_package_directories_closed'] and physical['all_frozen_source_modes_0644'] and
         physical['all_full_inputs_reread'] and physical['original3675_builder_gate_still_required'] and
         not physical['new_native_built'] and not physical['numerical_qualification_transferred'] and physical['full35_status'] == 'OPEN',
         'every complete successor and unchanged original physical source gate')
    return common, physical

def verifier_argv(source, arguments, config):
    return ['--basis-native', str(arguments['--basis-package']), '--adam-native', config['adam_native'],
        '--common-native', str(arguments['--common-package']), '--adam-package', str(arguments['--adam-package']),
        '--mse-package', str(arguments['--mse-package']), '--patch-package', str(arguments['--patch-package']),
        '--parent', str(arguments['--parent']), '--actual-parent', str(arguments['--actual-parent']),
        '--actual-common', str(arguments['--actual-common']), '--source-output', str(source)]

def check_verifier(report):
    need(report['status'] == 'PASS_COMPLETE_CORE3700_ADAM_ORDER_BUILD_SOURCE_ONLY' and
         report['source_files'] == 15 and report['source_component_files'] == 5 and
         report['original_common_native_source_files'] == 16 and report['original_Adam_native_source_files'] == 22 and
         report['original_native_source_files'] == 364 and report['patch_source_files'] == 9 and
         report['total_build_inverses'] == 16, 'all16 complete current controller inverses and whole source populations')
    common = report['complete_original_verifier_result']
    need(common['status'] == 'PASS_COMPLETE_CORE3700_BUILD_SOURCE_ONLY' and
         common['source_files'] == 16 and common['source_component_files'] == 5 and
         common['original_Adam_native_source_files'] == 22 and common['original_native_source_files'] == 364 and
         common['original_source_component_files'] == 353 and common['total_build_inverses'] == 14,
         'entire original common3700 verifier and all14 complete inverses')
    for current, controls in ((report, 8), (common, 7)):
        need(all(current[key] is True for key in PREDICATES), 'every original terminal, mode, source and resource predicate')
        need(len(current['source_proof_corruption_controls']) == controls and
             all(row['status'] == 'REJECTED' and row['error'] for row in current['source_proof_corruption_controls']),
             'all complete actual source corruption controls')
        need(len(current['closed_directory_and_mode_controls']) == 2 and
             all(row['status'] == 'REJECTED' and row['error'] for row in current['closed_directory_and_mode_controls']),
             'both actual complete directory and original permission rejection controls')
        need(len(current['new_complete_controller_inverses']) == 2 and
             {row['target'] for row in current['new_complete_controller_inverses']} == {'build.py', 'resource_build.py'} and
             all(row['complete_inverse'] for row in current['new_complete_controller_inverses']), 'both whole controller inverses')
        need(len(current['actual_cli_help']) == 2 and {row['script'] for row in current['actual_cli_help']} == {'build.py', 'resource_build.py'} and
             all(row['exit_code'] == 0 and row['stderr'] == pin(b'') and row['stdout']['bytes'] > 0 for row in current['actual_cli_help']),
             'both actual complete CLI parses with zero stderr')
        need(all(current[key] is False for key in ('compiler_executed', 'linker_executed', 'new_native_executed',
             'Torch_reference_executed', 'numerical_qualification_transferred')) and current['full35_status'] == 'OPEN',
             'source checks transfer no numerical or full rewrite qualification')
    adam = common['complete_original_verifier_result']
    need(adam['status'] == 'PASS_COMPLETE_ADAM3695_BUILD_SOURCE_ONLY' and adam['source_files'] == 22 and
         adam['source_component_files'] == 12 and adam['complete_original_native_package_files'] == 364 and
         adam['complete_original_source_files'] == 353 and adam['total_build_inverses'] == 12 and
         len(adam['source_corruption_controls']) == 7 and all(row['status'] == 'REJECTED' for row in adam['source_corruption_controls']) and
         all(adam[key] is True for key in PREDICATES), 'whole original Adam3695 verifier, seven controls and all12 inverses')
    base = adam['complete_original_build_verifier_report']
    need(base['status'] == 'PASS_COMPLETE_CORE3692_BUILD_SOURCE_ONLY' and base['source_files'] == 364 and
         base['producer_source_files'] == 353 and base['total_build_inverses'] == 10 and
         base['all_original_limits_and_terminal_predicates_unchanged'] and base['whole_original_supervisor_and_resource_unchanged'] and
         base['original1200s_phase_implementation_unchanged'] and base['original3675_source_gate_still_executed_by_new_builder'] and
         base['all_inputs_unchanged'], 'entire original3692 complete verifier and ten source inverses')
    return {'current': 16, 'common3700': 14, 'Adam3695': 12, 'common3692': 10}
