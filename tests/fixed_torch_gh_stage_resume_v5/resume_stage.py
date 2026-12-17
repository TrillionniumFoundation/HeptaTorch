#!/usr/bin/env python3
"""Explicit Range continuation of one actually timed-out official artifact download."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import os
import traceback

HERE=Path(__file__).resolve().parent
FIXED='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
V4='b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6'
FAILED=dict(bytes=59555840,sha256='e77582c640380fa3d31d9d30e5fb8bb1310972fa0bd1bfe6f694fb772cf4f223')
FAILED_RECEIPT=dict(bytes=1067,sha256='17e9cd38aceb1974c6c5723c7960ecf94050b7bfb5c3db08106d89de2c360292')
REUSE={'run-49777691222','run-49794379678','whole-preserver-artifact-list',
       'artifact-16999585935-metadata','artifact-16999585935-complete-zip',
       'artifact-16999675490-metadata'}

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for key in ('fixed-producer','original-source','prior-stage','gh','output'):
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    a=p.parse_args()
    fixed=a.fixed_producer.resolve(strict=True)
    common_path=fixed/'common.py'
    assert hashlib.sha256(common_path.read_bytes()).hexdigest()=='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
    spec=importlib.util.spec_from_file_location('range_resume_original_common',common_path)
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    need=c.need
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.fixed215.complete-original-gh-range-stage.v5',status='RUNNING',
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),executable=sys.executable),
        processes=[],original_failed_job='1a2825ad636-774e-414',old_failed_job_restarted=False,
        old_partial_discarded=False,prefix_created=False,Torch_executed=False,native_executed=False,
        authentication_credential_values_read_or_printed_by_controller=False,
        complete_range_response_headers_retained_privately=True)
    try:
        need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
             'real isolated source and transport controller')
        inputs=c.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(c.source_manifest(fixed,FIXED))
        original=a.original_source.resolve(strict=True)
        inputs.update(c.source_manifest(original,V4))
        prior=a.prior_stage.resolve(strict=True)
        prior_report_path=prior/'failure-report.json'
        prior_report=json.loads(c.read(prior_report_path))
        need(prior_report['status']=='FAIL_ORIGINAL_OFFICIAL_GH_STAGE'
             and len(prior_report['processes'])==7,'actual preceding complete failed stage remains failed')
        inputs[str(prior_report_path)]=c.identity(prior_report_path)
        failed_dir=prior/'processes/artifact-16999675490-complete-zip'
        failed_receipt=json.loads(c.read(failed_dir/'runner.json',FAILED_RECEIPT))
        need(failed_receipt['pid']==2517590 and failed_receipt['exit_code']==-9
             and failed_receipt['timed_out'] is True and failed_receipt['forced_cleanup'] is True
             and failed_receipt['timeout_seconds']==900 and failed_receipt['stdout_EOF'] is True
             and failed_receipt['stderr_EOF'] is True and failed_receipt['stderr_bytes']==0
             and failed_receipt['stdout_bytes']==FAILED['bytes']
             and failed_receipt['stdout_sha256']==FAILED['sha256'],
             'entire actual timeout receipt preserved; no success substituted')
        need(c.simple(c.identity(failed_dir/'runner.stdout'))==FAILED
             and c.read(failed_dir/'runner.stderr')==b'','whole actual prior partial and empty error stream')
        for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr'):
            inputs[str(failed_dir/name)]=c.identity(failed_dir/name)
        pins=c.load_pins(fixed)
        gh=a.gh.resolve(strict=True);inputs[str(gh)]=c.identity(gh)
        inverse=c.module(original/'derive-process.py','range_resume_exact_process_inverse')
        body,proof=inverse.derive(c.read(original/'basis-process-v2.py'))
        need(body==c.read(original/'gh-process.py') and c.encode(proof)==c.read(original/'process-inverse.json'),
             'same complete original gh-only exact pidfd supervisor, unchanged')
        process=c.module(original/'gh-process.py','range_resume_original_gh_pidfd')
        authorities=[]
        def invoke(name,suffix,timeout=120,headers=False):
            command=[str(gh),'api']
            if headers:command+=['--include','--header','Range: bytes=59555840-125836065']
            command+=['--method','GET','repos/'+pins['repository']+suffix]
            reused=name in REUSE
            directory=(prior if reused else out)/'processes'/name
            if reused:
                intent=json.loads(c.read(directory/'request-intent.json'))
                receipt=json.loads(c.read(directory/'runner.json'))
                need(intent==dict(argv=command,cwd=str(prior),actual_environment_inherited=True,
                    environment_values_not_enumerated=True),'entire original reused successful request')
            else:
                directory.mkdir(parents=True,exist_ok=False)
                c.save(directory/'request-intent.json',dict(argv=command,cwd=str(out),
                    actual_environment_inherited=True,environment_values_not_enumerated=True,
                    original_failed_download_restarted=False))
                receipt=process.execute(command,directory,timeout,cwd=out,mirror_stdout=False,
                    mirror_stderr=False,inherit_environment=True)
            report['processes'].append(dict(name=name,reused_complete_original_process=reused,process=receipt))
            need(c.complete_receipt(receipt,command) and receipt['stdout_mirrored'] is False
                 and receipt['actual_environment_inherited'] is True
                 and json.loads(c.read(directory/'runner.json'))==receipt,
                 'complete actual gh command, exact PID terminal and both complete EOF')
            for channel in ('stdout','stderr'):
                actual=c.identity(directory/('runner.'+channel))
                need(c.simple(actual)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                     'entire actual gh output stream')
            for member in ('request-intent.json','runner.json','runner.stdout','runner.stderr'):
                authorities.append(c.identity(directory/member))
            print(json.dumps(dict(event='COMPLETE_ACTUAL_GH_PROCESS',name=name,pid=receipt['pid'],
                reused=reused,stdout_bytes=receipt['stdout_bytes'],stdout_sha256=receipt['stdout_sha256'])),flush=True)
            return directory,receipt
        metadata={}
        for run_id,commit,conclusion in (
            (49777691222,'839a9ca9907d1408f54cd138f4d04a0e07be5790','failure'),
            (49794379678,'04fbaa73cb31606e51a7f04dcef1ef8387673fe6','success')):
            suffix='/actions/runs/'+str(run_id)
            directory,receipt=invoke('run-'+str(run_id),suffix)
            path=directory/'runner.stdout';value=json.loads(c.read(path))
            need(value['id']==run_id and value['head_sha']==commit and value['status']=='completed'
                 and value['conclusion']==conclusion,'whole unchanged original official run metadata')
            metadata[suffix]=c.identity(path)
        directory,receipt=invoke('whole-preserver-artifact-list','/actions/runs/49794379678/artifacts?per_page=100')
        list_path=directory/'runner.stdout';whole=json.loads(c.read(list_path))
        need(whole['total_count']==len(whole['artifacts'])==34,'whole original34 official artifact list')
        artifacts=[]
        for row in pins['artifacts']:
            suffix='/actions/artifacts/'+str(row['id'])
            directory,receipt=invoke('artifact-'+str(row['id'])+'-metadata',suffix)
            path=directory/'runner.stdout';value=json.loads(c.read(path))
            found=[item for item in whole['artifacts'] if item['id']==row['id']]
            need(len(found)==1 and value==found[0] and value['id']==row['id']
                 and value['name']==row['name'] and value['size_in_bytes']==row['bytes']
                 and value['digest']=='sha256:'+row['sha256'] and value['expired'] is False
                 and value['workflow_run']['id']==49794379678
                 and value['workflow_run']['head_sha']=='04fbaa73cb31606e51a7f04dcef1ef8387673fe6',
                 'entire individual metadata equals exact original whole-list row and original artifact pin')
            metadata[suffix]=c.identity(path)
            if row['id']==16999675490:
                directory,receipt=invoke('artifact-'+str(row['id'])+'-range-tail',suffix+'/zip',3600,True)
                raw_path=directory/'runner.stdout'
                raw_before=c.identity(raw_path)
                with raw_path.open('rb') as stream:
                    prefix=stream.read(65536)
                candidates=[(prefix.find(marker),marker) for marker in (b'\r\n\r\n',b'\n\n') if marker in prefix]
                need(candidates,'actual response header terminator within64KiB')
                at,marker=min(candidates,key=lambda pair:pair[0])
                header=prefix[:at];body_offset=at+len(marker)
                lines=header.decode('ascii').splitlines()
                need(re.fullmatch(r'HTTP/\d(?:\.\d)? 206(?: [^\r\n]*)?',lines[0]) is not None,
                     'actual final HTTP206 required; no ignored range accepted')
                response_headers={}
                for line in lines[1:]:
                    name,separator,value=line.partition(':')
                    need(separator and re.fullmatch(r'[!#$%&\x27*+.^_\x60|~0-9A-Za-z-]+',name),
                         'actual valid response header')
                    response_headers.setdefault(name.lower(),[]).append(value.strip())
                expected_range='bytes 59555840-125836065/125836066'
                need(response_headers.get('content-range')==[expected_range]
                     and response_headers.get('content-length')==['66280226'],
                     'actual Content-Range exact start end total and Content-Length')
                need(raw_before['bytes']-body_offset==66280226,'whole exact actual206 body extent through EOF')
                destination=out/('artifact-'+str(row['id'])+'-complete-reconstructed.zip')
                digest=hashlib.sha256();count=0
                with destination.open('xb') as target:
                    with (failed_dir/'runner.stdout').open('rb') as old:
                        while block:=old.read(c.CHUNK):
                            target.write(block);digest.update(block);count+=len(block)
                    need(count==59555840,'entire original partial prefix consumed exactly once')
                    with raw_path.open('rb') as tail:
                        tail.seek(body_offset)
                        while block:=tail.read(c.CHUNK):
                            target.write(block);digest.update(block);count+=len(block)
                need(dict(bytes=count,sha256=digest.hexdigest())==c.simple(row)
                     and c.simple(c.identity(destination))==c.simple(row)
                     and c.identity(raw_path)==raw_before,'whole reconstructed original ZIP and unchanged raw206 response')
                download=dict(method='original_partial_plus_actual_exact_HTTP206_tail',
                    complete_zip=c.identity(destination),old_failed_process=failed_receipt,
                    old_partial=c.identity(failed_dir/'runner.stdout'),
                    actual_successful_range_process=receipt,
                    request_intent=c.identity(directory/'request-intent.json'),
                    receipt=c.identity(directory/'runner.json'),stdout=raw_before,
                    stderr=c.identity(directory/'runner.stderr'),
                    response_header_bytes=body_offset,response_header_sha256=hashlib.sha256(prefix[:body_offset]).hexdigest(),
                    public_verified_response_headers=dict(status=206,content_range=expected_range,content_length=66280226),
                    complete_raw_header_retained_privately_at=str(raw_path),
                    original_failure_reclassified_as_success=False,whole_original_ZIP_bytes_verified=True)
                cache_path=destination
            else:
                directory,receipt=invoke('artifact-'+str(row['id'])+'-complete-zip',suffix+'/zip',3600)
                cache_path=directory/'runner.stdout'
                need(c.simple(c.identity(cache_path))==c.simple(row),'entire original official ZIP bytes and SHA256')
                download=dict(request_intent=c.identity(directory/'request-intent.json'),
                    receipt=c.identity(directory/'runner.json'),stdout=c.identity(cache_path),
                    stderr=c.identity(directory/'runner.stderr'),real_pid=receipt['pid'],
                    exit_code=receipt['exit_code'],stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'])
            artifacts.append(dict(id=row['id'],pin=row,cache_path=str(cache_path),complete_download_authority=download))
        c.unchanged(inputs);c.unchanged({row['path']:row for row in authorities})
        report.update(status='PASS_FOUR_COMPLETE_ORIGINAL_ZIPS_WITH_EXACT_RANGE_CONTINUATION',
            original_source_inputs=inputs,complete_process_authorities=authorities,
            metadata=metadata,whole34_artifact_list=c.identity(list_path),artifacts=artifacts,
            all_inputs_and_complete_outputs_unchanged=True,actual_GitHub_CI_execution_claimed=False)
        c.save(out/'report.json',report)
        # Bind every new producer file and all prior failed originals in the
        # original transport's complete input custody, without changing it.
        authorities.extend(inputs.values());authorities.append(c.identity(out/'report.json'))
        config=dict(schema='heptatorch.fixed215.official-gh-transport.v4',
            explicit_stage_successor='v5_actual206_partial_continuation',repository=pins['repository'],
            metadata=metadata,whole_artifact_list=c.identity(list_path),
            complete_gh_process_authorities=authorities,artifacts=artifacts,
            actual_execution_surface='stable-desktop-gh-api',actual_new_GitHub_CI_execution_claimed=False,
            authentication_credential_values_read_or_printed_by_controller=False,
            raw_range_headers_require_private_preservation=True)
        c.save(out/'transport-config.json',config)
        print(json.dumps(dict(status=report['status'],config=c.identity(out/'transport-config.json'),
            complete_artifact_ZIPs=4,reused_complete_original_processes=6)),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_EXPLICIT_RANGE_STAGE',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        c.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
