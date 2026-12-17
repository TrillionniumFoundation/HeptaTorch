#!/usr/bin/env python3
"""Complete branch24 source, whole original owner inverse and finite recipe admission."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-manifest-sha256',required=True)
    args=p.parse_args()
    m=(HERE/'source-manifest.json').read_bytes()
    need(hashlib.sha256(m).hexdigest()==args.source_manifest_sha256,'whole source manifest fixed before code admission')
    manifest=json.loads(m)
    paths=list(HERE.rglob('*'))
    need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),'ordinary full producer tree')
    need({p.relative_to(HERE).as_posix() for p in paths if p.is_file()}==set(manifest['files'])|{'source-manifest.json'},'all and only full source files')
    files={}
    for name,row in manifest['files'].items():
        raw=(HERE/name).read_bytes();files[name]=raw
        need(pin(raw)=={k:row[k] for k in ('bytes','sha256')}
             and hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()==row['blob'],'entire source pin')
        if name.endswith('.py'):ast.parse(raw,filename=str(HERE/name))
    portability=json.loads(files['portable-source-inverse.json'])
    for row in portability['changed_files']:
        old=files[row['basis']];new=files[row['path']]
        need(pin(old)=={k:row['original'][k] for k in ('bytes','sha256')}
             and pin(new)=={k:row['derived'][k] for k in ('bytes','sha256')},'complete physical portability source pair')
        forward=old.decode()
        for edit in row['edits']:
            need(forward.count(edit['before'])==edit['count'],'complete counted physical-path/image adaptation')
            forward=forward.replace(edit['before'],edit['after'])
        need(forward.encode()==new,'entire new producer is exactly the declared successor')
        reverse=forward
        for edit in reversed(row['edits']):
            need(reverse.count(edit['after'])==edit['count'],'complete physical portability inverse cardinality')
            reverse=reverse.replace(edit['after'],edit['before'])
        need(reverse.encode()==old,'complete old producer recovered without numerical/Owner weakening')
    proof=json.loads(files['owner-derivation.json']);oldproof=json.loads(files['basis-owner-derivation.json'])
    basis=files['basis-complete-chain-owner.py'];source=basis.decode()
    need(pin(basis)==proof['original']==oldproof['original'],'complete original21147-owner source')
    need(proof['edits'][:len(oldproof['edits'])]==oldproof['edits'],'every old typed specialization unchanged')
    for edit in proof['edits']:
        need(source.count(edit['before'])==edit['count'] and edit['after'] not in source,'whole counted owner source edit')
        source=source.replace(edit['before'],edit['after'])
    need(pin(source.encode())==proof['derived'],'complete derived owner source')
    inverse=source
    for edit in reversed(proof['edits']):
        need(inverse.count(edit['after'])==edit['count'],'whole counted owner inverse')
        inverse=inverse.replace(edit['after'],edit['before'])
    need(inverse.encode()==basis,'every original owner predicate recovered')
    part=lambda text:text.split('    def population(',1)[1].split('    def snapshot(',1)[0]
    need(part(source)==part(basis.decode()),'entire Storage/Version/geometry/strong-edge population function is byte-identical')
    expected=lambda text:text.split('        expected = [0] * 84',1)[1].split('        return dict(',1)[0]
    need(expected(source)==expected(basis.decode()),'complete84-word descriptor equation remains byte-identical')
    scope={'__name__':'branch24_source_only_recipes','__file__':str(HERE/'recipes.py')}
    exec(compile(files['recipes.py'],str(HERE/'recipes.py'),'exec'),scope)
    cases=scope['matrix']()
    need(len(cases)==24 and sum(len(c['terminals']) for c in cases)==48,'complete24 independent two-terminal cases')
    need(sum(len(c['nodes']) for c in cases)==144,'complete declared graph population')
    for case in cases:
        nodes=case['nodes']
        paths=set()
        for terminal in case['terminals']:
            at=terminal
            while True:
                paths.add(at)
                if nodes[at]['parent'] is None:break
                at=nodes[at]['parent']
        need(paths==set(range(len(nodes))),'both independent terminal paths cover the complete declared DAG')
        need(sorted(case['release_order'])==list(range(len(nodes))),'exact once-only normal graph release population')
        for contribution in case['contributions']:
            need(all(len(values)==__import__('math').prod(nodes[i]['shape']) and all(type(v) is int and abs(v)<=256 for v in values)
                     for i,values in contribution.items()),'all finite complete exact integer pullbacks are bounded')
    scope={'__name__':'branch24_original_supervisor_source','__file__':str(HERE/'process.py')}
    exec(compile(files['process.py'],str(HERE/'process.py'),'exec'),scope)
    inspect.signature(scope['execute']).bind(['/usr/bin/python3'],HERE/'not-created',1200,cwd=HERE,mirror_stderr=True)
    report=dict(status='PASS_BRANCH24_COMPLETE_SOURCE_INVERSE_AND_LITERAL_MATRIX_ONLY',
        files=len(files),cases=24,graph_nodes=144,independent_terminals=48,
        actual_native_executed=False,actual_Torch_executed=False,
        all_original_owner_population_and84word_equations_byte_identical=True,
        complete_original_owner_inverse=True,original_supervisor_signature_checked=True)
    print(json.dumps(report,sort_keys=True),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
