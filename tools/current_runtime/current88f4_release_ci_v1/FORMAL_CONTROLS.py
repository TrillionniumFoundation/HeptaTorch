#!/usr/bin/env python3
"""Bind the original four CI algorithms to the complete installed 88f4 release."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

PREFIX = 'tools/current_runtime/current88f4_release_ci_v1'
RELEASE = 'runtime/current88f4_release_v1'
COMMON_PIN = {'bytes': 11433, 'sha256': '52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099'}
TEMPLATES = {
    'ENTRY.py': {'bytes': 11421, 'sha256': 'a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20'},
    'SUPERVISED65.py': {'bytes': 21943, 'sha256': '8d41793fcc77ab5a46cf456c02705509b62242b9975219ed4ee96b44d10aa752'},
    'MACHINE64.py': {'bytes': 42183, 'sha256': 'f34dedd93d664c597364539ec9c86e801167c58e60170641b352c7aae1970afa'},
    'CI.py': {'bytes': 66255, 'sha256': '1e5b104cb64f9fb77bb61ce5d0857bef3eac4dfe355d6fefc864aba8e07013ea'},
    'CHECK_COMPLETE_ORIGINAL_HEADER.py': {'bytes': 24974, 'sha256': '039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'},
    'AF72_CI_COMMON.py': COMMON_PIN,
}
PROFILE_PIN = {'bytes': 107174, 'sha256': '378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0'}
MANIFEST_PIN = {'bytes': 60006, 'sha256': 'dde9f16f7103a26aa22ef7c7bca1f3ab04969ebb072f42647e174b7ba85e80b6'}
ENTRY_PIN = {'bytes': 11422, 'sha256': '8bef7f7916edaa071053c085538937af6f4004ea9dfbb4c7c4c8466026fd9121'}
SOURCE_PIN = {'bytes': 15863089, 'sha256': '88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81'}
IMAGE_PIN = {'bytes': 16769024, 'sha256': 'f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665'}
COUNTS = {'functions': 4540, 'blocks': 44496, 'instructions': 210296, 'units_planned': 64}

common_path = Path(__file__).with_name('basis') / 'AF72_CI_COMMON.py'
common_raw = common_path.read_bytes()
if {'bytes': len(common_raw), 'sha256': hashlib.sha256(common_raw).hexdigest()} != COMMON_PIN:
    raise ValueError('complete original common helper')
C = types.ModuleType('_release_fixed_original_common')
C.__file__ = str(common_path)
exec(compile(common_raw, str(common_path), 'exec', dont_inherit=True, optimize=0), C.__dict__)


def generate(repo, head, installed, formal):
    repo, installed, formal = map(C.clean, (repo, installed, formal))
    own, own_row = C.committed(repo, head, PREFIX + '/FORMAL_CONTROLS.py')
    C.need(own == Path(__file__).read_bytes(), 'complete committed derivation code')
    manifest_raw, manifest_row = C.committed(repo, head, RELEASE + '/MANIFEST.json', MANIFEST_PIN)
    manifest = C.parse(manifest_raw)
    C.need(manifest['schema'] == 'heptatorch.offline-runtime-release.v1'
           and manifest['file_count'] == 130 and manifest['source_file_count'] == 113
           and manifest['client_file_count'] == 14 and manifest['image'] == IMAGE_PIN,
           'whole fixed source client and image release')
    local_manifest, local_manifest_row = C.read(installed / 'RELEASE.json', MANIFEST_PIN)
    C.need(local_manifest == manifest_raw, 'installed complete manifest equals committed release')
    expected_names = {row['path'] for row in manifest['files']} | {'RELEASE.json', 'INSTALLATION.json'}
    C.need(len(expected_names) == 132, 'complete unique installed member population')
    actual_names = set()
    for path in installed.rglob('*'):
        C.need(not path.is_symlink(), 'ordinary installed member')
        if path.is_file():
            actual_names.add(path.relative_to(installed).as_posix())
    C.need(actual_names == expected_names, 'whole installed132 membership')
    installed_rows = {}
    for item in manifest['files']:
        raw, row = C.read(installed / item['path'], item)
        C.need((Path(row['path']).stat().st_mode & 0o7777) == item['mode'], 'exact installed mode')
        installed_rows[item['path']] = row
    package = installed / 'package'
    profile_raw, profile_row = C.read(package / 'PROFILE.json', PROFILE_PIN)
    profile = C.parse(profile_raw)
    C.need(profile['source_counts'] == COUNTS and profile['original14_limits'] == C.CAPS
           and profile['original_supervised_gate'] == {'timeout_seconds': 600, 'memory_max_bytes': 4294967296}
           and profile['original_tool_calls'] == {'compiler': 64, 'linker': 1, 'per_call_timeout_seconds': 120}
           and profile['expected_native_sha256'] is None and not profile['runtime_qualified']
           and not profile['full_pytorch_rewrite_complete'], 'exact original population bounds and qualification')
    C.need(C.ident(installed_rows['package/source82/tools/current_runtime/source/runtime.hepta']) == SOURCE_PIN,
           'entire exact 88f4 HIA source')
    installation_raw, installation_row = C.read(installed / 'INSTALLATION.json')
    installation = C.parse(installation_raw)
    C.need(installation['status'] == 'PASS_COMPLETE_OFFLINE_INSTALL'
           and installation['manifest'] == MANIFEST_PIN and installation['payload_files'] == 130
           and installation['native_image'] == IMAGE_PIN and not installation['native_executed']
           and not installation['compiler_executed'] and not installation['network_used'],
           'actual complete offline installer result')
    templates, template_rows = {}, {}
    for name, fixed in TEMPLATES.items():
        raw, row = C.committed(repo, head, PREFIX + '/basis/' + name, fixed)
        templates[name], template_rows[name] = raw.decode(), row
    results, relations = {}, {}

    def transform(name, changes, output_name=None):
        before = templates[name]
        after, edits = before, []
        for old, new, count in changes:
            C.need(count > 0 and after.count(old) == count, 'complete exact substitution: ' + name + ': ' + old)
            after = after.replace(old, new)
            edits.append({'before': old, 'after': new, 'count': count})
        reverse = after
        for edit in reversed(edits):
            C.need(reverse.count(edit['after']) == edit['count'], 'complete inverse substitution count')
            reverse = reverse.replace(edit['after'], edit['before'])
        C.need(reverse == before, 'whole original control inverse')
        ast.parse(after, filename=output_name or name)
        target = output_name or name
        results[target] = after.encode()
        relations[target] = {'before': template_rows[name], 'after': C.pin(results[target]),
                             'edits': edits, 'complete_forward_inverse': True}
        return C.pin(results[target])

    def compact(value):
        return json.dumps(C.ident(value), separators=(',', ':'))

    def tup(value):
        return '(' + str(value['bytes']) + ', "' + value['sha256'] + '")'

    ep = transform('ENTRY.py', [
        ('EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}',
         'EXPECTED_PROFILE = ' + compact(PROFILE_PIN), 1)])
    C.need(ep == ENTRY_PIN, 'exact previously installed and exercised ENTRY')
    committed_entry, _ = C.committed(repo, head, RELEASE + '/ENTRY.py', ENTRY_PIN)
    C.need(committed_entry == results['ENTRY.py'], 'release entry and CI entry identical')
    sp = transform('SUPERVISED65.py', [
        ('EXPECTED_ENTRY = {"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}', 'EXPECTED_ENTRY = ' + compact(ep), 1),
        ('dict(functions=4524,blocks=44594,instructions=210300,units_planned=64)', 'dict(functions=4540,blocks=44496,instructions=210296,units_planned=64)', 1),
        ('["complete_core_bodies_matched"]==4524', '["complete_core_bodies_matched"]==4540', 2),
        ('assert imported_calls==26682', 'assert imported_calls==26763', 1),
        ('J["instructions"]==210300', 'J["instructions"]==210296', 1),
        ('J["blocks"]==44594', 'J["blocks"]==44496', 1)])
    mp = transform('MACHINE64.py', [
        ('EXPECTED_ENTRY = {"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}', 'EXPECTED_ENTRY = ' + compact(ep), 1),
        ('EXPECTED_SUPERVISOR = {"bytes":21943,"sha256":"8d41793fcc77ab5a46cf456c02705509b62242b9975219ed4ee96b44d10aa752"}', 'EXPECTED_SUPERVISOR = ' + compact(sp), 1),
        ('EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}', 'EXPECTED_PROFILE = ' + compact(PROFILE_PIN), 1),
        ('EXPECTED_COUNTS = {"functions":4524,"blocks":44594,"instructions":210300,"external_calls":26682,"unit_count":64}', 'EXPECTED_COUNTS = {"functions":4540,"blocks":44496,"instructions":210296,"external_calls":26763,"unit_count":64}', 1),
        ('J["complete_core_bodies_matched"] == 4524', 'J["complete_core_bodies_matched"] == 4540', 1),
        ('profile["source_counts"] == {"functions": 4483, "blocks": 44388, "instructions": 210013, "units_planned": 64}',
         'profile["source_counts"] == {"functions": 4540, "blocks": 44496, "instructions": 210296, "units_planned": 64}', 1)])
    changes = [
        ('ENTRY = "tools/current_runtime/currentaf72_native22_once_v1/ENTRY.py"', 'ENTRY = ' + json.dumps(str(formal / 'ENTRY.py')), 1),
        ('PROFILE = "runtime/currentaf72_native22_once_v1/PROFILE.json"', 'PROFILE = ' + json.dumps(str(package / 'PROFILE.json')), 1),
        ('MACHINE = "tools/current_runtime/currentaf72_native22_once_v1/MACHINE64.py"', 'MACHINE = ' + json.dumps(str(formal / 'MACHINE64.py')), 1),
        ('ENTRY_PIN = (11421, "a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20")', 'ENTRY_PIN = ' + tup(ep), 1),
        ('PROFILE_PIN = (49864, "3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d")', 'PROFILE_PIN = ' + tup(PROFILE_PIN), 1),
        ('MACHINE_PIN = (42183, "f34dedd93d664c597364539ec9c86e801167c58e60170641b352c7aae1970afa")', 'MACHINE_PIN = ' + tup(mp), 1)]
    literal = '"runtime/currentaf72_native22_once_v1"'
    changes.append((literal, json.dumps(str(package)), templates['CI.py'].count(literal)))
    transform('CI.py', changes)
    transform('CHECK_COMPLETE_ORIGINAL_HEADER.py', [])
    transform('AF72_CI_COMMON.py', [
        ('SOURCE={"bytes":15733074,"sha256":"af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129"}', 'SOURCE=' + compact(SOURCE_PIN), 1),
        ('NATIVE={"bytes":16777216,"sha256":"1d232f655e46de3d7d2a8afdab57995b21e96069adc3abe4e80c3a596b615855"}', 'NATIVE=' + compact(IMAGE_PIN), 1),
        ('{"functions":4524,"complete_core_bodies_matched":4524,"blocks":44594,"instructions":210300,"units_planned":64}', '{"functions":4540,"complete_core_bodies_matched":4540,"blocks":44496,"instructions":210296,"units_planned":64}', 1),
        ('machine["imported_call_occurrences"]==26682', 'machine["imported_call_occurrences"]==26763', 1),
        ('machine["stack"]["required_stack_bytes"]==472512', 'machine["stack"]["required_stack_bytes"]==470176', 1)], 'ADMIT_CURRENT_CI.py')
    for row in [own_row, manifest_row, local_manifest_row, profile_row, installation_row,
                *installed_rows.values(), *template_rows.values()]:
        C.same(row)
    return results, {'schema': 'heptatorch.current88f4.complete-formal-binding.v1', 'head': head,
                     'installed': str(installed), 'package': str(package), 'formal': str(formal),
                     'profile': profile_row, 'manifest': manifest_row, 'installed_manifest': local_manifest_row,
                     'installation': installation_row, 'all130_installed_files': installed_rows,
                     'controls': relations, 'original14_limits': C.CAPS, 'source_counts': COUNTS,
                     'imported_call_occurrences': 26763, 'required_stack_bytes': 470176,
                     'all_original_resource_and_algorithm_logic_unchanged': True,
                     'compiler_or_native_executed': False, 'qualification_inherited': False}


def materialize(repo, head, installed, formal):
    formal = C.clean(formal)
    code, relation = generate(repo, head, installed, formal)
    C.need(not formal.exists(), 'new formal output directory')
    formal.mkdir(parents=True)
    rows = {name: C.put(formal / name, raw) for name, raw in code.items()}
    relation_row = C.dump(formal / 'COMPLETE_CONTROL_RELATION.json', relation)
    return {'controls': rows, 'relation': relation_row, 'profile': relation['profile']}


def prepared(repo, head, root):
    root = C.clean(root)
    raw, row = C.read(root / 'REPORT.json')
    report = C.parse(raw)
    C.need(report['status'] == 'PASS_COMPLETE130_OFFLINE_INSTALL_AND_FORMAL_CONTROLS'
           and report['head'] == head and report['native_executed'] is False
           and report['all_complete_inputs_unchanged'] is True, 'complete same-head preparation')
    installed, formal = root / 'installed', root / 'formal'
    code, relation = generate(repo, head, installed, formal)
    for name, raw in code.items():
        actual, actual_row = C.read(formal / name)
        C.need(actual == raw and actual_row == report['formal']['controls'][name],
               'same complete derived control and physical identity')
    actual, actual_row = C.read(formal / 'COMPLETE_CONTROL_RELATION.json')
    C.need(actual == C.enc(relation) and actual_row == report['formal']['relation'],
           'complete reproducible formal derivation')
    C.same(row)
    return report, code, relation, row
