#!/usr/bin/env python3
"""Resume only immutable blobs, retaining every prior terminal and full GET."""
import argparse, base64, hashlib, importlib.util, json, sys, traceback
from pathlib import Path

HERE=Path(__file__).resolve().parent
OLD=Path('/data/heptatorch-half47-lowrank8-v5-v6-complete-publication-v1')
FAILED=OLD/'run-after-core-reset-v2'
GH=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/source')
PENDING=Path('/data/heptatorch-half47-native8-capture-prepared-local-roundtrip-v1/pending-publication-map.json')
PENDING_PIN=dict(bytes=30300,sha256='db40bb41ae0e6863886ded1a019d7f052c6a86481ec80c9f22402494f6e0c0bc')
REPO='TrillionniumFoundation/HeptaTorch'
PREFIX='reports/half47_lowrank8_common2662_v6_complete/'
if hashlib.sha256((HERE/'common.py').read_bytes()).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
    raise AssertionError('whole exact common source')
spec=importlib.util.spec_from_file_location('complete559_resume_common',HERE/'common.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
need=C.need
def gpin(raw):
    return dict(**C.bytes_pin(raw),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def terminal(receipt,argv,code):
    return (receipt.get('started') is True and receipt.get('argv')==argv
        and receipt.get('exit_code')==code and receipt.get('stdout_EOF') is True
        and receipt.get('stderr_EOF') is True and receipt.get('forced_cleanup') is False
        and not any(receipt.get(k) for k in ('timed_out','error','execution_error','cleanup_errors',
                                            'terminated_process_groups','running_descendants_after_cleanup'))
        and receipt.get('actual_environment_inherited') is True
        and receipt.get('stdout_mirrored') is False and receipt.get('stderr_mirrored') is False)
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--source-manifest-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(status='RUNNING',main_ref_changed=False,native_reexecuted=False,Torch_executed=False,
        original_403_and_later_HTTP400_preserved=True,actual_network_processes=[],completed_objects=[])
    inputs={}
    def read(path,pin=None):
        path=Path(path).resolve(strict=True);row=C.identity(path)
        need(str(path) not in inputs or inputs[str(path)]==row,'same whole bound physical source')
        inputs[str(path)]=row
        return C.read(path,pin or C.simple(row))
    def receipt(directory,argv,code):
        value=json.loads(read(directory/'runner.json'))
        need(terminal(value,argv,code),'true immutable API argv, actual terminal and complete two EOF')
        for channel in ('stdout','stderr'):
            raw=read(directory/('runner.'+channel),
                dict(bytes=value[channel+'_bytes'],sha256=value[channel+'_sha256']))
        intent=json.loads(read(directory/'request-intent.json'))
        need(intent['argv']==argv and intent['actual_environment_inherited'] is True
             and intent['environment_values_not_enumerated'] is True,'whole original requested API identity')
        return value
    def decode_get(raw,row,current):
        obj=json.loads(raw)
        need(obj['sha']==row['blob'] and obj['encoding']=='base64' and obj['size']==row['bytes'],
             'complete API GET exact Git identity and extent')
        body=base64.b64decode(''.join(obj['content'].splitlines()),validate=True)
        need(body==current and gpin(body)=={k:row[k] for k in ('bytes','sha256','blob')},
             'all immutable object bytes and independent SHA1/SHA256 equal original')
    try:
        need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
             'actual isolated source controller')
        inputs.update(C.source_manifest(HERE,args.source_manifest_sha256))
        inputs.update(C.source_manifest(OLD/'source','82b65abc6c1e5157805daaba61890036240a3d20f44366f57468fdd3bbb542ba'))
        inputs.update(C.source_manifest(GH,'b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6'))
        need(read(HERE/'basis-publish-v1.py')==read(OLD/'source/publish.py'),'entire previous publisher retained')
        derive=C.module(GH/'derive-process.py','resume_exact_gh_process_inverse')
        body,inverse=derive.derive(read(GH/'basis-process-v2.py'))
        need(body==read(GH/'gh-process.py') and C.encode(inverse)==read(GH/'process-inverse.json'),
             'complete original pidfd source and explicit gh environment inverse')
        process=C.module(GH/'gh-process.py','resume_exact_gh_pidfd')
        pending=json.loads(read(PENDING,PENDING_PIN))
        rows=sorted(pending['files'],key=lambda row:row['path'])
        need(len(rows)==54 and len({r['path'] for r in rows})==54 and all(r['path'].startswith(PREFIX) for r in rows),
             'all and only previously prepared54 immutable objects')
        failed=json.loads(read(FAILED/'failure-report.json'))
        previous=failed['completed_objects']
        need(failed['status']=='FAIL_PRESERVED_IMMUTABLE_GIT_PUBLISHER' and len(previous)==30
             and len(failed['actual_network_processes'])==61
             and failed['main_ref_changed'] is False and failed['native_reexecuted'] is False,
             'actual prior complete30 objects plus one failed31st POST, without rewriting terminal')
        faildir=FAILED/'api/0030-post'
        failed_receipt=json.loads(read(faildir/'runner.json',
            dict(bytes=1133,sha256='f3bcca644316ee959dcd89101c932b4b4640f3b7b5451e8343198e6833f0ec86')))
        need(terminal(failed_receipt,failed_receipt['argv'],1)
             and failed_receipt['pid']==3055739,'original actual HTTP400 process retained')
        need(read(faildir/'runner.stdout',dict(bytes=161,sha256='0e47a9f1508db7a6c412458ef61b8e01e561c1e3fa8ec9dc012efc3fa25242ae'))
             ==b'{"message": "We received a malformed request from your client. Sorry about that. Please try resubmitting your request and contact us if the problem persists."}\r\n',
             'entire actual original HTTP400 response')
        read(faildir/'runner.stderr',dict(bytes=160,sha256='a15f1ebf2deb86c7e35d27a6aecf038b2a990ed75f4fcb804d522c8cef07965a'))
        gh=Path('/usr/bin/gh').resolve(strict=True);read(gh)
        for index,(row,old) in enumerate(zip(rows,previous)):
            need({k:row[k] for k in ('path','bytes','sha256','blob')}==
                 {k:old[k] for k in ('path','bytes','sha256','blob')} and old['full_GET_verified'] is True,
                 'same complete previously finished immutable object')
            current=read(row['local_path'],C.simple(row))
            need(gpin(current)=={k:row[k] for k in ('bytes','sha256','blob')},'complete current local Git input')
            postdir=FAILED/'api'/('%04d-post'%index);getdir=FAILED/'api'/('%04d-get'%index)
            postargv=[str(gh),'api','--method','POST','repos/'+REPO+'/git/blobs','--input',str(FAILED/'requests'/('%04d.json'%index))]
            getargv=[str(gh),'api','--method','GET','repos/'+REPO+'/git/blobs/'+row['blob']]
            pr=receipt(postdir,postargv,0);gr=receipt(getdir,getargv,0)
            need(pr==failed['actual_network_processes'][2*index]['receipt']
                 and gr==failed['actual_network_processes'][2*index+1]['receipt'],
                 'all recorded successful API process receipts wholly joined')
            need(json.loads(read(FAILED/'requests'/('%04d.json'%index)))==
                 dict(encoding='utf-8',content=current.decode('utf-8')),'whole original POST body equals same current object')
            need(json.loads(read(postdir/'runner.stdout'))['sha']==row['blob'],'complete original POST identity')
            decode_get(read(getdir/'runner.stdout'),row,current)
            report['completed_objects'].append(dict(old,local_path=row['local_path'],
                previous_full_GET_bytes_independently_rehashed_and_reused=True))
        print(json.dumps(dict(event='REVERIFIED_ALL30_ORIGINAL_COMPLETE_POST_GET_CACHES',files=30)),flush=True)
        def api(label,argv):
            directory=out/'api'/label;directory.mkdir(parents=True,exist_ok=False)
            C.save(directory/'request-intent.json',dict(argv=argv,cwd=str(out),
                actual_environment_inherited=True,environment_values_not_enumerated=True))
            result=process.execute(argv,directory,300,cwd=out,mirror_stdout=False,mirror_stderr=False,inherit_environment=True)
            report['actual_network_processes'].append(dict(label=label,receipt=result))
            for channel in ('stdout','stderr'):
                read(directory/('runner.'+channel),dict(bytes=result[channel+'_bytes'],sha256=result[channel+'_sha256']))
            need(json.loads(read(directory/'runner.json'))==result,'complete actual API terminal file')
            need(terminal(result,argv,result.get('exit_code')) and result.get('exit_code') in (0,1),
                 'actual API process completed without cleanup or lost streams')
            return result,read(directory/'runner.stdout'),read(directory/'runner.stderr'),directory
        def get(index,row,current,label):
            argv=[str(gh),'api','--method','GET','repos/'+REPO+'/git/blobs/'+row['blob']]
            r,stdout,stderr,directory=api('%04d-%s'%(index,label),argv)
            if r['exit_code']==0:
                need(stderr==b'','successful GET has empty stderr')
                decode_get(stdout,row,current)
                return directory
            value=json.loads(stdout)
            need(value.get('message')=='Not Found' and b'(HTTP 404)' in stderr,
                 'only actual404 permits creating an absent immutable object')
            return None
        for index in range(30,len(rows)):
            row=rows[index];current=read(row['local_path'],C.simple(row))
            need(gpin(current)=={k:row[k] for k in ('bytes','sha256','blob')},'complete unchanged prepared object')
            getdir=get(index,row,current,'reconcile-get')
            postdirs=[]
            if getdir is None:
                request=out/'requests'/('%04d.json'%index);request.parent.mkdir(parents=True,exist_ok=True)
                C.save(request,dict(encoding='utf-8',content=current.decode('utf-8')))
                for attempt in range(2):
                    argv=[str(gh),'api','--method','POST','repos/'+REPO+'/git/blobs','--input',str(request)]
                    pr,stdout,stderr,postdir=api('%04d-post-attempt%d'%(index,attempt),argv);postdirs.append(postdir)
                    if pr['exit_code']==0:
                        need(stderr==b'' and json.loads(stdout)['sha']==row['blob'],'complete successful immutable POST')
                    else:
                        need(b'(HTTP 400)' in stderr and json.loads(stdout).get('message')==
                            'We received a malformed request from your client. Sorry about that. Please try resubmitting your request and contact us if the problem persists.',
                            'only explicit preserved actual HTTP400 may enter one bounded same-input retry')
                    getdir=get(index,row,current,'post%d-get'%attempt)
                    if getdir is not None:break
                    need(pr['exit_code']==1 and attempt==0,'no unconfirmed successful POST or unbounded retry')
                need(getdir is not None,'complete immutable object GET required')
            done=dict(path=row['path'],local_path=row['local_path'],**gpin(current),mode=row['mode'],
                physical_mode=C.identity(row['local_path'])['mode'],full_GET_verified=True,
                actual_POST_receipts=[C.identity(d/'runner.json') for d in postdirs],
                actual_GET_receipt=C.identity(getdir/'runner.json'),
                actual_full_GET_response=C.identity(getdir/'runner.stdout'),
                existing_expected_Git_blob_reconciled_before_any_POST=True)
            report['completed_objects'].append(done)
            (out/'verified').mkdir(exist_ok=True)
            C.save(out/'verified'/('%04d.json'%index),done)
            print(json.dumps(dict(event='COMPLETE_IMMUTABLE_OBJECT_RECONCILED_AND_FULL_GET',
                index=index,total=54,blob=row['blob'],bytes=row['bytes'],path=row['path'])),flush=True)
        need(len(report['completed_objects'])==54,'every original prepared object complete')
        C.unchanged(inputs)
        prepared=dict(schema='heptatorch.complete-prepared-publication-map.v1',files=report['completed_objects'],
            physical_selection_sha256='2038c5285b1da9ba918568670f9d6e2ef75e6ec70e4c900ad50835985bdaaf12',
            original_packet_manifest_sha256='2b7357f519d1776fae35a6b0fc5c62817d4bbf084fb4eff59f7a595cb6a51a58',
            complete_capture_scope='559 full originals / 90402502B / old v5 failure and v6 native8+pure8',
            original_packet_parts_not_modified=True,all_complete_original_bytes_and_modes_preserved=True,
            original47_qualified=False,original239_qualified=False,actual_Torch_comparison_completed=False,
            original403_and_HTTP400_terminals_preserved=True,root_is_only_main_ref_publisher=True)
        report.update(status='PASS_ALL54_COMPLETE_IMMUTABLE_GIT_BLOBS_AFTER_EXPLICIT_HTTP400_RECONCILIATION',
            prepared_map=C.save(out/'prepared-map.json',prepared),complete_inputs=inputs,
            all_complete_inputs_unchanged=True)
        C.save(out/'report.json',report)
        print(json.dumps({k:report[k] for k in ('status','prepared_map')}),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_IMMUTABLE_RESUME_AFTER_HTTP400',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
            complete_inputs=inputs)
        C.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],completed_objects=len(report['completed_objects']),error=report['error'])),flush=True)
        return 1
if __name__=='__main__':raise SystemExit(main())
