#!/usr/bin/env python3
"""Frozen-parser SOURCE admission and pinned-toolchain cold build for final2075 V2.

The complete original2073 -> draft1 -> final V2 chain, one direct replacement,
two new bodies, all2072 retained bodies and38 original-parser units are bound
before compilation. New ELF identity is read only after actual cold output.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import stat
import sys
import tarfile
import traceback
import types

HERE = Path(__file__).resolve().parent
PARENT = 'tools/current_runtime/typed_view_chain218_v1/aggregate.hepta'
PARENT_PIN = {'bytes': 6508671, 'sha256': '1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c', 'git_blob_sha1': '09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9'}
CANDIDATE = 'tools/current_runtime/typed_view_chain218_v1/gradient_state2075_v2/aggregate.hepta'
CANDIDATE_PIN = {'bytes': 6515895, 'sha256': 'fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba', 'git_blob_sha1': '38e71f732a4c3d2dec89be9698aa303ec637f850'}
CHANGED = ['tad218_backward']
SOURCE_CONTRACT = 'tools/ci/typed_chain2075_metadata_v2_cold_v1/source-contract.json'
SOURCE_INVERSE = 'tools/ci/typed_chain2075_metadata_v2_cold_v1/whole-inverse.json'
PARTITION_PREDICTION = 'tools/ci/typed_chain2075_metadata_v2_cold_v1/expected-partition.json'
LINEAGE_INVERSES = ['tools/ci/typed_chain2075_metadata_v2_cold_v1/lineage/original2073-to-draft1.json', 'tools/ci/typed_chain2075_metadata_v2_cold_v1/lineage/draft1-to-final-v2.json']
DRAFT_PIN = {'bytes': 6515068, 'sha256': 'abb998b392c60fa8b9207a040ce479dc0e2576e833657c2ba22002c0e44ab236', 'git_blob_sha1': 'a2305f8a9bc24d26d47917ab0bc21cab08119b9e'}
EXTERNALS = ["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]
FIXED = {'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': {'bytes': 6372, 'sha256': 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de', 'git_blob_sha1': '3c017e8d94bf7176293b85f3b6cede61ee9d26b7'}, 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': {'bytes': 18770, 'sha256': '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead', 'git_blob_sha1': '756e9c48354559a6409340f8c488c0372f64db6e'}, 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': {'bytes': 23515, 'sha256': '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865', 'git_blob_sha1': 'bd552c2a9b063d5b4f77b20571647cb2273adeb8'}, 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': {'bytes': 19708, 'sha256': 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e', 'git_blob_sha1': '7b6681a65640bdf984fa0870c093929270ca3b47'}, 'tools/current_runtime/linker_input32_v1/portable.py': {'bytes': 18771, 'sha256': 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a', 'git_blob_sha1': '8c11537ed7997530e15f955215b0c0eb1ea2922f'}, 'tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92', 'git_blob_sha1': '1212da145674c3dd3f2afcd319d02a38b5cf9bc6'}, 'tests/current_runtime_process.py': {'bytes': 9586, 'sha256': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523', 'git_blob_sha1': 'd4341ebeaea9423433f92b1ea19807445a843724'}, 'tests/native_extensions_v3/cold_pair.py': {'bytes': 9857, 'sha256': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58', 'git_blob_sha1': '30f02306a24beff1b8a9219f9baa1801bb0d6924'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/artifacts38.py': {'bytes': 4041, 'sha256': 'd9fdd6390e9fe4c5eafac3832dabd3178c22ed79906ea6ddf563fa764e3d9f51', 'git_blob_sha1': '5323012cf20c33e84cfa78c1a0e34ef55b5f6907'}, 'tools/current_runtime/typed_view_chain218_v1/build-core.js': {'bytes': 8561, 'sha256': '47fb5b7bdcb4d03d518aab497bfdafe0e366d52ab93b3f1ed822604e4ee5a7de', 'git_blob_sha1': '12c67dd80aa85d77ce565e83b2e4ee0bc06a4efb'}, 'tools/current_runtime/typed_view_chain218_v1/build-numerics.js': {'bytes': 14144, 'sha256': 'b295eb3f8aecaecbb939b41f854a8d6e9f1f4770895c474db781477cabcec59e', 'git_blob_sha1': '7889c565d6d7354abf7221a0ee7f981c9240e739'}, 'tools/current_runtime/typed_view_chain218_v1/build-commands.js': {'bytes': 6030, 'sha256': '0d1cbc946625bf87c4b8362d1dcc387f414f2a246eceba3a7af66eab9716df0f', 'git_blob_sha1': '28045a4c150235e15cea0e0d02510c0b3a9ee8a4'}, 'tools/current_runtime/typed_view_chain218_v1/typed-ssa-check.js': {'bytes': 3473, 'sha256': 'ae70e5a8ed95287ab8803c027647d7bf4cbc108d55ee05a9d4a999dbfed1de8b', 'git_blob_sha1': '9be09f956e40942983114f398de8aa26a7913630'}, 'tools/current_runtime/typed_view_chain218_v1/compose.js': {'bytes': 3601, 'sha256': '4a97262a1d1e93bdbbc5517041b92e85cc8855b7c8c3fd25c4208d878a7d764b', 'git_blob_sha1': 'caf37c197b0a2f4430908da67b7ee5c4726b9b01'}, 'tools/current_runtime/typed_view_chain218_v1/whole-inverse.json': {'bytes': 647499, 'sha256': '1654dbb0c0bab2a651571691ed80ac22929b9a210df09ed33b8888909d4aab67', 'git_blob_sha1': 'd864c1c3bb2223777c9e3bbd15b76d4b2ec5009a'}, 'tools/current_runtime/typed_view_chain218_v1/source-contract.json': {'bytes': 12410, 'sha256': '9d288f1056da42daf4d6079be87106b41d336f7bd1a67bfd94ac1925ea414667', 'git_blob_sha1': 'd47998b9d1cb1678655a1485b53147e54a515f40'}, 'tools/current_runtime/typed_view_chain218_v1/README.md': {'bytes': 7138, 'sha256': '00127e3646f4e36e4bacb276db52630df641eb01b0c95d7319c5d0673e1da6ab', 'git_blob_sha1': 'b565f5034e5d46f3111f6efd5cb331c384c526cb'}, 'tools/current_runtime/typed_view_chain218_v1/static-typed-result.json': {'bytes': 174, 'sha256': '0ecac3f39c73ebe76931b43122eac63725d4b70048618db06080fd0d34225bc6', 'git_blob_sha1': 'd8b79e8ac6bdc50d64f384a5d3e084abe823b566'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/expected-partition.json': {'bytes': 35097, 'sha256': '84d90a2d6469394aee38c32149d227ff6573deb43e0b04acc313ddc9010fb93d', 'git_blob_sha1': '14219e1b28fdf7c76389c23e8a46d04b66cad860'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/source-contract.json': {'bytes': 4412, 'sha256': 'fc175633b20725bed0d3ff57fd9926c63bffea98e0d44daea4824756d2c66543', 'git_blob_sha1': '1fe224640758f371ec8dc232e0c585c2bfb98922'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/whole-inverse.json': {'bytes': 566476, 'sha256': '403639ce221d312c235dc3db1b5aebe51e5550c89c87c3490231575b35187a2a', 'git_blob_sha1': '1d5ed123c49b03bbf6fa339317d77c9fd207faa5'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/lineage/original2073-to-draft1.json': {'bytes': 95517, 'sha256': 'f32b05c48cd44eecb4f0c2a3f2ea9c70e39623fc4414d73e310a3334b55a4b20', 'git_blob_sha1': '6f13ca13446743d4af91f8c53b3d02874086071a'}, 'tools/ci/typed_chain2075_metadata_v2_cold_v1/lineage/draft1-to-final-v2.json': {'bytes': 100111, 'sha256': '0b4f889e69afb8e69db0676a3bc25e91cd53d310fd144a0a923f3dc0d62219f3', 'git_blob_sha1': '400263bffd96d9be0992ab2dd581c295957c7f30'}}
ARCHIVE = 'evidence/combined2044-native-v1/combined2044-complete.tar.xz'
ARCHIVE_PIN = {
  "bytes": 6960672,
  "git_blob_sha1": "1f1f0f3bc710ffa9ff97f6d21751c6f8dd6d2ace",
  "sha256": "8891371c9f7415b4a954e619d44b635675a3c592c9fd6798ddc3e98f975dfad7"
}
MANIFEST_PIN = {
  "bytes": 2320035,
  "git_blob_sha1": "253fba494dc99519c157c8442e4ec0057a3bc4b3",
  "sha256": "7a3d68eba1f19c1446a50426d595727406e6064ebad8c02d3f7b7c2a3be42e5f"
}
ARCHIVE_MEMBERS = 3545
ARCHIVE_TOTAL_PAYLOAD_BYTES = 203093993
TOOL_PINS = {
    'stack-module-compiler': dict(bytes=729088,
        sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
    'generator-session-linker32': dict(bytes=450560,
        sha256='8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417'),
}
PROFILE = 'typed_chain2075_metadata_v2'
PROCESS_LIMITS = dict(address_space_bytes=1536 << 20, cpu_seconds_per_process=900,
                      individual_file_bytes=64 << 20, minimum_available_bytes=512 << 20,
                      image_bytes=8 << 20)
BACKEND_LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256,
    blocks=2560, blocks_per_function=256, instructions=8192, parameters=16, results=3,
    objects=64, link_bytes=33554432, stack_path_bytes=8384512, stack_bytes=8388608,
    stack_reserve_bytes=4096)
FIXED_BASE = 'tools/current_runtime/integrated_is_set_to1317_v1'
ARTIFACT_READER = 'tools/ci/typed_chain2075_metadata_v2_cold_v1/artifacts38.py'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mode,
            s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
         ('ordinary entire file', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same pathname and opened file', str(path)))
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before),
             ('same full-read file descriptor', str(path)))
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         ('whole stable file', str(path)))
    value = pin(raw)
    if expected is not None:
        need(all(value[key] == expected[key] for key in ('bytes', 'sha256')),
             ('complete frozen length and SHA', str(path)))
        if 'git_blob_sha1' in expected:
            need(value['git_blob_sha1'] == expected['git_blob_sha1'],
                 ('complete frozen Git identity', str(path)))
    return raw, dict(path=str(path), **value, mode=stat.S_IMODE(before.st_mode),
                     physical=list(signature(before)))

def canonical_file(path):
    path = Path(os.path.abspath(path))
    need(path.resolve(strict=True) == path and not path.is_symlink(),
         ('canonical existing input path', str(path)))
    return path

def write_new(path, raw, mode=0o600):
    path = Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw)
        stream.flush()
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and stat.S_IMODE(before.st_mode) == mode, 'fresh single-link output mode')
    actual, record = read(path)
    need(actual == raw and signature(path.lstat()) == signature(before),
         ('whole exclusive output readback', str(path)))
    return record

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def dump_new(path, value):
    return write_new(path, json_bytes(value))

def load_pinned(path, expected, name):
    raw, _ = read(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def verify_source(parser, parent, candidate):
    """Verify the complete original2073 -> draft1 -> final2075 V2 source chain."""
    repository = HERE.parents[2]
    contract_raw, _ = read(repository / SOURCE_CONTRACT, FIXED[SOURCE_CONTRACT])
    inverse_raw, _ = read(repository / SOURCE_INVERSE, FIXED[SOURCE_INVERSE])
    contract = json.loads(contract_raw, object_pairs_hook=parser.unique_object)
    inverse = json.loads(inverse_raw, object_pairs_hook=parser.unique_object)
    need(contract['schema'] == 'heptatorch.typed-chain2075.gradient-state-v2.source-contract.v1'
         and contract['parent'] == PARENT_PIN and contract['candidate'] == CANDIDATE_PIN
         and contract['functions'] == 2075 and contract['changes'] == 1
         and contract['added_functions'] == 2 and contract['unchanged_functions'] == 2072
         and contract['wire'] == 218 and all(value is None for value in contract['actual'].values()),
         'entire frozen inactive2075 V2 contract; no borrowed execution credit')
    need(pin(parent) == PARENT_PIN and pin(candidate) == CANDIDATE_PIN,
         'complete fixed original2073 and final2075 V2 bytes')
    old, new = parser.parse_source(parent), parser.parse_source(candidate)
    old_names, new_names = list(old['definitions']), list(new['definitions'])
    need(old['functions'] == len(old_names) == 2073
         and new['functions'] == len(new_names) == 2075
         and new_names[:2073] == old_names,
         'complete retained original2073 order plus two new bodies')
    added = new_names[2073:]
    changed = [name for name in old_names if old['definitions'][name] != new['definitions'][name]]
    need(CHANGED == ['tad218_backward'] and changed == CHANGED
         and added == ['tad218_leaf_edge', 'tad218_gradient_policy']
         and len(added) == len(set(added)) == 2 and not set(added) & set(old_names),
         'one exact old backward replacement and two complete new metadata helpers')
    for name in old_names:
        need(old['signatures'][name] == new['signatures'][name],
             ('every original full parameter/result/effect declaration is preserved', name))
    need(inverse['schema'] == 'heptatorch.typed-chain2075.gradient-state-v2.whole-source-inverse.v1'
         and inverse['parent'] == PARENT_PIN and inverse['candidate'] == CANDIDATE_PIN
         and inverse['order'] == old_names and inverse['added_order'] == added,
         'complete explicit direct inverse endpoint and body order')
    header = inverse['header'].encode('utf-8')
    need(header + b''.join(old['definitions'][name] for name in old_names) == parent
         and header + b''.join(new['definitions'][name] for name in new_names) == candidate,
         'both aggregate prefixes and every source byte are accounted for')
    replacements = inverse['replaced']
    need(len(replacements) == 1 and [row['name'] for row in replacements] == CHANGED,
         'one unique whole replacement inverse row')
    for row in replacements:
        name = row['name']
        before, after = row['before'].encode('utf-8'), row['after'].encode('utf-8')
        need(before == old['definitions'][name] and after == new['definitions'][name]
             and pin(before) == row['before_pin'] and pin(after) == row['after_pin'],
             ('entire original2073 replacement preimage and final2075 postimage', name))
    need([row['name'] for row in inverse['added']] == added, 'every added body in order')
    for row in inverse['added']:
        body = row['text'].encode('utf-8')
        need(body == new['definitions'][row['name']] and pin(body) == row['pin'],
             ('entire added source identity', row['name']))
    unchanged = [name for name in old_names if name not in CHANGED]
    need([row['name'] for row in inverse['unchanged']] == unchanged
         and len(unchanged) == 2072, 'all2072 untouched original bodies explicitly present')
    for row in inverse['unchanged']:
        name = row['name']
        need(old['definitions'][name] == new['definitions'][name]
             and pin(new['definitions'][name]) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha1')},
             ('complete unchanged original2073 body', name))
    need(set(contract['functions_full_identity']) == set(CHANGED) | set(added),
         'exact three changed/added body identities')
    for name, expected in contract['functions_full_identity'].items():
        need(pin(new['definitions'][name]) == expected, ('complete final body contract', name))
    need(inverse['protected'] == contract['protected'], 'entire protected-function census')
    for row in contract['protected']:
        name = row['name']
        need(name not in CHANGED and old['definitions'][name] == new['definitions'][name]
             and pin(new['definitions'][name]) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha1')},
             ('old217, tvjp216 and Bool normalization bodies remain exact', name))
    restored = header + b''.join(old['definitions'][name] if name in CHANGED
                                 else new['definitions'][name] for name in old_names)
    composed = header + b''.join(new['definitions'][name] if name in CHANGED
                                else old['definitions'][name] for name in old_names)
    composed += b''.join(new['definitions'][name] for name in added)
    need(restored == parent and composed == candidate,
         'complete direct parent inverse and candidate forward reconstruction')

    # The original two scope-owned inverse documents remain exact inputs. Their
    # complete intermediate source is reconstructed here; no history is renamed.
    lineage_raw = []
    lineage = []
    for path in LINEAGE_INVERSES:
        raw, _ = read(repository / path, FIXED[path])
        record = json.loads(raw, object_pairs_hook=parser.unique_object)
        need(set(record) == {'parent', 'candidate', 'original_order', 'replaced', 'added'},
             ('exact original scope inverse schema', path))
        lineage_raw.append(raw)
        lineage.append(record)
    need(len(lineage) == 2 and contract['lineage_inverse_pins'] == [pin(raw) for raw in lineage_raw]
         and lineage[0]['parent'] == PARENT_PIN and lineage[0]['candidate'] == DRAFT_PIN
         and lineage[1]['parent'] == DRAFT_PIN and lineage[1]['candidate'] == CANDIDATE_PIN,
         'both immutable original correction stages and complete draft1 identity')
    stage_bytes = parent
    stage_parsed = old
    stage_records = []
    for index, record in enumerate(lineage):
        names = list(stage_parsed['definitions'])
        need(record['original_order'] == names, ('complete original stage function order', index))
        expected_changed = [['tad218_backward'], ['tad218_backward', 'tad218_gradient_policy']][index]
        expected_added = [['tad218_leaf_edge', 'tad218_gradient_policy'], []][index]
        need([row['name'] for row in record['replaced']] == expected_changed
             and [row['name'] for row in record['added']] == expected_added,
             ('exact complete stage replacement and addition populations', index))
        replacements_by_name = {}
        for row in record['replaced']:
            need(set(row) == {'name', 'before', 'after'} and row['name'] in names,
                 ('original stage replacement schema and existing name', index))
            before, after = row['before'].encode('utf-8'), row['after'].encode('utf-8')
            need(before == stage_parsed['definitions'][row['name']],
                 ('whole original stage preimage', index, row['name']))
            replacements_by_name[row['name']] = after
        additions = []
        for row in record['added']:
            need(set(row) == {'name', 'text'} and row['name'] not in names,
                 ('original stage addition schema and fresh name', index))
            additions.append(row['text'].encode('utf-8'))
        next_bytes = header + b''.join(replacements_by_name.get(name, stage_parsed['definitions'][name])
                                       for name in names) + b''.join(additions)
        need(pin(stage_bytes) == record['parent'] and pin(next_bytes) == record['candidate'],
             ('both complete original stage endpoint identities', index))
        next_parsed = parser.parse_source(next_bytes)
        need(list(next_parsed['definitions']) == names + expected_added,
             ('every newly parsed intermediate body/order', index))
        for name in names:
            need(stage_parsed['signatures'][name] == next_parsed['signatures'][name],
                 ('every original stage function declaration retained', index, name))
            expected = replacements_by_name.get(name, stage_parsed['definitions'][name])
            need(next_parsed['definitions'][name] == expected,
                 ('whole parsed stage body', index, name))
        for row, body in zip(record['added'], additions):
            need(next_parsed['definitions'][row['name']] == body,
                 ('whole parsed stage addition', index, row['name']))
        restored_stage = header + b''.join(
            stage_parsed['definitions'][name] if name in replacements_by_name
            else next_parsed['definitions'][name] for name in names)
        need(restored_stage == stage_bytes, ('whole exact reverse reconstruction', index))
        stage_records.append(dict(input=pin(lineage_raw[index]), parent=pin(stage_bytes),
            candidate=pin(next_bytes), replaced=expected_changed, added=expected_added,
            old_functions=len(names), new_functions=len(next_parsed['definitions']),
            complete_forward=True, complete_inverse=True))
        stage_bytes, stage_parsed = next_bytes, next_parsed
    need(stage_bytes == candidate, 'the two original full stages reproduce the exact final candidate')
    external_before = sorted(set().union(*old['calls'].values()) - set(old_names))
    external_after = sorted(set().union(*new['calls'].values()) - set(new_names))
    need(external_before == external_after == EXTERNALS, 'same exact nine external support bindings')
    need(new['blocks'] == 22686 and new['instructions'] == 89067,
         'complete final source parser counts, never borrowed from original2073')
    return new, dict(schema='heptatorch.typed-chain2075.gradient-state-v2.complete-source-policy.v1',
        parent=pin(parent), candidate=pin(candidate), source_contract=pin(contract_raw),
        whole_inverse=pin(inverse_raw), functions=2075, parent_functions=2073,
        ordered_functions=new_names, changed_functions=changed, added_functions=added,
        replacements=replacements, additions=inverse['added'], unchanged_full_functions=inverse['unchanged'],
        protected_full_functions=contract['protected'], all_original_signatures_preserved=2073,
        original_scope_lineage=stage_records, external_bindings=external_after,
        complete_parent_inverse=True, complete_candidate_forward=True,
        parsed_blocks=new['blocks'], parsed_instructions=new['instructions'],
        parser_only=True, compiler_or_native_qualification=False)

def recover_tools(archive_raw, output):
    """Read all fixed members; write only the two approved tools and evidence."""
    need(pin(archive_raw) == {key: ARCHIVE_PIN[key] for key in ('bytes', 'sha256', 'git_blob_sha1')},
         'whole frozen archive before decompression')
    names, rows, selected, matches = set(), [], {}, {name: [] for name in TOOL_PINS}
    retained_manifest = None
    manifest_members = []
    total = 0
    selected_sizes = {row['bytes'] for row in TOOL_PINS.values()} | {MANIFEST_PIN['bytes']}
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode='r|xz') as archive:
        for member in archive:
            need(len(rows) < ARCHIVE_MEMBERS, 'no additional archive member')
            path = PurePosixPath(member.name)
            need(member.isfile() and not member.issym() and not member.islnk()
                 and not path.is_absolute() and '..' not in path.parts
                 and member.name not in names, ('unique ordinary read-only member', member.name))
            need(0 <= member.size <= ARCHIVE_TOTAL_PAYLOAD_BYTES - total,
                 ('bounded original member size', member.name))
            names.add(member.name)
            digest = hashlib.sha256()
            git_digest = hashlib.sha1(b'blob ' + str(member.size).encode() + b'\0')
            chunks = [] if member.size in selected_sizes else None
            count = 0
            stream = archive.extractfile(member)
            need(stream is not None, ('complete member stream', member.name))
            with stream:
                while True:
                    chunk = stream.read(1 << 20)
                    if not chunk:
                        break
                    count += len(chunk)
                    need(count <= member.size, ('member does not grow', member.name))
                    digest.update(chunk)
                    git_digest.update(chunk)
                    if chunks is not None:
                        chunks.append(chunk)
            need(count == member.size, ('every member reaches exact EOF', member.name))
            row = dict(name=member.name, bytes=count, sha256=digest.hexdigest(),
                       git_blob_sha1=git_digest.hexdigest(), mode=member.mode)
            rows.append(row)
            total += count
            for name, expected in TOOL_PINS.items():
                if (count, row['sha256']) == (expected['bytes'], expected['sha256']):
                    need(chunks is not None, 'complete selected tool bytes retained')
                    raw = b''.join(chunks)
                    need(pin(raw)['sha256'] == expected['sha256'], 'complete selected tool')
                    matches[name].append(row)
                    if name not in selected:
                        selected[name] = raw
                    else:
                        need(selected[name] == raw, 'all matching complete tool copies agree')
            if all(row[key] == MANIFEST_PIN[key] for key in ('bytes', 'sha256', 'git_blob_sha1')):
                need(chunks is not None and retained_manifest is None,
                     'one full embedded member manifest')
                retained_manifest = b''.join(chunks)
                manifest_members.append(row)
    need(len(rows) == ARCHIVE_MEMBERS and total == ARCHIVE_TOTAL_PAYLOAD_BYTES,
         'entire exact 3545-member population and full payload bytes')
    need(set(selected) == set(TOOL_PINS) and all(matches.values()),
         'both tools identified only by full fixed length and SHA')
    need(retained_manifest is not None and pin(retained_manifest) == MANIFEST_PIN
         and len(manifest_members) == 1, 'whole embedded manifest byte identity')
    tools_directory = output / 'tools'
    tools_directory.mkdir(exist_ok=False)
    tool_records = {}
    for name, raw in selected.items():
        destination = tools_directory / name
        tool_records[name] = write_new(destination, raw, 0o500)
        need(tool_records[name]['bytes'] == TOOL_PINS[name]['bytes']
             and tool_records[name]['sha256'] == TOOL_PINS[name]['sha256'],
             'fresh full exact tool copy')
    manifest_record = write_new(output / 'embedded-archive-member-manifest.json', retained_manifest)
    census_record = dump_new(output / 'archive-census.json', dict(
        archive={key: ARCHIVE_PIN[key] for key in ('bytes', 'sha256', 'git_blob_sha1')},
        member_count=len(rows), payload_bytes=total, members=rows))
    proof = dict(schema='heptatorch.caller2044.pinned-tool-discovery.v1',
        archive={key: ARCHIVE_PIN[key] for key in ('bytes', 'sha256', 'git_blob_sha1')},
        complete_members=len(rows), complete_payload_bytes=total,
        matched_tool_members=matches, selected_tool_records=tool_records,
        embedded_manifest_member=manifest_members[0], embedded_manifest_output=manifest_record,
        embedded_manifest_is_archive_body_not_a_claim_of_independent_Git_object=True,
        member_census=census_record, every_member_completely_read=True,
        written_executables=sorted(tool_records), historical_heptatorch_extracted=False,
        historical_heptatorch_executed=False, toolchain_bootstrapped=False)
    proof_record = dump_new(output / 'toolchain-discovery.json', proof)
    return tool_records, proof, proof_record

def bind_process(directory, result, command, timeout):
    raw, receipt = read(directory / 'runner.json')
    recorded = json.loads(raw)
    need(recorded == result and recorded['argv'] == [str(x) for x in command]
         and recorded['timeout_seconds'] == timeout, 'complete actual original process receipt')
    streams = {}
    for stream in ('stdout', 'stderr'):
        data, observed = read(directory / ('runner.' + stream))
        need(len(data) == recorded[stream + '_bytes']
             and hashlib.sha256(data).hexdigest() == recorded[stream + '_sha256'],
             ('whole original supervised stream', stream))
        streams[stream] = observed
    need(recorded['started'] is True and recorded['exit_code'] == 0
         and recorded['stdout_EOF'] is True and recorded['stderr_EOF'] is True
         and not recorded.get('timed_out') and not recorded.get('execution_error')
         and not recorded['forced_cleanup'] and not recorded['cleanup_errors']
         and not recorded['running_descendants_after_cleanup'], 'complete clean supervised stage')
    return dict(receipt=receipt, streams=streams, original=result)

def validate_new_build(repository, output, source_raw, summary, tools, artifacts):
    native = output / 'native'
    raw, report_record = read(native / 'build.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.complete-runtime-build.v1'
         and report['status'] == 'PASS_NATIVE_BUILD_ONLY'
         and report['source_sha256'] == pin(source_raw)['sha256']
         and report['functions'] == report['complete_core_bodies_matched'] == 2075
         and report['blocks'] == summary['blocks'] and report['instructions'] == summary['instructions']
         and report['units_planned'] == len(report['units']) == 38
         and len(report['processes']) == 39 and report['profile'] == PROFILE,
         'own complete new source, 38 units and 39 actual compiler/linker processes')
    need(report['limits'] == BACKEND_LIMITS and report['objects_reused'] is False
         and report['all_inputs_unchanged'] is True
         and report['historical_runtime_executed'] is False
         and report['result_executable_executed'] is False and report['torch_executed'] is False
         and report['runtime_qualified'] is False and report['full_pytorch_rewrite_complete'] is False,
         'unchanged original backend limits and build-only execution scope')
    need(report['compiler_sha256'] == TOOL_PINS['stack-module-compiler']['sha256']
         and report['linker_sha256'] == TOOL_PINS['generator-session-linker32']['sha256']
         and report['stack_inspector_sha256'] == FIXED['tools/stack_budget/inspect_stack.py']['sha256'],
         'fixed whole compiler, linker and machine-frame inspector')
    stack = report['stack']
    need(stack['reserved_helper_and_startup_bytes'] == 4096
         and stack['required_stack_bytes'] == stack['maximum_path_bytes'] + 4096
         and stack['maximum_path_bytes'] <= BACKEND_LIMITS['stack_path_bytes']
         and stack['required_stack_bytes'] <= BACKEND_LIMITS['stack_bytes'], 'complete actual stack budget')
    for name, expected in tools.items():
        _, current = read(output / 'tools' / name)
        need(current == expected and current['mode'] == 0o500 and current['physical'][-1] == 1,
             ('entire independently staged tool unchanged', name))
    runtime, _ = read(native / 'runtime.hepta')
    need(runtime == source_raw, 'entire newly compiled source is the admitted candidate')
    manifest_raw, manifest_record = read(native / 'manifest.json')
    partition_manifest, _ = read(output / 'partition/manifest.json')
    need(manifest_raw == partition_manifest
         and pin(manifest_raw)['sha256'] == report['manifest_sha256'], 'whole partition manifest')
    manifest = json.loads(manifest_raw)
    unit_names = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(36)] + ['owners']
    need(manifest['schema'] == 'heptatorch.complete-runtime-source.v1' and manifest['name'] == PROFILE
         and manifest['runtime'] == dict(path='runtime.hepta', sha256=pin(source_raw)['sha256'],
                                        functions=2075, blocks=summary['blocks'],
                                        instructions=summary['instructions'])
         and [row['name'] for row in manifest['units']] == unit_names
         and [row['path'] for row in manifest['units']] == ['units/' + n + '.hepta' for n in unit_names]
         and [row['name'] for row in report['units']] == unit_names,
         'entire exact source summary, unit population, order and paths')
    need('expected_native_sha256' not in manifest
         and all('expected_object_sha256' not in row for row in manifest['units']),
         'new cold artifacts are not checked against guessed or historical output digests')
    expected_inputs = {
        str(repository / 'tools/current_runtime/linker_input32_v1/portable.py'),
        str(output / 'partition/manifest.json'), str(output / 'partition/runtime.hepta'),
        str(repository / 'tools/stack_budget/inspect_stack.py'),
        *(str(output / 'partition/units' / (name + '.hepta')) for name in unit_names),
        *(str(output / 'tools' / name) for name in TOOL_PINS),
    }
    need(set(report['inputs']) == expected_inputs and len(expected_inputs) == 44,
         'independently specified complete 44-input build population')
    observed_inputs = {}
    for path in sorted(expected_inputs):
        body, observed = read(Path(path))
        need(dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == report['inputs'][path],
             ('entire original build input still exact', path))
        observed_inputs[path] = observed
    # This complete-inverse 38-unit adaptation binds all raw objects, tool copies,
    # request bytes, executable and both tool streams without executing ELF.
    binding = artifacts.bind(native, 2075, PROFILE, repository)
    need(binding['functions'] == 2075 and binding['units'] == 38
         and len(binding['artifacts']) == 120
         and binding['source_sha256'] == pin(source_raw)['sha256'], 'all complete actual120 artifacts')
    executable, executable_record = read(native / 'heptatorch')
    actual_elf = dict(bytes=len(executable), sha256=hashlib.sha256(executable).hexdigest())
    need(0 < len(executable) <= PROCESS_LIMITS['image_bytes'] and executable.startswith(b'\x7fELF')
         and executable_record['mode'] == 0o500 and executable_record['physical'][-1] == 1
         and actual_elf == binding['artifacts']['heptatorch']
         and actual_elf == dict(bytes=report['native_bytes'], sha256=report['native_sha256']),
         'actual new ELF whole bytes, size bound and fresh ordinary executable')
    need(binding['native_sha256'] == actual_elf['sha256'], 'same newly observed ELF identity')
    for declared, compiled in zip(manifest['units'], report['units']):
        name = declared['name']
        partition_raw, _ = read(output / 'partition' / declared['path'])
        native_raw, _ = read(native / (name + '.hepta'))
        need(partition_raw == native_raw
             and pin(partition_raw)['sha256'] == declared['sha256'] == compiled['source_sha256']
             and dict(bytes=len(native_raw), sha256=pin(native_raw)['sha256'])
                 == binding['artifacts'][name + '.hepta'],
             ('entire declared partition body equals actual compiled body', name))
    for path, before in observed_inputs.items():
        _, after = read(Path(path))
        need(after == before, ('complete build input identity stable through verification', path))
    need(artifacts.bind(native, 2075, PROFILE, repository) == binding,
         'all120 complete artifact bytes and receipts unchanged during full verification')
    return dict(build_report=report_record, manifest=manifest_record,
        source=pin(source_raw), native=executable_record, objects=38, tool_processes=39,
        all120_artifacts=binding, complete_build_input_records=observed_inputs,
        backend_limits=report['limits'], stack=stack,
        unknown_native_digest_discovered_from_complete_actual_bytes=True,
        candidate_executed=False, qualification_transferred=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--source-bytes', type=int, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repository', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         'isolated CPython3.12 with assertions and no site or bytecode')
    need(re.fullmatch(r'[0-9a-f]{64}', args.source_sha256) is not None
         and args.source_bytes > 0, 'explicit whole candidate length and SHA are required')
    repository = Path(os.path.abspath(args.repository))
    need(repository.is_dir() and repository.resolve(strict=True) == repository
         and repository == HERE.parents[2], 'canonical complete repository containing this exact helper')
    source_path = canonical_file(args.source)
    output = Path(os.path.abspath(args.output))
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(repository)
         and not source_path.is_relative_to(output), 'fresh independent canonical output parent')
    output.mkdir(exist_ok=False)
    report = dict(schema='heptatorch.typed-chain2075.gradient-state-v2.pinned-toolchain-cold.v1',
        status='RUNNING', phase='limits', repository=str(repository),
        requested_source=str(source_path), requested_source_sha256=args.source_sha256,
        requested_source_bytes=args.source_bytes, output=str(output),
        argv=list(sys.argv), orig_argv=list(sys.orig_argv), python=sys.version,
        interpreter=str(Path(sys.executable).resolve()), limits=PROCESS_LIMITS,
        stages=[], pinned_toolchain_discovery=True, toolchain_bootstrapped=False,
        historical_runtime_executed=False, result_executable_executed=False,
        Tensor_executed=False, Torch_executed=False, runtime_qualified=False,
        historical_numeric_qualification_transferred=False, automatic_retry=False)
    inputs, records, generated = {}, {}, {}

    def admit(path, expected=None):
        path = canonical_file(path)
        raw, current = read(path, expected)
        name = str(path)
        need(name not in inputs or (inputs[name] == raw and records[name] == current),
             ('same full input identity on every use', name))
        inputs[name], records[name] = raw, current
        return raw

    def recheck():
        for name, before in records.items():
            raw, after = read(Path(name))
            need(raw == inputs[name] and after == before, ('whole bound input unchanged', name))
        for name, before in generated.items():
            _, after = read(Path(name))
            need(after == before, ('whole new tool/source/evidence unchanged', name))

    try:
        resource.setrlimit(resource.RLIMIT_AS, (PROCESS_LIMITS['address_space_bytes'],) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (PROCESS_LIMITS['cpu_seconds_per_process'],) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (PROCESS_LIMITS['individual_file_bytes'],) * 2)
        fs = os.statvfs(output)
        report['initial_available_bytes'] = fs.f_bavail * fs.f_frsize
        need(report['initial_available_bytes'] >= PROCESS_LIMITS['minimum_available_bytes'],
             'original minimum512MiB available before any archive/tool staging')
        dump_new(output / 'invocation.json', {key: report[key] for key in
            ('argv', 'orig_argv', 'python', 'interpreter', 'repository', 'requested_source',
             'requested_source_sha256', 'requested_source_bytes', 'limits', 'initial_available_bytes')})
        report['phase'] = 'complete-source-policy'
        for relative, expected in FIXED.items():
            admit(repository / relative, expected)
        admit(Path(__file__).resolve())
        parent = admit(repository / PARENT, PARENT_PIN)
        candidate = admit(source_path, dict(bytes=args.source_bytes, sha256=args.source_sha256))
        archive_raw = admit(repository / ARCHIVE, ARCHIVE_PIN)
        original_parser = load_pinned(repository / FIXED_BASE / 'build_portable.py',
            FIXED[FIXED_BASE + '/build_portable.py'], 'typed_chain2075_metadata_v2_exact_original_source_parser')
        parsed, policy = verify_source(original_parser, parent, candidate)
        support = original_parser.parse_source(inputs[str(repository / FIXED_BASE / 'rng03.hepta')], unit=True)
        need(sorted(support['exports']) == EXTERNALS
             and all(name in support['definitions'] for name in EXTERNALS),
             'the nine exact external definitions come from the unchanged full RNG support')
        policy['external_definition_pins'] = {
            name: pin(support['definitions'][name]) for name in EXTERNALS}
        source_policy = dump_new(output / 'source-policy.json', policy)
        generated[source_policy['path']] = source_policy
        source_copy = write_new(output / 'source.hepta', candidate)
        generated[source_copy['path']] = source_copy
        report.update(source_policy=source_policy, candidate_source=source_copy, original_parent=pin(parent),
                      changed_functions=policy['changed_functions'], added_functions=policy['added_functions'],
                      unchanged_functions=2072, external_bindings=EXTERNALS)
        report['phase'] = 'fixed-archive-tool-discovery'
        tools, archive_proof, archive_proof_record = recover_tools(archive_raw, output)
        for row in [*tools.values(), archive_proof['embedded_manifest_output'],
                    archive_proof['member_census'], archive_proof_record]:
            generated[row['path']] = row
        report['toolchain_discovery'] = archive_proof_record
        report['tool_copies'] = tools
        recheck()
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            FIXED['tests/current_runtime_process.py'], 'typed_chain2075_metadata_v2_original_process_supervisor')
        artifacts = load_pinned(repository / ARTIFACT_READER, FIXED[ARTIFACT_READER],
                                'typed_chain2075_metadata_v2_complete_original120_reader')

        def run(label, script, arguments, timeout):
            destination = output / 'processes' / label
            destination.mkdir(parents=True, exist_ok=False)
            command = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
            stage = dict(label=label, command=command, timeout_seconds=timeout,
                         original_receipt_path=str(destination / 'runner.json'))
            report['stages'].append(stage)
            try:
                result = process.execute(command, destination, timeout, cwd=repository)
            except BaseException as error:
                stage['call_error'] = dict(type=type(error).__name__, message=str(error),
                                          traceback=traceback.format_exc())
                receipt_path = destination / 'runner.json'
                if receipt_path.is_file() and not receipt_path.is_symlink():
                    raw, receipt_pin = read(receipt_path)
                    stage['original_partial_receipt'] = dict(pin=receipt_pin, text=raw.decode('utf-8'))
                raise
            stage['actual'] = bind_process(destination, result, command, timeout)
            recheck()

        report['phase'] = 'partition'
        run('partition', repository / FIXED_BASE / 'partition_portable.py', [
            '--runtime', output / 'source.hepta', '--rng', repository / FIXED_BASE / 'rng03.hepta',
            '--owners', repository / FIXED_BASE / 'owners.hepta',
            '--name', PROFILE, '--prefix', PROFILE, '--output', output / 'partition'], 60)
        manifest_raw, _ = read(output / 'partition/manifest.json')
        manifest = json.loads(manifest_raw)
        prediction_raw = admit(repository / PARTITION_PREDICTION, FIXED[PARTITION_PREDICTION])
        prediction = json.loads(prediction_raw, object_pairs_hook=original_parser.unique_object)
        need(prediction['schema'] == 'heptatorch.typed-chain2075.gradient-state-v2.frozen-source-partition.v1'
             and prediction['source'] == CANDIDATE_PIN and manifest == prediction['manifest']
             and len(prediction['units']) == 38,
             'actual original Python partition equals every frozen newly derived2075 source unit')
        need(manifest['runtime'] == dict(path='runtime.hepta', sha256=args.source_sha256,
            functions=2075, blocks=parsed['blocks'], instructions=parsed['instructions'])
            and len(manifest['units']) == 38 and manifest['name'] == PROFILE,
            'actual original partition must remain the frozen38-unit domain before compiling')
        precompile_units = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(36)] + ['owners']
        need(set(manifest) == {'schema', 'name', 'runtime', 'units'}
             and manifest['schema'] == 'heptatorch.complete-runtime-source.v1'
             and [unit['name'] for unit in manifest['units']] == precompile_units
             and [unit['path'] for unit in manifest['units']]
                 == ['units/' + name + '.hepta' for name in precompile_units]
             and all(set(unit) == {'name', 'path', 'sha256'} for unit in manifest['units']),
             'exact full38 generated paths; no old output pins or reused objects admitted')
        partition_report_raw = admit(output / 'partition/partition.json')
        partition_report = json.loads(partition_report_raw)
        partition_expected = {
            str(repository / FIXED_BASE / 'partition_portable.py'):
                FIXED[FIXED_BASE + '/partition_portable.py']['sha256'],
            str(repository / FIXED_BASE / 'build_portable.py'):
                FIXED[FIXED_BASE + '/build_portable.py']['sha256'],
            str(output / 'source.hepta'): args.source_sha256,
            str(repository / FIXED_BASE / 'rng03.hepta'):
                FIXED[FIXED_BASE + '/rng03.hepta']['sha256'],
            str(repository / FIXED_BASE / 'owners.hepta'):
                FIXED[FIXED_BASE + '/owners.hepta']['sha256'],
        }
        need(partition_report['schema'] == 'heptatorch.complete-runtime-partition.v1'
             and partition_report['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
             and partition_report['compiler_executed'] is False
             and partition_report['runtime_executed'] is False
             and partition_report['original_unit_pins_reproduced'] is False
             and partition_report['inputs'] == partition_expected
             and partition_report['source_sha256'] == args.source_sha256
             and partition_report['functions'] == partition_report['complete_core_bodies_matched'] == 2075
             and partition_report['blocks'] == parsed['blocks']
             and partition_report['instructions'] == parsed['instructions']
             and partition_report['units_planned'] == 38
             and partition_report['manifest_sha256'] == pin(manifest_raw)['sha256'],
             'whole original partition report and its independent exact five-input union')
        need(admit(output / 'partition/manifest.json') == manifest_raw
             and admit(output / 'partition/runtime.hepta') == candidate,
             'whole partition manifest and runtime bound before compilation')
        declared_partition_sources = []
        for unit, expected in zip(manifest['units'], prediction['units']):
            raw = admit(output / 'partition' / unit['path'])
            need(unit['name'] == expected['name'] and pin(raw)['sha256'] == unit['sha256']
                 and pin(raw) == {key: expected[key] for key in ('bytes', 'sha256', 'git_blob_sha1')},
                 'every complete original-parser-generated unit matches the frozen new partition')
            declared_partition_sources.append(str(output / 'partition' / unit['path']))
        need(len(set(declared_partition_sources)) == 38,
             'all38 generated partition sources have distinct complete before records')
        report['partition_report'] = records[str(output / 'partition/partition.json')]
        report['partition_precompile_inventory'] = {
            name: records[name] for name in [str(output / 'partition/manifest.json'),
                str(output / 'partition/partition.json'), str(output / 'partition/runtime.hepta'),
                *declared_partition_sources]}
        recheck()
        report['phase'] = 'cold-compile-and-link'
        run('cold', repository / 'tools/current_runtime/linker_input32_v1/portable.py', [
            '--manifest', output / 'partition/manifest.json', '--source-root', output / 'partition',
            '--compiler', output / 'tools/stack-module-compiler',
            '--linker', output / 'tools/generator-session-linker32',
            '--output', output / 'native'], 1800)
        report['phase'] = 'full-original120-readback'
        build_binding = validate_new_build(repository, output, candidate, parsed, tools, artifacts)
        recheck()
        report.update(status='PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY', phase='complete',
            source_sha256=args.source_sha256, source_bytes=args.source_bytes,
            functions=2075, blocks=parsed['blocks'], instructions=parsed['instructions'],
            units=38, compile_link_processes=39, supervised_python_stages=2,
            actual_native=build_binding['native'], full_native_binding=build_binding,
            bound_input_inventory=records, generated_input_inventory=generated,
            all_complete_inputs_rechecked=True, all_original120_artifacts_bound=True,
            future_native_gates_require_new_exact_ELF_binding=True)
        dump_new(output / 'report.json', report)
        print(json.dumps(dict(status=report['status'], source_sha256=args.source_sha256,
            source_bytes=args.source_bytes, native_sha256=build_binding['native']['sha256'],
            native_bytes=build_binding['native']['bytes'], units=38, tool_processes=39,
            result_executable_executed=False, toolchain_bootstrapped=False), sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status='FAIL_PINNED_TOOLCHAIN_COLD_DISCOVERY', error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc(),
                      bound_input_inventory=records, generated_input_inventory=generated,
                      all_partial_outputs_preserved=True, output_removed=False)
        dump_new(output / 'failure.json', report)
        print(json.dumps(dict(status=report['status'], phase=report['phase'],
                              error_type=type(error).__name__, error=str(error)),
                         sort_keys=True), file=sys.stderr)
        raise

if __name__ == '__main__':
    raise SystemExit(main())
