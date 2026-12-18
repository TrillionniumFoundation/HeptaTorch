#!/usr/bin/env python3
"""Read-only admission of exact dense3324 cold products and separate capacity evidence."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
PROFILE_SHA = 'f2637722fb65c722967abad6089b10ee2e746e0de8c2ad979ca503d8a46104de'
PARTITION = 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'
PREFIX = 'tools/current_runtime/integrated_is_set_to1317_v1/'
EMPTY = {'bytes': 0, 'sha256': hashlib.sha256(b'').hexdigest()}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         'ordinary complete input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'stable complete input: ' + str(path))
    return raw


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inverse(original, generated, proof):
    need(pin(original) == proof['original'] and pin(generated) == proof['generated']
         and proof['whole_original_inverse'] is True, 'entire derivation identities')
    reverse = generated
    for edit in reversed(proof['edits']):
        offset, before, after = edit['offset'], edit['before'].encode(), edit['after'].encode()
        need(reverse[offset:offset + len(after)] == after, 'exact complete inverse offset')
        reverse = reverse[:offset] + before + reverse[offset + len(after):]
    need(reverse == original, 'all original source bytes recovered')


def successful_receipt(receipt):
    need(receipt['started'] is True and receipt['exit_code'] == 0
         and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and receipt['stderr_bytes'] == 0
         and not any(receipt.get(key) for key in ('timed_out', 'error', 'execution_error',
             'forced_cleanup', 'cleanup_errors', 'terminated_process_groups',
             'running_descendants_after_cleanup')), 'complete successful process receipt')


def admit(paired):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated admission with assertions and no source mutation')
    ledger = {}

    def bind(path, expected=None):
        path = Path(path)
        raw = read(path)
        actual = pin(raw)
        if expected is not None:
            need(actual == {key: expected[key] for key in ('bytes', 'sha256')},
                 'complete expected input: ' + str(path))
        if str(path) in ledger:
            need(ledger[str(path)] == actual, 'bound input changed: ' + str(path))
        ledger[str(path)] = actual
        return raw

    def data(path, expected=None):
        return json.loads(bind(path, expected))

    bind(Path(__file__).resolve())
    profile_raw = bind(HERE / 'profile.json')
    need(pin(profile_raw)['sha256'] == PROFILE_SHA, 'frozen independent admission profile')
    profile = json.loads(profile_raw)
    need(profile['schema'] == 'heptatorch.dense3324.independent-admission-profile.r132.v1',
         'exact admission profile schema')
    original_root, base, capacity = map(Path, (profile['original_root'],
                                             profile['paired_root'], profile['capacity_root']))
    need(Path(paired).resolve() == base, 'exact original dense production cold pair')
    source_pin, native_pin = profile['source'], profile['native']
    for path, expected in profile['whole_inputs'].items():
        bind(path, expected)
    for name, expected in profile['local_evidence'].items():
        need(not Path(name).is_absolute() and '..' not in Path(name).parts, 'contained full evidence')
        bind(HERE / name, expected)

    # Run the full sealed63-unit admission unchanged. Its result qualifies only its own image.
    old_module_path = HERE / 'basis-3324-admission.py'
    bind(old_module_path, profile['original_admission'])
    original = load_module(old_module_path, 'dense3324_sealed_original_admission').admit(original_root)
    need(original['source'] == source_pin and original['units_per_build'] == 63
         and original['products_per_build'] == 196 and original['cold_builds_repeated'] is False,
         'entire previous source/Owner/builder contract retained')
    for path, expected in original['inputs'].items():
        bind(path, expected)
    old_limits = data(original_root / 'native-first/build.json')['limits']

    request = data(capacity / 'request.json')
    launch = data(HERE / 'evidence/capacity-v3-launch-request.json')
    launched = json.loads(launch['stdin'])
    need(launched['root'] == str(capacity) and launched['parent'] == str(original_root / 'composed/aggregate.hepta')
         and launched['completed_base_pair'] == str(base), 'exact original durable launch intent')
    need(bind(capacity / 'controller.py') == launched['controller_code'].encode(),
         'entire launched controller bytes')
    need(request == {key: value for key, value in launched.items()
                     if key not in ('package', 'controller_code')}, 'complete persisted launch payload')
    package = {row['name']: row for row in launched['package']}
    index = data(capacity / 'source/source-index.json', package['source-index.json']['pin'])
    need(len(package) == 10 and set(package) == set(index['files']) | {'source-index.json'}
         and {path.name for path in (capacity / 'source').iterdir()} == set(package),
         'all ten exact producer source files')
    for name, row in package.items():
        raw = bind(capacity / 'source' / name, row['pin'])
        need(raw == row['text'].encode()
             and hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['blob'],
             'whole Git blob producer input')
        if name != 'source-index.json':
            need(index['files'][name] == row['pin'], 'complete producer source index')

    whole = data(capacity / 'report.json')
    gate = data(capacity / 'composed/report.json', whole['source_admission'])
    need(whole['status'] == 'PASS_DENSE_ORIGINAL_PAIR_AND_NEW_CAPACITY_BUILD_ONLY'
         and whole['error'] is None and whole['all_inputs_unchanged'] is True
         and whole['actual_native_application_executed'] is False
         and whole['numerical_qualification_transferred'] is False,
         'actual separate production/capacity scope')
    need(gate['status'] == 'PASS_COMPLETE_SOURCE_ONLY' and gate['parent'] == source_pin
         and gate['source_inputs'] == index['files'] and gate['source_index'] == pin(bind(capacity / 'source/source-index.json')),
         'full exact source admission')
    lock = data(capacity / 'inputs.json')
    expected_lock = {str(capacity / 'source' / name): row['pin'] for name, row in package.items()}
    expected_lock.update({str(Path(request['builder']) / name): value
                         for name, value in request['builder_pins'].items()})
    for name in ('parent', 'supervisor', 'original_composer'):
        expected_lock[request[name]] = pin(bind(request[name]))
    for name in ('compiler', 'linker'):
        expected_lock[request[name]] = request['tool_pins'][name]
    need(lock == expected_lock and len(lock) == 23, 'every original immutable producer input')
    for path, expected in lock.items():
        bind(path, expected)

    previous_partition = bind(capacity / 'source/original-partition.py')
    dense_partition = bind(capacity / 'source/partition_portable.py')
    partition_proof = data(capacity / 'source/partition-inverse.json')
    inverse(previous_partition, dense_partition, partition_proof)
    outside = []
    for raw in (previous_partition, dense_partition):
        tree = ast.parse(raw)
        need(sum(isinstance(node, ast.FunctionDef) and node.name == 'partition' for node in tree.body) == 1,
             'one whole partition function')
        tree.body = [node for node in tree.body
                     if not (isinstance(node, ast.FunctionDef) and node.name == 'partition')]
        outside.append(ast.dump(tree, include_attributes=False))
    need(outside[0] == outside[1], 'entire non-partition syntax unchanged')
    inverse(bind(request['original_composer']), bind(capacity / 'source/compose.py'),
            data(capacity / 'source/capacity-fixture-inverse.json'))
    dependencies = data(capacity / 'source/builder-dependencies.json')
    need(dependencies == request['builder_pins'] == gate['original_builder'] and len(dependencies) == 8,
         'entire sealed eight-input builder')
    builder = capacity / 'composed/builder'
    derived = {}
    for relative, expected in dependencies.items():
        before = bind(Path(request['builder']) / relative, expected)
        after = bind(builder / relative, gate['derived_builder'][relative])
        need(after == (dense_partition if relative == PARTITION else before),
             'only complete partition body changes in builder')
        if relative == PARTITION:
            need(before == previous_partition, 'exact old partition source')
        derived[relative] = pin(after)
        need(bind(base / 'composed/builder' / relative, derived[relative]) == after,
             'original cold pair used the same full derived builder')
    need(derived == gate['derived_builder'] == whole['derived_builder']
         and {path.relative_to(builder).as_posix() for path in builder.rglob('*') if path.is_file()} == set(derived),
         'all and only eight complete builder inputs')
    dense = load_module(builder / PARTITION, 'dense3324_current_partition')
    sealed = types.ModuleType('dense3324_sealed_partition')
    sealed.__file__ = str(builder / PARTITION)
    exec(compile(previous_partition, sealed.__file__, 'exec'), sealed.__dict__)
    build = dense.build
    need(build.LIMITS == sealed.build.LIMITS == gate['limits']
         and build.SUPPORT == sealed.build.SUPPORT, 'every original unit and support limit retained')
    need(build.LIMITS['objects'] == 64 and build.LIMITS['functions'] == 256
         and build.LIMITS['instructions'] == 8192 and build.LIMITS['blocks'] == 2560
         and build.LIMITS['source_bytes'] == build.LIMITS['object_bytes'] == 1048576,
         'sealed native unit ceiling')
    rng, owners = (bind(builder / (PREFIX + name)) for name in ('rng03.hepta', 'owners.hepta'))
    need(pin(owners) == gate['owners'] == whole['owners'] == profile['owners']
         and pin(rng) == gate['rng'], 'unchanged entire support source')
    parent = bind(original_root / 'composed/aggregate.hepta', source_pin)
    need(bind(base / 'composed/aggregate.hepta', source_pin) == parent
         and bind(capacity / 'composed/aggregate.hepta', source_pin) == parent,
         'all production aggregate bytes identical')
    full_capacity = bind(capacity / 'composed/capacity.hepta', profile['capacity_source'])
    delta = bind(capacity / 'composed/capacity-delta.hepta', gate['capacity_delta'])
    need(full_capacity == parent + delta, 'complete ordered capacity parent inverse')
    parsed_parent, parsed_capacity = build.parse_source(parent), build.parse_source(full_capacity)
    expected_names = ['capacity3324_chain_' + str(i) for i in range(32)]
    need(parsed_parent['functions'] == 3324 and parsed_capacity['functions'] == 3356
         and set(parsed_capacity['definitions']) == set(parsed_parent['definitions']) | set(expected_names)
         and all(parsed_capacity['definitions'][name] == raw for name, raw in parsed_parent['definitions'].items()),
         'every original function preserved with only32 capacity additions')
    expected_delta = []
    for name in expected_names:
        lines = [f'fn {name}(seed:u64) -> (u64) effects(trap) entry(start)',
                 'block start(seed:u64)', '  one:u64 = const() {"value":1}']
        previous = 'seed'
        for j in range(511):
            current = 'sum_' + str(j)
            lines.append(f'  {current}:u64 = int.add.wrap({previous},one)')
            previous = current
        lines.extend([f'  ret({previous})', 'end'])
        body = ('\n'.join(lines) + '\n').encode()
        need(body == parsed_capacity['definitions'][name] and body.count(b' = ') == 512,
             'each real dependent wrapping chain contains512 instructions')
        expected_delta.append(body)
    need(b''.join(expected_delta) == delta
         and parsed_capacity['instructions'] - parsed_parent['instructions'] == 16384,
         'all16384 genuine additional instructions')
    checker = load_module(capacity / 'source/basis-source-checker.py', 'dense3324_sealed_ssa_checker')
    calls = load_module(capacity / 'source/basis-call-checker.py', 'dense3324_sealed_call_checker')
    for name, body in parsed_capacity['definitions'].items():
        checker.check_function(name, body)
    call_report = calls.check_calls({name: raw.decode() for name, raw in parsed_parent['definitions'].items()},
                                   {name: raw.decode() for name, raw in parsed_capacity['definitions'].items()})
    need(call_report == gate['call_check'], 'entire call arity and acyclic graph rechecked')

    variant_results = {}
    actual_units = {}
    manifests = {}
    for label, raw, prefix, expected_count, old_count in (
            ('base', parent, 'r132dense', 28, 63), ('capacity', full_capacity, 'r132cap', 30, 67)):
        units = dense.partition(raw, rng, owners, prefix)
        old_units = sealed.partition(raw, rng, owners, 'r132legacy')
        need(len(units) == expected_count and len(old_units) == old_count,
             'actual exact dense and original partition counts')
        partition_root = capacity / ('partition-' + label)
        manifest_raw = bind(partition_root / 'manifest.json')
        manifest = json.loads(manifest_raw)
        parsed = build.parse_source(raw)
        expected_manifest = dict(schema='heptatorch.complete-runtime-source.v1',
            name='dense-' + label + '-r132-v1',
            runtime=dict(path='runtime.hepta', sha256=pin(raw)['sha256'],
                         **{key: parsed[key] for key in ('functions', 'blocks', 'instructions')}),
            units=[dict(name=name, path='units/' + name + '.hepta', sha256=pin(body)['sha256'])
                   for name, body in units])
        need(manifest == expected_manifest and manifest_raw == build.json_bytes(expected_manifest),
             'entire actual partition manifest equals independently regenerated units')
        need(bind(partition_root / 'runtime.hepta') == raw, 'actual partition aggregate bytes')
        rows = []
        for name, body in units:
            need(bind(partition_root / ('units/' + name + '.hepta')) == body,
                 'all compiled source module bytes regenerated exactly')
            item = build.parse_source(body, unit=True)
            rows.append(dict(name=name, source=pin(body), definitions=item['functions'],
                imports=len(item['imports']), signatures=len(item['signatures']),
                instructions=item['instructions'], blocks=item['blocks']))
        need(rows == gate['variants'][label]['units'], 'all actual parsed module metrics')
        _, _, checked = build.check_sources(manifest, partition_root,
                                           lambda path, expected=None: bind(path, None if expected is None
                                               else dict(bytes=Path(path).stat().st_size, sha256=expected)))
        need(checked == gate['variants'][label]['source_summary'],
             'complete core bodies, exact signatures and module DAG independently checked')
        partition_report = data(partition_root / 'partition.json')
        need(all(partition_report[key] == value for key, value in checked.items())
             and partition_report['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
             and partition_report['manifest_sha256'] == pin(manifest_raw)['sha256']
             and partition_report['compiler_executed'] is False and partition_report['runtime_executed'] is False,
             'actual partition report bound to every module byte')
        for path, digest in partition_report['inputs'].items():
            need(pin(bind(path))['sha256'] == digest, 'every full actual partition input')
        refusal = None
        if label == 'capacity':
            old_manifest = dict(manifest, units=[dict(name=name, path='units/' + name + '.hepta',
                                sha256=pin(body)['sha256']) for name, body in old_units])
            try:
                old_memory = {'runtime.hepta': raw,
                              **{'units/' + name + '.hepta': body for name, body in old_units}}
                def old_bind(path, expected=None):
                    relative = path.relative_to(partition_root).as_posix()
                    need(relative in old_memory, 'complete original partition memory input')
                    value = old_memory[relative]
                    if expected is not None:
                        need(pin(value)['sha256'] == expected, 'original partition memory identity')
                    return value
                build.check_sources(old_manifest, partition_root, old_bind)
            except ValueError as exc:
                refusal = str(exc)
            need(refusal == 'invalid unit count', 'old64-object limit actually rejects67 modules')
        need(refusal == gate['variants'][label]['legacy_refusal'], 'exact original fail-closed result')
        variant_results[label] = dict(source=pin(raw), functions=parsed['functions'],
            legacy_units=old_count, units=expected_count, legacy_refusal=refusal,
            all_complete_bodies_and_signatures_checked=True, units_reproduced_byte_for_byte=True)
        actual_units[label], manifests[label] = units, manifest_raw

    def stage(root, row, success):
        folder = root / 'processes' / row['phase']
        terminal = data(folder / 'terminal.json')
        need(terminal == row['terminal'] == data(folder / 'runner.json'), 'full actual stage terminal')
        intent = data(folder / 'request.json')
        need(intent['argv'] == terminal['argv'] and intent['timeout_seconds'] == terminal['timeout_seconds'],
             'original complete stage command')
        for channel in ('stdout', 'stderr'):
            bind(folder / ('runner.' + channel),
                 dict(bytes=terminal[channel + '_bytes'], sha256=terminal[channel + '_sha256']))
        need(terminal['started'] is True and terminal['pid'] > 0 and terminal['stdout_EOF'] is True
             and terminal['stderr_EOF'] is True and not terminal.get('timed_out', False),
             'actual complete stage')
        if success:
            successful_receipt(terminal)
        else:
            need(terminal['exit_code'] != 0, 'preserved original failed stage')

    inventories = {}
    all_builds = {}
    for label, root, variant, expected_products in (
            ('native-first', base / 'native-first', 'base', 91),
            ('native-second', base / 'native-second', 'base', 91),
            ('capacity-native', capacity / 'capacity-native', 'capacity', 97)):
        declared = whole['builds'][label]
        need(declared['actual_execution_root'] == str(root)
             and declared['reexecuted_in_this_job'] is (variant == 'capacity'),
             'production cold executions remain their original executions')
        report = data(root / 'build.json', declared['build'])
        source = variant_results[variant]['source']
        expected_native = profile['capacity_native'] if variant == 'capacity' else native_pin
        need(report['status'] == 'PASS_NATIVE_BUILD_ONLY' and report['source_sha256'] == source['sha256']
             and report['functions'] == variant_results[variant]['functions']
             and report['native_sha256'] == expected_native['sha256']
             and report['native_bytes'] == expected_native['bytes']
             and report['units_planned'] == len(report['units']) == len(actual_units[variant])
             and report['objects_reused'] == 0 and report['all_inputs_unchanged'] is True
             and report['link_exit'] == 0 and report['limits'] == old_limits,
             'entire actual cold build with every original compiler/link/stack limit')
        need(report['compiler_sha256'] == request['tool_pins']['compiler']['sha256']
             and report['linker_sha256'] == request['tool_pins']['linker']['sha256']
             and report['linker_image16_derivation'] == data(original_root / 'native-first/build.json')['linker_image16_derivation'],
             'entire unchanged native toolchain and image16 derivation')
        need(bind(root / 'manifest.json') == manifests[variant]
             and bind(root / 'runtime.hepta', source) == (parent if variant == 'base' else full_capacity),
             'actual compiler manifest and aggregate')
        bind(root / 'heptatorch', expected_native)
        expected_files = {'heptatorch', 'runtime.hepta', 'manifest.json', 'link.request.bin', 'link.stderr',
                          'toolchain/stack-module-compiler', 'toolchain/stack-linker-session'}
        need(len(report['processes']) == len(report['units']) + 1, 'every compiler and linker receipt')
        for (name, body), unit, receipt in zip(actual_units[variant], report['units'], report['processes']):
            need(name == unit['name'] == receipt['name'] and unit['source_sha256'] == pin(body)['sha256']
                 and unit['compiler_exit'] == 0 and unit['compiler_stderr_bytes'] == 0,
                 'actual module identity and native compiler success')
            need(bind(root / (name + '.hepta')) == body, 'complete actual compiled source')
            object_raw = bind(root / (name + '.o'), dict(bytes=unit['object_bytes'], sha256=unit['object_sha256']))
            bind(root / (name + '.stderr'), EMPTY)
            successful_receipt(receipt)
            need(pin(body) == dict(bytes=receipt['input_bytes'], sha256=receipt['input_sha256'])
                 and pin(object_raw) == dict(bytes=receipt['stdout_bytes'], sha256=receipt['stdout_sha256']),
                 'complete compiler stdin/stdout attribution')
            expected_files.update(name + suffix for suffix in ('.hepta', '.o', '.stderr'))
        link = report['processes'][-1]
        successful_receipt(link)
        need(link['name'] == 'link' and expected_native == dict(bytes=link['stdout_bytes'], sha256=link['stdout_sha256']),
             'entire final linker output attribution')
        bind(root / 'link.request.bin', dict(bytes=link['input_bytes'], sha256=link['input_sha256']))
        bind(root / 'link.stderr', EMPTY)
        for key, filename in (('compiler', 'stack-module-compiler'), ('linker', 'stack-linker-session')):
            bind(root / 'toolchain' / filename, request['tool_pins'][key])
        inventory = {}
        for path in sorted(root.rglob('*')):
            need(not path.is_symlink(), 'no indirect cold product')
            if path.is_file() and path.name != 'build.json':
                inventory[path.relative_to(root).as_posix()] = dict(mode=stat.S_IMODE(path.lstat().st_mode),
                                                                  **pin(bind(path)))
        recorded = data(capacity / (label + '-products.json'), declared['products'])
        need(inventory == recorded and set(inventory) == expected_files and len(inventory) == expected_products,
             'all and only complete native products with original modes')
        for path, expected in report['inputs'].items():
            bind(path, expected)
        inventories[label] = inventory
        all_builds[label] = dict(root=str(root), report=pin(bind(root / 'build.json')),
            source=source, native=expected_native, units=len(report['units']), product_count=len(inventory),
            products=inventory, stage_reexecuted_by_this_admission=False)
    need(inventories['native-first'] == inventories['native-second'],
         'both original dense cold builds have91 identical complete products and modes')
    need([row['phase'] for row in whole['processes']] ==
         ['compose', 'partition-base', 'native-first', 'native-second', 'partition-capacity', 'capacity-native'],
         'all six source/cold/capacity stages')
    for row in whole['processes']:
        origin = base if row['phase'] in ('native-first', 'native-second') else capacity
        stage(origin, row, True)

    def outer_terminal(name, code):
        record = data(HERE / name)
        terminal = record['authoritative_terminal']
        need(terminal['exit_code'] == code and terminal['state'] == ('succeeded' if code == 0 else 'failed')
             and terminal['output_complete'] is True and terminal['output_durable'] is True
             and record['both_streams_complete_EOF'] is True, 'authoritative preserved outer terminal')
        for channel in ('stdout', 'stderr'):
            need(pin(record['complete_' + channel].encode()) == record[channel + '_pin']
                 and terminal['log_bytes'][channel]['seen'] == terminal['log_bytes'][channel]['stored']
                 == record[channel + '_pin']['bytes'] and not terminal['log_truncated'][channel]
                 and terminal['log_synced'][channel] is True, 'complete outer original stream')
        return record['job_id']

    current_job = outer_terminal('evidence/capacity-v3-complete-terminal.json', 0)
    preserved_failures = []
    for name, root_text in profile['failure_roots'].items():
        root = Path(root_text)
        failed = data(root / 'report.json')
        failed_build = data(root / 'capacity-native/build.json')
        need(failed['status'] == failed_build['status'] == 'FAIL'
             and failed_build['error'] == 'native tool refused: r132cap_26'
             and failed_build['processes'][-1]['exit_code'] == 2
             and failed_build['processes'][-1]['stdout_EOF'] is True
             and failed_build['processes'][-1]['stderr_EOF'] is True,
             'original capacity failure is retained as failure')
        failing = failed['processes'][-1]
        need(failing['phase'] == 'capacity-native', 'exact failed capacity stage')
        stage(root, failing, False)
        receipt = failed_build['processes'][-1]
        bind(root / 'capacity-native/r132cap_26.hepta',
             dict(bytes=receipt['input_bytes'], sha256=receipt['input_sha256']))
        bind(root / 'capacity-native/r132cap_26.stderr', EMPTY)
        job = outer_terminal('evidence/' + name + '-complete-terminal.json', 1)
        preserved_failures.append(dict(root=str(root), job_id=job, status='FAIL',
            report=pin(bind(root / 'report.json')), failed_build=pin(bind(root / 'capacity-native/build.json'))))

    diagnostic_root = Path(profile['diagnostic_root'])
    diagnostic = data(diagnostic_root / 'report.json')
    need(diagnostic['status'] == 'COMPLETE_ACTUAL_DIAGNOSTIC' and len(diagnostic['cases']) == 13
         and diagnostic['numerical_qualification'] is False, 'separate complete original diagnostic')
    for row in diagnostic['cases']:
        folder = diagnostic_root / row['label']
        need(data(folder / 'terminal.json') == row, 'entire diagnostic receipt')
        raw = bind(folder / 'unit.hepta', row['input'])
        obj = bind(folder / 'object.o', row['output'])
        bind(folder / 'stderr.bin', row['stderr'])
        need(raw.count(b' = ') == row['instructions'] and row['pid'] > 0 and row['started'] is True
             and row['stdout_EOF'] is True and row['stderr_EOF'] is True and row['timed_out'] is False,
             'actual diagnostic inputs and complete process')
        need(row['valid_relocatable_ELF'] == bool(len(obj) >= 64 and obj[:4] == b'\x7fELF'
             and struct.unpack_from('<H', obj, 16)[0] == 1), 'actual diagnostic object format')
    diagnostic_job = outer_terminal('evidence/diagnostic-complete-terminal.json', 0)
    for path, expected in ledger.items():
        need(pin(read(path)) == expected, 'all complete admission inputs unchanged')
    return dict(schema='heptatorch.dense3324.independent-admission.r132.v1',
        status='PASS_COMPLETE_DENSE_COLD_AND_CAPACITY_ADMISSION_ONLY',
        source=source_pin, native=native_pin, owners=profile['owners'],
        units_per_build=28, products_per_build=91, cold_builds_repeated=False,
        actual_native_application_executed=False, numerical_qualification_transferred=False,
        source_parent_admission=profile['original_admission'], original_owner_and_builder_contract_retained=True,
        complete_partition_inverse=True, all_non_partition_source_unchanged=True,
        current_capacity_outer_job=current_job, original_production_executions_reused_without_rerun=True,
        variants=variant_results, builds=all_builds, preserved_failures=preserved_failures,
        diagnostic=dict(job_id=diagnostic_job, cases=13, precise_function_limit_inferred=False),
        inputs=ledger, all_inputs_unchanged=True, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--paired', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = admit(args.paired)
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as output:
        output.write(raw)
    print(json.dumps(dict(status=result['status'], source=result['source'], native=result['native'],
        units=28, products=91, capacity_units=30, capacity_products=97, bound_inputs=len(result['inputs']),
        preserved_failed_scopes=len(result['preserved_failures']), report=pin(raw))), flush=True)


if __name__ == '__main__':
    main()
