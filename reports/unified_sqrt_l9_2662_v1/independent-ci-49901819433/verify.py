#!/usr/bin/env python3
"""Independently read the entire pinned GitHub Actions artifact without executing it."""
import hashlib,json,stat,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path('/home/agent/heptatorch-root-ci49901819433')
ARCHIVE=ROOT/'artifact.zip'
PREFIX='/home/runner/work/_temp/heptatorch-unified2662-portable/'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,value):
    with (ROOT/name).open('xb') as f:f.write((json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def main():
    archive=ARCHIVE.read_bytes()
    need(identity(archive)==dict(bytes=26352625,sha256='6ac590069480ed93655ebce24d37acb058c100c11f0bbc13cde81e7b3f382658'),'exact downloaded full artifact')
    files={};inventory={}
    with zipfile.ZipFile(ARCHIVE) as z:
        for info in z.infolist():
            path=PurePosixPath(info.filename)
            need(not path.is_absolute() and '..' not in path.parts and str(path)==info.filename and not info.is_dir(),'bounded regular artifact name')
            mode=info.external_attr>>16
            need(not stat.S_ISLNK(mode) and info.filename not in files and not info.flag_bits&1,'no duplicate, encrypted or symlink artifact entry')
            raw=z.read(info)
            need(len(raw)==info.file_size,'complete ZIP entry including CRC check')
            files[info.filename]=raw;inventory[info.filename]=dict(**identity(raw),zip_crc32=info.CRC)
    need(len(files)==434 and sum(len(v) for v in files.values())==157823483,'entire original 434-entry archive')
    manifest=json.loads(files['restored/capsule-manifest.json'])
    need(identity(files['restored/capsule-manifest.json'])==dict(bytes=86221,sha256='9cd0daea5d731495962fa0ae9784e81fc42aac465e321efde977a7248e52dfc2'),'pinned project manifest')
    members=manifest['members'];need(len(members)==207,'all original capsule members')
    for relative,pin in members.items():
        need(identity(files['restored/'+relative])=={k:pin[k] for k in ('bytes','sha256')},'every restored original byte: '+relative)
    restored=json.loads(files['restored/restore-report.json'])
    need(restored['status']=='PASS_COMPLETE_PINNED_CAPSULE_RESTORE' and restored['files']==207 and restored['logical_file_bytes']==84266020 and restored['all_bytes_and_modes_restored'] is True,'original complete restore report')
    need(restored['restored']=={k:{p:r[p] for p in ('bytes','sha256')} for k,r in members.items()},'whole original restore inventory')
    runner=json.loads(files['runner-inputs.json'])
    need(runner['commit']=='859540ca6ba26cdc58da23424b0301a8b091be5d' and runner['run_id']=='49901819433' and runner['run_attempt']=='1','exact independent run and commit')
    need(runner['runner_os']=='Linux' and runner['machine']=='x86_64' and runner['python'].startswith('3.12.'),'observed runner platform')
    build=json.loads(files['rebuilt/native/build.json']);report=json.loads(files['rebuilt/report.json'])
    need(report['status']=='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_160_PRODUCTS' and report['functions']==2662 and report['units']==51,'whole rebuild report')
    need(report['source_sha256']==SOURCE and report['native_sha256']==IMAGE and report['native_processes']==52 and report['coordinator_processes']==2,'exact image and process counts')
    need(report['original_product_inventory_byte_equal'] is True and report['all_capsule_files_unchanged'] is True,'original product and input invariants')
    products=manifest['native_products'];need(len(products)==160 and products==report['complete_products'],'entire product inventory equality')
    for relative,pin in products.items():
        old=files['restored/native/'+relative];new=files['rebuilt/native/'+relative]
        need(old==new and identity(new)==pin,'every byte of every cold product: '+relative)
    for label in ('all_project_inputs','inputs'):
        source=report if label=='all_project_inputs' else build
        for path,pin in source[label].items():
            need(path.startswith(PREFIX),'all project inputs inside actual captured runner root')
            need(identity(files[path[len(PREFIX):]])=={k:pin[k] for k in ('bytes','sha256')},'complete project input: '+path)
    need(len(report['all_project_inputs'])==report['project_input_files']==64 and len(build['inputs'])==59,'all project-input inventories')
    need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['functions']==2662 and build['units_planned']==len(build['units'])==51 and build['objects_reused'] is False,'all newly compiled units')
    need(len(build['processes'])==52 and build['link_exit']==0 and build['native_sha256']==IMAGE,'actual 51 compilers and linker')
    for process in build['processes']:
        name=process['name'];root='rebuilt/native/'
        need(process['started'] is True and process['exit_code']==0 and process['stdout_EOF'] is True and process['stderr_EOF'] is True and process['stderr_bytes']==0,'complete native process: '+name)
        before=files[root+('link.request.bin' if name=='link' else name+'.hepta')]
        after=files[root+('heptatorch' if name=='link' else name+'.o')]
        stderr=files[root+name+'.stderr']
        for role,raw in (('input',before),('stdout',after),('stderr',stderr)):
            need(identity(raw)==dict(bytes=process[role+'_bytes'],sha256=process[role+'_sha256']),'whole native '+role+' stream: '+name)
    for process in report['processes']:
        stage=process['stage'];receipt=process['receipt'];root='rebuilt/processes/'+stage+'/'
        need(json.loads(files[root+'runner.json'])==receipt,'complete original coordinator receipt')
        request=json.loads(files[root+'request.json'])
        need(request['argv']==receipt['argv'],'actual coordinator argument binding')
        need(receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('execution_error') and not receipt.get('error') and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'actual clean coordinator completion')
        for stream in ('stdout','stderr'):
            need(identity(files[root+'runner.'+stream])==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'whole coordinator stream')
    need(report['runtime_qualified'] is False and report['prior_numeric_qualifications_transferred'] is False and report['full_pytorch_rewrite_complete'] is False,'build-only scope preserved')
    result=dict(schema='heptatorch.root.independent-ci434-complete-artifact-readback.v1',status='PASS_COMPLETE_434_CI_FILES_207_INPUTS_160_BYTE_EQUAL_PRODUCTS',
        run_id=49901819433,job_id=153790662672,artifact_id=17049896606,commit=runner['commit'],archive=identity(archive),
        files=434,logical_bytes=157823483,capsule_files=207,capsule_file_bytes=84266020,native_products=160,functions=2662,units=51,native_processes=52,coordinator_processes=2,
        source_sha256=SOURCE,native_sha256=IMAGE,all_files=inventory,all_project_inputs_rechecked=64,
        artifact_zip_permissions_used_as_original_mode_evidence=False,original_runner_restore_mode_assertion_retained=True,
        root_executed_compiler=False,root_executed_native=False,Torch_executed=False,tensor_numerical_qualification=False,default_image_promoted=False,full_pytorch_rewrite_complete=False)
    save('root-complete-artifact-readback.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='all_files'},sort_keys=True))
if __name__=='__main__':main()
