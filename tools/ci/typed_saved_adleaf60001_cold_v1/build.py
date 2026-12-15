#!/usr/bin/env python3
"""Portable independent wire60001 F32 AD-leaf Saved SOURCE and cold build.

All2111 other2115 bodies and126 protected numerical bodies remain byte-exact.
Four wrappers and21 helpers change; all2115 complete declaration lines remain.
The fixed fa1119 registry is checked; later main heads require a new census."""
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
PARENT = 'tools/current_runtime/typed_saved_original220_v1/aggregate.hepta'
PARENT_PIN = {'bytes': 6683011, 'sha256': 'fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa', 'git_blob_sha1': '1b1425b9d1512c89a5aed028962bda32c88ab90f'}
CANDIDATE = 'tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta'
CANDIDATE_PIN = {'bytes': 6749142, 'sha256': '7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25', 'git_blob_sha1': 'db859d68c290705431888422c8eaa18e17787748'}
CHANGED = ['command', 'saved_release', 'so_audit_records', 'optimizer_audit']
PUBLISHED_REPLACEMENT_ORDER = ['saved_release', 'optimizer_audit', 'so_audit_records', 'command']
HEADER_REBINDING = {}
SOURCE_CONTRACT = 'tools/ci/typed_saved_adleaf60001_cold_v1/source-contract.json'
SOURCE_INVERSE = 'tools/ci/typed_saved_adleaf60001_cold_v1/whole-inverse.json'
PARTITION_PREDICTION = 'tools/ci/typed_saved_adleaf60001_cold_v1/expected-partition.json'
SAVED_INVERSE = 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-2115-inverse.json'
SAVED_FORMAT = {'wire': 60001, 'version': 1, 'magic': '3544385916372079688', 'hold_bytes': 192, 'actions': {'create': 1, 'check': 2, 'unpack': 3, 'release': 4}, 'domain': {'dtype': 'Float32', 'dtype_code': 0, 'rank': [0, 4], 'max_numel': 262144, 'nonview': True, 'leaf': True, 'requires_grad_at_save': True, 'hooks': False, 'nonleaf_restore': False, 'forward_ad': False}, 'identity': 'same original node+UID, dynamically retained actual gradient binding384/392', 'requires_grad_after_save': 'current0or1 is retained; not frozen by Saved', 'stale_version': 'check/unpack fail through original graph_saved_check; release remains possible', 'accounting': 'old graph208 total and optimizer336==312 audits plus one new Saved-private entry; original graph and numerical bodies unchanged'}
EXTERNALS = ["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]
FIXED = {'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': {'bytes': 6372, 'sha256': 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de', 'git_blob_sha1': '3c017e8d94bf7176293b85f3b6cede61ee9d26b7'}, 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': {'bytes': 18770, 'sha256': '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead', 'git_blob_sha1': '756e9c48354559a6409340f8c488c0372f64db6e'}, 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': {'bytes': 23515, 'sha256': '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865', 'git_blob_sha1': 'bd552c2a9b063d5b4f77b20571647cb2273adeb8'}, 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': {'bytes': 19708, 'sha256': 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e', 'git_blob_sha1': '7b6681a65640bdf984fa0870c093929270ca3b47'}, 'tools/current_runtime/linker_input32_v1/portable.py': {'bytes': 18771, 'sha256': 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a', 'git_blob_sha1': '8c11537ed7997530e15f955215b0c0eb1ea2922f'}, 'tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92', 'git_blob_sha1': '1212da145674c3dd3f2afcd319d02a38b5cf9bc6'}, 'tests/current_runtime_process.py': {'bytes': 9586, 'sha256': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523', 'git_blob_sha1': 'd4341ebeaea9423433f92b1ea19807445a843724'}, 'tests/native_extensions_v3/cold_pair.py': {'bytes': 9857, 'sha256': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58', 'git_blob_sha1': '30f02306a24beff1b8a9219f9baa1801bb0d6924'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/compose.py': {'bytes': 6836, 'sha256': '2a786b59764bf8a1d584d17b1225e44eba752f19407c13d319e2b4f876b7f3fe', 'git_blob_sha1': '3b6b23cc34fd5113fc7a081b5126d3562e00024b'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/check-main-routes.py': {'bytes': 6968, 'sha256': '4ab3722fec90911d4154f31003695623ec925968e5c1c905ab4fc4f7b38f7b7c', 'git_blob_sha1': '19c5a2fbea0fdb7118e588c5cb7d6245e5926fbe'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/protocol-registration.json': {'bytes': 1537, 'sha256': '70227ef0b545947f4a5e4b22a8af119f70a7f29902aeebe56a88ac511afcf5bd', 'git_blob_sha1': 'fe478dbf778b07a1e5e7f8666098956f92fbb349'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-inverse.json': {'bytes': 341803, 'sha256': '90554b6bf09cfe9d089fb93b5bbf7494e8d4a8023c29b7ab9100e80c22bd69a4', 'git_blob_sha1': '40bbf63f23ffd49d6992e9a68f47477cb1f43881'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/source-report.json': {'bytes': 1766, 'sha256': '5784a97e9a43a478a0817ef33e0d7719fef4a4608080c32f325d9866e521ec09', 'git_blob_sha1': '990b19ad6627aa4ffdaa5ea3f39c6343e4140e86'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/check-source.js': {'bytes': 1101, 'sha256': '1472584a4bd9b33885ef5bef0ad4067d5cee862318a0a0669be5ffda135db495', 'git_blob_sha1': '05d2d705349981f653f65684e5aeea27b884cb6c'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/typed-source-result.json': {'bytes': 553, 'sha256': '856cf8277fe434cebea2048503ba243d4311e6ba8efb92645d515dba6704f308', 'git_blob_sha1': '8911b3cc36b109dc85827497266fd5d80570f223'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/derive-cold.py': {'bytes': 6770, 'sha256': 'd4f833299108be0808dcc9e45dd5c2cfd17db86893fcd263293802a11d95a925', 'git_blob_sha1': '6f553f0e904d652118ff1ced0d77267e89e17aa5'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/run-cold-supervised.py': {'bytes': 3600, 'sha256': '0fa50efdc953fbee1db0cad27bbaf14e30afb639c3b1d53f25cd31904ea6c907', 'git_blob_sha1': '82c460cf6bcaffa114880f32b5240e5c4addbb95'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/cold-source-v1/build.py': {'bytes': 29198, 'sha256': '8f0a0da3e47638ac497089590aabfc3d19716735945db1e5b801af729d4018dc', 'git_blob_sha1': '9aa43c632d6c5b695b5513592a1fcd17bb812b0e'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/cold-source-v1/artifacts39.py': {'bytes': 4004, 'sha256': '2a25a1141e4c758acf94f9cd238c71d4826b8a7330a98cb26d07077df6da19e1', 'git_blob_sha1': '0c34df34b40c9b4273b1182ab20c03f8ee3f72cf'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/cold-source-v1/whole-inverse.json': {'bytes': 80337, 'sha256': '77386e9dcdb74d5195ded67715171de556c590a1bf1c268d1c862c93c86a7793', 'git_blob_sha1': '835af93b9eb2c0a3123a7cec75218c88d13d3d69'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-2115-inverse.json': {'bytes': 202203, 'sha256': '4070726766e746e80d0992773d9618cbab75d4563eb0d9df4abc3c55c5b6f3ad', 'git_blob_sha1': '3e90cc0d19aec8361bce2a11e4d8e706d4fb964a'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/derivation-failure-v1/derive-cold.py': {'bytes': 6421, 'sha256': 'fc943b263b575a1a97e34b19d9b67a34e7e5957fef36e8a9efbfb06be9e54e62', 'git_blob_sha1': 'd3485f59bab2e4180a43525e5218cdc2cdb6718c'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/derivation-failure-v2/derive-cold.py': {'bytes': 6768, 'sha256': '172e07666987a06d7ec8ba951f00a72807b06d6df2212861bdf20567235a123d', 'git_blob_sha1': '46ee7973ec505116b5292ca7cbb236660f88e859'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/routing-inputs.json': {'bytes': 1818800, 'sha256': '80397c63a17fed560655ae07ca30bfbb479c578bff2f3b149bb7e45fe6b62489', 'git_blob_sha1': '0e6c4cd7143e8fe4fea3ec0f295aafd17a49dcab'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/main-route-census.json': {'bytes': 1797232, 'sha256': '65b615db55d61167aa72c2c98f1c5277e8b8231284a8b00665718d6af7e5f979', 'git_blob_sha1': 'cb4bf5b7411f852f7c804c3aff5e7bceaf011c0a'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/current-main-inputs.json': {'bytes': 6079351, 'sha256': '20567e7815b8ef6215ea6950fdb4bb7a6a36d54eec19f13c92af355de71f72fc', 'git_blob_sha1': '560118ac471459b025ed1269bbe39ebf14b0a194'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/current-main-census.json': {'bytes': 2749800, 'sha256': '39b4b7d4908020d4df889784c0328efffd673fee4a7421c69981fab737d55984', 'git_blob_sha1': 'eea0e166b0d2c807d10c4b230131fb80cbb7a61e'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/reproduce-current-main.js': {'bytes': 10373, 'sha256': '13f6345adae64578fb0f892933ae2c0bbc3328fcf2246e8f04d35beb91b16fde', 'git_blob_sha1': '7af3cee4641a045a854e4548fa832ad09432c26b'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/current-main-check-result.json': {'bytes': 144, 'sha256': '7f707acc760790b7c8bdac5889cfd785909d01398b42d52727405a926921cf51', 'git_blob_sha1': '624d71e08ab4e8f57d9aeab884cca88620d129cd'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/registry.json': {'bytes': 3139, 'sha256': '94888c66d65dc837d5c0d9989a7a0d86ca2d3561442814ac0f6f36492831d07b', 'git_blob_sha1': 'a76c2f7c89e380774f9f4a5f0b478f58a6631555'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/check-registration.py': {'bytes': 8095, 'sha256': '90c98c5350d2d8fd51731e6826b549a603298ffe911e732e8c14c5d3d513854d', 'git_blob_sha1': '64bc992b13dc9d48f686bc4a8083e1ab1741f2e1'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/registration-checker-whole-inverse.json': {'bytes': 18357, 'sha256': '1f581c5aa9320aa0007e7c1e677288a709e00175790207b7c3224b103dafba68', 'git_blob_sha1': 'aea9ee2e7009db36e6766d60e63dd1f862fcea1d'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/check-current-main.py': {'bytes': 12662, 'sha256': 'e5ee4f2c8cf9f1c4a0d4db6850f27d48b7c65ef2b6f0a3e2d1c14528c669e5ee', 'git_blob_sha1': '9fea125f28a12eb6566ec994610276d9967ac659'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/compose-registered.py': {'bytes': 7098, 'sha256': 'eb0b2d2c8f753f7bcd5bb688433dab1892a2e94423086921dc833c17d302af31', 'git_blob_sha1': 'f519efa8dee527a3443b3c446fa9eed3ed993649'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/registered-source-v2/source-report.json': {'bytes': 7492, 'sha256': '89734cecb9290fdeae62978b3943a603c969bb3e36317af807873b0e9a00a0cf', 'git_blob_sha1': '2344de735dc56a6ff2e33b03afa80a78070809bc'}, 'tools/current_runtime/typed_saved_adleaf60001_v1/README.md': {'bytes': 3623, 'sha256': 'd80cc28e892a0ea6254b5368b3f9920ce643fd99b23027344aa7630069e018c7', 'git_blob_sha1': '0e359da982c8e51f1de01280ba0c181deaad78b4'}, 'tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta': {'bytes': 6748956, 'sha256': '00b436448456793d0a463d7e46886f9bd8139a7f3ae593173ed0ed4429294f9b', 'git_blob_sha1': 'fda36de31e527a7efd58bd655e1d0d362b63f5c6'}, 'tools/current_runtime/typed_saved219_v1/upstream/saved_variable.cpp': {'bytes': 11205, 'sha256': '3051d8fc2ac1a4c2715f0b567ab18d6d46b429edead6dc688aaa35efe65f04dd', 'git_blob_sha1': '60587f7634cf2d82dac80a425d99caf028a15bc3'}, 'tools/current_runtime/typed_saved219_v1/upstream/saved_variable.h': {'bytes': 5401, 'sha256': '9d726a325024e3f58f65081f3354393dea360e5940214347b9f04f1878725346', 'git_blob_sha1': '3b02a28b435e29177a0cd730fe211fddeb94b1b3'}, 'tools/ci/typed_saved_adleaf60001_cold_v1/whole-inverse.json': {'bytes': 744930, 'sha256': 'd4978226e620f066af47ed0172740f392d8079b9f0eaab0d523f6ba6880ac76d', 'git_blob_sha1': 'd03d2a85e2caaa9d30793a4012c84c2a2a480337'}, 'tools/ci/typed_saved_adleaf60001_cold_v1/source-contract.json': {'bytes': 36924, 'sha256': '375e45b6d7654b5806ee711fb08017af76d463374ffddcbc33178225f77afa7d', 'git_blob_sha1': '86a7bf714e69c49e453e453fb26a15fd1edc344f'}, 'tools/ci/typed_saved_adleaf60001_cold_v1/expected-partition.json': {'bytes': 17989, 'sha256': '0f847f26b99dbf68854e406de2400b3be5b12e75b8469584071217ac473bdfeb', 'git_blob_sha1': 'e43d15ad0bab88662f650f1543ecf0db569a0e63'}, 'tools/ci/typed_saved_adleaf60001_cold_v1/artifacts39.py': {'bytes': 4044, 'sha256': '4580ae0c36176485d8675899cc09639d6f94bad9f31a58733fe96a9273cd21bc', 'git_blob_sha1': '4af8354ecf62a4332b2be35a38d1d17f4d7f274c'}}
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
PROFILE = 'typed_saved_adleaf60001_v1'
PROCESS_LIMITS = dict(address_space_bytes=1536 << 20, cpu_seconds_per_process=900,
                      individual_file_bytes=64 << 20, minimum_available_bytes=512 << 20,
                      image_bytes=8 << 20)
BACKEND_LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256,
    blocks=2560, blocks_per_function=256, instructions=8192, parameters=16, results=3,
    objects=64, link_bytes=33554432, stack_path_bytes=8384512, stack_bytes=8388608,
    stack_reserve_bytes=4096)
FIXED_BASE = 'tools/current_runtime/integrated_is_set_to1317_v1'
ARTIFACT_READER = 'tools/ci/typed_saved_adleaf60001_cold_v1/artifacts39.py'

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
    need(contract['schema'] == 'heptatorch.typed-saved-adleaf60001.source-contract.v1'
         and contract['parent'] == PARENT_PIN and contract['candidate'] == CANDIDATE_PIN
         and contract['parent_functions'] == 2115 and contract['functions'] == 2136
         and contract['changes'] == 4 and contract['added_functions'] == 21
         and contract['unchanged_functions'] == 2111 and contract['wire'] == 60001
         and contract['exact_header_rebindings'] == HEADER_REBINDING
         and all(value is None for value in contract['actual'].values()),
         'exact SavedADleaf60001 source-only contract, with all future qualification slots unfilled')
    need(pin(parent) == PARENT_PIN and pin(candidate) == CANDIDATE_PIN
         and len(parent) <= 8 << 20 and len(candidate) <= 8 << 20,
         'complete fixed immediate2115 parent and complete SavedADleaf60001 candidate bytes')
    old = parser.parse_source(parent)
    new = parser.parse_source(candidate)
    before, after = old['definitions'], new['definitions']
    old_order, new_order = list(before), list(after)
    declared = contract['changed_function_names']
    added = contract['added_function_names']
    need(len(declared) == len(set(declared)) == 4 and all(name in before for name in declared)
         and len(added) == len(set(added)) == 21
         and set(added).isdisjoint(before), 'all declared changed and added names are unique and correctly scoped')
    changed = [name for name in old_order if before[name] != after.get(name)]
    expected_changed = [name for name in old_order if name in set(declared)]
    need(changed == expected_changed == CHANGED
         and [name for name in new_order if name in before] == old_order
         and [name for name in new_order if name not in before] == added
         and new_order == [child for name in old_order
                           for child in (added + [name] if name == 'command' else [name])],
         'physical parent order, four exact replacements and twenty-one helpers inserted before command')
    need(old['functions'] == len(before) == 2115 and old['blocks'] == 23137
         and old['instructions'] == 91728 and new['functions'] == len(after) == 2136
         and new['blocks'] == contract['blocks'] == 23371
         and new['instructions'] == contract['instructions'] == 92811,
         'actual independent complete original Python parser counts for both fixed sources')
    header = parent[:parent.index(b'fn ')]
    need(header == candidate[:candidate.index(b'fn ')]
         and header + b''.join(before[name] for name in old_order) == parent
         and header + b''.join(after[name] for name in new_order) == candidate,
         'complete source coverage, original header and exact ordered function bodies')
    need(inverse['schema'] == 'heptatorch.typed-saved-adleaf60001.complete-immediate-parent-inverse.v1'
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
    need(len(unchanged) == 2111 and inverse['unchanged_full_functions'] == unchanged,
         'all2111 retained original functions have their full original identity')
    actual_header_changes = {}
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name]
             and before[name].split(b'\n', 1)[0] == after[name].split(b'\n', 1)[0],
             ('every complete original declaration, parameter/order, return and effects unchanged', name))
        if name not in changed:
            need(before[name] == after[name], ('every complete unchanged parent function', name))
    need({name: pin(after[name]) for name in changed + added}
         == contract['functions_full_identity'], 'all twenty-five complete changed/added function pins')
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
         'complete published60001 parent/inverse and all four replacements and21 additions')
    for row in scope_inverse['replaced']:
        need(row['before'].encode() == before[row['name']]
             and row['after'].encode() == after[row['name']], 'published complete replacement bodies')
    for row in scope_inverse['added']:
        need(row['body'].encode() == after[row['name']], 'published complete added bodies')
    retained_functions = []
    for name, retained_name in [('saved_release', 'saved_adleaf60001_previous_saved_release'),
                                ('command', 'saved_adleaf60001_previous_command')]:
        retained = after[retained_name]
        need(retained_name in added and retained.startswith(('fn '+retained_name+'(').encode())
             and retained.replace(('fn '+retained_name+'(').encode(), ('fn '+name+'(').encode(), 1) == before[name],
             ('entire original function retained under declaration-only delegate', name))
        retained_functions.append(dict(name=name, retained_as=retained_name, body=pin(retained)))
    repository = HERE.parents[2]
    registered_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/compose-registered.py'
    registered = load_pinned(repository / registered_path, FIXED[registered_path],
                             'saved60001_formal_registered_source')
    registered_candidate, registered_inverse, registered_report_raw = registered.generate(repository)
    registered_report = json.loads(registered_report_raw, object_pairs_hook=parser.unique_object)
    wire_inverse_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-inverse.json'
    wire_inverse_raw, _ = read(repository / wire_inverse_path, FIXED[wire_inverse_path])
    need(registered_candidate == candidate and registered_inverse == wire_inverse_raw,
         'complete original228-to60001 inverse and generated candidate reproduced')
    need(registered_report['main'] == contract['registered_main'] == 'fa111912acc9165225b956e16284feefad056a53'
         and registered_report['source'] == CANDIDATE_PIN
         and registered_report['exact_registration']['present_opcodes'] == [60001]
         and registered_report['exact_registration']['registered_dispatcher_aliases'] == {'60001':['command']}
         and registered_report['current_main_numerical_qualification'] is False
         and registered_report['qualification_transferred_from_saved228'] is False
         and all(registered_report[k] is None for k in ('formal_parser','formal_cold_first','formal_cold_second','formal_native','formal_official_reference')),
         'complete fixed-main census/registration, exclusive wire and no transferred actual qualification')
    wire_inverse = json.loads(wire_inverse_raw, object_pairs_hook=parser.unique_object)
    old228_path = 'tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'
    old228_raw, _ = read(repository / old228_path, FIXED[old228_path])
    parsed228 = parser.parse_source(old228_raw);bodies228=parsed228['definitions']
    need(wire_inverse['parent'] == pin(old228_raw) and wire_inverse['candidate'] == CANDIDATE_PIN
         and wire_inverse['old_order'] == list(bodies228) and wire_inverse['new_order'] == new_order
         and len(wire_inverse['whole_functions']) == 25, 'complete same-size function-population wire inverse')
    restored=dict(after)
    for row in wire_inverse['whole_functions']:
        need(row['before'].encode() == bodies228[row['before_name']]
             and row['after'].encode() == after[row['after_name']], 'complete25 wire/namespace function inverse')
        del restored[row['after_name']]
    for row in wire_inverse['whole_functions']: restored[row['before_name']]=row['before'].encode()
    need(header + b''.join(restored[name] for name in wire_inverse['old_order']) == old228_raw,
         'whole exact original228 source recovered without inheriting its execution')
    need(contract['source_format'] == SAVED_FORMAT
         and inverse['scope_inverse'] == FIXED[SAVED_INVERSE]
         and contract['published_scope_inverse'] == FIXED[SAVED_INVERSE],
         'exact frozen SavedOriginal wire60001 source protocol and full original inverse identity')
    external_before = sorted({name.decode() for body in before.values()
                              for name in parser.CALL.findall(body)} - set(before))
    external_after = sorted({name.decode() for body in after.values()
                             for name in parser.CALL.findall(body)} - set(after))
    need(external_before == external_after == EXTERNALS,
         'the complete immediate-parent and Saved candidate share only the same nine external definitions')
    return new, dict(schema='heptatorch.typed-saved-adleaf60001.complete-source-policy.v1',
        parent=PARENT_PIN, candidate=CANDIDATE_PIN, source_contract=pin(contract_raw),
        whole_inverse=pin(inverse_raw), published_scope_inverse=pin(scope_inverse_raw),
        parent_functions=2115, functions=2136, ordered_functions=new_order,
        changed_functions=changed, added_functions=added,
        replacements=replacements, additions=additions,
        unchanged_full_functions=unchanged, protected_full_functions=protected,
        all_original_signatures_preserved=2115, unchanged_original_declaration_lines=2115,
        exact_header_rebindings=actual_header_changes, complete_parent_inverse=True,
        complete_candidate_forward=True, published_wire_whole_derivations=25, retained_original_functions=retained_functions,
        fixed_main_registration=registered_report, wire_inverse=pin(wire_inverse_raw),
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
         and report['functions'] == report['complete_core_bodies_matched'] == 2136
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
                                        functions=2136, blocks=summary['blocks'],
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
    binding = artifacts.bind(native, 2136, PROFILE, repository)
    need(binding['functions'] == 2136 and binding['units'] == 39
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
    need(artifacts.bind(native, 2136, PROFILE, repository) == binding,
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
    report = dict(schema='heptatorch.typed-saved-adleaf60001.pinned-toolchain-cold.v1',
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
            FIXED[FIXED_BASE + '/build_portable.py'], 'typed_saved_adleaf60001_v1_exact_original_source_parser')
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
                      unchanged_functions=2111, external_bindings=EXTERNALS)
        report['phase'] = 'fixed-archive-tool-discovery'
        tools, archive_proof, archive_proof_record = recover_tools(archive_raw, output)
        for row in [*tools.values(), archive_proof['embedded_manifest_output'],
                    archive_proof['member_census'], archive_proof_record]:
            generated[row['path']] = row
        report['toolchain_discovery'] = archive_proof_record
        report['tool_copies'] = tools
        recheck()
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            FIXED['tests/current_runtime_process.py'], 'typed_saved_adleaf60001_v1_original_process_supervisor')
        artifacts = load_pinned(repository / ARTIFACT_READER, FIXED[ARTIFACT_READER],
                                'typed_saved_adleaf60001_v1_complete_original123_reader')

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
        need(prediction['schema'] == 'heptatorch.typed-saved-adleaf60001.frozen-source-partition.v1'
             and prediction['source'] == CANDIDATE_PIN and manifest == prediction['manifest']
             and len(prediction['units']) == 39,
             'actual original Python partition equals every frozen newly derived2136 source unit')
        need(manifest['runtime'] == dict(path='runtime.hepta', sha256=args.source_sha256,
            functions=2136, blocks=parsed['blocks'], instructions=parsed['instructions'])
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
             and partition_report['functions'] == partition_report['complete_core_bodies_matched'] == 2136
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
            functions=2136, blocks=parsed['blocks'], instructions=parsed['instructions'],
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
