#!/usr/bin/env python3
"""Verify the complete prior35 files and every explicit new source inverse."""
import argparse
import ast
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import types

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError('complete Generator3632 source: '+message)
def ident(raw):return dict(bytes=len(raw),sha256=sha(raw))
def module(path):
    result=types.ModuleType('complete_generator_source_'+path.stem)
    result.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result
def verify(root):
    root=Path(root).resolve(strict=True)
    lock=json.loads((root/'source-lock.json').read_bytes())
    inventory={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    need(inventory==set(lock['files'])|{'source-lock.json'} or inventory==set(lock['files'])|{'source-lock.json','publication-manifest.json'},
         'complete source population without hidden additions')
    for name,pin in lock['files'].items():
        p=root/name;need(p.is_file()and not p.is_symlink()and ident(p.read_bytes())=={k:pin[k]for k in ('bytes','sha256')}
            and p.stat().st_mode&0o7777==pin['mode'],'complete whole source and mode '+name)
        if p.suffix=='.py':ast.parse(p.read_bytes())
    parent=root/'parent-owner-v2'
    raw=(parent/'publication-manifest.json').read_bytes()
    need(ident(raw)==dict(bytes=9604,sha256='0512e7d50e8d8854150a2fd70556e18800cdd56a646d2b9091bd640169808706'),
         'complete published prior35 source manifest')
    manifest=json.loads(raw);need(len(manifest['files'])==35,'all35 prior source members')
    for row in manifest['files']:
        need(ident((parent/row['path']).read_bytes())=={k:row[k]for k in ('bytes','sha256')},'all complete prior v2 members')
    parent_proof=module(parent/'verify.py').verify(parent)
    image_pins=json.loads((root/'current31-image-observation.json').read_bytes())
    image_report=gzip.decompress(base64.b64decode(b''.join(
        (root/'current31-image-preparation-report.json.gz.b64').read_bytes().split()),validate=True))
    need(ident(image_report)==dict(bytes=271014,sha256='2e46142af8a47b1eb778039dde34716d02e052a7a7eccf213ceaf0e82f69f8ad'),
         'entire original current31 image-preparation report')
    prepared=json.loads(image_report)
    need(prepared['status']=='PASS_CURRENT31_ORIGINAL_PROBE_AND_REORDERED_LINKS_ONLY'
         and prepared['actual_native_processes']==3 and prepared['all_inputs_unchanged'] is True
         and prepared['application_or_Torch_executed'] is False and prepared['original_cases_executed'] is False
         and image_pins['probe']==prepared['probe']and image_pins['reordered']==prepared['reordered'],
         'source image pins bind the complete actual tool-only report without mathematical transfer')
    expected=['compile-original-probe','link-current31-original-probe','link-current31-reordered-entropy']
    need([row['label']for row in prepared['processes']]==expected
         and all(row['started']and row['exit_code']==0 and row['stdout_EOF']and row['stderr_EOF']
                 and not row['timed_out']and row['deadline_seconds']==30
                 and row['actual_proc_exe']==row['tool']for row in prepared['processes']),
         'all three complete actual original thirty-second tool processes')
    derive=module(root/'derive.py');tool=root/'candidate-files'/derive.TOOL_DIRECTORY
    files,proof=derive.candidate_sources(parent,(tool/'basis-source.py').read_bytes(),
        {name:(tool/('basis-process_population.py'if name=='process_population.py'else name)).read_bytes()
         for name in ('common.py','process_births.py','process_population.py')},
        (tool/'historical.py').read_bytes(),(tool/'original-admission.py').read_bytes(),
        image_pins)
    need(json.loads((root/'source-inverse.json').read_bytes())==proof,'whole independently regenerated source inverse')
    actual={p.relative_to(root/'candidate-files').as_posix():p.read_bytes()
            for p in(root/'candidate-files').rglob('*')if p.is_file()}
    need(actual==files and len(actual)==19,'every whole installed candidate source independently regenerated')
    prep=json.loads((root/'preparer-inverse.json').read_bytes())
    before=(parent/'prepare.py').read_bytes();after=(root/'prepare.py').read_bytes()
    need(ident(before)==prep['original']and ident(after)==prep['derived'],'complete old and new assembly program')
    inverse=after.decode()
    for row in reversed(prep['edits']):
        need(row['count']==1 and inverse.count(row['after'])==1,'one complete assembly inverse anchor')
        inverse=inverse.replace(row['after'],row['before'],1)
    need(inverse.encode()==before,'all original complete source/copy/cold predicates retained in inverse')
    fixture=json.loads((root/'qualifier-fixture-manifest.json').read_bytes())
    packed=base64.b64decode(b''.join((root/'qualifier-fixture.tar.xz.b64').read_bytes().split()),validate=True)
    need(ident(packed)==fixture['archive'],'whole previously generated qualifier source fixture')
    qualifier={};modes={}
    with tarfile.open(fileobj=io.BytesIO(packed),mode='r:xz')as archive:
        members=archive.getmembers();need(len(members)==126,'all126 complete prior qualifier files')
        for member in members:
            name=Path(member.name);need(member.isfile()and not name.is_absolute()and '..'not in name.parts
                and member.name not in qualifier,'unique complete qualifier source member')
            data=archive.extractfile(member).read();row=fixture['files'][member.name]
            need(ident(data)=={k:row[k]for k in ('bytes','sha256')}and member.mode==row['mode'],'full qualifier fixture member')
            qualifier[member.name]=data;modes[member.name]=member.mode
    manifest=json.loads(qualifier.pop('package-manifest.json'));modes.pop('package-manifest.json')
    adapter=module(tool/'source.py')
    overlaid=adapter.portable(qualifier,modes,manifest)
    restored=adapter.restore_portable(*overlaid)
    need(restored==(qualifier,modes,manifest),'all125 complete current3632 qualifier source files round-trip exactly')
    return dict(schema='heptatorch.generator131.current3632-source-verification.v3',
        status='PASS_COMPLETE_PRIOR_SOURCE_AND_EXPLICIT_DUAL_TOOL_SOURCE_INVERSES_ONLY',
        prior_source_files=35,installed_source_files=19,prior_qualifier_files=126,
        new_qualifier_files=len(overlaid[0])+1,parent_complete_source_proof=parent_proof,
        full_tool_adapter_source_inverse=proof,
        complete_original131_qualifier_restored=True,
        original131_comparisons_expectations_and_controls_unchanged=True,
        original_entry_deadline_seconds=30,native_or_Torch_executed=False,
        full_pytorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertions enabled')
    result=verify(Path(__file__).resolve().parent)
    need(not args.output.exists(),'fresh independent source check output')
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k]for k in ('status','prior_source_files','installed_source_files','prior_qualifier_files','new_qualifier_files')},sort_keys=True))
if __name__=='__main__':main()
