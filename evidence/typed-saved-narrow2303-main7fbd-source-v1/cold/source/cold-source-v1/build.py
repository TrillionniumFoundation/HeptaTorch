#!/usr/bin/env python3
"""Build only the complete fixed2303 candidate with the fixed main image16 tool.

The original partition and image16 portable builder are invoked unchanged.
This process does not execute the resulting runtime or claim numerical credit.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / 'repository'
OUT = ROOT / 'own-execution-v1/own-cold-v1'
SOURCE = '20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f'
MANIFEST = '13c551f27afc9de2cb27fc8a2d778e019cd926357a39a052fb48eee8642d089d'
PREFIX = 'saved60001_narrow60002_main2303_v1'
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
    bind(ROOT/'aggregate.hepta',SOURCE)
    bind(ROOT/'expected-manifest.json',MANIFEST)
    bind(ROOT/'source-report.json','3a4b37676525c6247a1f5ae3c4933f5a428b8e147de0f52d46ce103a0906e027')
    for name in ('build.py','artifacts42.py','whole-inverse.json'):
        bind(ROOT/'cold-source-v1'/name)
    OUT.mkdir()
    report=dict(schema='heptatorch.saved60001.narrow60002.main7fbd.own-cold.v1',status='STARTED',
                source=pin(bound[ROOT/'aggregate.hepta']), fixed_main='7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88',
                source_functions=2303,source_units=42,tool_processes=43,complete_artifacts=132,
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
        supervisor=module(REPO/'tests/current_runtime_process.py','original_main2303_process_supervisor')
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
             '--owners',str(base/'owners.hepta'),'--name','saved60001-narrow60002-main2303-v1',
             '--prefix',PREFIX,'--output',str(OUT/'partition')],120)
        manifest=read(OUT/'partition/manifest.json',MANIFEST)
        need(manifest==bound[ROOT/'expected-manifest.json'],'all42 freshly repartitioned unit pins')
        report['compiler_stage_attempted']=True
        child('native',[sys.executable,'-I','-S','-B',str(REPO/'tools/current_runtime/linker_image16_v1/portable.py'),
             '--manifest',str(OUT/'partition/manifest.json'),'--source-root',str(OUT/'partition'),
             '--compiler',str(ROOT/'tools/stack-module-compiler'),
             '--linker',str(ROOT/'tools/generator-session-linker-image16'),
             '--output',str(OUT/'native')],2100)
        build_raw=read(OUT/'native/build.json')
        build=json.loads(build_raw)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE
             and build['functions']==build['complete_core_bodies_matched']==2303
             and build['blocks']==24661 and build['instructions']==100102
             and build['units_planned']==42 and len(build['processes'])==43
             and not build['objects_reused'] and build['all_inputs_unchanged'], 'complete own fresh42 build')
        report['compiler_executed']=True
        need(build['limits']['parameters']==16 and build['limits']['results']==3
             and build['limits']['image_bytes']==16777216 and build['limits']['link_bytes']==33554432
             and build['linker_sha256']==TOOLS['generator-session-linker-image16']
             and build['linker_image16_derivation']['complete_original_source_inverse'], 'fixed main image16 ownership')
        report['linker_executed']=True
        reader=module(ROOT/'cold-source-v1/artifacts42.py','whole_main2303_artifact_reader')
        actual=reader.bind(OUT/'native',2303,PREFIX,REPO)
        need(actual['units']==42 and len(actual['artifacts'])==132,'full132 actual objects and streams')
        for path,expected in build['inputs'].items():
            need({k:pin(read(path))[k]for k in ('bytes','sha256')}==expected,'every physical builder input rechecked')
        for path,raw in bound.items():
            need(read(path)==raw,'every original input unchanged after build')
        native=read(OUT/'native/heptatorch')
        need(pin(native)['sha256']==build['native_sha256'] and len(native)==build['native_bytes']
             and len(native)<=16777216,'complete own native image')
        report.update(status='PASS_OWN_MAIN2303_COLD_ONLY',native=pin(native),build_report=pin(build_raw),
                      actual_artifact_binding=actual,all_inputs_unchanged=True,
                      artifact_reader_proof=reader.proof(REPO))
    except BaseException as error:
        report.update(status='FAIL_OWN_MAIN2303_COLD',error_type=type(error).__name__,error=str(error))
        raise
    finally:
        report['inputs']={str(path):pin(raw) for path,raw in bound.items()}
        dump(OUT/'report.json',report)
    print(json.dumps({k:report[k]for k in ('status','source','native','source_units','tool_processes','complete_artifacts','runtime_qualified')},sort_keys=True))


if __name__=='__main__':
    main()
