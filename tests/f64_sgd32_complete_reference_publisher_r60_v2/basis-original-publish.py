#!/usr/bin/env python3
"""Prepare and fully POST/GET immutable Git objects; never update any ref."""
import argparse
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
CAPTURE=Path('/data/heptatorch-half47-lowrank8-v5-v6-complete-capture-v1')
GH_SOURCE=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/source')
REPOSITORY='TrillionniumFoundation/HeptaTorch'
REPO_ROOT='reports/half47_lowrank8_common2662_v6_complete'
COMMON_SHA='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
if hashlib.sha256((HERE/'common.py').read_bytes()).hexdigest()!=COMMON_SHA:
    raise AssertionError('entire original common before publisher import')
spec=importlib.util.spec_from_file_location('capture_publisher_complete_common',HERE/'common.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
need=C.need
def git_pin(raw):
    return dict(**C.bytes_pin(raw),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    completed=[]
    report=dict(status='RUNNING',repository=REPOSITORY,main_ref_changed=False,
        native_reexecuted=False,Torch_executed=False,actual_network_processes=[])
    try:
        need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
             'real isolated immutable-object publication controller')
        inputs=C.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(C.source_manifest(GH_SOURCE,'b7348f93d1332ed10191bf9cd38f307843762a02777eecd31a7c420265f76cb6'))
        derive=C.module(GH_SOURCE/'derive-process.py','capture_git_exact_gh_process_inverse')
        body,inverse=derive.derive(C.read(GH_SOURCE/'basis-process-v2.py'))
        need(body==C.read(GH_SOURCE/'gh-process.py')
             and C.encode(inverse)==C.read(GH_SOURCE/'process-inverse.json'),
             'whole original gh-only process source and exact inverse')
        process=C.module(GH_SOURCE/'gh-process.py','capture_git_original_gh_pidfd')
        capture=json.loads(C.read(CAPTURE/'run/report.json'))
        need(capture['status']=='PASS_ALL_V5_FAILURE_AND_V6_NATIVE8_PURE_ORIGINALS_CAPTURED_AND_PACKET_RESTORED'
             and capture['complete_original_files']==559 and capture['complete_original_bytes']==90402502
             and capture['prior_v5_remains_failed'] is True
             and capture['original47_qualified'] is False and capture['original239_qualified'] is False,
             'complete existing physical capture scope and old failure preserved')
        population=C.physical_files(CAPTURE)
        selected={name:path for name,path in population.items() if not name.startswith('run/restored/')}
        originals={str(path):C.identity(path) for path in selected.values()}
        restored=json.loads(C.read(CAPTURE/'run/restored-restore-report.json'))
        need(restored['files']==559 and restored['logical_bytes']==90402502
             and restored['qualification_replayed'] is False and restored['original_absolute_paths_read'] is False,
             'whole previous reconstruction scope; duplicate tree is not a new unique original')
        objects={}
        def object_file(relative,raw,local=None):
            C.safe(relative)
            pin=git_pin(raw)
            if relative in objects:
                need(objects[relative]['pin']==pin,'same immutable repository path has identical bytes')
                return dict(repository_relative=relative,**pin)
            if local is None:
                local=out/'objects'/relative;local.parent.mkdir(parents=True,exist_ok=True)
                with local.open('xb') as target:target.write(raw)
            need(C.read(local,C.simple(pin))==raw,'all newly prepared physical object bytes')
            objects[relative]=dict(path=Path(local),pin=pin,identity=C.identity(local))
            return dict(repository_relative=relative,**pin)
        rows=[]
        for name,path in sorted(selected.items()):
            original=originals[str(path)]
            representations=[]
            if original['bytes']<=393216:
                raw=C.read(path)
                try:raw.decode('utf-8')
                except UnicodeDecodeError:plain=False
                else:plain=True
            else:plain=False
            if plain:
                piece=object_file('files/'+name,raw,path)
                representations.append(dict(**piece,encoding='utf-8',raw_offset=0,raw_pin=C.bytes_pin(raw)))
            else:
                offset=0
                with path.open('rb') as source:
                    while raw:=source.read(393216):
                        piece=object_file('segments/'+original['sha256']+'/%05d.b64'%len(representations),
                                          base64.b64encode(raw)+b'\n')
                        representations.append(dict(**piece,encoding='base64-ascii',raw_offset=offset,
                                                    raw_pin=C.bytes_pin(raw)))
                        offset+=len(raw)
                need(offset==original['bytes'],'whole large original file consumed through EOF')
            rows.append(dict(relative_path=name,original_path=str(path),
                bytes=original['bytes'],sha256=original['sha256'],mode=original['mode'],
                original_identity=original['identity'],original_nlink=original['nlink'],
                representations=representations))
        selection=dict(schema='heptatorch.Half47.complete559-capture-Git-transport.v1',
            original_capture_root=str(CAPTURE),selected_files=len(rows),files=rows,
            original_packet_files=559,original_packet_logical_bytes=90402502,
            original_packet_compressed_bytes=8040644,
            original_packet_compressed_sha256='b4a794167f3760e9a86098cba0ff794c81edcdb911b34fe5ff881f09d1ac5cf4',
            unchanged_packet_manifest_sha256='2b7357f519d1776fae35a6b0fc5c62817d4bbf084fb4eff59f7a595cb6a51a58',
            excluded_only_reconstructed_duplicate=dict(root=str(CAPTURE/'run/restored'),
                files=559,bytes=90402502,reproduced_by_exact_selected_immutable_packet=True),
            raw_segment_size=393216,original_modes_preserved=True,native_reexecuted=False,
            Torch_executed=False,qualification_replayed=False)
        object_file('physical-selection.json',C.encode(selection))
        for path in sorted(HERE.iterdir()):
            need(path.is_file() and not path.is_symlink(),'only complete ordinary current publisher source files')
            object_file('source/'+path.name,C.read(path),path)
        C.unchanged(originals);C.unchanged(inputs)
        need(set(C.physical_files(CAPTURE))==set(population),'entire original capture population unchanged')
        for key,value in objects.items():need(C.identity(value['path'])==value['identity'],'all prepared objects physically stable')
        gh=Path('/usr/bin/gh').resolve(strict=True);inputs[str(gh)]=C.identity(gh)
        (out/'verified').mkdir()
        def api(label,command):
            directory=out/'api'/label;directory.mkdir(parents=True,exist_ok=False)
            C.save(directory/'request-intent.json',dict(argv=command,cwd=str(out),
                actual_environment_inherited=True,environment_values_not_enumerated=True))
            receipt=process.execute(command,directory,300,cwd=out,mirror_stdout=False,
                mirror_stderr=False,inherit_environment=True)
            report['actual_network_processes'].append(dict(label=label,receipt=receipt))
            need(C.complete_receipt(receipt,command) and receipt['stdout_mirrored'] is False
                 and receipt['actual_environment_inherited'] is True
                 and json.loads(C.read(directory/'runner.json'))==receipt,
                 'complete actual immutable Git API process, true argv, no cleanup, both EOF')
            for channel in ('stdout','stderr'):
                need(C.simple(C.identity(directory/('runner.'+channel)))==
                    dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                    'all complete original Git API stdout/stderr bytes')
            return json.loads(C.read(directory/'runner.stdout')),directory
        for index,(relative,value) in enumerate(sorted(objects.items())):
            raw=C.read(value['path'],C.simple(value['pin']))
            request=out/'requests'/('%04d.json'%index);request.parent.mkdir(parents=True,exist_ok=True)
            C.save(request,dict(encoding='utf-8',content=raw.decode('utf-8')))
            created,postdir=api('%04d-post'%index,[str(gh),'api','--method','POST',
                'repos/'+REPOSITORY+'/git/blobs','--input',str(request)])
            need(created['sha']==value['pin']['blob'],'complete expected immutable Git blob created')
            fetched,getdir=api('%04d-get'%index,[str(gh),'api','--method','GET',
                'repos/'+REPOSITORY+'/git/blobs/'+value['pin']['blob']])
            need(fetched['sha']==value['pin']['blob'] and fetched['encoding']=='base64',
                 'complete immutable GET response names the same blob')
            decoded=base64.b64decode(''.join(fetched['content'].splitlines()),validate=True)
            need(decoded==raw and git_pin(decoded)==value['pin'] and fetched['size']==len(raw),
                 'full GET bytes, SHA256, Git SHA1 and length equal the entire original prepared object')
            row=dict(path=REPO_ROOT+'/'+relative,local_path=str(value['path']),
                **value['pin'],mode='100644',physical_mode=value['identity']['mode'],
                full_GET_verified=True,actual_POST_receipt=C.identity(postdir/'runner.json'),
                actual_GET_receipt=C.identity(getdir/'runner.json'),
                actual_full_GET_response=C.identity(getdir/'runner.stdout'))
            completed.append(row)
            C.save(out/'verified'/('%04d.json'%index),row)
            print(json.dumps(dict(event='COMPLETE_IMMUTABLE_POST_GET',index=index,total=len(objects),
                blob=row['blob'],bytes=row['bytes'],path=row['path'])),flush=True)
        C.unchanged(originals);C.unchanged(inputs)
        need(all(C.identity(v['path'])==v['identity'] for v in objects.values()),'every complete published object unchanged')
        prepared=dict(schema='heptatorch.complete-prepared-publication-map.v1',files=completed,
            complete_capture_scope='559 full originals / 90402502B / old v5 failure and v6 native8+pure8',
            physical_selection_sha256=C.bytes_pin(C.encode(selection))['sha256'],
            original_packet_manifest_sha256=selection['unchanged_packet_manifest_sha256'],
            original_packet_parts_not_modified=True,all_complete_original_bytes_and_modes_preserved=True,
            original47_qualified=False,original239_qualified=False,actual_Torch_comparison_completed=False,
            root_is_only_main_ref_publisher=True)
        C.save(out/'prepared-map.json',prepared)
        report.update(status='PASS_ALL_COMPLETE_IMMUTABLE_GIT_BLOBS_POST_AND_GET',
            files=len(completed),prepared_map=C.identity(out/'prepared-map.json'),complete_source_inputs=inputs,
            complete_capture_originals=originals,all_complete_inputs_unchanged=True)
        C.save(out/'report.json',report)
        print(json.dumps(dict(status=report['status'],files=len(completed),prepared_map=report['prepared_map'])),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_IMMUTABLE_GIT_PUBLISHER',completed_objects=completed,
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        C.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],completed_objects=len(completed),error=report['error'])),flush=True)
        return 1
if __name__=='__main__':raise SystemExit(main())
