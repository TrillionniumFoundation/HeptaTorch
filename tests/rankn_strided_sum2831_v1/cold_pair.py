#!/usr/bin/env python3
"""Bind and compare both actual 54-unit cold builds, including all external inputs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SOURCE='b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
NATIVE='adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
PROFILE=dict(functions=2831,units=54,prefix='hiatypedseed2831',source=SOURCE,native=NATIVE,
             linker='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')

def need(value,message):
    if not value:raise ValueError(message)

def pin(path):
    b=Path(path).read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def load(path,name):
    before=pin(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,'complete imported source unchanged')
    return module

def top_binding(root):
    original=(root/'build.json').read_bytes();top=json.loads(original)
    need(top['status']=='PASS_COMPLETE_NATIVE_BUILD_ONLY' and top['functions']==2831
         and top['units']==54 and top['native_processes']==55
         and top['objects_reused'] is False and top['all_inputs_unchanged'] is True,
         'entire actual 54-unit cold build')
    for key,path in [('source',root/'aggregate.hepta'),('native',root/'native/heptatorch'),
                     ('source_admission',root/'source-admission.json'),('native_build',root/'native/build.json')]:
        need(pin(path)=={k:top[key][k] for k in ('bytes','sha256')},'whole top receipt binding: '+key)
    before=json.loads((root/'inputs-before.json').read_bytes())
    after=json.loads((root/'inputs-after.json').read_bytes())
    actual={p:pin(p) for p in before}
    need(len(before)==14 and before==after==actual,'every actual external input re-read')
    composer=load(Path(top['composer']['path']),'combined2831_pair_source_composer')
    combined,admission=composer.compose(Path(top['parent']['path']))
    need(combined==(root/'aggregate.hepta').read_bytes()
         and admission==json.loads((root/'source-admission.json').read_bytes())
         and admission['complete_parent_source_inverse'] is True
         and admission['complete_second_parent_source_inverse'] is True
         and admission['complete_common_ancestor_source_inverse'] is True,
         'both complete parent and common ancestor source inverses')
    need(len(top['processes'])==3,'all three actual outer processes')
    for process,name in zip(top['processes'],('compose','partition','cold-native')):
        directory=root/'processes'/name
        need(process==json.loads((directory/'terminal.json').read_bytes())
             and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
             and process['timed_out'] is False
             and process['stdout']==pin(directory/'stdout')
             and process['stderr']==pin(directory/'stderr') and process['stderr']['bytes']==0,
             'actual outer child and both whole streams: '+name)
    need((root/'build.json').read_bytes()==original,'whole top receipt unchanged')
    return dict(top=pin(root/'build.json'),inputs=actual,source_admission=pin(root/'source-admission.json'))

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('first','second','reader-root','output'):p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'Python -I -S -B with assertions enabled')
    first=args.first.resolve(strict=True);second=args.second.resolve(strict=True)
    reader=load(args.reader_root/'tools/current_runtime/linker_image16_v1/application_reader.py','pair2831_original_reader')
    reader.PROFILES['combined2831']=PROFILE.copy()
    before=[top_binding(first),top_binding(second)]
    bounds=[reader.bind(first/'native','combined2831'),reader.bind(second/'native','combined2831')]
    original,proof=reader.reader('combined2831')
    pair=original.check(first/'native',second/'native',2831,PROFILE['prefix'])
    need(pair['status']=='PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY'
         and pair['compared_files']==168 and pair['shared_artifact_inodes_rejected'] is True,
         'all 168 complete physical native artifact pairs')
    need(bounds==[reader.bind(first/'native','combined2831'),reader.bind(second/'native','combined2831')]
         and before==[top_binding(first),top_binding(second)],'all source and artifacts unchanged after full comparison')
    report=dict(status='PASS_COMBINED2831_COMPLETE_COLD_PAIR',schema='heptatorch.combined2831.cold-pair.v1',
                pair=pair,artifact_reader_inverse=proof,top_bindings=before,
                complete_parent_and_second_parent_source_inverses=True,external_inputs_per_build=14,
                outer_processes_per_build=3,actual_native_artifact_pairs=168,
                native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('pair','artifact_reader_inverse','top_bindings')}))

if __name__=='__main__':main()
