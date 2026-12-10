#!/usr/bin/env python3
"""Seal and source-test one explicit corrected fixture package against its unique HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
WORK = BASE / 'refusal-fixture-v2-work'
POOL = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
MANIFEST = 'c23529cbb9c98e8582c7655fc0b46fd4026f0849af5ac95e537a7a17455fa180'
TARGETS = dict(
    glu=dict(functions=1083, source='c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
        project='427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d',
        contract='611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b',
        aggregate='integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta'),
    prelu=dict(functions=1102, source='f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777',
        project='02c6cd9849bf0f7c610c120b01e5522045ec0f6f818b4c25b3711720b0fb24a6',
        contract='6e218368a22a3d58958f3b8597fd5b361d3b1c5e4ee91a5ae659e3f5590a602d',
        aggregate='integrated-activation1102/source-only-v2/sealed/aggregate.hepta'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator', choices=('prelu',), required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3,12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    assert Path(sys.executable).absolute() == POOL/'oracle/bin/python' and Path.cwd() == ROOT
    target = TARGETS[args.operator]
    output = BASE/('activation%d-qualification'%target['functions'])/(args.operator+'-fixture-source-binding-v3')
    output.mkdir(parents=True,exist_ok=False)
    (output/'executed-controller.py').write_bytes(Path(__file__).read_bytes())
    processes = []
    try:
        assert sha(WORK/'prelu-v3-deployment-manifest.json') == MANIFEST
        manifest = json.loads((WORK/'prelu-v3-deployment-manifest.json').read_bytes())
        relative = 'tools/current_runtime/'+args.operator+'_f32_qualification_fixture_v3/'
        for row in manifest['files']:
            if row['path'].startswith(relative):
                assert sha(ROOT/row['path']) == row['sha256']
        probe = json.loads((WORK/'native-probe-v1/report.json').read_bytes())
        assert probe['status'] == 'PASS_ACTUAL_PRIVATE3_FIXTURE_AND_ALL55_GLU_REFUSALS_ONLY'
        assert len(probe['glu_rejections']) == 55 and len(probe['prelu_private_input_constructions']) == 2
        assert not probe['whole_native_qualification'] and probe['actual_frames'] == 396
        helper_path = ROOT/'tools/current_runtime/glu_f32_qualification/run.py'
        assert sha(helper_path) == 'b2bebc7cf9f342d2c7d45d4cd696a9134a807c77977fb5988bb13a91df3cbfb3'
        spec = importlib.util.spec_from_file_location('fixture_v2_stage_controller',helper_path)
        helper = importlib.util.module_from_spec(spec)
        exec(compile(helper_path.read_bytes(),str(helper_path),'exec',dont_inherit=True,optimize=0),helper.__dict__)
        here = ROOT/relative
        frozen = json.loads((here/'input-contract.json').read_bytes())
        for name, digest in frozen['local_inputs'].items():
            assert sha(here/name) == digest, 'complete premeasurement source pin before expensive admission'
        core = [POOL/'oracle/bin/python','-I','-S','-B']
        helper.stage(output,'complete-actual-source-seal',core+[here/'seal_candidate.py',
            '--candidate-directory',ROOT/'tools/current_runtime'/('integrated_activation%d'%target['functions']),
            '--source',BASE/target['aggregate'],'--expected-project-sha256',target['project'],
            '--expected-contract-sha256',target['contract'],'--expected-source-sha256',target['source'],
            '--expected-functions',str(target['functions']),'--output',output/'source-seal'],3600,processes)
        contract_sha = sha(here/'source-contract.json')
        contract = json.loads((here/'source-contract.json').read_bytes())
        assert contract['candidate_source_sha256'] == target['source'] and contract['candidate_functions'] == target['functions']
        assert contract['private_scalar_fixture_version'] == 2
        argv=core+[here/'source_controls.py','--output',output/'source-controls.json']
        if args.operator == 'prelu':
            argv += ['--expected-contract-sha256',sha(here/'input-contract.json'),
                     '--expected-source-sha256',sha(here/'source_controls.py')]
        helper.stage(output,'original-and-fixture-source-controls',argv,300,processes)
        if args.operator == 'glu':
            helper.stage(output,'additional-source-controls',core+[here/'source_controls_extra.py',
                '--output',output/'additional-source-controls.json'],300,processes)
        else:
            helper.stage(output,'complete-original-driver-inverses',core+[here/'source_controls_driver.py',
                '--output',output/'driver-source-controls.json',
                '--expected-source-contract-sha256',contract_sha],300,processes)
        result=dict(status='PASS_CORRECTED_PRIVATE3_SOURCE_BINDING_AND_ALL_SOURCE_CONTROLS_ONLY',
            operator=args.operator,source_sha256=target['source'],functions=target['functions'],
            source_contract_sha256=contract_sha,input_contract_sha256=sha(here/'input-contract.json'),
            fixture_derivation_sha256=sha(here/'refusal-fixture-derivation.json'),
            native_fixture_probe_report_sha256=sha(WORK/'native-probe-v1/report.json'),
            corrected_private_scalar_inputs=contract['corrected_private_scalar_refusal_inputs'],
            all_positive_matrix_inputs_unchanged=True,original_refusal_fixture_bytes_unchanged=False,
            native_qualification_transferred=False,all_native_and_pure_gates_still_required=True,
            processes=processes)
        dump(output/'report.json',result)
        print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        dump(output/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),processes=processes,
             partial_run_qualified=False,automatic_retry=False))
        raise


if __name__ == '__main__':
    main()
