#!/usr/bin/env python3
"""Restore and independently verify complete cold records as ordinary files."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import zlib

GZIP = (385637, '9fea3125a9d255c2bcb773a4b9a8e9e078260175ce70c2521ffdaea615940e92')
RAW = (2999054, 'f6a4235ea87510afd46b03d7f23b6b20bb539a7f6c7ab9d55b1a9f748cfffb92')
SOURCE = {'bytes': 11900931, 'sha256': '3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc'}
NATIVE = {'bytes': 13471744, 'sha256': 'aaef031057e1660626c829c3396ee02d53455e0e196f8c207b3f52e02bd896b2'}
LIMITS = {'schema': 'heptatorch.f32-triple3410.paired-resource.v1', 'startup_disk_bytes': 8589934592,
          'disk_reserve_bytes': 2147483648, 'startup_memory_bytes': 3221225472,
          'memory_reserve_bytes': 2147483648, 'group_output_cap_bytes': 4294967296,
          'stop_before_group_bytes': 3758096384, 'sample_interval_seconds': 2, 'timeout_seconds': 3600}
BAD = ('timed_out', 'execution_error', 'forced_cleanup', 'cleanup_errors',
       'terminated_process_groups', 'running_descendants_after_cleanup')

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, 'duplicate JSON key')
        result[key] = value
    return result

def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def terminal(value):
    need(value['started'] and value['exit_code'] == 0 and value['stdout_EOF'] and value['stderr_EOF']
         and value['stderr_bytes'] == 0 and not any(value.get(key) for key in BAD), 'complete terminal')

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    need(__debug__, 'assertions enabled')
    archive = a.archive.read_bytes()
    need(pin(archive) == dict(zip(('bytes', 'sha256'), GZIP)), 'whole compressed identity')
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(archive, RAW[0] + 1) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         'complete one-member gzip CRC and EOF')
    need(pin(raw) == dict(zip(('bytes', 'sha256'), RAW)), 'whole decoded identity')
    packet = decode(raw)
    need(packet['schema'] == 'heptatorch.complete-common3700-adam-order-cold-records.v1', 'packet schema')
    rows = packet['files']
    need(len(rows) == 28, 'all28 originals')
    files = {}
    for row in rows:
        name = row['path']
        path = PurePosixPath(name)
        need(not path.is_absolute() and '..' not in path.parts and path.as_posix() == name
             and name not in files and row['mode'] == 0o644, 'safe unique original path and mode')
        body = row['content'].encode()
        need(pin(body) == {key: row[key] for key in ('bytes', 'sha256')}, 'whole original ' + name)
        files[name] = body
    obj = lambda name: decode(files[name])
    outer, pair = obj('report.json'), obj('build/report.json')
    source, physical = obj('build/source/source-admission.json'), obj('build/complete-source-admission.json')
    need(outer['status'] == 'PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY'
         and pair['status'] == 'PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY', 'whole production status')
    need(outer['source'] == pair['source'] == source['source'] == physical['source'] == SOURCE
         and pair['native'] == outer['native'] == NATIVE, 'actual source and image joins')
    need(outer['paired_report'] == pin(files['build/report.json'])
         and pair['complete_source_admission'] == pin(files['build/complete-source-admission.json'])
         and physical['source_proof'] == pin(files['build/source/source-admission.json'])
         and outer['resource_report'] == pin(files['control/resource-report.json']), 'every whole report identity')
    need(pair['functions'] == 3700 and pair['units'] == 32 and pair['complete_products_identical']
         and pair['inputs_unchanged'] and pair['native_limits_unchanged'] and pair['whole_3700_runtime_built']
         and not pair['HIA_native_executed'] and not pair['combined_public_APIs_qualified'], 'build-only scope')
    need(source['status'] == 'PASS_COMPLETE_CORE3700_ADAM_ORDER_SOURCE_ONLY'
         and set(source['changed_functions']) == {'owned_adam_element', 'owned_amsgrad_element4'}
         and source['added_functions'] == [] and source['unchanged_parent_functions'] == 3698
         and source['all_inputs_unchanged'] and source['all_frozen_source_modes_0644']
         and source['all_original_common3700_producers_and_controls_executed']
         and source['all17_original_ancestor_gates_reexecuted']
         and len(source['all_seventeen_direct_whole_source_inverses']) == 17
         and source['all_L1_MSE_ND_cumsum_bodies_unchanged'], 'complete source chain')
    cap = source['complete_original_partition_report']['partition_capacity']
    need(cap['global_patch_capacity'] == 32768 and cap['external_call_sites'] == 32357
         and cap['units'] == 32 and cap['all_complete_function_bodies_unchanged']
         and cap['all_original_unit_limits_preserved'], 'original source capacity')
    need(physical['status'] == 'PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN'
         and physical['all_full_inputs_reread'] and physical['all_package_directories_closed']
         and physical['all_frozen_source_modes_0644'] and physical['original3675_builder_gate_still_required']
         and len(physical['all_seventeen_physical_source_inverses']) == 17
         and physical['source_population_counts'] == {'focused': 5, 'common_native': 16,
              'basis_native': 364, 'Adam': 12, 'MSE': 25, 'patch': 9}, 'complete physical gate')
    need(len(pair['inputs']) == 584 and len(physical['physical_inputs']) == 564, 'complete actual input populations')
    need(files['build/native-first-products.json'] == files['build/native-second-products.json'], 'whole product tables equal')
    products = obj('build/native-first-products.json')
    need(len(products) == 103, 'every103 product records')
    for side in ('native-first', 'native-second'):
        build = obj('build/' + side + '/build.json')
        need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['units_planned'] == 32
             and len(build['units']) == 32 and len(build['processes']) == 33 and not build['objects_reused']
             and build['complete_core_bodies_matched'] and build['all_inputs_unchanged']
             and build['link_exit'] == 0 and not build['result_executable_executed']
             and not build['torch_executed'] and not build['runtime_qualified'], 'complete fresh build')
        need(build['source_sha256'] == SOURCE['sha256'] and build['native_sha256'] == NATIVE['sha256']
             and build['native_bytes'] == NATIVE['bytes']
             and pair['builds'][side]['report'] == pin(files['build/' + side + '/build.json']), 'whole build joins')
        for key, value in {'image_bytes': 16777216, 'link_bytes': 33554432, 'objects': 64,
                           'instructions': 8192, 'functions': 256, 'parameters': 16, 'stack_bytes': 8388608}.items():
            need(build['limits'][key] == value, 'unchanged limit ' + key)
        for process in build['processes']:
            terminal(process)
    phases = ('source', 'partition', 'native-first', 'native-second')
    need(len(pair['processes']) == 4, 'all four phases')
    for name, row in zip(phases, pair['processes'], strict=True):
        base = 'build/processes/' + name + '/'
        process = obj(base + 'terminal.json')
        terminal(process)
        need(row['phase'] == name and row['terminal'] == process
             and obj(base + 'request.json')['timeout_seconds'] == 1200, 'whole original phase and budget')
        for channel in ('stdout', 'stderr'):
            need(pin(files[base + 'runner.' + channel]) == {'bytes': process[channel + '_bytes'],
                 'sha256': process[channel + '_sha256']}, 'whole original phase stream')
    terminal(outer['process'])
    need(outer['process'] == obj('control/terminal.json'), 'whole resource process')
    for channel in ('stdout', 'stderr'):
        need(pin(files['control/runner.' + channel]) == {'bytes': outer['process'][channel + '_bytes'],
             'sha256': outer['process'][channel + '_sha256']}, 'whole resource stream')
    resource = obj('control/resource-report.json')
    need(resource['profile'] == LIMITS and resource['sample_count'] == outer['sample_count'] == 219
         and resource['actual_process_resource_violation'] is None and resource['final_resource_violation'] is None
         and resource['minima']['disk_free_bytes'] >= LIMITS['disk_reserve_bytes']
         and resource['minima']['memory_available_bytes'] >= LIMITS['memory_reserve_bytes']
         and max(resource['peaks']['group_logical_bytes'], resource['peaks']['group_allocated_bytes'])
             < LIMITS['stop_before_group_bytes'], 'all original resource conditions')
    a.output.mkdir(parents=True, exist_ok=False)
    for name, body in files.items():
        path = a.output / 'original' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(body)
        path.chmod(0o644)
        need(path.read_bytes() == body and (path.stat().st_mode & 0o777) == 0o644, 'complete local reread')
    result = {'schema': 'heptatorch.common3700-adam-order.complete-cold-primary-readback.v1',
              'status': 'PASS_ALL28_COMPLETE_RECORDS_AND_ORIGINAL_CONDITIONS', 'archive': pin(archive),
              'raw': pin(raw), 'files': [{key: row[key] for key in ('path', 'bytes', 'sha256', 'mode')} for row in rows],
              'source': SOURCE, 'native': NATIVE, 'units': 32, 'products_per_build': 103,
              'compiler_link_processes': 66, 'resource_samples': 219, 'pair_input_count': 584,
              'physical_input_count': 564, 'all_record_bytes_and_modes_reread': True,
              'actual_H_products_rehash': 'Original73ef collector verified every product; local archive contains whole product tables, not individual object bytes.',
              'new_native_or_Torch_execution': False, 'new_numeric_qualification': False, 'original14_and_full35': 'OPEN'}
    (a.output / 'recovery-report.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: result[key] for key in ('status', 'units', 'products_per_build', 'compiler_link_processes', 'resource_samples')}, sort_keys=True))

if __name__ == '__main__':
    main()
