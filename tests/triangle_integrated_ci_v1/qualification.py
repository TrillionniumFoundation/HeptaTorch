#!/usr/bin/env python3
"""Bind complete original gates and new AD records to one exact common2322 CI."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = 'c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e'
NATIVE = 'e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d'
POPULATION = '0e0f7cc4338b05ab54782e4efcbcea69c72af4161f7d9cb2d85993b72d88da38'

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def identity(path):
    path = Path(path); before = path.stat(); h = hashlib.sha256(); size = 0
    with path.open('rb') as f:
        while block := f.read(1048576):
            h.update(block); size += len(block)
    after = path.stat()
    need(size == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'complete input stable during read: ' + str(path))
    return dict(bytes=size, sha256=h.hexdigest())

def fields(report, expected, label):
    for key, value in expected.items():
        need(report.get(key) == value, label + ': ' + key)

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

class Reader:
    def __init__(self, repository, application, evidence):
        self.repository = Path(repository).resolve(strict=True)
        self.application = Path(application).resolve(strict=True)
        self.evidence = Path(evidence).resolve(strict=True)
        self.inputs = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        actual = self.inputs.get(str(path)) or identity(path)
        if expected is not None:
            need(all(actual[key] == expected[key] for key in ('bytes', 'sha256')),
                 'complete bound original bytes: ' + str(path))
        self.inputs[str(path)] = actual
        return actual

    def read(self, path):
        self.bind(path)
        return json.loads(Path(path).read_bytes())

    def exact_inventory(self, directory, expected):
        directory = Path(directory).resolve(strict=True)
        names = set()
        for item in directory.rglob('*'):
            need(not item.is_symlink(), 'ordinary original evidence entries')
            if item.is_file():
                names.add(item.relative_to(directory).as_posix())
        need(names == set(expected), 'complete original file census: ' + str(directory))
        for relative, record in expected.items():
            path = (directory / relative).resolve(strict=True)
            need(path.is_relative_to(directory), 'bounded complete original input')
            self.bind(path, record)
        return dict(files=len(expected), bytes=sum(row['bytes'] for row in expected.values()))

    def list_inventory(self, native_label, replay_label):
        replay = self.read(self.evidence / replay_label / 'report.json')
        path = self.evidence / replay_label / 'input-inventory.json'
        rows = self.read(path)
        need(self.bind(path)['sha256'] == replay['input_inventory_sha256']
             and len(rows) == replay['complete_files_read'], 'exact retained pure-reader census')
        mapping = {row['path']: row for row in rows}
        need(len(mapping) == len(rows), 'unique complete original paths')
        return self.exact_inventory(self.evidence / native_label, mapping)

    def image(self, build, after):
        fields(build, dict(functions=2322, source_sha256=SOURCE, native_sha256=NATIVE,
                           source_inverse_regenerated=True), 'exact same AD image')
        self.bind(self.application / 'report.json', build['paired_build_report'])
        need(build['complete_build_recheck'] == after,
             'complete AD build proof equals the final original paired-build reader')
        need(build['counts'] == after['counts'] and build['complete_files_rechecked'] == after['complete_files_rechecked'],
             'all complete AD build files and native process/product counts')

    def sources(self, report, directory):
        for relative, expected_sha in report['sources'].items():
            source = (self.repository / relative).resolve(strict=True)
            need(source.is_relative_to(self.repository), 'bounded original producer')
            actual = self.bind(source)
            need(actual['sha256'] == expected_sha, 'entire frozen original AD producer')
            self.bind(directory / 'producer' / relative, actual)

    def autograd(self):
        after = self.read(self.evidence / 'build-after.json')
        fields(after, dict(status='PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK',
                           native_sha256=NATIVE, source_sha256=SOURCE,
                           source_inverse_regenerated=True, original_reports_modified=False),
               'complete same-image source and build proof')
        derive = module(self.repository / 'tests/triangle_integrated_autograd_v1/derive.py',
                        'joint_ci_frozen_complete_ad_derivations')
        derivations = {name: derive.derive(name)[1] for name in ('native.py', 'replay.py', 'resources.py', 'negative.py')}
        directory = self.evidence / 'autograd-native'
        actual = self.read(directory / 'report.json')
        replay = self.read(self.evidence / 'autograd-replay/report.json')
        reference = self.read(self.evidence / 'autograd-reference-read.json')
        counts = dict(cases=906, population_sha256=POPULATION, backward_successes=3624,
                      frames=29540, owner_observations=15448, rollback_frames=924)
        fields(actual, dict(status='PASS_NATIVE_TRIANGLE_INTEGRATED_AUTOGRAD_ACTUAL_DIFFERENTIAL',
            native_executed=True, actual_torch_comparison=True, torch_executed_by_this_process=False,
            planned_cases=906, controls=dict(protocol_refusals=8,
            unsupported_dtype_or_rank_refusals=9, successful_prefix_rollbacks=1), **counts),
            'all original AD906 native cases and controls')
        replay_counts = {key: value for key, value in counts.items() if key != 'population_sha256'}
        fields(replay, dict(status='PASS_COMPLETE_TRIANGLE_INTEGRATED_AUTOGRAD_ACTUAL_DIFFERENTIAL_READBACK',
            native_executed_by_reader=False, torch_executed_by_reader=False,
            actual_torch_comparison=True, original_evidence_modified=False,
            complete_owner_bytes_read=10798522752, **replay_counts), 'complete AD906 raw replay')
        need(actual['reference'] == replay['reference'] == reference,
             'native and raw AD replay used the entire same fresh actual reference')
        fields(reference, dict(status='PASS_COMPLETE_ACTUAL_TORCH_TRIANGLE_AUTOGRAD_REFERENCE_READBACK',
            cases=906, population_sha256=POPULATION,
            counts=dict(success=906, error=0, backward_success=3624, backward_error=0)),
            'all literal actual AD observations')
        self.bind(self.evidence / 'autograd-reference/report.json', reference['reference_report'])
        self.bind(self.evidence / 'autograd-reference/cases.jsonl.gz', reference['observations'])
        self.image(actual['build'], after)
        need(actual['post_execution_build'] == actual['build'] == replay['build'],
             'complete common build unchanged throughout all AD execution and replay')
        need(actual['source_derivation'] == derivations['native.py']
             and replay['source_derivation'] == derivations['replay.py'],
             'all complete original AD numerical and raw predicates recovered by inverse')
        self.sources(actual, directory)
        self.bind(directory / 'report.json', replay['original_report'])
        inventory = self.exact_inventory(directory, replay['original_inventory'])
        need(inventory == dict(files=replay['complete_original_files'], bytes=replay['complete_original_bytes']),
             'all retained original AD bytes match the complete raw-reader inventory')
        resource_dir = self.evidence / 'autograd-resource-native'
        resource = self.read(resource_dir / 'report.json')
        resource_replay = self.read(self.evidence / 'autograd-resource-replay/report.json')
        resource_counts = dict(forward_oom=12, backward_oom=18, forward_prefix_rollbacks=6,
            gradient_prefix_rollbacks=6, same_process_recoveries=6, stale_refusals=6,
            larger_budget_forward_successes=12, larger_budget_backward_successes=12)
        fields(resource, dict(status='PASS_NATIVE_TRIANGLE_INTEGRATED_AUTOGRAD_ALLOCATION_RECOVERY',
            native_executed=True, torch_executed=False, cases=12, counts=resource_counts,
            frames=348, owner_observations=132, rollback_frames=36,
            actual_low_address_limit=20971520, actual_higher_address_limit=134217728,
            population_sha256='ef2f1ecb72e35b2c7b820d866b19a6c8e3234e1af95c60fe135e3e99f22ddd02'),
            'all original AD allocation limits, real failures and recovery sessions')
        fields(resource_replay, dict(status='PASS_COMPLETE_TRIANGLE_INTEGRATED_AUTOGRAD_RESOURCE_REPLAY',
            native_executed=False, torch_executed=False, cases=12, counts=resource_counts,
            complete_owner_bytes_read=350220864), 'all original AD resource observations replayed')
        need(resource['build'] == resource_replay['build'] == actual['build']
             and resource['source_derivation'] == resource_replay['source_derivation'] == derivations['resources.py'],
             'same exact common image and unchanged complete resource predicates')
        self.sources(resource, resource_dir)
        self.bind(resource_dir / 'report.json', resource_replay['original_report'])
        resource_inventory = self.exact_inventory(resource_dir, resource_replay['original_inventory'])
        need(resource_inventory == dict(files=resource_replay['complete_original_files'],
             bytes=resource_replay['complete_original_bytes']), 'whole original resource census and bytes')
        control_dir = self.evidence / 'autograd-integrity-control'
        control = self.read(control_dir / 'report.json')
        fields(control, dict(status='PASS_CHANGED_GRADIENT_REJECTED', changed_file='cases.jsonl',
            reader_exit_code=1, original_evidence_unchanged=True, other_private_files_unchanged=True,
            native_executed=False, torch_executed=False), 'original saved-gradient corruption control')
        need(control['source_derivation'] == derivations['negative.py']
             and control['original_inventory'] == replay['original_inventory']
             and control['complete_original_files'] == inventory['files']
             and control['unchanged_private_files'] == inventory['files'] - 1,
             'the unchanged original corruption controller protected this entire AD run')
        self.bind(directory / 'cases.jsonl', control['changed_file_before'])
        changed = dict(control['original_inventory']); changed['cases.jsonl'] = control['changed_file_after']
        need(changed['cases.jsonl'] != control['changed_file_before'], 'one actual saved-gradient claim was changed')
        self.exact_inventory(control_dir / 'changed-evidence', changed)
        for name in ('stdout', 'stderr'):
            self.bind(control_dir / ('reader.' + name + '.bin'), control[name])
        reason = 'all raw-owner, graph, gradient and numerical observations replay exactly'
        need(control['expected_stderr_fragment'] == reason
             and reason.encode() in (control_dir / 'reader.stderr.bin').read_bytes(),
             'the pure reader rejected the intended changed-gradient comparison')
        argv = control['reader_argv']
        need(argv[1:4] == ['-I', '-S', '-B']
             and Path(argv[4]).resolve() == self.repository / 'tests/triangle_integrated_autograd_v1/replay.py',
             'the complete original derived pure reader was the executed control')
        for option, expected in (('--native', control_dir / 'changed-evidence'),
            ('--runtime', self.application / 'native-first/heptatorch'),
            ('--build-report', self.application / 'report.json'),
            ('--reference', self.evidence / 'autograd-reference')):
            need(argv.count(option) == 1 and Path(argv[argv.index(option) + 1]).resolve() == expected.resolve(),
                 'exact corruption control input: ' + option)
        return dict(**counts, native_status=actual['status'], replay_status=replay['status'],
            complete_owner_bytes_read=replay['complete_owner_bytes_read'], complete_original_files=inventory['files'],
            resources=dict(cases=12, counts=resource_counts, complete_owner_bytes_read=350220864,
                           native_status=resource['status'], replay_status=resource_replay['status']),
            saved_gradient_corruption_control=control['status'])

    def parents(self):
        legacy = self.read(self.evidence / 'legacy-qualification.json')
        indices = self.read(self.evidence / 'indices-qualification.json')
        fields(legacy, dict(status='PASS_INTEGRATED_IMAGE_COMPLETE_TRIANGLE_RESOURCE_SGD120_CAPTURED96_BINDINGS',
            functions=2322, native_sha256=NATIVE, source_sha256=SOURCE, all_bound_inputs_unchanged=True,
            subprocesses_started=0, native_executed_by_this_reader=False, torch_executed_by_this_reader=False),
            'complete original2305 inherited populations on the new exact image')
        need(legacy['source_derivation']['complete_original_inverse']
             and legacy['source_derivation']['original_numeric_owner_exception_predicates_unchanged'],
             'all original legacy comparisons preserved without population or numeric edits')
        fields(indices, dict(status='PASS_COMPLETE_PRIVATE_TRIANGLE_INDICES_NATIVE_REPLAY_AND_AD_REFERENCE',
            all_complete_inputs_unchanged=True, original_reports_modified=False,
            actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False),
            'all original indices population, resources and fresh reference custody')
        fields(indices['build'], dict(functions=2322, source_sha256=SOURCE, native_sha256=NATIVE, units_planned=42),
               'indices and inherited gates use the identical complete native image')
        for path, expected in legacy['complete_input_reports_and_sources'].items():
            self.bind(path, expected)
        for path, expected in indices['inputs'].items():
            self.bind(path, expected)
        self.bind(HERE / 'legacy_ci.py', legacy['producer'])
        for label, replay_label in (('triangle-native', 'triangle-replay'), ('resource-native', 'resource-replay')):
            self.list_inventory(label, replay_label)
        after = self.read(self.evidence / 'build-after.json')
        need(after['parent_mode'] == 'reconstructed_and_cold_built_2305'
             and after['counts'] == dict(native_products=266, native_processes=86, coordinator_processes=5),
             'default complete historical rebuild and both independent current cold products')
        return legacy, indices

    def private(self, legacy, indices):
        before = self.read(self.evidence / 'private-environment-before.json')
        after = self.read(self.evidence / 'private-environment-after.json')
        need(before == after, 'complete private interpreter unchanged across all six actual populations')
        dependencies = self.read(self.evidence / 'private-dependencies-after.json')
        need(dependencies == self.read(self.evidence / 'private-dependencies-before.json'),
             'all actual private imports and dependency bytes unchanged')
        manifest = self.read(self.evidence / 'private-copy-manifest.json')
        expected_python = manifest['bin/python3.12']
        self.bind(Path(after['python']), expected_python)
        labels = ('triangle-reference', 'sgd120-reference', 'captured96-reference',
                  'indices-reference', 'autograd-reference', 'owned-reference')
        processes = []
        for label in labels:
            reference = self.read(self.evidence / label / 'report.json'); process = reference['process']
            need(process['executable'] == after['python'] == dependencies['python']
                 and process['prefix'] == after['prefix'] == dependencies['prefix'],
                 'every actual population used the same complete private interpreter')
            need(Path(process['executable']).relative_to(process['prefix']).as_posix() == 'bin/python3.12'
                 and process['argv'][0] == process['executable'],
                 'every actual collector selected the admitted whole private Python')
            if 'python' in process:
                need(all(process['python'][key] == expected_python[key] for key in ('bytes', 'sha256')),
                     'the collector recorded the same complete copied private interpreter bytes')
            processes.append(dict(label=label, cases=reference['cases'], process=process,
                                  collector_embedded_python_byte_identity=('python' in process),
                                  report=self.bind(self.evidence / label / 'report.json')))
        need(len(legacy['gates']['private_environment']['reference_processes']) == 3
             and len(indices['private_reference']['references']) == 2, 'all five complete parent custody checks')
        owned = self.read(self.evidence / 'owned-reference-custody.json')
        fields(owned, dict(status='PASS_COMPLETE_PRIVATE_ACTUAL_TRAINING48_REFERENCE',
            cases=48, all_complete_inputs_unchanged=True, original_reports_modified=False,
            counts=dict(success=48, error=0, backward_success=192, backward_error=0),
            training=dict(optimizer_calls=432, parameter_updates=192, none_gradient_steps=240)),
            'the complete original training48 private-reference custody reader')
        need(owned['reference'] == self.read(self.evidence / 'owned-reference-read.json'),
             'training48 custody used the exact complete native-compared reference')
        for path, expected in owned['inputs'].items():
            self.bind(path, expected)
        return dict(installation_files=after['installation_files'], wheel_members=after['wheel_members'],
            dependency_wheels=dependencies['wheels'], private_interpreter=expected_python,
            complete_actual_reference_processes=processes)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'application', 'evidence', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'use Python -I -S -B with assertions enabled')
    reader = Reader(args.repository, args.application, args.evidence)
    legacy, indices = reader.parents(); ad = reader.autograd()
    owned_reader = module(HERE / 'owned_training.py', 'common_ci_complete_owned_training')
    owned = owned_reader.read(reader, need, fields)
    public_reader = module(HERE / 'public_training.py', 'common_ci_complete_public_training')
    public = public_reader.read(reader, need, fields, owned_reader.COUNTS)
    private = reader.private(legacy, indices)
    for path in HERE.iterdir():
        if path.is_file():
            reader.bind(path)
    for path, expected in reader.inputs.items():
        need(identity(path) == expected, 'every complete bound input remains unchanged: ' + path)
    result = dict(schema='heptatorch.triangle-integrated.complete-ci-qualification.v1',
        status='PASS_COMPLETE_PRIVATE_COMMON2322_TRIANGLE_INDICES_AD_AND_TRAINING_CI',
        functions=2322, source_sha256=SOURCE, native_sha256=NATIVE,
        inherited_original_gates=legacy['gates'], indices=indices['indices'],
        indices_resources=indices['resource'], autograd=ad, owned_training48=owned,
        public_owned_training48=public, private_reference=private,
        original_source_and_population_predicates_unchanged=True,
        all_complete_inputs_unchanged=True, complete_files_bound=len(reader.inputs), inputs=reader.inputs,
        native_autograd_qualified=True, native_training48_qualified=True,
        native_mode0_python_none_return_qualified=False,
        public_python_none_return_qualified=True,
        original_reports_modified=False, subprocesses_started=0,
        native_executed_by_this_reader=False, torch_executed_by_this_reader=False,
        full_original_regression_executed=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2); stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'functions', 'source_sha256',
          'native_sha256', 'complete_files_bound', 'native_autograd_qualified', 'native_training48_qualified')}, sort_keys=True))

if __name__ == '__main__':
    main()
