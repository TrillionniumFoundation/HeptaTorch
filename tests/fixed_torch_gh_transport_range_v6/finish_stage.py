#!/usr/bin/env python3
"""Finish only actual part006's remaining bytes; retain both earlier failures."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXED='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
V4='b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6'
V5='434efa23d4a238164e08ea7d3173c1fc0492c61afa4975ddc8ed547b139b3c0d'
PARTIAL003=dict(bytes=59555840,sha256='e77582c640380fa3d31d9d30e5fb8bb1310972fa0bd1bfe6f694fb772cf4f223')
PARTIAL006=dict(bytes=99893248,sha256='32e08121987a4b2810fb2e0b6dcbc98691e27476618d2cd552339f81d97cf449')
RECEIPT006=dict(bytes=1033,sha256='92dd3f1d29bbc6c7d139f27ad3d566937342ac5a305dfd52e6f2062a2c3df9dc')
STDERR006=dict(bytes=77,sha256='0b78736722a387d19ace2d7095f0b4085123c8880df941284b41b814805afedb')

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('fixed-producer','original-source','range-source','original-stage',
                 'partial-stage','gh','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    a=p.parse_args()
    fixed=a.fixed_producer.resolve(strict=True)
    common_path=fixed/'common.py'
    if hashlib.sha256(common_path.read_bytes()).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
        raise AssertionError('entire original complete common source')
    spec=importlib.util.spec_from_file_location('part006_finish_exact_common',common_path)
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    need=c.need
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.fixed215.explicit-final-part006-range-stage.v6',status='RUNNING',
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),executable=sys.executable),
        original_timeout_job='1a2825ad636-774e-414',
        original_core403_job='1a282707366-774e-624',
        original_connection_reset_job='1a28277faed-774e-6e3',
        original_failed_jobs_restarted=False,existing_complete_archives_redownloaded=False,
        actual_new_processes=[],prefix_created=False,Torch_executed=False,native_executed=False,
        authentication_credential_values_read_or_printed_by_controller=False,
        raw_response_headers_retained_privately=True)
    try:
        need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
             'real isolated unoptimized final-range producer')
        inputs=c.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(c.source_manifest(fixed,FIXED))
        original=a.original_source.resolve(strict=True)
        inputs.update(c.source_manifest(original,V4))
        inputs.update(c.source_manifest(a.range_source.resolve(strict=True),V5))
        first=a.original_stage.resolve(strict=True)
        partial=a.partial_stage.resolve(strict=True)
        authorities=[]
        def bind(path,expected=None):
            path=Path(path).resolve(strict=True)
            current=c.identity(path)
            need(expected is None or c.simple(current)==c.simple(expected),'whole fixed original complete input')
            need(str(path) not in inputs or inputs[str(path)]==current,'stable whole physical input identity')
            inputs[str(path)]=current
            return c.read(path,c.simple(current))
        def record(path):
            path=Path(path).resolve(strict=True)
            identity=c.identity(path)
            need(str(path) not in inputs or inputs[str(path)]==identity,'all original stream identities remain unchanged')
            inputs[str(path)]=identity
            authorities.append(identity)
            return identity
        earlier=json.loads(bind(first/'failure-report.json'))
        previous=json.loads(bind(partial/'failure-report.json'))
        need(earlier['status']=='FAIL_ORIGINAL_OFFICIAL_GH_STAGE' and len(earlier['processes'])==7
             and previous['status']=='FAIL_PRESERVED_EXPLICIT_RANGE_STAGE'
             and len(previous['processes'])==11
             and previous['processes'][-1]['name']=='artifact-16998044129-complete-zip',
             'complete actual preceding timeout and later connection-reset stages remain failed')
        gh=a.gh.resolve(strict=True);record(gh)
        pins=c.load_pins(fixed)
        inverse=c.module(original/'derive-process.py','part006_finish_exact_pidfd_inverse')
        body,proof=inverse.derive(c.read(original/'basis-process-v2.py'))
        need(body==c.read(original/'gh-process.py')
             and c.encode(proof)==c.read(original/'process-inverse.json'),
             'all original gh-only supervisor bytes and exact inverse remain unchanged')
        process=c.module(original/'gh-process.py','part006_finish_original_gh_pidfd')
        old_rows={row['name']:row for row in previous['processes']}
        def reused(name,suffix,from_first=False,range_start=None):
            root=first if from_first else partial
            directory=root/'processes'/name
            command=[str(gh),'api']
            if range_start is not None:
                command+=['--include','--header','Range: bytes=%d-125836065'%range_start]
            command+=['--method','GET','repos/'+pins['repository']+suffix]
            intent=json.loads(bind(directory/'request-intent.json'))
            receipt=json.loads(bind(directory/'runner.json'))
            expected=dict(argv=command,cwd=str(root),actual_environment_inherited=True,
                          environment_values_not_enumerated=True)
            if not from_first:expected['original_failed_download_restarted']=False
            need(intent==expected and old_rows[name]['process']==receipt
                 and old_rows[name]['reused_complete_original_process'] is from_first
                 and c.complete_receipt(receipt,command)
                 and receipt['stdout_mirrored'] is False
                 and receipt['actual_environment_inherited'] is True,
                 'entire exact original successful request receipt and true process argv')
            for channel in ('stdout','stderr'):
                got=record(directory/('runner.'+channel))
                need(c.simple(got)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                     'both complete original successful actual streams')
            for member in ('request-intent.json','runner.json'):
                record(directory/member)
            return directory,receipt
        # Preserve and fully read both failed processes, including all completed
        # partial bytes. Neither old request is relaunched or relabelled PASS.
        failed003=first/'processes/artifact-16999675490-complete-zip'
        r003=json.loads(bind(failed003/'runner.json',
            dict(bytes=1067,sha256='17e9cd38aceb1974c6c5723c7960ecf94050b7bfb5c3db08106d89de2c360292')))
        need(r003['pid']==2517590 and r003['exit_code']==-9 and r003['timed_out'] is True
             and r003['forced_cleanup'] is True and r003['stdout_EOF'] is True
             and r003['stderr_EOF'] is True and r003['stderr_bytes']==0
             and c.simple(record(failed003/'runner.stdout'))==PARTIAL003
             and bind(failed003/'runner.stderr')==b'','entire original timed-out003 partial and actual failure')
        failed006=partial/'processes/artifact-16998044129-complete-zip'
        r006=json.loads(bind(failed006/'runner.json',RECEIPT006))
        need(r006==old_rows['artifact-16998044129-complete-zip']['process']
             and r006['pid']==2710292 and r006['exit_code']==1 and r006['started'] is True
             and r006['forced_cleanup'] is False and not r006.get('timed_out')
             and r006['stdout_EOF'] is True and r006['stderr_EOF'] is True
             and r006['timeout_seconds']==3600 and not r006.get('error')
             and not r006.get('cleanup_errors') and not r006.get('terminated_process_groups')
             and not r006.get('running_descendants_after_cleanup')
             and dict(bytes=r006['stdout_bytes'],sha256=r006['stdout_sha256'])==PARTIAL006
             and dict(bytes=r006['stderr_bytes'],sha256=r006['stderr_sha256'])==STDERR006
             and c.simple(record(failed006/'runner.stdout'))==PARTIAL006,
             'entire actual006 connection-reset receipt and all99893248 completed bytes')
        error_raw=bind(failed006/'runner.stderr',STDERR006)
        need(error_raw.endswith(b'read: connection reset by peer\n'),
             'observed transport failure is preserved without guessing a timeout or quota failure')
        for directory in (failed003,failed006):
            for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr'):record(directory/name)
        metadata={}
        for run_id,commit,conclusion in (
            (49777691222,'839a9ca9907d1408f54cd138f4d04a0e07be5790','failure'),
            (49794379678,'04fbaa73cb31606e51a7f04dcef1ef8387673fe6','success')):
            suffix='/actions/runs/'+str(run_id)
            directory,receipt=reused('run-'+str(run_id),suffix,True)
            path=directory/'runner.stdout';value=json.loads(bind(path))
            need(value['id']==run_id and value['head_sha']==commit
                 and value['status']=='completed' and value['conclusion']==conclusion,
                 'complete original run metadata and exact original commit')
            metadata[suffix]=c.identity(path)
        directory,receipt=reused('whole-preserver-artifact-list',
            '/actions/runs/49794379678/artifacts?per_page=100',True)
        list_path=directory/'runner.stdout';whole=json.loads(bind(list_path))
        need(whole['total_count']==len(whole['artifacts'])==34,'all34 original official artifacts')
        def range_body(path,start,total):
            before=c.identity(path)
            with path.open('rb') as stream:prefix=stream.read(65536)
            ends=[(prefix.find(marker),marker) for marker in (b'\r\n\r\n',b'\n\n') if marker in prefix]
            need(ends,'complete actual response headers terminate within64KiB')
            at,marker=min(ends,key=lambda row:row[0]);offset=at+len(marker)
            lines=prefix[:at].decode('ascii').splitlines()
            need(re.fullmatch(r'HTTP/\d(?:\.\d)? 206(?: [^\r\n]*)?',lines[0]) is not None,
                 'real final response is206; an ignored Range is never accepted')
            headers={}
            for line in lines[1:]:
                name,colon,value=line.partition(':')
                need(colon and re.fullmatch(r'[!#$%&\x27*+.^_\x60|~0-9A-Za-z-]+',name),
                     'actual syntactically valid response header')
                headers.setdefault(name.lower(),[]).append(value.strip())
            wanted='bytes %d-%d/%d'%(start,total-1,total)
            need(headers.get('content-range')==[wanted]
                 and headers.get('content-length')==[str(total-start)]
                 and before['bytes']-offset==total-start,
                 'actual Content-Range, Content-Length, complete response extent and both EOF')
            need(c.identity(path)==before,'entire raw response remains physically unchanged')
            return offset,dict(status=206,content_range=wanted,content_length=total-start,
                response_header_bytes=offset,response_header_sha256=hashlib.sha256(prefix[:offset]).hexdigest())
        def assembled(old,tail,offset,destination,wanted,create):
            before_old=c.identity(old);before_tail=c.identity(tail)
            before_destination=None if create else c.identity(destination)
            digest=hashlib.sha256();count=0
            with destination.open('xb' if create else 'rb') as output:
                for path,skip in ((old,0),(tail,offset)):
                    with path.open('rb') as source:
                        source.seek(skip)
                        while block:=source.read(c.CHUNK):
                            if create:output.write(block)
                            else:need(output.read(len(block))==block,'existing complete003 ZIP equals all original prefix/tail bytes')
                            digest.update(block);count+=len(block)
                if not create:need(output.read(1)==b'','whole existing reconstructed ZIP has no trailing bytes')
            need(dict(bytes=count,sha256=digest.hexdigest())==c.simple(wanted)
                 and c.simple(c.identity(destination))==c.simple(wanted)
                 and c.identity(old)==before_old and c.identity(tail)==before_tail
                 and (create or c.identity(destination)==before_destination),
                 'all actual prefix and206 tail bytes reconstruct the one exact fixed official ZIP')
        artifacts=[]
        for row in pins['artifacts']:
            suffix='/actions/artifacts/'+str(row['id'])
            directory,receipt=reused('artifact-'+str(row['id'])+'-metadata',suffix,
                                     row['id'] in (16999585935,16999675490))
            path=directory/'runner.stdout';value=json.loads(bind(path))
            found=[item for item in whole['artifacts'] if item['id']==row['id']]
            need(len(found)==1 and value==found[0]
                 and value['id']==row['id'] and value['name']==row['name']
                 and value['size_in_bytes']==row['bytes'] and value['digest']=='sha256:'+row['sha256']
                 and value['expired'] is False and value['workflow_run']['id']==49794379678
                 and value['workflow_run']['head_sha']=='04fbaa73cb31606e51a7f04dcef1ef8387673fe6',
                 'each complete original metadata equals its exact original whole-list row and fixed pin')
            metadata[suffix]=c.identity(path)
            if row['id'] in (16999585935,16999780419):
                directory,receipt=reused('artifact-'+str(row['id'])+'-complete-zip',suffix+'/zip',
                                         row['id']==16999585935)
                cache=directory/'runner.stdout'
                need(c.simple(c.identity(cache))==c.simple(row),'entire already-complete official ZIP pin')
                download=dict(method='whole_prior_successful_download_reused_without_network',
                    real_pid=receipt['pid'],receipt=c.identity(directory/'runner.json'),
                    request_intent=c.identity(directory/'request-intent.json'),
                    stdout=c.identity(cache),stderr=c.identity(directory/'runner.stderr'),
                    exit_code=0,stdout_EOF=True,stderr_EOF=True)
            else:
                if row['id']==16999675490:
                    directory,receipt=reused('artifact-16999675490-range-tail',suffix+'/zip',False,59555840)
                    raw=directory/'runner.stdout';old=failed003/'runner.stdout';start=59555840
                    cache=partial/'artifact-16999675490-complete-reconstructed.zip'
                    create=False;old_receipt=r003
                else:
                    directory=out/'processes/artifact-16998044129-range-tail';directory.mkdir(parents=True,exist_ok=False)
                    command=[str(gh),'api','--include','--header','Range: bytes=99893248-125836065',
                             '--method','GET','repos/'+pins['repository']+suffix+'/zip']
                    intent=dict(argv=command,cwd=str(out),actual_environment_inherited=True,
                        environment_values_not_enumerated=True,original_failed_download_restarted=False,
                        prior_completed_bytes_reused=99893248,requested_remaining_bytes=25942818)
                    c.save(directory/'request-intent.json',intent)
                    receipt=process.execute(command,directory,1800,cwd=out,mirror_stdout=False,
                        mirror_stderr=False,inherit_environment=True)
                    report['actual_new_processes'].append(receipt)
                    need(c.complete_receipt(receipt,command) and receipt['stdout_mirrored'] is False
                         and receipt['actual_environment_inherited'] is True
                         and json.loads(c.read(directory/'runner.json'))==receipt,
                         'actual one new bounded006 range process completes0 with both EOF')
                    for channel in ('stdout','stderr'):
                        need(c.simple(c.identity(directory/('runner.'+channel)))==
                             dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                             'all complete new actual range stdout/stderr')
                    for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr'):
                        record(directory/name)
                    raw=directory/'runner.stdout';old=failed006/'runner.stdout';start=99893248
                    cache=out/'artifact-16998044129-complete-reconstructed.zip'
                    create=True;old_receipt=r006
                offset,public_headers=range_body(raw,start,row['bytes'])
                assembled(old,raw,offset,cache,row,create)
                record(cache)
                download=dict(method='complete_actual_failed_prefix_plus_exact_actual206_tail',
                    complete_zip=c.identity(cache),old_failed_process=old_receipt,old_partial=c.identity(old),
                    actual_successful_range_process=receipt,receipt=c.identity(directory/'runner.json'),
                    request_intent=c.identity(directory/'request-intent.json'),
                    stdout=c.identity(raw),stderr=c.identity(directory/'runner.stderr'),
                    public_verified_response_headers=public_headers,
                    complete_raw_header_retained_privately_at=str(raw),
                    old_failure_reclassified_as_success=False,whole_original_ZIP_bytes_verified=True,
                    already_complete003_reassembled_again=False if not create else None)
            artifacts.append(dict(id=row['id'],pin=row,cache_path=str(cache),
                                  complete_download_authority=download))
            print(json.dumps(dict(event='WHOLE_FIXED_OFFICIAL_ZIP_VERIFIED',artifact_id=row['id'],
                bytes=row['bytes'],sha256=row['sha256'],new_network_download=row['id']==16998044129)),flush=True)
        need(len(report['actual_new_processes'])==1,'only the final25942818-byte tail uses the network')
        c.unchanged(inputs)
        report.update(status='PASS_FOUR_COMPLETE_ORIGINAL_ZIPS_AFTER_EXACT_FINAL006_RANGE',
            complete_source_and_prior_inputs=inputs,complete_process_authorities=authorities,
            metadata=metadata,whole34_artifact_list=c.identity(list_path),artifacts=artifacts,
            all_old_originals_unchanged=True,original_failure_scopes_preserved=True,
            actual_new_GitHub_CI_execution_claimed=False)
        c.save(out/'report.json',report)
        authorities.extend(inputs.values());authorities.append(c.identity(out/'report.json'))
        config=dict(schema='heptatorch.fixed215.official-gh-transport.v4',
            explicit_stage_successor='v6_actual206_final006_after_actual_connection_reset',
            repository=pins['repository'],metadata=metadata,whole_artifact_list=c.identity(list_path),
            complete_gh_process_authorities=authorities,artifacts=artifacts,
            actual_execution_surface='stable-desktop-gh-api',actual_new_GitHub_CI_execution_claimed=False,
            authentication_credential_values_read_or_printed_by_controller=False,
            raw_range_headers_require_private_preservation=True)
        c.save(out/'transport-config.json',config)
        print(json.dumps(dict(status=report['status'],config=c.identity(out/'transport-config.json'),
            complete_artifact_ZIPs=4,new_actual_network_processes=1)),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_EXPLICIT_FINAL006_RANGE_STAGE',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        c.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
