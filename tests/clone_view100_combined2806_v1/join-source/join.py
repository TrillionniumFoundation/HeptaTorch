#!/usr/bin/env python3
"""Join all original100 native raw records to the independently observed fixed-Torch100."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('complete actual-reference/native join cannot launch processes: ' + event)
    if event == 'import' and args and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('complete actual-reference/native join cannot import Torch')
sys.addaudithook(audit)

import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--configuration', type=Path, required=True)
    parser.add_argument('--configuration-sha256', required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.original100.independent-actual-Torch-native-complete-join.portable-v3',
        status='RUNNING', cases=[], failures=[], audit=AUDIT,
        new_native_execution=False, new_Torch_execution=False, full_PyTorch_qualified=False)
    try:
        if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
            raise AssertionError('real -I -S -B replay with earliest no-process/no-Torch audit')
        manifest_raw = (HERE / 'source-manifest.json').read_bytes()
        if hashlib.sha256(manifest_raw).hexdigest() != args.source_manifest_sha256:
            raise AssertionError('whole caller-fixed independent join source manifest')
        manifest = json.loads(manifest_raw)
        paths = list(HERE.rglob('*'))
        if not all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths):
            raise AssertionError('ordinary complete frozen join producer')
        if {p.relative_to(HERE).as_posix() for p in paths if p.is_file()} != set(manifest['files']) | {'source-manifest.json'}:
            raise AssertionError('all and only complete frozen join source files')
        for name, expected in manifest['files'].items():
            data = (HERE / name).read_bytes()
            if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256'] or hashlib.sha1(('blob ' + str(len(data)) + '\0').encode() + data).hexdigest() != expected['blob']:
                raise AssertionError('complete independent source bytes and immutable Git identity')
        replay = load(HERE / 'native_replay.py', 'original100_complete_native_replay')
        initial_owner = load(HERE / 'initial_owner.py', 'original100_complete_initial_owner_admission')
        need, pin = replay.need, replay.pin
        inputs = replay.Inputs()
        for name in manifest['files']:
            inputs.read(HERE / name, manifest['files'][name])
        inputs.read(HERE / 'source-manifest.json', args.source_manifest_sha256)
        config_raw = inputs.read(args.configuration, args.configuration_sha256)
        cfg = json.loads(config_raw)
        need(cfg['schema'] == 'heptatorch.original100.complete-join.physical-configuration.v1'
             and cfg['original_cases'] == 100 and cfg['original_view_requests'] == 140,
             'explicit whole fixed scope and physical identities')
        native_root = Path(cfg['native_root']).resolve(strict=True)
        native_raw = inputs.read(native_root / 'report.json', cfg['native_report'])
        native = json.loads(native_raw)
        need(native['status'] == 'PASS_NATIVE2806_EXACT_INTEGER_CHAIN_MATRIX'
             and native['cases'] == native['complete_matrix_cases'] == len(native['results']) == 100
             and native['failures'] == [] and native['explicit_diagnostic_prefix'] is False
             and native['native']['sha256'] == cfg['native_sha256']
             and native['source_sha256'] == cfg['runtime_source_sha256'],
             'complete100 actual source/ELF/image scope before any comparison')
        paired_path = Path(cfg['paired_report']).resolve(strict=True)
        paired_raw = inputs.read(paired_path, cfg['paired_report_pin'])
        paired = json.loads(paired_raw)
        need(pin(paired_raw) == native['original_paired_build']
             and paired['status'] == 'PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY'
             and paired['functions'] == 2806 and paired['paired_artifacts'] == 169
             and paired['complete_products_identical'] is True and paired['all_inputs_unchanged'] is True
             and paired['source']['sha256'] == cfg['runtime_source_sha256']
             and paired['native_sha256'] == cfg['native_sha256']
             and set(paired['builds']) == {'native-first', 'native-second'},
             'exact original two-cold build, source and native execution joined')
        for path, expected in paired['inputs'].items():
            inputs.read(path, expected)
        for row in paired['child_reports'].values():
            inputs.read(row['path'], row)
        initial_runtime_proofs = []
        for name, build in paired['builds'].items():
            build_root = Path(build['path']).resolve(strict=True)
            need(build['units'] == 54 and len(build['artifacts']) == 169
                 and build['native_sha256'] == cfg['native_sha256'], 'complete54 units/169 artifacts for each combined cold build')
            paths = list(build_root.rglob('*'))
            need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths)
                 and {p.relative_to(build_root).as_posix() for p in paths if p.is_file()}
                     == set(build['artifacts']) | {'build.json'}, 'every actual native build product remains exactly censused')
            for path, expected in build['artifacts'].items():
                raw = inputs.read(build_root / path, expected)
                if path == 'runtime.hepta':
                    initial_runtime_proofs.append(initial_owner.admit_runtime(raw))
                    need(hashlib.sha256(raw).hexdigest() == cfg['runtime_source_sha256']
                         and len(re.findall(rb'^fn ', raw, re.M)) == 2806, 'entire fixed HIA runtime and function population')
            need(build['artifacts']['heptatorch'] == native['native'], 'all bytes of each actual fixed native executable')
        need(paired['builds']['native-first']['artifacts'] == paired['builds']['native-second']['artifacts'],
             'all original complete cold products remain equal')
        for receipt in paired['processes']:
            need(receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and receipt['stderr']['bytes'] == 0 and not receipt['timed_out'], 'complete original successful build process terminal')
        numeric_source = inputs.read(cfg['native_numeric_source'], cfg['native_numeric_source_pin'])
        basis = inputs.read(HERE / 'basis-native2774-numeric.py', 'f4a2a42f90b02be340ebea5507e75761ab74a0cf818a690d3ffb0d940f0bbb44')
        numeric_identity_edits = [
            ("SOURCE='6eeb0dbf9da41709b47c228afdb5009dce45f6a282c141e2f8fe0a6b8b209b0d'", "SOURCE='" + cfg['runtime_source_sha256'] + "'", 1),
            ("build['status']=='PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY'", "build['status']=='PASS_TYPED_MATMUL2806_PAIRED_COLD_BUILD_ONLY'", 1),
            ("build['functions']==2774", "build['functions']==2806", 1),
            ("NATIVE2774_EXACT_INTEGER_CHAIN_MATRIX", "NATIVE2806_EXACT_INTEGER_CHAIN_MATRIX", 2)]
        expected_numeric = basis.decode()
        for before, after, count in numeric_identity_edits:
            need(expected_numeric.count(before) == count, 'complete exact original native identity edit count')
            expected_numeric = expected_numeric.replace(before, after)
        recovered_numeric = numeric_source.decode()
        for before, after, count in reversed(numeric_identity_edits):
            need(recovered_numeric.count(after) == count, 'complete current native identity inverse count')
            recovered_numeric = recovered_numeric.replace(after, before)
        need(expected_numeric.encode() == numeric_source and recovered_numeric.encode() == basis,
             'entire original native program recovered; only source/build identity and report label changed, no oracle execution')
        reference_root = Path(cfg['reference_root']).resolve(strict=True)
        reference_source = Path(cfg['reference_source']).resolve(strict=True)
        reference_reader = inputs.read(reference_source / 'read.py', '1ac250edf2ab5d4ce56ffb86914b7e1aca2548a71e124dd7bb4d73dc77936441')
        original_pure_raw = inputs.read(cfg['reference_pure_report'], dict(bytes=656510, sha256='8ddbc7330ebdbe14acc94ceff1923b06b17c51a350e7d65db39f8bd08601b90b'))
        portable = load(HERE / 'portable_reference.py', 'complete_recorded_original100_reference')
        reference_proof = portable.verify(cfg, inputs)
        need(reference_proof['status'] == 'PASS_COMPLETE_ARCHIVED100_NUMERICAL_REPLAY_AND_ORIGINAL_PROVENANCE_JOIN'
             and reference_proof['complete_original_numerical_proofs_recomputed'] is True
             and reference_proof['current17467_physical_custody_recomputed'] is False,
             'explicit portable recorded-reference scope; no original physical environment impersonation')
        actual_outer_raw = inputs.read(reference_root / 'report.json', dict(bytes=18340, sha256='6c10499fcc2470712b596f4975195b8a30c6f52cb577548734d496214aa625a9'))
        actual_outer = json.loads(actual_outer_raw)
        actual_raw = inputs.read(reference_root / 'reference/hundred-report.json', actual_outer['actual_hundred_report'])
        actual = json.loads(actual_raw)
        population = load(HERE / 'population.py', 'original100_independent_literal_population')
        def bind(path, digest, size):
            return inputs.read(path, dict(bytes=size, sha256=digest))
        cases, literal_proof = population.population(bind)
        need(actual['cases'] == cases and actual['original_input_source_proof'] == literal_proof,
             'same complete independent request-only population')
        blobs = {digest: inputs.read(reference_root / 'reference/hundred' / row['path'], row)
                 for digest, row in actual['all_observed_blobs'].items()}
        codec, wire, codec_proof = replay.admit_codec(HERE / 'codec', '25b76f97f4836d6917480449d639e0e3dd1a57f76025956b455a83d47de7cc31', inputs)
        need({p.name for p in native_root.iterdir()} == {'report.json'} | {case['case_id'] for case in cases},
             'all and only complete original100 native cases')
        for case, record, expected_result in zip(cases, actual['rows'], native['results']):
            try:
                compressed = inputs.read(reference_root / 'reference/hundred' / record['path'], record['compressed'])
                raw = gzip.decompress(compressed)
                need(pin(raw) == record['uncompressed'], 'complete unchanged actual reference case bytes')
                observed = json.loads(raw)
                need(observed['spec'] == case, 'literal original case before cross-runtime comparison')
                result = replay.replay_case(native_root, case, observed, blobs, codec, wire, inputs, expected_result, initial_owner)
            except BaseException as error:
                result = dict(index=case['index'], case_id=case['case_id'], status='FAIL_COMPLETE_CASE_REPLAY',
                    error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
            report['cases'].append(result)
            if result['status'] != 'PASS_COMPLETE_NATIVE_AND_REAL_TORCH_JOIN':
                report['failures'].append(case['index'])
            print(json.dumps(dict(index=case['index'], status=result['status'], differences=len(result.get('differences', [])), error=result.get('error', {}).get('message')), sort_keys=True), flush=True)
        inputs.unchanged()
        need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'earliest join audit saw no process or Torch attempt')
        report.update(status='PASS_COMPLETE_ORIGINAL100_NATIVE_REAL_TORCH_JOIN' if not report['failures'] else 'FAIL_COMPLETE_ORIGINAL100_NATIVE_REAL_TORCH_JOIN',
            original_cases=100, original_view_requests=140, cases_attempted=len(report['cases']),
            cases_passed=100-len(report['failures']),
            actual_reference_tensor_snapshots=sum(r.get('actual_Torch_tensor_snapshots', 0) for r in report['cases']),
            complete_native_frames=sum(r.get('complete_frames', 0) for r in report['cases']),
            complete_native_owner_endpoints=sum(r.get('complete_owner_endpoints', 0) for r in report['cases']),
            complete_observed_owner_bytes=sum(r.get('complete_observed_owner_bytes', 0) for r in report['cases']),
            complete_tensor_decodes=sum(r.get('complete_tensor_decodes', 0) for r in report['cases']),
            native_report=pin(native_raw), source_sha256=cfg['runtime_source_sha256'], native=native['native'],
            original_paired_build=pin(paired_raw), original_native_numeric_source=pin(numeric_source),
            original_actual_reference=pin(actual_raw), original_actual_supervisor=pin(actual_outer_raw),
            original_reference_pure=pin(original_pure_raw), reference_pure_recomputed_exactly=False,
            reference_numerical_pure_recomputed_exactly=True, original_reference_custody_rechecked_here=False,
            portable_reference={k:v for k,v in reference_proof.items() if k not in ('inputs','proofs')},
            complete_original_reference_source=pin(reference_reader), complete_owner_codec=codec_proof,
            complete_initial_runtime_source_proofs=initial_runtime_proofs,
            actual_reference_pid=actual['actual_process']['pid'], actual_reference_process=actual['actual_process'],
            configuration=pin(config_raw), source_manifest_sha256=args.source_manifest_sha256,
            all_complete_inputs_unchanged=True, inputs=inputs.rows,
            raw_signed_zero_bits_not_normalized=True, prior_image_qualification_transferred=False,
            reference_wrapper_release_not_native_heap_release=True,
            native_descriptor_pages_retained_not_full_heap_unmapped=True)
        if not report['failures']:
            need(report['actual_reference_tensor_snapshots'] == 7240, 'all7240 real observed Tensor snapshots fully joined')
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_ORIGINAL100_JOIN_ADMISSION_OR_EXECUTION',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    save(output / 'report.json', report)
    print(json.dumps({k: report.get(k) for k in ('status', 'cases_attempted', 'cases_passed', 'actual_reference_tensor_snapshots', 'complete_native_frames', 'complete_native_owner_endpoints', 'audit', 'error')}, sort_keys=True), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_ORIGINAL100_NATIVE_REAL_TORCH_JOIN' else 1

if __name__ == '__main__':
    raise SystemExit(main())
