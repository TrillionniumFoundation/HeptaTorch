#!/usr/bin/env python3
"""Collect complete original official metadata and ZIPs with the existing authenticated gh."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
def need(value,message):
    if not value:
        raise AssertionError(message)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--fixed-producer',type=Path,required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--gh',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated metadata/download controller')
    fixed=a.fixed_producer.resolve(strict=True)
    common_path=fixed/'common.py'
    need(hashlib.sha256(common_path.read_bytes()).hexdigest()=='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471',
         'complete original common source')
    spec=importlib.util.spec_from_file_location('actual_gh_stage_common',common_path)
    common=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.fixed215.complete-original-gh-stage.v4',status='RUNNING',
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),executable=sys.executable),
        processes=[],Torch_executed=False,native_executed=False,
        original_cloud_unknown_session_restarted=False,
        authentication_credential_values_read_or_printed_by_controller=False)
    try:
        inputs=common.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(common.source_manifest(fixed,FIXED_MANIFEST))
        pins=common.load_pins(fixed)
        gh=a.gh.resolve(strict=True)
        inputs[str(gh)]=common.identity(gh)
        original=common.read(HERE/'basis-process-v2.py',
            dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        need(original==common.read(fixed/'basis-process.py'),'entire original supervisor retained')
        derive=common.module(HERE/'derive-process.py','actual_gh_process_inverse')
        body,inverse=derive.derive(original)
        need(common.read(HERE/'gh-process.py')==body
             and common.read(HERE/'process-inverse.json')==common.encode(inverse),
             'complete executed physical gh-only supervisor derivation')
        process=common.module(HERE/'gh-process.py','actual_gh_complete_pidfd')
        authorities=[]
        def invoke(name,suffix,timeout=120):
            directory=out/'processes'/name
            directory.mkdir(parents=True)
            command=[str(gh),'api','--method','GET','repos/'+pins['repository']+suffix]
            common.save(directory/'request-intent.json',dict(argv=command,cwd=str(out),
                actual_environment_inherited=True,environment_values_not_enumerated=True))
            receipt=process.execute(command,directory,timeout,cwd=out,mirror_stdout=False,
                                    mirror_stderr=False,inherit_environment=True)
            report['processes'].append(dict(name=name,process=receipt))
            need(common.complete_receipt(receipt,command)
                 and receipt['stdout_mirrored'] is False
                 and receipt['actual_environment_inherited'] is True
                 and json.loads(common.read(directory/'runner.json'))==receipt,
                 'actual gh command, exact PID supervision, exit0 and both complete EOF')
            for channel in ('stdout','stderr'):
                found=common.identity(directory/('runner.'+channel))
                need(common.simple(found)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                     'every complete original gh output stream')
            for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr'):
                authorities.append(common.identity(directory/name))
            print(json.dumps(dict(event='COMPLETE_ACTUAL_GH_PROCESS',name=directory.name,
                                  pid=receipt['pid'],stdout_bytes=receipt['stdout_bytes'],
                                  stdout_sha256=receipt['stdout_sha256'])),flush=True)
            return directory,receipt
        metadata={}
        for run_id,commit,conclusion in (
            (49777691222,'839a9ca9907d1408f54cd138f4d04a0e07be5790','failure'),
            (49794379678,'04fbaa73cb31606e51a7f04dcef1ef8387673fe6','success')):
            suffix='/actions/runs/'+str(run_id)
            directory,receipt=invoke('run-'+str(run_id),suffix)
            raw=common.read(directory/'runner.stdout')
            value=json.loads(raw)
            need(value['id']==run_id and value['head_sha']==commit
                 and value['status']=='completed' and value['conclusion']==conclusion,
                 'complete exact original official run identity')
            metadata[suffix]=common.identity(directory/'runner.stdout')
        directory,receipt=invoke('whole-preserver-artifact-list','/actions/runs/49794379678/artifacts?per_page=100')
        list_path=directory/'runner.stdout'
        full_list=json.loads(common.read(list_path))
        need(full_list['total_count']==len(full_list['artifacts'])==34,'all34 original preserver artifact metadata rows')
        artifacts=[]
        for row in pins['artifacts']:
            suffix='/actions/artifacts/'+str(row['id'])
            directory,receipt=invoke('artifact-'+str(row['id'])+'-metadata',suffix)
            path=directory/'runner.stdout'
            value=json.loads(common.read(path))
            found=[r for r in full_list['artifacts'] if r['id']==row['id']]
            need(len(found)==1 and value==found[0],'complete individual metadata equals the whole official list row')
            need(value['id']==row['id'] and value['name']==row['name']
                 and value['size_in_bytes']==row['bytes'] and value['digest']=='sha256:'+row['sha256']
                 and value['expired'] is False
                 and value['workflow_run']['id']==49794379678
                 and value['workflow_run']['head_sha']=='04fbaa73cb31606e51a7f04dcef1ef8387673fe6',
                 'entire pinned original artifact identity and preservation lineage')
            metadata[suffix]=common.identity(path)
            directory,receipt=invoke('artifact-'+str(row['id'])+'-complete-zip',suffix+'/zip',900)
            archive=common.identity(directory/'runner.stdout')
            need(common.simple(archive)==common.simple(row),'whole original official ZIP, fixed size and SHA256')
            artifacts.append(dict(id=row['id'],pin=row,cache_path=str(directory/'runner.stdout'),
                complete_download_authority=dict(
                    request_intent=common.identity(directory/'request-intent.json'),
                    receipt=common.identity(directory/'runner.json'),
                    stdout=archive,stderr=common.identity(directory/'runner.stderr'),
                    real_pid=receipt['pid'],exit_code=receipt['exit_code'],
                    stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'])))
        common.unchanged(inputs)
        common.unchanged({r['path']:r for r in authorities})
        report.update(status='PASS_ALL_FOUR_ORIGINAL_OFFICIAL_ZIPS_AND_COMPLETE_GH_METADATA',
            original_source_inputs=inputs,complete_process_authorities=authorities,
            explicit_gh_supervisor_inverse=inverse,metadata=metadata,
            whole34_artifact_list=common.identity(list_path),artifacts=artifacts,
            all_inputs_and_complete_process_outputs_unchanged=True,
            old_connector_download_authority_transferred=False,
            prefix_created=False,original_eleven_reference_predicates_executed=False)
        report_path=out/'report.json'
        common.save(report_path,report)
        authorities.append(common.identity(report_path))
        config=dict(schema='heptatorch.fixed215.official-gh-transport.v4',
            repository=pins['repository'],metadata=metadata,
            whole_artifact_list=common.identity(list_path),complete_gh_process_authorities=authorities,
            artifacts=artifacts,actual_execution_surface='stable-desktop-gh-api',
            actual_new_GitHub_CI_execution_claimed=False,
            authentication_credential_values_read_or_printed_by_controller=False)
        config_path=out/'transport-config.json'
        common.save(config_path,config)
        print(json.dumps(dict(status=report['status'],config=common.identity(config_path),
                              processes=len(report['processes']),complete_artifact_ZIPs=4)),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_ORIGINAL_OFFICIAL_GH_STAGE',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        common.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
