#!/usr/bin/env python3
"""Complete immediate2090-to-SavedOriginal2115 SOURCE and pinned-toolchain cold build.

Seven complete old bodies change and25 helpers are inserted; all2083 others remain
byte-exact. Only the original-noAD-root wire220 domain is added. ELF is actual-only."""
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
PARENT = 'tools/current_runtime/typed_saved219_v1/aggregate.hepta'
PARENT_PIN = {'bytes': 6586178, 'sha256': 'aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df', 'git_blob_sha1': 'f2cd1aca73386a500e13656e6d0cb3c2eb06046a'}
CANDIDATE = 'tools/current_runtime/typed_saved_original220_v1/aggregate.hepta'
CANDIDATE_PIN = {'bytes': 6683011, 'sha256': 'fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa', 'git_blob_sha1': '1b1425b9d1512c89a5aed028962bda32c88ab90f'}
CHANGED = ['command', 'saved_release', 'so_audit_records', 'optimizer_audit', 'rankn_views_geometry_valid', 'rankn_views_base_private', 'rankn_views_metadata_valid']
PUBLISHED_REPLACEMENT_ORDER = ['rankn_views_geometry_valid', 'rankn_views_metadata_valid', 'rankn_views_base_private', 'saved_release', 'optimizer_audit', 'so_audit_records', 'command']
PUBLISHED_DERIVATION_ORDER = ['typed_saved220_geometry', 'typed_saved220_private_retain', 'typed_saved220_private_release', 'typed_saved220_previous_rankn_views_geometry_valid', 'rankn_views_geometry_valid', 'typed_saved220_previous_rankn_views_metadata_valid', 'rankn_views_metadata_valid', 'typed_saved220_previous_rankn_views_base_private', 'rankn_views_base_private', 'typed_saved220_publish', 'typed_saved220_previous_release', 'saved_release', 'optimizer_audit', 'so_audit_records', 'typed_saved220_emit_response', 'typed_saved220_command', 'typed_saved220_previous_command', 'command']
HEADER_REBINDING = {'saved_release': {'before': 'fn saved_release(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)', 'after': 'fn saved_release(s:mutbuf,handle:u64) -> (u64) effects(read,write,trap) entry(start)', 'parameters': ['mutbuf', 'u64'], 'results': ['u64'], 'effects': ['read', 'write', 'trap'], 'retained_as': 'typed_saved220_previous_release'}}
SOURCE_CONTRACT = 'tools/ci/typed_saved_original2115_cold_v1/source-contract.json'
SOURCE_INVERSE = 'tools/ci/typed_saved_original2115_cold_v1/whole-inverse.json'
PARTITION_PREDICTION = 'tools/ci/typed_saved_original2115_cold_v1/expected-partition.json'
SAVED_INVERSE = 'tools/current_runtime/typed_saved_original220_v1/whole-inverse.json'
SAVED_FORMAT = {'wire': 220, 'version': 1, 'actions': {'create': 1, 'check': 2, 'unpack': 3, 'release': 4}, 'magic': '3544388098518373448', 'hold_bytes': 192, 'rank': [0, 64], 'dtypes': [0, 1, 2, 4, 5, 6], 'max_numel': 262144, 'max_storage_bytes': 1073741824, 'max_offset_bytes': 1073741824, 'scope': 'original-noAD-root', 'saved_owns': 'one private original Tensor reference (descriptor312 and208)', 'saved_storage_version': 'borrowed through retained Tensor row', 'unpack': 'same descriptor and UID; acquire public reference or republish a fresh public token after all prior public handles are released', 'autograd_restoration': False}
EXTERNALS = ["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]
FIXED = {'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': {'bytes': 6372, 'sha256': 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de', 'git_blob_sha1': '3c017e8d94bf7176293b85f3b6cede61ee9d26b7'}, 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': {'bytes': 18770, 'sha256': '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead', 'git_blob_sha1': '756e9c48354559a6409340f8c488c0372f64db6e'}, 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': {'bytes': 23515, 'sha256': '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865', 'git_blob_sha1': 'bd552c2a9b063d5b4f77b20571647cb2273adeb8'}, 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': {'bytes': 19708, 'sha256': 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e', 'git_blob_sha1': '7b6681a65640bdf984fa0870c093929270ca3b47'}, 'tools/current_runtime/linker_input32_v1/portable.py': {'bytes': 18771, 'sha256': 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a', 'git_blob_sha1': '8c11537ed7997530e15f955215b0c0eb1ea2922f'}, 'tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92', 'git_blob_sha1': '1212da145674c3dd3f2afcd319d02a38b5cf9bc6'}, 'tests/current_runtime_process.py': {'bytes': 9586, 'sha256': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523', 'git_blob_sha1': 'd4341ebeaea9423433f92b1ea19807445a843724'}, 'tests/native_extensions_v3/cold_pair.py': {'bytes': 9857, 'sha256': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58', 'git_blob_sha1': '30f02306a24beff1b8a9219f9baa1801bb0d6924'}, 'tools/current_runtime/typed_saved_original220_v1/build-original220.js': {'bytes': 19213, 'sha256': 'e02b3912f5cb6a3788a28ab6203a1a0fb78ef0d8cc7779f9579517b87e70c616', 'git_blob_sha1': '6c61a27204f8311109bfd8033ceedf50725c9e2f'}, 'tools/current_runtime/typed_saved_original220_v1/compose.js': {'bytes': 4890, 'sha256': 'aeb48b2d8bb1511ab3de7c5f690007a19d26f7e1388cc4d07fb935d0f55a8ae7', 'git_blob_sha1': 'afaf6f836fd8cfeb0775cc3f44e6bbd841fb3ff7'}, 'tools/current_runtime/typed_saved_original220_v1/hia-emitter.js': {'bytes': 2408, 'sha256': 'e04f28618a41cfcce3d885a7c6d4db07567a492af43a64c4eb759c42981cc5e7', 'git_blob_sha1': '276b810e7d9e2dbcc7cb70ce408aae5cccfa7fe5'}, 'tools/current_runtime/typed_saved_original220_v1/typed-ssa-check.js': {'bytes': 3473, 'sha256': 'ae70e5a8ed95287ab8803c027647d7bf4cbc108d55ee05a9d4a999dbfed1de8b', 'git_blob_sha1': '9be09f956e40942983114f398de8aa26a7913630'}, 'tools/current_runtime/typed_saved_original220_v1/draft-before-acyclic-release.js': {'bytes': 18746, 'sha256': '992801fedbd2c9c7c505bdbb563ebba605da764ab661803757809ffc6a676ce7', 'git_blob_sha1': '8a86b340189ff2d4bcc221e751a5df22bea393eb'}, 'tools/current_runtime/typed_saved_original220_v1/source-report.json': {'bytes': 19149, 'sha256': 'c4e78fbb2fd925ecd111b39c01be4bb8f03d404df182ef883303e43cbdb44609', 'git_blob_sha1': '3edf892f2d07b6030837fa13d1ad4b5d5654ae1e'}, 'tools/current_runtime/typed_saved_original220_v1/whole-inverse.json': {'bytes': 583238, 'sha256': '592aa123805b4e22fad5b0e6405fb4cc38e6962aa9c08b8767cb62015108c5a6', 'git_blob_sha1': 'e4f3150876ea1354f5ad239a776a499cec15b565'}, 'tools/current_runtime/typed_saved_original220_v1/formal-partition.json': {'bytes': 18199, 'sha256': '2eaee4f7527d056041fe443f3eb509a6674f159071e72582944effc634d927c2', 'git_blob_sha1': '143be840cfe8ac1e5f3ee8350e6ecc186eb8480c'}, 'tools/current_runtime/typed_saved_original220_v1/formal-manifest.json': {'bytes': 8173, 'sha256': 'bb2ba228c0c058b096f87df372f5e0689414823a95c98de25c700c5ecc2b54ef', 'git_blob_sha1': '213987c0ec152e234c18a078aaea4a47b3e3bd9c'}, 'tools/current_runtime/typed_saved_original220_v1/README.md': {'bytes': 5719, 'sha256': '9c73e770c97170ace19e829bd47aa28c3c27a9453a723728a6642a0d74d05091', 'git_blob_sha1': 'c333970a01d780d90efb89539cf7cded9e2a40f2'}, 'tools/current_runtime/typed_saved219_v1/upstream/saved_variable.cpp': {'bytes': 11205, 'sha256': '3051d8fc2ac1a4c2715f0b567ab18d6d46b429edead6dc688aaa35efe65f04dd', 'git_blob_sha1': '60587f7634cf2d82dac80a425d99caf028a15bc3'}, 'tools/current_runtime/typed_saved219_v1/upstream/saved_variable.h': {'bytes': 5401, 'sha256': '9d726a325024e3f58f65081f3354393dea360e5940214347b9f04f1878725346', 'git_blob_sha1': '3b02a28b435e29177a0cd730fe211fddeb94b1b3'}, 'tools/ci/typed_saved_original2115_cold_v1/whole-inverse.json': {'bytes': 833145, 'sha256': '8d2261c90824951088b58c8aad6ad01e04f9a5f36280ee0b67f80bdf5aef1f4f', 'git_blob_sha1': '0f4ffb86c18c7af99169267342a68349af16b97d'}, 'tools/ci/typed_saved_original2115_cold_v1/source-contract.json': {'bytes': 27580, 'sha256': 'ea8d18a6da7038733cfae163c8899b1544523e1c8169befe2f84387a41effe54', 'git_blob_sha1': 'eb56749076cdc482af5052e18838bb46e721d583'}, 'tools/ci/typed_saved_original2115_cold_v1/expected-partition.json': {'bytes': 18104, 'sha256': '4c1fc0ddf64dc8ff2c32cb439479299bbaa7ad8f86374b919950bb259d4e1e7f', 'git_blob_sha1': '7352a4c4f5efc6d5c0fe3d7196478135b71c64fe'}, 'tools/ci/typed_saved_original2115_cold_v1/artifacts39.py': {'bytes': 4046, 'sha256': 'ae2cca7ced41dd28d006715172a137ae76e3d8f26fcac49797f97b9f0a0d87ee', 'git_blob_sha1': '7f05049c13dbe4de2af5032e35f797275f0a5ee7'}}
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
PROFILE = 'typed_saved_original2115_v1'
PROCESS_LIMITS = dict(address_space_bytes=1536 << 20, cpu_seconds_per_process=900,
                      individual_file_bytes=64 << 20, minimum_available_bytes=512 << 20,
                      image_bytes=8 << 20)
BACKEND_LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256,
    blocks=2560, blocks_per_function=256, instructions=8192, parameters=16, results=3,
    objects=64, link_bytes=33554432, stack_path_bytes=8384512, stack_bytes=8388608,
    stack_reserve_bytes=4096)
