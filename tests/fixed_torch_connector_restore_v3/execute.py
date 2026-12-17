#!/usr/bin/env python3
"""Execute the explicit connector transport and the full unchanged extraction/custody core."""
import sys
PROCESS_ATTEMPTS = []
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('restoration cannot execute another process')
    if event == 'import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        raise RuntimeError('restoration cannot import Torch')
sys.addaudithook(audit)
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
FIXED_MANIFEST = '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
def need(value,message):
    if not value:
        raise AssertionError(message)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('fixed-producer','repository','transport-config','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--transport-sha256',required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'real isolated source execution without flag changes')
    fixed=a.fixed_producer.resolve(strict=True)
    raw=(fixed/'common.py').read_bytes()
    need(hashlib.sha256(raw).hexdigest()=='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471',
         'entire original pure common implementation')
    spec=importlib.util.spec_from_file_location('connector_restore_original_common',fixed/'common.py')
    common=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.fixed215.explicit-connector-execution.v3',status='RUNNING',
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),executable=sys.executable,
          flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode)),
        actual_execution_surface='local-executor-with-explicit-GitHub-connector-artifacts',
        original_v2_CI_schema_and_status_labels_retained_for_exact_original_custody=True,
        actual_new_GitHub_CI_execution_claimed=False,native_executed=False,Torch_executed=False)
    try:
        source_inputs=common.source_manifest(HERE,a.source_manifest_sha256)
        source_inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
        derive=common.module(HERE/'derive.py','connector_complete_derivation')
        basis=common.read(HERE/'basis-restore-v2.py',
            dict(bytes=25198,sha256='c840290a1ab55995c703d482fd176f5853504b911f59b77de9bec968497a4ed0'))
        need(basis==common.read(fixed/'restore.py'),'complete original v2 source is retained unchanged')
        body,inverse=derive.derive(basis)
        derived_path=HERE/'restore-derived.py'
        need(common.read(derived_path)==body
             and common.read(HERE/'source-inverse.json')==common.encode(inverse),
             'whole exact executed physical derivation and complete inverse')
        module=common.module(HERE/'transport.py','complete_connector_transport')
        transport=module.Transport(common,a.transport_config,a.transport_sha256,fixed,HERE,
                                   a.source_manifest_sha256,HERE/'source-inverse.json')
        spec=importlib.util.spec_from_file_location('actual_explicit_connector_restore',derived_path)
        actual=importlib.util.module_from_spec(spec)
        actual.ORIGINAL_FIXED_DIRECTORY=fixed
        actual.CONNECTOR_TRANSPORT=transport
        spec.loader.exec_module(actual)
        need(Path(actual.__file__).resolve(strict=True)==derived_path.resolve(strict=True),
             'executed derivation retains its real physical file')
        original_args=SimpleNamespace(repository=a.repository.resolve(strict=True),output=out,
                                     source_manifest_sha256=FIXED_MANIFEST)
        original_report=dict(schema='heptatorch.fixed215.complete-CI-restore.v2',status='RUNNING',
            actual_process=report['actual_process'],original_pins=actual.PINS,
            actual_execution_surface=report['actual_execution_surface'],
            actual_new_GitHub_CI_execution_claimed=False,
            original_CI_schema_and_status_identifiers_retained=True,
            explicit_connector_source_inverse=common.identity(HERE/'source-inverse.json'),
            explicit_connector_source_manifest_sha256=a.source_manifest_sha256,
            native_executed=False,Torch_executed=False)
        summary=actual.run(original_args,original_report)
        config_path=out/'environment.json'
        config_sha=common.identity(config_path)['sha256']
        custody=common.module(fixed/'custody.py','unchanged_full_initial_custody',
            dict(bytes=8581,sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'))
        proof=custody.verify(config_path,config_sha)
        common.save(out/'initial-complete-custody.json',proof)
        need(proof['files']==17467 and proof['official_members']==12567
             and proof['all_complete_inputs_unchanged'] is True and not PROCESS_ATTEMPTS
             and 'torch' not in sys.modules,'complete installation and official wheel custody without process/Torch')
        common.unchanged(source_inputs)
        common.unchanged(transport.producer_inputs())
        report.update(status='PASS_COMPLETE17467_12567_CONNECTOR_RESTORATION_AND_INITIAL_PURE_CUSTODY',
            original_core_summary=summary,environment=common.identity(config_path),
            initial_custody=common.identity(out/'initial-complete-custody.json'),
            explicit_whole_source_inverse=inverse,complete_source_inputs=source_inputs,
            complete_connector_inputs=transport.producer_inputs(),process_attempts=PROCESS_ATTEMPTS,
            original_eleven_reference_predicates_executed=False,
            actual_fixed_Torch_numerical_reference_executed=False)
    except BaseException as error:
        report.update(status='FAIL_EXPLICIT_CONNECTOR_RESTORATION',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
            process_attempts=PROCESS_ATTEMPTS)
    common.save(out/'connector-execution-report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','environment','initial_custody','error')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':
    raise SystemExit(main())
