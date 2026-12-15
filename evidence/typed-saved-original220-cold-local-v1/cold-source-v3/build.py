#!/usr/bin/env python3
"""Own2090 typed Saved local cold; original fixed lower-level tools and guards, no candidate execution."""
import hashlib,json,os,resource,stat,sys,traceback,types
from pathlib import Path
FIXED = {
  "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
    "bytes": 6372,
    "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "git_blob_sha1": "3c017e8d94bf7176293b85f3b6cede61ee9d26b7"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "git_blob_sha1": "756e9c48354559a6409340f8c488c0372f64db6e"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "git_blob_sha1": "bd552c2a9b063d5b4f77b20571647cb2273adeb8"
  },
  "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
    "bytes": 19708,
    "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "git_blob_sha1": "7b6681a65640bdf984fa0870c093929270ca3b47"
  },
  "tools/current_runtime/linker_input32_v1/portable.py": {
    "bytes": 18771,
    "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "git_blob_sha1": "8c11537ed7997530e15f955215b0c0eb1ea2922f"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
    "git_blob_sha1": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "git_blob_sha1": "d4341ebeaea9423433f92b1ea19807445a843724"
  },
  "tests/native_extensions_v3/cold_pair.py": {
    "bytes": 9857,
    "sha256": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    "git_blob_sha1": "30f02306a24beff1b8a9219f9baa1801bb0d6924"
  },
  "tools/ci/typed_chain2073_cold_v1/artifacts38.py": {
    "bytes": 3991,
    "sha256": "dc3d2fdaf73ab44ee233301bd7855963f7c95b29b2fef80702b2dbbd938c5514",
    "git_blob_sha1": "f99e39a4b9464dd43616a275bfb99e5f7a0f57eb"
  },
  "tools/current_runtime/typed_view_chain218_v1/build-core.js": {
    "bytes": 8561,
    "sha256": "47fb5b7bdcb4d03d518aab497bfdafe0e366d52ab93b3f1ed822604e4ee5a7de",
    "git_blob_sha1": "12c67dd80aa85d77ce565e83b2e4ee0bc06a4efb"
  },
  "tools/current_runtime/typed_view_chain218_v1/build-numerics.js": {
    "bytes": 14144,
    "sha256": "b295eb3f8aecaecbb939b41f854a8d6e9f1f4770895c474db781477cabcec59e",
    "git_blob_sha1": "7889c565d6d7354abf7221a0ee7f981c9240e739"
  },
  "tools/current_runtime/typed_view_chain218_v1/build-commands.js": {
    "bytes": 6030,
    "sha256": "0d1cbc946625bf87c4b8362d1dcc387f414f2a246eceba3a7af66eab9716df0f",
    "git_blob_sha1": "28045a4c150235e15cea0e0d02510c0b3a9ee8a4"
  },
  "tools/current_runtime/typed_view_chain218_v1/typed-ssa-check.js": {
    "bytes": 3473,
    "sha256": "ae70e5a8ed95287ab8803c027647d7bf4cbc108d55ee05a9d4a999dbfed1de8b",
    "git_blob_sha1": "9be09f956e40942983114f398de8aa26a7913630"
  },
  "tools/current_runtime/typed_view_chain218_v1/compose.js": {
    "bytes": 3601,
    "sha256": "4a97262a1d1e93bdbbc5517041b92e85cc8855b7c8c3fd25c4208d878a7d764b",
    "git_blob_sha1": "caf37c197b0a2f4430908da67b7ee5c4726b9b01"
  },
  "tools/current_runtime/typed_view_chain218_v1/whole-inverse.json": {
    "bytes": 647499,
    "sha256": "1654dbb0c0bab2a651571691ed80ac22929b9a210df09ed33b8888909d4aab67",
    "git_blob_sha1": "d864c1c3bb2223777c9e3bbd15b76d4b2ec5009a"
  },
  "tools/current_runtime/typed_view_chain218_v1/source-contract.json": {
    "bytes": 12410,
    "sha256": "9d288f1056da42daf4d6079be87106b41d336f7bd1a67bfd94ac1925ea414667",
    "git_blob_sha1": "d47998b9d1cb1678655a1485b53147e54a515f40"
  },
  "tools/current_runtime/typed_view_chain218_v1/README.md": {
    "bytes": 7138,
    "sha256": "00127e3646f4e36e4bacb276db52630df641eb01b0c95d7319c5d0673e1da6ab",
    "git_blob_sha1": "b565f5034e5d46f3111f6efd5cb331c384c526cb"
  },
  "tools/current_runtime/typed_view_chain218_v1/static-typed-result.json": {
    "bytes": 174,
    "sha256": "0ecac3f39c73ebe76931b43122eac63725d4b70048618db06080fd0d34225bc6",
    "git_blob_sha1": "d8b79e8ac6bdc50d64f384a5d3e084abe823b566"
  },
  "tools/ci/typed_chain2073_cold_v1/expected-partition.json": {
    "bytes": 30538,
    "sha256": "8336cbd9cad5b464aa035d12e2cf9555db1b58983737bfe43b92f9c527840307",
    "git_blob_sha1": "5fa5c3782b55c8f84776bf18407937f8beefb25d"
  }
}
TOOL_PINS = {
    'stack-module-compiler': dict(bytes=729088,
        sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
    'generator-session-linker32': dict(bytes=450560,
        sha256='8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417'),
}
PROCESS_LIMITS = dict(address_space_bytes=1536 << 20, cpu_seconds_per_process=900,
                      individual_file_bytes=64 << 20, minimum_available_bytes=512 << 20,
                      image_bytes=8 << 20)
BACKEND_LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256,
    blocks=2560, blocks_per_function=256, instructions=8192, parameters=16, results=3,
    objects=64, link_bytes=33554432, stack_path_bytes=8384512, stack_bytes=8388608,
    stack_reserve_bytes=4096)
