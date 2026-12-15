#!/usr/bin/env python3
"""Build only the new durable diagonal60005 successor with the fixed image16 tool.

The complete new SOURCE report is bound before the original partition and image16
portable builder are invoked unchanged. This does not execute the new runtime.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / 'repository'
OUT = ROOT / 'own-cold-v2'
SOURCE = '1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f'
MANIFEST = '1208cb4fde69bfe00d2f42866c602a670618abaf408240fb3d5957e719a9f5d9'
PREFIX = 'diagonal_backward60005_successor_v2'
SOURCE_LOCK = '5ea8870759f3669c11cdca09b50df4bb0feed084181f01b0037fbc8b3ab837fa'
FIXED = {
 'tools/current_runtime/linker_image16_v1/portable.py': '2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d',
 'tools/current_runtime/linker_image16_v1/native-lock.json': '90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38',
 'tools/current_runtime/linker_input32_v1/portable.py': 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a',
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead',
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': 'ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de',
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865',
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e',
 'tools/stack_budget/inspect_stack.py': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92',
 'tests/current_runtime_process.py': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
 'tests/native_extensions_v3/cold_pair.py': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58',
}
TOOLS = {
 'stack-module-compiler': 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f',
 'generator-session-linker-image16': '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68',
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


def signature(s):
    return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)


def read(path, expected=None):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1, 'single-link ordinary file '+str(path))
    raw=path.read_bytes()
    need(signature(path.lstat())==signature(before) and len(raw)==before.st_size, 'stable complete input '+str(path))
    need(expected is None or pin(raw)['sha256']==expected, 'exact complete input identity '+str(path))
    return raw


def dump(path, value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with Path(path).open('xb') as stream:
        stream.write(raw)
    need(read(path)==raw, 'complete report readback')
    return pin(raw)


def module(path, name):
    raw=read(path)
    result=types.ModuleType(name)
    result.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-report-sha256',required=True)
    parser.add_argument('--cold-source-lock-sha256',required=True)
    args=parser.parse_args()
    need(re.fullmatch(r'[0-9a-f]{64}',args.source_report_sha256)
         and re.fullmatch(r'[0-9a-f]{64}',args.cold_source_lock_sha256),
         'explicit actual SOURCE and frozen cold-source lock digests')
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated Python with original assertions')
    need(not OUT.exists(), 'new independent output')
    OUT.parent.resolve(strict=True)
    capacity=os.statvfs(OUT.parent)
    need(capacity.f_bavail*capacity.f_frsize>=512*1024**2, 'unchanged local512MiB minimum capacity')
    bound={}
    def bind(path, expected=None):
        raw=read(path,expected)
        if path in bound:
            need(bound[path]==raw,'unchanged repeated input')
        bound[path]=raw
        return raw
    for name,expected in FIXED.items():
        bind(REPO/name,expected)
    for name,expected in TOOLS.items():
        bind(ROOT/'tools'/name,expected)
    source_lock=json.loads(bind(ROOT/'source-lock.json',SOURCE_LOCK))
    need(source_lock['schema']=='heptatorch.diagonal60005.successor-source-lock.v2'
         and len(source_lock['files'])==49,'complete frozen new SOURCE49')
    for relative,expected in source_lock['files'].items():
        path=Path(relative)
        need(not path.is_absolute() and str(path)==relative and '..' not in path.parts,'normalized SOURCE path')
        raw=bind(ROOT/path,expected['sha256'])
        need(pin(raw)==expected,'all complete SOURCE bytes/SHA/Git')
    need(pin(bound[ROOT/'aggregate.hepta'])==dict(bytes=7403374,sha256=SOURCE,
         git_blob_sha1='23b79aa21208882ad4c31f6707b385f0969a31a4'),'own successor complete identity')
    bind(ROOT/'expected-manifest.json',MANIFEST)
    source_root=ROOT/'source-execution-v2'
    source_report_raw=bind(source_root/'report.json',args.source_report_sha256)
    source_report=json.loads(source_report_raw)
    need(source_report['schema']=='heptatorch.diagonal60005.successor-SOURCE.v2'
         and source_report['status']=='PASS_NEW_SOURCE_ONLY'
         and source_report['candidate']==pin(bound[ROOT/'aggregate.hepta'])
         and source_report['functions']==2379 and source_report['blocks']==25247
         and source_report['instructions']==102837 and source_report['units']==43
         and source_report['finite_recipes']==132 and source_report['complete_parent_inverse']
         and source_report['unchanged_noncommand_parent_bodies']==2363
         and source_report['all_inputs_unchanged']
         and not source_report['prior_local2379_source_inherited']
         and not source_report['native_executed'] and not source_report['Torch_executed']
         and not source_report['compiler_executed'],'actual independent SOURCE success only')
    need(set(source_report['inputs'])==set(source_lock['files']),'all actual SOURCE inputs')
    for relative,record in source_report['inputs'].items():
        path=ROOT/relative
        need({k:record[k]for k in ('bytes','sha256','git_blob_sha1')}==pin(bound[path]),
             'actual SOURCE input bytes')
        info=path.lstat()
        actual=[info.st_dev,info.st_ino,info.st_mode,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns]
        need(actual==record['physical'],'actual SOURCE input physical identity unchanged')
    for relative,record in source_report['outputs'].items():
        path=Path(relative)
        need(not path.is_absolute() and str(path)==relative and '..' not in path.parts,
             'normalized original SOURCE output path')
        raw=bind(source_root/path,record['sha256'])
        need(pin(raw)=={k:record[k]for k in ('bytes','sha256','git_blob_sha1')},
             'complete actual SOURCE output')
        info=(source_root/path).lstat()
        actual=[info.st_dev,info.st_ino,info.st_mode,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns]
        need(actual==record['physical'],'actual SOURCE output physical identity unchanged')
    need(bound[source_root/'partition/manifest.json']==bound[ROOT/'expected-manifest.json'],
         'actual new Python manifest still byte exact')
    original_source_process=source_report['original_SOURCE_process']
    need(original_source_process['exit_code']==0 and original_source_process['stdout_EOF']
         and original_source_process['stderr_EOF'] and original_source_process['stderr_bytes']==0
         and not any(original_source_process.get(k) for k in
             ('forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),
         'whole original SOURCE child terminal')
    cold_lock=json.loads(bind(ROOT/'cold-source-v2/lock.json',args.cold_source_lock_sha256))
    need(cold_lock['schema']=='heptatorch.diagonal60005.frozen-cold-source.v2'
         and len(cold_lock['files'])==24,'complete own cold24 source lock')
    for relative,expected in cold_lock['files'].items():
        path=Path(relative)
        need(not path.is_absolute() and str(path)==relative and '..' not in path.parts,'normalized cold source path')
        raw=bind(ROOT/path,expected['sha256'])
        need(pin(raw)==expected,'whole frozen cold input')
    need(Path(__file__).resolve(strict=True)==ROOT/'cold-source-v2/build.py'
         and read(Path(__file__))==bound[ROOT/'cold-source-v2/build.py'],
         'exact invoked cold controller')
    OUT.mkdir()
    report=dict(schema='heptatorch.diagonal60005.successor.own-cold.v2',status='STARTED',
                source=pin(bound[ROOT/'aggregate.hepta']), fixed_main='6d117db685b11021665edcd9c877fc85bae251b6',
                source_functions=2379,source_units=43,tool_processes=44,complete_artifacts=135,
                actual_SOURCE=pin(source_report_raw),argv=sys.argv,orig_argv=sys.orig_argv,
                prior_local2379_source_inherited=False,
                compiler_executed=False,linker_executed=False,result_executable_executed=False,
                torch_executed=False,runtime_qualified=False,qualification_transferred=False,
                capacity_free_bytes=capacity.f_bavail*capacity.f_frsize,processes=[])
    try:
        for path,raw in bound.items():
            relative=path.relative_to(ROOT)
            frozen=OUT/'complete-inputs'/relative
            frozen.parent.mkdir(parents=True,exist_ok=True)
            with frozen.open('xb') as stream:
                stream.write(raw)
            need(read(frozen)==raw,'whole input frozen')
        supervisor=module(REPO/'tests/current_runtime_process.py','original_diagonal60005_process_supervisor')
        def child(name, argv, timeout):
            directory=OUT/'processes'/name
            directory.mkdir(parents=True,exist_ok=False)
            receipt=supervisor.execute(argv,directory,timeout,cwd=REPO)
            report['processes'].append(dict(name=name,directory=str(directory),receipt=receipt))
            need(receipt.get('exit_code')==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and not receipt.get('forced_cleanup') and not receipt.get('execution_error')
                 and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup')
                 and receipt['stderr_bytes']==0, 'complete successful original process '+name)
        base=REPO/'tools/current_runtime/integrated_is_set_to1317_v1'
        child('partition',[sys.executable,'-I','-S','-B',str(base/'partition_portable.py'),
             '--runtime',str(ROOT/'aggregate.hepta'),'--rng',str(base/'rng03.hepta'),
             '--owners',str(base/'owners.hepta'),'--name','diagonal-backward60005-successor-v2',
             '--prefix',PREFIX,'--output',str(OUT/'partition')],120)
        manifest=read(OUT/'partition/manifest.json',MANIFEST)
        need(manifest==bound[ROOT/'expected-manifest.json'],'all43 freshly repartitioned unit pins')
        report['compiler_stage_attempted']=True
        child('native',[sys.executable,'-I','-S','-B',str(REPO/'tools/current_runtime/linker_image16_v1/portable.py'),
             '--manifest',str(OUT/'partition/manifest.json'),'--source-root',str(OUT/'partition'),
             '--compiler',str(ROOT/'tools/stack-module-compiler'),
             '--linker',str(ROOT/'tools/generator-session-linker-image16'),
             '--output',str(OUT/'native')],2100)
        build_raw=read(OUT/'native/build.json')
        build=json.loads(build_raw)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE
             and build['functions']==build['complete_core_bodies_matched']==2379
             and build['blocks']==25247 and build['instructions']==102837
             and build['units_planned']==43 and len(build['processes'])==44
             and not build['objects_reused'] and build['all_inputs_unchanged'], 'complete own fresh43 build')
        report['compiler_executed']=True
        need(build['limits']['parameters']==16 and build['limits']['results']==3
             and build['limits']['image_bytes']==16777216 and build['limits']['link_bytes']==33554432
             and build['linker_sha256']==TOOLS['generator-session-linker-image16']
             and build['linker_image16_derivation']['complete_original_source_inverse'], 'fixed main image16 ownership')
        report['linker_executed']=True
        reader=module(ROOT/'cold-source-v2/artifacts43.py','whole_diagonal60005_artifact_reader')
        actual=reader.bind(OUT/'native',2379,PREFIX,REPO)
        need(actual['units']==43 and len(actual['artifacts'])==135,'full135 actual objects and streams')
        for path,expected in build['inputs'].items():
            need({k:pin(read(path))[k]for k in ('bytes','sha256')}==expected,'every physical builder input rechecked')
        for path,raw in bound.items():
            need(read(path)==raw,'every original input unchanged after build')
        native=read(OUT/'native/heptatorch')
        need(pin(native)['sha256']==build['native_sha256'] and len(native)==build['native_bytes']
             and len(native)<=16777216,'complete own native image')
        report.update(status='PASS_OWN_DIAGONAL60005_COLD_ONLY',native=pin(native),build_report=pin(build_raw),
                      actual_artifact_binding=actual,all_inputs_unchanged=True,
                      artifact_reader_proof=reader.proof(REPO))
    except BaseException as error:
        report.update(status='FAIL_OWN_DIAGONAL60005_COLD',error_type=type(error).__name__,error=str(error))
        raise
    finally:
        report['inputs']={str(path):pin(raw) for path,raw in bound.items()}
        dump(OUT/'report.json',report)
    print(json.dumps({k:report[k]for k in ('status','source','native','source_units','tool_processes','complete_artifacts','runtime_qualified')},sort_keys=True))


if __name__=='__main__':
    main()
