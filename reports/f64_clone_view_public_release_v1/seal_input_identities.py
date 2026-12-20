"""Recheck pinned physical identities after all fresh execution and sealing."""
import argparse
import importlib.util
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();root=args.root.resolve()
    spec=importlib.util.spec_from_file_location('pin_helpers',root/'freeze_candidate.py')
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    frozen=json.loads((root/'freeze-candidate-v2.json').read_bytes())
    resource=json.loads((root/'resource-verification-v2.json').read_bytes())
    checks={}
    for label,pins in [('frozen_observations',frozen['observed']),('fresh_build_inputs',resource['inputs'])]:
        for path,physical in pins.items():
            assert helper.pin(Path(path))[1]==physical
        checks[label]=len(pins)
    native=root/'native-second-v1/heptatorch'
    assert helper.pin(native)[1]==resource['native_physical']
    for label in ('basis-release34-v1','candidate-release34-v1'):
        report=json.loads((root/'tests'/label/'report.json').read_bytes())
        for path,physical in report['sources_before'].items():
            assert helper.pin(Path(path))[1]==physical==report['sources_after'][path]
        expected=report['native_before']
        image=root/('basis/native-first-v1/heptatorch' if label.startswith('basis') else 'native-second-v1/heptatorch')
        assert helper.pin(image)[1]==expected==report['native_after']
    manifest=json.loads((root/'public/reports/f64_clone_view_public_release_v1/originals-manifest.json').read_bytes())
    for row in manifest['members']:
        raw,physical=helper.pin(root/row['path'])
        assert physical['sha256']==row['sha256'] and len(raw)==row['bytes'] and physical['mode']==row['mode']
    result=dict(status='PASS_FRESH_EXECUTION_INPUTS_STILL_PHYSICALLY_UNCHANGED',checks=checks,
                candidate_native_physical=resource['native_physical'],release_suite_source_sets=2,
                archived_originals_rechecked=len(manifest['members']),
                all_before_after_physical_identities_equal=True,
                source33_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
