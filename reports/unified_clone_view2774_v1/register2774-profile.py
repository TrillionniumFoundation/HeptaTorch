#!/usr/bin/env python3
"""Add one explicit complete source profile and its pinned image16 builder."""
import ast
import hashlib
import json
from pathlib import Path
import pprint

ROOT = Path(__file__).resolve().parent
DIRECTORY = 'tools/current_runtime/clone_view2774_v1/'
BUILDER = ROOT/'tools/current_runtime/rankn_current/build.py'
ORIGINAL_SHA = 'db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    original = BUILDER.read_bytes()
    if sha(original) != ORIGINAL_SHA and sha(original[:-1]) == ORIGINAL_SHA:
        original = original[:-1]
    assert sha(original) == ORIGINAL_SHA
    snapshot = ROOT/DIRECTORY
    dependency = json.loads((ROOT/'tools/current_runtime/typed_clone_view2774_v3/build-dependencies.json').read_bytes())
    pins = {key: value['sha256'] for key, value in dependency['project_inputs'].items()}
    pins[DIRECTORY+'source-index.json'] = sha((snapshot/'source-index.json').read_bytes())
    package = 'tools/current_runtime/typed_clone_view2774_v3/'
    for relative in ('compose.py', 'basis-hia-dsl.py', 'tools/current_runtime/typed_view_retained2743_v2/basis-source-checker.py'):
        pins[package+relative] = sha((ROOT/package/relative).read_bytes())
    profile = {
        'composer': DIRECTORY+'compose.py', 'composer_sha256': sha((snapshot/'compose.py').read_bytes()),
        'profile_file': DIRECTORY+'profile.json',
        'profile_schema': 'heptatorch.complete-clone-view2774.profile.v1',
        'source_sha256': '2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8',
        'manifest_sha256': '793dc8ca574ff5efe401799e7c17ec7dc2a7a4de5385c490ae4dd9692724c762',
        'native_sha256': '669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73',
        'functions': 2774, 'units': 53, 'name': 'typed-clone-view2774-v1', 'prefix': 'hiacview',
        'last_rankn_opcode': 60025, 'source_gate': 'complete_hia_snapshot_and_original_composer',
        'snapshot_directory': DIRECTORY.rstrip('/'),
        'builder': 'tools/current_runtime/linker_image16_v1/portable.py',
        'source_pins': pins,
        'tool_pins': {'compiler': dependency['compiler']['sha256'], 'linker': dependency['linker_image16']['sha256']},
        'admission_required_fields': {
            'complete_parent_inverse': True, 'parent_functions': 2748, 'unchanged_parent_functions': 2730,
            'whole_native_callgraph_acyclic': True, 'all_new_blocks_reachable': True,
            'all_new_direct_call_arities_verified': True, 'snapshot_source_rejoined_exactly': True,
            'original_composer_reexecuted': True, 'snapshot_parts': 60,
        },
    }
    frozen = {'schema': profile['profile_schema'], **profile}
    raw = (json.dumps(frozen, sort_keys=True, indent=2)+'\n').encode()
    (snapshot/'profile.json').write_bytes(raw)
    profile['profile_sha256'] = sha(raw)
    edits = [
        ('PROFILES = {\n', 'PROFILES = {\n    \'clone_view2774\': '+pprint.pformat(profile, sort_dicts=True, width=110)+',\n'),
        ('        for relative, digest in pins.items():\n            check_file(root / relative, digest)\n        if "profile_file" in profile:',
         '        pins.update(profile.get("source_pins", {}))\n        for relative, digest in pins.items():\n            check_file(root / relative, digest)\n        builder = profile.get("builder", PORTABLE + "/build_portable.py")\n        require(builder in pins, "selected builder must have a complete source pin")\n        if "profile_file" in profile:'),
        ('            for role in TOOL_PINS:\n', '            selected_tool_pins = profile.get("tool_pins", TOOL_PINS)\n            for role in selected_tool_pins:\n'),
        ('                check_file(path, TOOL_PINS[role])\n', '                check_file(path, selected_tool_pins[role])\n'),
        ('                  portable / "build_portable.py", arguments, root)\n',
         '                  root / builder, arguments, root)\n'),
    ]
    derived = original.decode()
    for before, after in edits:
        assert derived.count(before) == 1
        derived = derived.replace(before, after, 1)
    inverse = derived
    for before, after in reversed(edits):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before, 1)
    assert inverse.encode() == original
    def profiles(text):
        tree = ast.parse(text)
        return next(ast.literal_eval(node.value) for node in tree.body
                    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                    and node.targets[0].id == 'PROFILES')
    old, new = profiles(original), profiles(derived)
    assert all(new[key] == value for key, value in old.items()) and set(new)-set(old) == {'clone_view2774'}
    BUILDER.write_text(derived)
    report = {'status': 'PASS_EXPLICIT_PROFILE_REGISTRATION_SOURCE_ONLY',
              'original_builder_sha256': sha(original), 'derived_builder_sha256': sha(derived.encode()),
              'complete_original_builder_inverse': True, 'unchanged_existing_profiles': len(old),
              'existing_default_unchanged': 'integrated1409', 'new_profile': profile,
              'edits': [{'before': first, 'after': last, 'count': 1} for first, last in edits],
              'native_executed': False, 'runtime_qualified': False}
    (ROOT/'registration-inverse.json').write_text(json.dumps(report, sort_keys=True, indent=2)+'\n')
    print(json.dumps({key: report[key] for key in ('status', 'unchanged_existing_profiles', 'complete_original_builder_inverse', 'derived_builder_sha256')}, sort_keys=True))

if __name__ == '__main__':
    main()
