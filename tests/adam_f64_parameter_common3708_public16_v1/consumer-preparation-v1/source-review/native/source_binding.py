#!/usr/bin/env python3
"""Bind the successor to its exact cold request and all complete source ancestors."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

SOURCE = {'bytes': 11914640, 'sha256': '756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc'}
MANIFEST = {'bytes': 2425, 'sha256': '992ce2533e57a0239b704139d7a825f04e0440d891dcbc17b4b5c5cfadfbfeb3'}
ADMISSION = {'bytes': 15326, 'sha256': '6cdf662694bc4b015256e811c817ecec40a105e560d6ad9a685bfa49dbf8f3b6'}
VERIFIER = {'bytes': 12647, 'sha256': '14fd952cc8b02e61d2f020a70d00962331164aae0d4b6b40b6fb191fb42f74ae'}
ORIGINAL_BINDING = {"bytes":12477,"sha256":"a1a10539cba9fed925fa2d95f69893e677197974e8533b4ff2dec0e3f13ee6c0"}
BASE_ADMISSION = {'bytes': 17601, 'sha256': 'faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852'}
PARENT_PROOF = {'bytes': 691935, 'sha256': '4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870'}
ADAM_MANIFEST = {'bytes': 4401, 'sha256': '152a07f6c0b01542712d074440d78dca8b3bb502dab3761c885a8efaec07c177'}
SOURCE_FLAGS = ('--parent', '--basis-package', '--actual-parent', '--adam-package', '--mse-package',
                '--common-package', '--patch-package', '--actual-common', '--prior-native', '--f64-package',
                '--actual-current', '--output')
SOURCE_COUNTS = {'own': 5, 'prior_native': 15, 'focused_f64': 68}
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
    need(manifest['source'] == SOURCE and manifest['functions'] == 3708 and manifest['source_input_count'] == 5,
         'same actual full3708 source and five source components')
    capture(production_root / 'source_admission.py', ADMISSION)
    capture(production_root / 'verify_build.py', VERIFIER)
    request = json.loads(capture(build_root / 'build/processes/source/request.json'))
    argv = request['argv']
    need(type(argv) is list and len(argv) == 29 and all(type(x) is str for x in argv) and
         argv[1:4] == ['-I', '-S', '-B'] and Path(argv[0]).resolve() == Path(sys.executable).resolve() and
         argv[4] == str(production_root / 'source-package/compose.py') and tuple(argv[5::2]) == SOURCE_FLAGS and
         request['cwd'] == str(build_root / 'build') and request['timeout_seconds'] == 1200,
         'entire original1200 source phase with twelve exact successor arguments')
    parsed = {name: Path(text) for name, text in zip(argv[5::2], argv[6::2])}
    need(all(p.is_absolute() and p.resolve() == p for p in parsed.values()) and
         parsed['--output'] == build_root / 'build/source' and
         {name: str(p) for name, p in parsed.items()} == config['source_arguments'],
         'every declared source argument equals its whole frozen actual cold request')
    need(config['basis_native'] == str(parsed['--basis-package']) and
         config['actual_parent'] == str(parsed['--actual-parent']), 'entire original basis and parent physical bindings')
    closed(Path(config['adam_native']), 'native-source-manifest.json', ADAM_MANIFEST, 22, capture)
    capture(Path(__file__).with_name('basis_source_binding.py'), ORIGINAL_BINDING)
    return parsed

def check_proof(document, production_root, arguments, capture):
    production_root = Path(production_root)
    capture(production_root / 'source_admission.py', ADMISSION)
    current = module(production_root / 'source_admission.py', 'adam_f64_current_complete_source_reader')
    current.admit_basis(arguments['--basis-package'], capture, arguments['--common-package'], arguments['--prior-native'])
    prior = current.legacy(arguments['--prior-native'], capture)
    original = prior.legacy(arguments['--common-package'], capture)
    capture(arguments['--basis-package'] / 'source_admission.py', BASE_ADMISSION)
    base = module(arguments['--basis-package'] / 'source_admission.py', 'adam_f64_original_complete3692_reader')
    old_adam = original.legacy(capture)
    common = current.validate(document, prior, original, base, old_adam)
    parent = document['complete_original_order3700_source_proof']['complete_original_common3700_source_proof']['complete_Adam_source_proof']['complete_original_common3692_source_proof']
    need(pin(encoded(parent)) == PARENT_PROOF and parent['source'] == current.PARENT and parent['functions'] == 3692,
         'entire original691935-byte parent proof unchanged')
    need(common['source'] == current.COMMON and common['functions'] == 3675,
         'unchanged whole original3675 source gate remains mandatory')
    return common

def admit_source(source, production_root, arguments, capture):
    production_root = Path(production_root)
    capture(production_root / 'source_admission.py', ADMISSION)
    current = module(production_root / 'source_admission.py', 'adam_f64_complete_actual_physical_reader')
    common, physical = current.admit(source, production_root / 'source-package', arguments['--basis-package'],
        arguments['--common-package'], arguments['--adam-package'], arguments['--mse-package'], arguments['--patch-package'],
        arguments['--prior-native'], arguments['--f64-package'], capture,
        saved_parent=arguments['--parent'], actual_parent=arguments['--actual-parent'],
        actual_common=arguments['--actual-common'], actual_current=arguments['--actual-current'])
    need(common['source'] == current.COMMON and common['functions'] == 3675 and
         physical['status'] == 'PASS_COMPLETE_PHYSICAL3708_ADAM_F64_AND_ORIGINAL_ORDER_CHAIN' and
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
        '--actual-common', str(arguments['--actual-common']), '--prior-native', str(arguments['--prior-native']),
        '--f64-package', str(arguments['--f64-package']), '--actual-current', str(arguments['--actual-current']),
        '--source-output', str(source)]

def check_verifier(report):
    prior_path = Path(__file__).with_name('basis_source_binding.py')
    need(pin(prior_path.read_bytes()) == ORIGINAL_BINDING, 'entire frozen original16 source binding')
    prior = module(prior_path, 'adam_f64_unchanged_all_original_verifier_checks')
    counts = prior.check_verifier(report['complete_original_verifier_result'])
    need(report['status'] == 'PASS_COMPLETE_CORE3708_ADAM_F64_BUILD_SOURCE_ONLY' and
         report['source_files'] == 15 and report['source_component_files'] == 5 and
         report['original_order_native_source_files'] == 15 and report['original_common_native_source_files'] == 16 and
         report['original_Adam_native_source_files'] == 22 and report['original_native_source_files'] == 364 and
         report['patch_source_files'] == 9 and report['focused_F64_source_files'] == 68 and
         report['total_build_inverses'] == 18, 'all18 complete current inverses and whole original source populations')
    need(all(report[key] is True for key in PREDICATES),
         'every original terminal, mode, source and resource predicate')
    need(len(report['source_proof_corruption_controls']) == 12 and
         all(row['status'] == 'REJECTED' and row['error'] for row in report['source_proof_corruption_controls']),
         'all twelve actual complete source corruption controls')
    need(len(report['closed_directory_and_mode_controls']) == 2 and
         all(row['status'] == 'REJECTED' and row['error'] for row in report['closed_directory_and_mode_controls']),
         'both actual complete directory and original permission rejection controls')
    need(len(report['new_complete_controller_inverses']) == 2 and
         {row['target'] for row in report['new_complete_controller_inverses']} == {'build.py', 'resource_build.py'} and
         all(row['complete_inverse'] for row in report['new_complete_controller_inverses']),
         'both whole new controller inverses')
    need(len(report['actual_cli_help']) == 2 and {row['script'] for row in report['actual_cli_help']} == {'build.py', 'resource_build.py'} and
         all(row['exit_code'] == 0 and row['stderr'] == pin(b'') and row['stdout']['bytes'] > 0 for row in report['actual_cli_help']),
         'both actual complete CLI parses with zero stderr')
    need(all(report[key] is False for key in ('compiler_executed', 'linker_executed', 'new_native_executed',
         'Torch_reference_executed', 'numerical_qualification_transferred')) and report['full35_status'] == 'OPEN',
         'source checks transfer no numerical or full rewrite qualification')
    return {'current': 18, 'order3700': counts['current'], 'common3700': counts['common3700'],
            'Adam3695': counts['Adam3695'], 'common3692': counts['common3692']}