FIXED_BASE = 'tools/current_runtime/integrated_is_set_to1317_v1'
ARTIFACT_READER = 'tools/ci/typed_saved_original2115_cold_v1/artifacts39.py'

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
    contract_raw, _ = read(HERE / 'source-contract.json', FIXED[SOURCE_CONTRACT])
    inverse_raw, _ = read(HERE / 'whole-inverse.json', FIXED[SOURCE_INVERSE])
    scope_inverse_raw, _ = read(HERE.parents[2] / SAVED_INVERSE, FIXED[SAVED_INVERSE])
    contract = json.loads(contract_raw, object_pairs_hook=parser.unique_object)
    inverse = json.loads(inverse_raw, object_pairs_hook=parser.unique_object)
    scope_inverse = json.loads(scope_inverse_raw, object_pairs_hook=parser.unique_object)
    need(contract['schema'] == 'heptatorch.typed-saved-original2115.source-contract.v1'
         and contract['parent'] == PARENT_PIN and contract['candidate'] == CANDIDATE_PIN
         and contract['parent_functions'] == 2090 and contract['functions'] == 2115
         and contract['changes'] == 7 and contract['added_functions'] == 25
         and contract['unchanged_functions'] == 2083 and contract['wire'] == 220
         and contract['exact_header_rebindings'] == HEADER_REBINDING
         and all(value is None for value in contract['actual'].values()),
         'exact SavedOriginal2115 source-only contract, with all future qualification slots unfilled')
    need(pin(parent) == PARENT_PIN and pin(candidate) == CANDIDATE_PIN
         and len(parent) <= 8 << 20 and len(candidate) <= 8 << 20,
         'complete fixed immediate2077 parent and complete SavedOriginal2115 candidate bytes')
    old = parser.parse_source(parent)
    new = parser.parse_source(candidate)
    before, after = old['definitions'], new['definitions']
    old_order, new_order = list(before), list(after)
    declared = contract['changed_function_names']
    added = contract['added_function_names']
    need(len(declared) == len(set(declared)) == 7 and all(name in before for name in declared)
         and len(added) == len(set(added)) == 25
         and set(added).isdisjoint(before), 'all declared changed and added names are unique and correctly scoped')
    changed = [name for name in old_order if before[name] != after.get(name)]
    expected_changed = [name for name in old_order if name in set(declared)]
    need(changed == expected_changed == CHANGED
         and [name for name in new_order if name in before] == old_order
         and [name for name in new_order if name not in before] == added
         and new_order == [child for name in old_order
                           for child in (added + [name] if name == 'command' else [name])],
         'physical parent order, seven exact replacements and twenty-five helpers inserted before command')
    need(old['functions'] == len(before) == 2090 and old['blocks'] == 22845
         and old['instructions'] == 90104 and new['functions'] == len(after) == 2115
         and new['blocks'] == contract['blocks'] == 23137
         and new['instructions'] == contract['instructions'] == 91728,
         'actual independent complete original Python parser counts for both fixed sources')
    header = parent[:parent.index(b'fn ')]
    need(header == candidate[:candidate.index(b'fn ')]
         and header + b''.join(before[name] for name in old_order) == parent
         and header + b''.join(after[name] for name in new_order) == candidate,
         'complete source coverage, original header and exact ordered function bodies')
    need(inverse['schema'] == 'heptatorch.typed-saved-original2115.complete-immediate-parent-inverse.v1'
         and inverse['parent'] == PARENT_PIN and inverse['candidate'] == CANDIDATE_PIN
         and inverse['header'].encode() == header
         and inverse['original_order'] == old_order and inverse['candidate_order'] == new_order
         and [row['name'] for row in inverse['replacements']] == changed
         and [row['name'] for row in inverse['additions']] == added,
         'entire own immediate-parent inverse and complete ordered populations')
    replacements = []
    for row in inverse['replacements']:
        name = row['name']
        need(set(row) == {'name', 'before', 'after'}
             and row['before'].encode() == before[name]
             and row['after'].encode() == after[name]
             and old['signatures'][name] == new['signatures'][name],
             ('complete replaced body with unchanged public signature', name))
        replacements.append(dict(name=name, before=pin(before[name]), after=pin(after[name])))
    additions = []
    for row in inverse['additions']:
        name = row['name']
        need(set(row) == {'name', 'body'} and row['body'].encode() == after[name],
             ('complete added function body', name))
        additions.append(dict(name=name, **pin(after[name])))
    unchanged = [dict(name=name, **pin(before[name])) for name in old_order if name not in changed]
    need(len(unchanged) == 2083 and inverse['unchanged_full_functions'] == unchanged,
         'all2075 retained original functions have their full original identity')
    actual_header_changes = {}
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name],
             ('original parameter type/order, result and effect ABI preserved', name))
        old_header, new_header = [body.split(b'\n', 1)[0] for body in (before[name], after[name])]
        if name == 'saved_release':
            exact = HEADER_REBINDING[name]
            need(old_header.decode() == exact['before'] and new_header.decode() == exact['after']
                 and old['signatures'][name] == (tuple(x.encode() for x in exact['parameters']),
                     tuple(x.encode() for x in exact['results']), tuple(sorted(x.encode() for x in exact['effects']))),
                 'single exact saved_release local parameter/entry-label rebinding; ABI remains original')
            actual_header_changes[name] = exact
        else:
            need(old_header == new_header, ('all2089 other complete original declaration lines unchanged', name))
        if name not in changed:
            need(before[name] == after[name], ('every complete unchanged parent function', name))
    need({name: pin(after[name]) for name in changed + added}
         == contract['functions_full_identity'], 'all thirty-two complete changed/added function pins')
    protected = []
    for expected in contract['protected']:
        name = expected['name']
        need(name not in changed and before[name] == after[name]
             and dict(name=name, **pin(after[name])) == expected,
             ('entire retained AD, layout, Bool and historical Saved function', name))
        protected.append(expected)
    inverse_parent = header + b''.join(
        next(row['before'].encode() for row in inverse['replacements'] if row['name'] == name)
        if name in changed else after[name] for name in old_order)
    forward = header + b''.join(
        next(row['body'].encode() for row in inverse['additions'] if row['name'] == name)
        if name in added else
        next(row['after'].encode() for row in inverse['replacements'] if row['name'] == name)
        if name in changed else before[name] for name in new_order)
    need(inverse_parent == parent and forward == candidate,
         'full candidate-to-parent inverse and full parent-to-candidate forward byte equality')
    need(scope_inverse['parent'] == PARENT_PIN and scope_inverse['candidate'] == CANDIDATE_PIN
         and scope_inverse['original_order'] == old_order
         and [row['name'] for row in scope_inverse['replaced']] == PUBLISHED_REPLACEMENT_ORDER
         and set(PUBLISHED_REPLACEMENT_ORDER) == set(CHANGED)
         and [row['name'] for row in scope_inverse['added']] == added,
         'complete published220 parent/inverse and all seven replacements and25 additions')
    for row in scope_inverse['replaced']:
        need(row['before'].encode() == before[row['name']]
             and row['after'].encode() == after[row['name']], 'published complete replacement bodies')
    for row in scope_inverse['added']:
        need(row['body'].encode() == after[row['name']], 'published complete added bodies')
    derivations = scope_inverse['full_derivations']
    need([row['name'] for row in derivations] == PUBLISHED_DERIVATION_ORDER
         and contract['published_derivation_names'] == PUBLISHED_DERIVATION_ORDER,
         'all18 original full-function derivations and declaration order')
    retained_functions = []
    for row in derivations:
        name = row['name']
        original_name = row['parent'] if row['kind'] == 'new-derived-function' else name
        need(row['before'].encode() == before[original_name]
             and row['after'].encode() == after[name], ('published complete parent/child function', name))
        if row['kind'] == 'replace-function-with-delegate':
            retained_name = row['retained_as']
            retained = row['retained_body'].encode()
            need(retained_name in added and retained == after[retained_name]
                 and retained.replace(('fn ' + retained_name + '(').encode(),
                                      ('fn ' + name + '(').encode(), 1) == before[name],
                 ('complete original function preserved under explicit delegate name', name))
            retained_functions.append(dict(name=name, retained_as=retained_name, body=pin(retained)))
    need(len(retained_functions) == 5 and retained_functions[-1]['name'] == 'command',
         'five complete original delegating bodies including prior command are preserved')
    need(contract['source_format'] == SAVED_FORMAT
         and inverse['scope_inverse'] == FIXED[SAVED_INVERSE]
         and contract['published_scope_inverse'] == FIXED[SAVED_INVERSE],
         'exact frozen SavedOriginal wire220 source protocol and full original inverse identity')
    external_before = sorted({name.decode() for body in before.values()
                              for name in parser.CALL.findall(body)} - set(before))
    external_after = sorted({name.decode() for body in after.values()
                             for name in parser.CALL.findall(body)} - set(after))
    need(external_before == external_after == EXTERNALS,
         'the complete immediate-parent and Saved candidate share only the same nine external definitions')
    return new, dict(schema='heptatorch.typed-saved-original2115.complete-source-policy.v1',
        parent=PARENT_PIN, candidate=CANDIDATE_PIN, source_contract=pin(contract_raw),
        whole_inverse=pin(inverse_raw), published_scope_inverse=pin(scope_inverse_raw),
        parent_functions=2090, functions=2115, ordered_functions=new_order,
        changed_functions=changed, added_functions=added,
        replacements=replacements, additions=additions,
        unchanged_full_functions=unchanged, protected_full_functions=protected,
        all_original_signatures_preserved=2090, unchanged_original_declaration_lines=2089,
        exact_header_rebindings=actual_header_changes, complete_parent_inverse=True,
        complete_candidate_forward=True, published_full_derivations=18, retained_original_functions=retained_functions,
        complete_previous_command_preserved=True, source_format=SAVED_FORMAT,
        external_bindings=EXTERNALS, parsed_blocks=new['blocks'],
        parsed_instructions=new['instructions'], parser_only=True,
        compiler_or_native_qualification=False)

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
         and report['functions'] == report['complete_core_bodies_matched'] == 2115
         and report['blocks'] == summary['blocks'] and report['instructions'] == summary['instructions']
         and report['units_planned'] == len(report['units']) == 39
         and len(report['processes']) == 40 and report['profile'] == PROFILE,
         'own complete new source, 39 units and 40 actual compiler/linker processes')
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
    unit_names = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(37)] + ['owners']
    need(manifest['schema'] == 'heptatorch.complete-runtime-source.v1' and manifest['name'] == PROFILE
         and manifest['runtime'] == dict(path='runtime.hepta', sha256=pin(source_raw)['sha256'],
                                        functions=2115, blocks=summary['blocks'],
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
    need(set(report['inputs']) == expected_inputs and len(expected_inputs) == 45,
         'independently specified complete 45-input build population')
    observed_inputs = {}
    for path in sorted(expected_inputs):
        body, observed = read(Path(path))
        need(dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == report['inputs'][path],
             ('entire original build input still exact', path))
        observed_inputs[path] = observed
    # This complete-inverse 39-unit adaptation binds all raw objects, tool copies,
    # request bytes, executable and both tool streams without executing ELF.
    binding = artifacts.bind(native, 2115, PROFILE, repository)
    need(binding['functions'] == 2115 and binding['units'] == 39
         and len(binding['artifacts']) == 123
         and binding['source_sha256'] == pin(source_raw)['sha256'], 'all complete actual123 artifacts')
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
    need(artifacts.bind(native, 2115, PROFILE, repository) == binding,
         'all123 complete artifact bytes and receipts unchanged during full verification')
    return dict(build_report=report_record, manifest=manifest_record,
        source=pin(source_raw), native=executable_record, objects=39, tool_processes=40,
        all123_artifacts=binding, complete_build_input_records=observed_inputs,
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
    report = dict(schema='heptatorch.typed-saved-original2115.pinned-toolchain-cold.v1',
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
            FIXED[FIXED_BASE + '/build_portable.py'], 'typed_saved_original2115_v1_exact_original_source_parser')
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
                      unchanged_functions=2083, external_bindings=EXTERNALS)
        report['phase'] = 'fixed-archive-tool-discovery'
        tools, archive_proof, archive_proof_record = recover_tools(archive_raw, output)
        for row in [*tools.values(), archive_proof['embedded_manifest_output'],
                    archive_proof['member_census'], archive_proof_record]:
            generated[row['path']] = row
        report['toolchain_discovery'] = archive_proof_record
        report['tool_copies'] = tools
        recheck()
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            FIXED['tests/current_runtime_process.py'], 'typed_saved_original2115_v1_original_process_supervisor')
        artifacts = load_pinned(repository / ARTIFACT_READER, FIXED[ARTIFACT_READER],
                                'typed_saved_original2115_v1_complete_original123_reader')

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
        need(prediction['schema'] == 'heptatorch.typed-saved-original2115.frozen-source-partition.v1'
             and prediction['source'] == CANDIDATE_PIN and manifest == prediction['manifest']
             and len(prediction['units']) == 39,
             'actual original Python partition equals every frozen newly derived2115 source unit')
        need(manifest['runtime'] == dict(path='runtime.hepta', sha256=args.source_sha256,
            functions=2115, blocks=parsed['blocks'], instructions=parsed['instructions'])
            and len(manifest['units']) == 39 and manifest['name'] == PROFILE,
            'actual original partition must remain the frozen39-unit domain before compiling')
        precompile_units = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(37)] + ['owners']
        need(set(manifest) == {'schema', 'name', 'runtime', 'units'}
             and manifest['schema'] == 'heptatorch.complete-runtime-source.v1'
             and [unit['name'] for unit in manifest['units']] == precompile_units
             and [unit['path'] for unit in manifest['units']]
                 == ['units/' + name + '.hepta' for name in precompile_units]
             and all(set(unit) == {'name', 'path', 'sha256'} for unit in manifest['units']),
             'exact full39 generated paths; no old output pins or reused objects admitted')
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
             and partition_report['functions'] == partition_report['complete_core_bodies_matched'] == 2115
             and partition_report['blocks'] == parsed['blocks']
             and partition_report['instructions'] == parsed['instructions']
             and partition_report['units_planned'] == 39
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
        need(len(set(declared_partition_sources)) == 39,
             'all39 generated partition sources have distinct complete before records')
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
        report['phase'] = 'full-original123-readback'
        build_binding = validate_new_build(repository, output, candidate, parsed, tools, artifacts)
        recheck()
        report.update(status='PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY', phase='complete',
            source_sha256=args.source_sha256, source_bytes=args.source_bytes,
            functions=2115, blocks=parsed['blocks'], instructions=parsed['instructions'],
            units=39, compile_link_processes=40, supervised_python_stages=2,
            actual_native=build_binding['native'], full_native_binding=build_binding,
            bound_input_inventory=records, generated_input_inventory=generated,
            all_complete_inputs_rechecked=True, all_original123_artifacts_bound=True,
            future_native_gates_require_new_exact_ELF_binding=True)
        dump_new(output / 'report.json', report)
        print(json.dumps(dict(status=report['status'], source_sha256=args.source_sha256,
            source_bytes=args.source_bytes, native_sha256=build_binding['native']['sha256'],
            native_bytes=build_binding['native']['bytes'], units=39, tool_processes=40,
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
