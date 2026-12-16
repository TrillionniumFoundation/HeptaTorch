#!/usr/bin/env python3
"""Bind the complete clone720 gate to one explicitly built common image."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

BASE = Path('/data/heptatorch-26f138-clone720-gates-draft04/source/tests/rankn_clone_retain_grad_native_v1')
MAP = BASE.parents[2] / 'publication-map-created.json'
COUNTER_BEFORE = '''        def owner(self, label):
            value = super().owner(label)
            self.logical_owner_bytes += len(value['bytes'])
            return value
'''
COUNTER_AFTER = '        # Inherit the original whole-Owner reader and its byte counter exactly once.\n'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'ordinary complete fixed gate input')
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'whole gate input stable through read')
    return raw


def compose(config, output):
    need(set(config) == {'image', 'candidate', 'source_package', 'build_report', 'binary',
                         'source_sha256', 'native_sha256', 'reader', 'reader_sha256',
                         'reader_counts', 'functions'}, 'complete explicit common-image configuration')
    need(re.fullmatch(r'common[0-9]+', config['image']) is not None
         and config['image'] == 'common' + str(config['functions'])
         and config['functions'] >= 2632, 'one explicit common-image function inventory')
    need(set(config['reader_counts']) == {'native_products', 'native_processes', 'coordinator_processes'},
         'complete paired build denominator')
    for key in ('source_sha256', 'native_sha256', 'reader_sha256'):
        need(re.fullmatch('[0-9a-f]{64}', config[key]) is not None, 'whole SHA256 binding')
    need(pin(identity(config['binary']))['sha256'] == config['native_sha256']
         and pin(identity(config['reader']))['sha256'] == config['reader_sha256'],
         'actual whole common ELF and complete independent reader')
    original_map = json.loads(identity(MAP))
    files = {}
    for row in original_map['files']:
        path = Path(row['local_path'])
        if not path.is_relative_to(BASE):
            continue
        raw = identity(path)
        need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'all complete published original gate files')
        files[path.relative_to(BASE).as_posix()] = raw
    need(len(files) == 15, 'entire original fifteen-file gate package')
    edits, original = [], dict(files)

    def edit(name, before, after, count=1):
        need(before != after and files[name].count(before.encode()) == count and after.encode() not in files[name],
             ('exact counted gate adapter', name, before))
        files[name] = files[name].replace(before.encode(), after.encode())
        edits.append(dict(name=name, before=before, after=after, count=count))

    profile = files['profile.py'].decode()
    replacements = {
        'CANDIDATE': 'Path(' + repr(config['candidate']) + ')',
        'SOURCE_PACKAGE': 'Path(' + repr(config['source_package']) + ')',
        'BUILD': 'Path(' + repr(config['build_report']) + ')',
        'BINARY': 'Path(' + repr(config['binary']) + ')',
        'SOURCE': repr(config['source_sha256']),
        'NATIVE': repr(config['native_sha256']),
        'RETAINED': '60025',
    }
    for name, value in replacements.items():
        lines = [line for line in profile.splitlines(True) if line.startswith(name + ' = ')]
        need(len(lines) == 1, 'one full original profile assignment')
        edit('profile.py', lines[0], name + ' = ' + value + '\n')
    append = ('\nCOMMON_READER = Path(' + repr(config['reader']) + ')\n'
              + 'COMMON_READER_SHA = ' + repr(config['reader_sha256']) + '\n'
              + 'COMMON_READER_COUNTS = ' + repr(config['reader_counts']) + '\n')
    files['profile.py'] += append.encode()
    edit('binding.py', 'old_profile.RETAINED == profile.RETAINED',
         'old_profile.RETAINED == 60024 and profile.RETAINED == 60025')
    edit('binding.py', "    paths |= {profile.BOUNDARY / 'binding.py', profile.PARENT_READER,\n",
         "    paths |= {profile.COMMON_READER, profile.BOUNDARY / 'binding.py', profile.PARENT_READER,\n")
    edit('binding.py', 'candidate2625', config['image'], 3)
    for name in ('run.py', 'recheck.py', 'replay.py'):
        edit(name, "('baseline2611', 'candidate2625')", '(' + repr(config['image']) + ',)')
    edit('replay.py', "original['image'] == 'candidate2625'", "original['image'] == " + repr(config['image']))
    edit('replay.py', COUNTER_BEFORE, COUNTER_AFTER)
    edit('recheck.py', 'def recheck(build_report, source_package):\n',
         'def previous2625_recheck(build_report, source_package):\n')
    edit('recheck.py', '    _, profile, _ = derive()\n',
         "    profile = load(HERE / 'profile.py', 'clone720_exact_common_profile')\n")
    bridge = '''def recheck(build_report, source_package):
    profile = load(HERE / 'profile.py', 'clone720_exact_common_build_profile')
    raw = profile.COMMON_READER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != profile.COMMON_READER_SHA:
        raise ValueError('whole exact common-image independent build reader')
    reader = load(profile.COMMON_READER, 'clone720_complete_common_image_reader')
    result = reader.recheck(Path(build_report), Path(source_package))
    if (result['source_sha256'] != profile.SOURCE or result['native_sha256'] != profile.NATIVE
            or result['counts'] != profile.COMMON_READER_COUNTS
            or not result['source_inverse_regenerated']
            or result['complete_files_rechecked'] <= 0 or result['complete_reports_rechecked'] <= 0):
        raise ValueError('every exact common source, paired native product and complete original report')
    if profile.COMMON_READER.read_bytes() != raw:
        raise ValueError('whole common reader unchanged')
    result['clone720_common_reader'] = dict(path=str(profile.COMMON_READER), bytes=len(raw),
        sha256=profile.COMMON_READER_SHA, explicit_retained_route=60025, explicit_clone_route=60020)
    return result


'''
    edit('recheck.py', '\ndef main():\n', '\n' + bridge + 'def main():\n')
    inverse = dict(files)
    need(inverse['profile.py'].endswith(append.encode()), 'one explicit common reader profile suffix')
    inverse['profile.py'] = inverse['profile.py'][:-len(append.encode())]
    for row in reversed(edits):
        need(inverse[row['name']].count(row['after'].encode()) == row['count'], 'entire adapter inverse cardinality')
        inverse[row['name']] = inverse[row['name']].replace(row['after'].encode(), row['before'].encode())
    need(inverse == original, 'all fifteen original source files recovered byte for byte')
    need(files['engine.py'] == original['engine.py'] and files['observer.py'] == original['observer.py'],
         'all original execution, numerical, physical, geometry, Version and lifetime predicates byte-identical')
    need(all(identity(BASE / name) == raw for name, raw in original.items()), 'all original gate files remain unchanged')
    for name, raw in files.items():
        if name.endswith('.py'):
            ast.parse(raw)
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    report = dict(schema='heptatorch.clone720.common-image-gate-source.v1',
        status='PASS_COMPLETE_COMMON_CLONE720_GATE_INVERSE', configuration=config,
        original_root=str(BASE), output=str(output), edits=edits, profile_append=append,
        original_files={name: pin(raw) for name, raw in original.items()},
        derived_files={name: pin(raw) for name, raw in files.items()},
        all_fifteen_complete_original_files_inverse=True, original_execution_and_observer_byte_identical=True,
        retained_route=dict(original_source_provenance=60024, selected_common_image=60025), clone_route=60020,
        redundant_reader_counter_removed=True, original_shared_owner_and_finish_unchanged=True,
        population_sha256='4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0',
        native_executed=False, runtime_qualified=False, previous_image_qualification_transferred=False)
    (output / 'common-gate-derivation.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    (output / 'common-image-configuration.json').write_text(json.dumps(config, sort_keys=True, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--configuration', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = compose(json.loads(identity(args.configuration)), args.output)
    print(json.dumps({key: report[key] for key in ('status', 'configuration', 'original_execution_and_observer_byte_identical')},
                     sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
