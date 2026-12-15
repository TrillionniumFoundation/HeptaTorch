#!/usr/bin/env python3
"""Run original strict17 main with explicit retained-archive reads; no product runs."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
    q=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
def write(path,value):
    with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('recovered','native','pure-report','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'strict isolated read-only driver')
    out=a.output.absolute();need(out.parent.is_dir() and not out.exists(),'fresh independent output');out.mkdir()
    repository=a.recovered.resolve(strict=True)/'payload/reference-repository'
    here=repository/'tests/rankn_narrow_copy60002_v1'
    s=load(here/'support.py','original_narrow_reference_support')
    backend=load(HERE/'archive_context.py','retained_narrow_context')
    archive=backend.Archive(a.recovered,s)
    raw=archive.read(here/'compare_reference.py','31ac07bf6c3693ebb3620e672155aef137cbf0f3fb1370c4a2b4fed4f1703dd2')
    original=raw.decode();start=original.index('def reference(');end=original.index('\ndef main():',start)
    d=json.loads((HERE/'reference-derivation.json').read_bytes())
    before=original[start:end];need(before==d['before'],'complete original reference function')
    after=before
    for old,new in d['edits']:
        need(after.count(old)==1,'unique narrow archive read substitution');after=after.replace(old,new)
    need(after==d['after'],'complete derived reference function')
    inverse=after
    for old,new in reversed(d['edits']):need(inverse.count(new)==1,'unique reverse substitution');inverse=inverse.replace(new,old)
    need(inverse==before,'whole original reference function restored')
    m=load(here/'compare_reference.py','original_narrow_strict17')
    m.ARCHIVE=archive;exec(compile(after,str(out/'retained-reference.py'),'exec'),m.__dict__)
    node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='main')
    main_text='\n'.join(original.splitlines()[node.lineno-1:node.end_lineno])+'\n'
    nr=archive.read(a.native/'report.json','e5530f313bb0570a765b2ea6b78a5f85e559574255ac8128140a27e30bd8c77e')
    pr=archive.read(a.pure_report,'824c773e0d8f9b036084e8cdeb28df5b30a071f180c41707e08ad29d3b3039ac')
    q=json.loads(pr)
    need(q['status']=='PASS_COMPLETE_RETAINED_NATIVE_REPLAY' and q['original_report']==dict(bytes=len(nr),sha256=sha(nr)),
         'complete actual own2303 retained replay and native report')
    write(out/'read-derivation.json',dict(original_compare=dict(bytes=len(raw),sha256=sha(raw)),
        complete_before_reference=before,complete_after_reference=after,edits=d['edits'],
        whole_inverse_verified=True,complete_unchanged_main=main_text,
        current_source_sha256='20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f',
        current_ELF_sha256='2a153c1cb2546d8a3a06f4df8e61e3a42b035824ed0394b2857688e518c08c49',
        actual_original_native_report_sha256=sha(nr),actual_original_pure_report_sha256=sha(pr)))
    (out/'original-compare-reference.py').write_bytes(raw);(out/'retained-reference.py').write_text(after)
    old_argv=sys.argv[:]
    try:
        sys.argv=[str(here/'compare_reference.py'),'--repository',str(repository),
            '--reference-capture',str(archive.payload/'capture'),'--native',str(a.native.resolve(strict=True)),
            '--pure-report',str(a.pure_report.resolve(strict=True)),
            '--reference-source-lock-sha256','1bbd4f02e4e1511d1ccea0cb091b37e8c4d4978ce9a2d2c91d670d24d6c81998',
            '--output',str(out/'comparison.json')]
        m.main()
    finally:
        sys.argv=old_argv;write(out/'retained-admission.json',archive.proof())
if __name__=='__main__':main()
