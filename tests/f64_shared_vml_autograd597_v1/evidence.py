"""Read all AD597 actual observations and all three complete private processes."""
import json
from pathlib import Path
import struct

import binding

def recorded_inputs(value, inputs):
    for path, pin in value['inputs'].items():
        inputs.bind(path, pin['sha256'])
        binding.need(inputs.records[str(Path(path).absolute())] == pin, 'entire original input identity')

def process(root, label, inputs):
    directory = root / 'processes' / label
    row = json.loads(inputs.bind(directory / 'process.json'))
    request = json.loads(inputs.bind(directory / 'request.json'))
    binding.need(row == json.loads(inputs.bind(directory / 'runner.json'))
        and row['argv'] == request['argv'], 'complete same actual process and argument vector')
    for channel in ('stdout', 'stderr'):
        raw = inputs.bind(directory / ('runner.' + channel), row[channel + '_sha256'])
        binding.need(len(raw) == row[channel + '_bytes'], 'entire actual process stream')
    binding.need(row['started'] is True and row['exit_code'] == 0 and row['stdout_EOF'] is True
        and row['stderr_EOF'] is True and row['stderr_bytes'] == 0 and not row['forced_cleanup']
        and not row.get('timed_out') and not row.get('execution_error') and not row.get('error')
        and not row['cleanup_errors'] and not row['running_descendants_after_cleanup']
        and not row['terminated_process_groups'], 'complete clean actual reference process')
    return row, request

