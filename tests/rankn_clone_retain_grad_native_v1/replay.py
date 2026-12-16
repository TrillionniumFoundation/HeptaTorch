#!/usr/bin/env python3
"""Reconstruct all720 original request, response, complete Owner and actual comparison records."""
import argparse
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import engine
import observer
import profile


def inventory(root):
    files = {}
    for path in sorted(root.rglob('*')):
        binding.need(not path.is_symlink(), 'ordinary complete immutable evidence tree')
        if path.is_file():
            files[path.relative_to(root).as_posix()] = binding.identity(path)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--native', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated unoptimized pure raw reader without Tensor execution')
    root = args.native.resolve(strict=True)
    original_files = inventory(root)
    original = json.loads((root / 'report.json').read_bytes())
    binding.need(original['schema'] == 'heptatorch.clone720.native-complete-differential.v1'
                 and original['population_sha256'] == profile.POPULATION
                 and original['image'] in ('baseline2611', 'candidate2625')
                 and original['complete_population_attempted'] and not original['failures'],
                 'complete original720 successful capture on an explicit image')
    expected_status = ('OPEN_COMPLETE_OLD2611_CLONE_RETAINED_DIFFERENTIAL' if original['image'] == 'baseline2611'
                       else 'PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL')
    binding.need(original['status'] == expected_status and original['counts']['cases_attempted'] == 720
                 and original['counts']['cases_completed'] == 720 and original['counts']['capture_failures'] == 0,
                 'full original720 report and exact declared outcome')
    old, prior_replay, cases, reader, recipes, actual, reference, proof, sources = binding.configure()
    engine.configure(old)
    binding.need(original['reference'] == reference and original['sources'] == sources
                 and original['original_transport_proof'] == proof and original['observer_derivation'] == observer.DERIVATION,
                 'same complete actual reference, every producer and whole original transport/Owner inverses')
    for index, (path, pin) in enumerate(sorted(sources.items())):
        destination = root / 'producer' / (str(index) + '-' + Path(path).name)
        binding.need(binding.identity(destination) == pin, 'every entire original preserved producer')
    binding.need(binding.identity(root / 'cases.jsonl.gz') == original['complete_cases'], 'whole original case stream identity')
    with gzip.open(root / 'cases.jsonl.gz', 'rb') as stream:
        rows = [json.loads(line) for line in stream]
        binding.need(stream.read() == b'', 'complete gzip stream to EOF and CRC')
    binding.need(len(rows) == len(original['sessions']) == len(recipes) == 720, 'all720 original case/session/reference rows')
    args.output.mkdir(parents=True, exist_ok=False)
    before = binding.recheck(original['image'], args.output / 'build-before')
    binding.need(before == original['build'] == original['post_execution_build'], 'entire original source and product proof')
    class Replay(prior_replay.Replay):
        def __init__(self, directory, build):
            self.logical_owner_bytes = 0
            super().__init__(directory, build)
        def owner(self, label):
            value = super().owner(label)
            self.logical_owner_bytes += len(value['bytes'])
            return value
        def memory(self, label):
            return observer.Memory(self.owner(label)['bytes'])
    counts = engine.empty_counts()
    owners = frames = rollbacks = owner_bytes = 0
    for index, (recipe, expected, recorded, session) in enumerate(zip(recipes, actual, rows, original['sessions'])):
        binding.need(recorded['session'] == session and recorded['directory'] == session['directory']
                     and session['directory'] == 'case-%04d' % index
                     and recorded['recipe_sha256'] == cases.digest(recipe)
                     and recorded['actual_reference_sha256'] == cases.digest(expected), 'each original complete ordered identity')
        run = Replay(root / session['directory'], before)
        counts['cases_attempted'] += 1
        result = engine.execute(run, recipe, expected)
        result.update(directory=session['directory'], session=session, recipe_sha256=cases.digest(recipe),
            actual_reference_sha256=cases.digest(expected))
        binding.need(result == recorded, 'every complete original numerical/metadata/Owner/lifetime outcome reconstructed')
        run.finish(session)
        engine.count_result(counts, result)
        owners += run.owners
        frames += run.calls
        rollbacks += run.rollbacks
        owner_bytes += run.logical_owner_bytes
        if (index + 1) % 48 == 0 or index + 1 == 720:
            print(json.dumps(dict(reconstructed=index + 1, frames=frames, owners=owners), sort_keys=True), flush=True)
    binding.need(counts == original['counts'] and frames == original['frames']
                 and owners == original['owner_observations'] and rollbacks == original['rollback_frames'],
                 'all original counters independently reconstructed from every complete frame')
    after = binding.recheck(original['image'], args.output / 'build-after')
    binding.need(after == before and reader.read(profile.REFERENCE, recipes)[1] == reference,
                 'all original source/build/reference bytes unchanged after pure replay')
    binding.need(inventory(root) == original_files and all(binding.identity(p) == v for p, v in sources.items()),
                 'entire original evidence census and all producers unchanged')
    if original['image'] == 'candidate2625':
        binding.need(counts['full_agreements'] == 720 and counts['actual_mismatches'] == 0
                     and counts['backward_success'] == 2880 and counts['retention_success'] == 2880,
                     'all original720 numerical qualifications remain exact after complete replay')
    report = dict(schema='heptatorch.clone720.complete-pure-readback.v1',
        status='PASS_COMPLETE_CLONE720_RAW_READBACK', image=original['image'], build=before,
        post_execution_build=after, original_report=dict(path=str(root / 'report.json'), **binding.identity(root / 'report.json')),
        reference=reference, sources=sources, counts=counts, frames=frames, owner_observations=owners,
        rollback_frames=rollbacks, complete_owner_logical_bytes=owner_bytes,
        files=original_files, complete_files_read=len(original_files),
        complete_file_bytes=sum(row['bytes'] for row in original_files.values()),
        native_executed=False, actual_torch_executed=False, original_native_evidence_unchanged=True,
        original_population_unchanged=True, host_tensor_arithmetic=False,
        old_baseline_difference_preserved=original['image'] == 'baseline2611',
        runtime_numerical_qualified=original['runtime_numerical_qualified'], full_pytorch_rewrite_complete=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'image', 'counts', 'frames', 'owner_observations',
        'rollback_frames', 'complete_files_read', 'complete_owner_logical_bytes')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