EXTERNALS = ["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]
REPOSITORY = '/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace'
OUTPUT = '/tmp/heptatorch_scope_original220_cold_v1/own-cold-v1'
PROFILE = 'typed_saved_original2115_v1'
FIXED_BASE = 'tools/current_runtime/integrated_is_set_to1317_v1'
ORIGINAL_TOOLS = '/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/runner-temp/typed-chain2073-source-cold-ci/first/tools'
PARENT_SOURCE = '/workspace/scratch/96be4b2d4f31/scope_saved219_v1/generated/aggregate.hepta'
PARENT_PIN = {'bytes': 6586178, 'sha256': 'aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df', 'git_blob_sha1': 'f2cd1aca73386a500e13656e6d0cb3c2eb06046a'}
CANDIDATE_SOURCE = '/workspace/scratch/96be4b2d4f31/scope_savedoriginal220_v1/generated-v2/aggregate.hepta'
CANDIDATE_PIN = {'bytes': 6683011, 'sha256': 'fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa', 'git_blob_sha1': '1b1425b9d1512c89a5aed028962bda32c88ab90f'}
SOURCE_INVERSE = '/workspace/scratch/96be4b2d4f31/scope_savedoriginal220_v1/generated-v2/whole-inverse.json'
SOURCE_INVERSE_PIN = {'bytes': 583238, 'sha256': '592aa123805b4e22fad5b0e6405fb4cc38e6962aa9c08b8767cb62015108c5a6', 'git_blob_sha1': 'e4f3150876ea1354f5ad239a776a499cec15b565'}
ANCESTOR_BUILD = '/workspace/scratch/96be4b2d4f31/runtime_v294/cold2073-frozen/build.py'
ANCESTOR_BUILD_PIN = {'bytes': 45925, 'sha256': '2898b50dc305eb200acef2e9c4a2092d57bdba8464c8eb8edbb0449e1aa8dc41', 'git_blob_sha1': 'ad6cf6764c4288a7bfca6c0fedef30e7cf5cd39e'}
ARTIFACT_READER = '/workspace/scratch/96be4b2d4f31/scope_savedoriginal220_v1/cold-source-v3/artifacts39.py'
ARTIFACT_READER_PIN = {'bytes': 4000, 'sha256': 'e6d17fedda75e7112d60573bf28547dfda8afadc3e91af3e832708c6a966d340', 'git_blob_sha1': '9625f76600c34d2ecc77331712cb0c85c1aadb49'}
FIXED_INPUT_NAMES = ['tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py', 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py', 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta', 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta', 'tools/current_runtime/linker_input32_v1/portable.py', 'tools/stack_budget/inspect_stack.py', 'tests/current_runtime_process.py', 'tests/native_extensions_v3/cold_pair.py']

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
    need(artifacts.bind(native, 2115, PROFILE, repository) == binding,
         'all123 complete artifact bytes and receipts unchanged during full verification')
    return dict(build_report=report_record, manifest=manifest_record,
        source=pin(source_raw), native=executable_record, objects=39, tool_processes=40,
        all123_artifacts=binding, complete_build_input_records=observed_inputs,
        backend_limits=report['limits'], stack=stack,
        unknown_native_digest_discovered_from_complete_actual_bytes=True,
        candidate_executed=False, qualification_transferred=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), 'isolated CPython3.12 original limits')
    repository = Path(REPOSITORY)
    output = Path(OUTPUT)
    need(not output.exists() and not output.is_symlink(), 'fresh own2115 typed Saved output; no retry')
    need(output.parent.resolve(strict=True) == output.parent, 'canonical independent output parent')
    output.mkdir()
    inputs, records = {}, {}
    report = dict(schema='heptatorch.typed-saved-original2115.local-cold.v1', status='RUNNING',
        argv=list(sys.argv), orig_argv=list(sys.orig_argv), python=sys.version,
        phase='inputs', stages=[], limits=PROCESS_LIMITS, parent_source=PARENT_PIN,
        candidate_source=CANDIDATE_PIN, original2073_modified=False,
        result_executable_executed=False, Torch_executed=False, runtime_qualified=False,
        policy='DRAFT_ORIGINAL_NOAD_ROOT_SAVED_UNQUALIFIED', automatic_retry=False)

    def admit(path, expected=None):
        path = canonical_file(path)
        raw, record = read(path, expected)
        key = str(path)
        need(key not in records or (records[key] == record and inputs[key] == raw), 'same complete input')
        inputs[key], records[key] = raw, record
        return raw

    def recheck():
        for name, before in records.items():
            raw, after = read(name)
            need(after == before and raw == inputs[name], ('unchanged entire input', name))

    try:
        resource.setrlimit(resource.RLIMIT_AS, (PROCESS_LIMITS['address_space_bytes'],) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (PROCESS_LIMITS['cpu_seconds_per_process'],) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (PROCESS_LIMITS['individual_file_bytes'],) * 2)
        fs = os.statvfs(output)
        report['initial_available_bytes'] = fs.f_bavail * fs.f_frsize
        need(report['initial_available_bytes'] >= PROCESS_LIMITS['minimum_available_bytes'], 'original512MiB available')
        for name in FIXED_INPUT_NAMES:
            admit(repository / name, FIXED[name])
        admit(Path(__file__).resolve())
        admit(Path(ARTIFACT_READER), ARTIFACT_READER_PIN)
        admit(Path(ANCESTOR_BUILD), ANCESTOR_BUILD_PIN)
        parent = admit(Path(PARENT_SOURCE), PARENT_PIN)
        candidate = admit(Path(CANDIDATE_SOURCE), CANDIDATE_PIN)
        inverse_raw = admit(Path(SOURCE_INVERSE), SOURCE_INVERSE_PIN)
        parser = load_pinned(repository / FIXED_BASE / 'build_portable.py',
            FIXED[FIXED_BASE + '/build_portable.py'], 'local2075_fixed_parser')
        inverse = json.loads(inverse_raw, object_pairs_hook=parser.unique_object)
        parsed_parent = parser.parse_source(parent)
        parsed = parser.parse_source(candidate)
        old, new = parsed_parent['definitions'], parsed['definitions']
        need(inverse['parent'] == PARENT_PIN and inverse['candidate'] == CANDIDATE_PIN
             and list(old) == inverse['original_order'] and len(old) == 2090 and len(new) == 2115,
             'complete frozen2090 and own2115 typed Saved formal parser')
        need([r['name'] for r in inverse['replaced']] == ['rankn_views_geometry_valid', 'rankn_views_metadata_valid', 'rankn_views_base_private', 'saved_release', 'optimizer_audit', 'so_audit_records', 'command']
             and [r['name'] for r in inverse['added']] == ['typed_saved220_hold', 'typed_saved220_snapshot', 'typed_saved220_count', 'typed_saved220_geometry', 'typed_saved220_root', 'typed_saved220_private', 'typed_saved220_private_retain', 'typed_saved220_private_release', 'typed_saved220_previous_rankn_views_geometry_valid', 'typed_saved220_previous_rankn_views_metadata_valid', 'typed_saved220_previous_rankn_views_base_private', 'typed_saved220_admit', 'typed_saved220_audit_private', 'typed_saved220_create', 'typed_saved220_checked', 'typed_saved220_publish', 'typed_saved220_unpack', 'typed_saved220_release', 'typed_saved220_collect_release', 'typed_saved220_audit_hold', 'typed_saved220_borrowed_row', 'typed_saved220_previous_release', 'typed_saved220_emit_response', 'typed_saved220_command', 'typed_saved220_previous_command'],
             'seven exact old-function changes and twenty-five original-Tensor Saved helpers')
        restored = candidate
        for row in inverse['replaced']:
            before, after = row['before'].encode(), row['after'].encode()
            need(old[row['name']] == before and new[row['name']] == after and restored.count(after) == 1,
                 'complete changed body before/after')
            restored = restored.replace(after, before)
        for row in reversed(inverse['added']):
            body = row['body'].encode()
            need(new[row['name']] == body and restored.count(body) == 1, 'entire new helper')
            restored = restored.replace(body, b'')
        need(restored == parent and [n for n in new if n in old] == list(old)
             and all(new[n] == body for n, body in old.items() if n not in {'command', 'optimizer_audit', 'rankn_views_base_private', 'rankn_views_geometry_valid', 'rankn_views_metadata_valid', 'saved_release', 'so_audit_records'}),
             'whole byte inverse, old order and all2083 unchanged bodies')
        support = parser.parse_source(inputs[str(repository / FIXED_BASE / 'rng03.hepta')], unit=True)
        external = sorted({x.decode() for x in parser.CALL.findall(candidate)} - set(new))
        need(external == EXTERNALS and sorted(support['exports']) == EXTERNALS, 'exact nine external definitions')
        policy = dict(parent=PARENT_PIN, candidate=CANDIDATE_PIN, functions=parsed['functions'],
            blocks=parsed['blocks'], instructions=parsed['instructions'], changed=['rankn_views_geometry_valid', 'rankn_views_metadata_valid', 'rankn_views_base_private', 'saved_release', 'optimizer_audit', 'so_audit_records', 'command'],
            added=[r['name'] for r in inverse['added']], unchanged_bodies=2083,
            entire_inverse_verified=True, external_functions=external, policy_not_yet_qualified=True)
        report['source_policy'] = dump_new(output / 'source-policy.json', policy)
        write_new(output / 'source.hepta', candidate)
        (output / 'tools').mkdir()
        tools = {}
        for name, expected in TOOL_PINS.items():
            tool = admit(Path(ORIGINAL_TOOLS) / name, expected)
            tools[name] = write_new(output / 'tools' / name, tool, 0o500)
            need(tools[name]['physical'][1] != records[str(Path(ORIGINAL_TOOLS) / name)]['physical'][1],
                 'independent new tool inode')
        process = load_pinned(repository / 'tests/current_runtime_process.py',
            FIXED['tests/current_runtime_process.py'], 'own2075_original_process_supervisor')
        artifacts = load_pinned(Path(ARTIFACT_READER), ARTIFACT_READER_PIN, 'own2075_complete123_reader')

        def run(label, script, arguments, timeout):
            destination = output / 'processes' / label
            destination.mkdir(parents=True, exist_ok=False)
            command = [sys.executable, '-I', '-S', '-B', str(script), *map(str, arguments)]
            stage = dict(label=label, command=command, timeout_seconds=timeout)
            report['stages'].append(stage)
            result = process.execute(command, destination, timeout, cwd=repository)
            stage['actual'] = bind_process(destination, result, command, timeout)
            recheck()

        report['phase'] = 'partition'
        run('partition', repository / FIXED_BASE / 'partition_portable.py', [
            '--runtime', output / 'source.hepta', '--rng', repository / FIXED_BASE / 'rng03.hepta',
            '--owners', repository / FIXED_BASE / 'owners.hepta', '--name', PROFILE,
            '--prefix', PROFILE, '--output', output / 'partition'], 60)
        manifest_raw = admit(output / 'partition/manifest.json')
        manifest = json.loads(manifest_raw, object_pairs_hook=parser.unique_object)
        need(manifest['runtime'] == dict(path='runtime.hepta', sha256=CANDIDATE_PIN['sha256'],
             functions=2115, blocks=parsed['blocks'], instructions=parsed['instructions'])
             and manifest['name'] == PROFILE and len(manifest['units']) == 39,
             'actual original partition yields own2115 and39 full new units')
        unit_names = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(37)] + ['owners']
        need([r['name'] for r in manifest['units']] == unit_names
             and [r['path'] for r in manifest['units']] == ['units/' + n + '.hepta' for n in unit_names],
             'all39 ordered generated paths')
        for row in manifest['units']:
            raw = admit(output / 'partition' / row['path'])
            need(pin(raw)['sha256'] == row['sha256'], 'whole actual partition source')
            parser.parse_source(raw, unit=True)
        need(admit(output / 'partition/runtime.hepta') == candidate, 'actual whole source')
        report['partition_report'] = json.loads(admit(output / 'partition/partition.json'))
        need(report['partition_report']['functions'] == 2115
             and report['partition_report']['units_planned'] == 39
             and report['partition_report']['compiler_executed'] is False,
             'actual original partition-only result')
        report['phase'] = 'all-new-cold'
        run('cold', repository / 'tools/current_runtime/linker_input32_v1/portable.py', [
            '--manifest', output / 'partition/manifest.json', '--source-root', output / 'partition',
            '--compiler', output / 'tools/stack-module-compiler', '--linker', output / 'tools/generator-session-linker32',
            '--output', output / 'native'], 1800)
        report['phase'] = 'complete123-artifacts'
        report['full_native_binding'] = validate_new_build(repository, output, candidate, parsed, tools, artifacts)
        recheck()
        report.update(status='PASS_OWN2115_LOCAL_COLD_ONLY', phase='complete',
            bound_inputs=records, objects=39, tool_processes=40, artifacts=123,
            actual_native=report['full_native_binding']['native'], all_inputs_rechecked=True)
        dump_new(output / 'report.json', report)
        print(json.dumps(dict(status=report['status'], native=report['actual_native'], objects=39,
            tool_processes=40, result_executable_executed=False), sort_keys=True), flush=True)
    except BaseException as error:
        report.update(status='FAIL_OWN2115_LOCAL_COLD', error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), bound_inputs=records,
            all_partial_outputs_preserved=True, output_removed=False)
        dump_new(output / 'failure.json', report)
        raise

if __name__ == '__main__':
    main()