def read_reference(bundle, context, inputs):
    bundle = Path(bundle).resolve(strict=True)
    repository, source = context['repository'], context['reference_source']
    outer = json.loads(inputs.bind(bundle / 'report.json'))
    binding.need(outer['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_F64_AD597_REFERENCE'
        and outer['Torch_executed'] is True and outer['native_executed'] is False
        and outer['private_before_after_equal'] is True and outer['all_inputs_unchanged'] is True
        and Path(outer['repository']).resolve() == repository, 'whole actual reference suite')
    recorded_inputs(outer, inputs)
    root = bundle / 'reference'
    inventory = binding.census(root, inputs)
    binding.need(inventory == outer['reference_inventory'], 'entire original reference file and mode inventory')
    raw = inputs.bind(root / 'report.json', outer['reference_report']['sha256'])
    report_identity = binding.identity(raw)
    binding.need(report_identity == outer['reference_report'], 'complete actual reference report')
    report = json.loads(raw)
    binding.need(report['schema'] == 'heptatorch.f64-unary-autograd.actual-reference.v1'
        and report['status'] == 'OBSERVED_COMPLETE_FIXED_TORCH_F64_AD597'
        and report['cases'] == len(report['rows']) == 597 and not report['failures']
        and report['Torch_executed'] is True and report['native_executed'] is False
        and report['host_expected_values_computed'] is False and report['all_inputs_unchanged'] is True
        and report['rng_unchanged'] is True and report['cpu_capability'] == 'AVX2' and report['torch_threads'] == 1,
        'all fixed fresh actual Torch observations')
    provenance = report['oracle_provenance']
    binding.need(provenance['status'] == 'PASS' and len(provenance['checks']) == 11
        and all(v is True for v in provenance['checks'].values()), 'eleven original actual oracle checks')
    recorded_inputs(report, inputs)
    private = [json.loads(inputs.bind(bundle / ('private-' + phase + '.json'))) for phase in ('before', 'after')]
    binding.need(private[0] == private[1] == outer['private_environment'] and private[0]['wheel_members'] == 12567
        and private[0]['installation_files'] == 17482
        and private[0]['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
        and private[0]['complete_wheel_member_bytes_and_modes_verified'] is True,
        'entire original wheel/private environment before and after')
    prefix = Path(outer['private_prefix']).resolve(strict=True)
    python = prefix / 'bin/python3.12'
    records = {}
    for label in ('private-before', 'reference', 'private-after'):
        row, request = process(bundle, label, inputs)
        binding.need(request['cwd'] == str(repository) and row['argv'][:3] == [str(python), '-I', '-B'],
                     'same actual isolated private interpreter for every stage')
        if label == 'reference':
            wanted = [str(python), '-I', '-B', str(source / 'reference.py'), '--repository', str(repository),
                '--private-prefix', str(prefix), '--observer-source', str(context['observer_source']), '--output', str(root)]
            binding.need(row['argv'] == wanted == report['actual_process']['argv']
                and row['pid'] == report['actual_process']['pid'], 'exact actually executed collector and PID')
        else:
            wanted = [str(python), '-I', '-B', str(repository / 'tests/rankn_float_copysign_v1/reference_environment.py'),
                '--prefix', str(prefix), '--wheel', str(prefix / 'pytorch-reference-wheel.whl'),
                '--copied-manifest', outer['copied_manifest'], '--output', str(bundle / (label + '.json'))]
            binding.need(row['argv'] == wanted, 'complete original private custodian argv')
        records[label] = row
    binding.need(outer['stages'] == [dict(stage=label, receipt=records[label]) for label in ('private-before', 'reference', 'private-after')],
                 'whole original private process census')
    binding.need(report['actual_process']['python'] == dict(path=str(python), **binding.identity(inputs.bind(python))),
                 'same actual interpreter entire bytes')
    fixed, population = context['fixed'], context['population']
    binding.need(inputs.bind(bundle / 'population.json.gz') == inputs.bind(source / 'population.json.gz')
        and report['population'] == outer['population'] == population.summary(fixed), 'complete frozen population identity')
    blob_names = set()
    def blob(pin):
        binding.need(set(pin) == {'path', 'bytes', 'sha256'} and pin['path'] == 'blobs/' + pin['sha256'] + '.bin',
                     'canonical whole actual observation blob')
        data = inputs.bind(root / pin['path'], pin['sha256'])
        binding.need(len(data) == pin['bytes'], 'entire actual blob')
        blob_names.add(pin['path'])
        return data
    def tensor(value):
        binding.need(value['dtype'] == 'torch.float64' and value['element_size'] == 8,
                     'actual binary64 tensor observation')
        logical, storage = blob(value['logical']), blob(value['storage'])
        binding.need(len(logical) == value['numel'] * 8 and len(storage) == value['storage_bytes'],
                     'entire logical and physical observation extents')
    for index, (spec, row) in enumerate(zip(fixed['cases'], report['rows'])):
        binding.need(row == json.loads(inputs.bind(root / ('case-%04d.json' % index))) and row['spec'] == spec
            and row['index'] == index and all(row[k] is True for k in ('accepted', 'complete_source_tensor_unchanged',
                'all_old_nonleaf_gradients_unchanged', 'gradients_survive_all_graph_handles_dropped')),
            'every complete frozen input and actual forward/backward observation')
        literal = struct.pack('<%dQ' % len(spec['logical_words']), *spec['logical_words'])
        binding.need(blob(row['input']['logical']) == literal == blob(row['input']['storage']), 'whole literal contiguous AD leaf')
        tensor(row['input'])
        binding.need(len(row['forwards']) == len(spec['operations']) and len(row['steps']) == 3,
                     'complete forward and repeated backward census')
        for value in row['forwards']:
            tensor(value)
        for step_index, step in enumerate(row['steps']):
            binding.need(step['index'] == step_index and len(step['gradients']) == len(spec['operations']) + 1
                and len(step['same_previous_gradient_tensor']) == len(step['gradients'])
                and all(value is True for value in step['previous_nonleaf_gradients_unchanged']), 'complete actual gradient census')
            seed = struct.pack('<%dQ' % len(spec['logical_words']), *spec['gradient_seeds'][step_index])
            binding.need(blob(step['seed']['logical']) == seed == blob(step['seed']['storage']), 'exact independent literal seed')
            tensor(step['seed'])
            for value in step['gradients']:
                tensor(value)
        binding.need(row['freed_backward_error']['type'] == 'RuntimeError' and row['freed_backward_error']['message'],
                     'actually observed freed graph error')
        binding.need(row['held_after_clear'] == row['held_after_drop']
            and len(row['held_after_clear']) == 1 + 3 * len(spec['operations']), 'every distinct held actual gradient survives graph release')
        for label in ('held_after_clear', 'held_after_drop'):
            for item in row[label]:
                binding.need(0 <= item['node_index'] <= len(spec['operations']), 'original gradient owner index')
                tensor(item['tensor'])
    wanted = {'report.json', 'maps-before.txt', 'maps-after.txt', 'rng-before.bin', 'rng-after.bin'}
    wanted |= {'case-%04d.json' % i for i in range(597)} | blob_names
    binding.need(set(inventory) == wanted, 'all and only complete actual reference files')
    binding.need(inputs.bind(root / 'rng-before.bin') == inputs.bind(root / 'rng-after.bin'), 'whole actual Generator unchanged')
    binding.need(binding.census(root, inputs) == inventory, 'every actual reference file unchanged')
    return dict(report=report, blob=blob, report_identity=report_identity, root=root, suite=outer,
                complete_reference_inventory=inventory, original_processes=records)
