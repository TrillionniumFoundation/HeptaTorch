#!/usr/bin/env python3
"""Bind a new source-only candidate to the unchanged complete paired builder."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--functions',type=int,required=True)
    p.add_argument('--composer',type=Path,required=True)
    p.add_argument('--admission',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    basis=root/'source2760-v2'
    admission=json.loads(a.admission.read_bytes())
    assert admission['functions']==a.functions and admission['parent_functions']==2748
    assert admission['complete_parent_inverse'] and admission['whole_native_callgraph_acyclic']
    assert not admission['runtime_qualified'] and not admission['numerical_qualifications_transferred']
    shutil.copytree(basis,a.output)
    composer=a.composer.read_bytes()
    (a.output/'compose.py').write_bytes(composer)
    proof=json.loads((basis/'paired-build-inverse.json').read_bytes())
    original=(a.output/'basis-paired-build2748.py').read_bytes()
    assert pin(original)==proof['basis']
    text=original.decode()
    for edit in proof['edits']:
        edit['after']=edit['after'].replace('typed-clone-view2760','typed-clone-view'+str(a.functions))
        edit['after']=edit['after'].replace('count == 2760','count == '+str(a.functions))
        edit['after']=edit['after'].replace('VIEW_CHAIN2760','VIEW_CHAIN'+str(a.functions))
        assert text.count(edit['before'])==edit['count'] and edit['after'] not in text
        text=text.replace(edit['before'],edit['after'])
    proof['derived']=pin(text.encode())
    inverse=text
    for edit in reversed(proof['edits']):
        assert inverse.count(edit['after'])==edit['count']
        inverse=inverse.replace(edit['after'],edit['before'])
    assert inverse.encode()==original
    (a.output/'paired-build-derived.py').write_text(text)
    (a.output/'paired-build-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    files={}
    for x in sorted(a.output.rglob('*')):
        if x.is_file():
            raw=x.read_bytes()
            files[x.relative_to(a.output).as_posix()]=pin(raw)
            if x.suffix=='.py':
                ast.parse(raw,filename=str(x));compile(raw,str(x),'exec')
    assert a.composer.read_bytes()==composer
    report=dict(status='PASS_SUCCESSOR_BUILD_SOURCE_PARSE_AND_COMPLETE_INVERSE_ONLY',
                functions=a.functions,files=files,complete_original_builder_inverse=True,
                composer=pin(composer),admission=pin(a.admission.read_bytes()),
                all_cold_build_predicates_unchanged=True,numerical_qualification_transferred=False)
    (a.output.parent/(a.output.name+'-source-report.json')).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
