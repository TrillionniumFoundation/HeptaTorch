"""Correct only the outer reference schema; retain every original family/core predicate."""
from pathlib import Path
import ast,base64,hashlib,json,shutil
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
old=Path('forward_families_exact2504_v1');new=Path('forward_families_exact2504_v2');new.mkdir(exist_ok=False)
for p in old.iterdir():
    if p.is_file():shutil.copy2(p,new/p.name)
edits=[]
p=new/'derive.py';source=p.read_text()
for before,after in [
    ("PARENT_PATH='tests/forward_families_exact2504_v1/entry.py'","PARENT_PATH='tests/forward_families_exact2504_v2/entry.py'"),
    ("report['allow_unverified_local'] is False","report['production_oracle_qualified'] is True")]:
    assert source.count(before)==1 and after not in source
    source=source.replace(before,after);edits.append(dict(before=before,after=after,count=1))
p.write_text(source)
extra='''
## Version 2: actual outer family schema

The five unchanged reference producers record `production_oracle_qualified`, not
an outer `allow_unverified_local` field. The first version therefore completed
actual reference capture but failed before native execution on its new outer
schema check. This successor requires the actual production flag to be exactly
true, the original `allow` argument to be exactly false, and the exact family
script role. The original reader independently checks the actual process mode,
argv, environment, complete installation and eleven normalized core predicates.

Only the new boundary check and the actual versioned parent path change.
`read_reference` stays byte-identical, as do the frozen reference producers,
all numerical comparators, Owner checks and resource controls. Every version-1
source and actual failure retains its original bytes and status. No failed run
is relabeled as a successful native run.
'''
(new/'README.md').write_bytes((new/'README.md').read_bytes()+extra.encode())
rows=[]
for p in sorted(old.iterdir()):
    if not p.is_file():continue
    before=p.read_bytes();after=(new/p.name).read_bytes();inverse=after
    if p.name=='README.md':assert inverse.endswith(extra.encode());inverse=inverse[:-len(extra.encode())]
    if p.name=='derive.py':
        for e in reversed(edits):
            assert inverse.count(e['after'].encode())==1
            inverse=inverse.replace(e['after'].encode(),e['before'].encode())
    assert inverse==before
    rows.append(dict(name=p.name,original=identity(before),derived=identity(after),
        edits=edits if p.name=='derive.py' else [],appended_documentation_suffix=extra if p.name=='README.md' else '',whole_inverse_equal=True))
(new/'source-correction-from-v1.json').write_bytes(encoded(dict(status='PASS_ALL_COMPLETE_V1_SOURCE_INVERSES',files=rows,
    original_normalized_core_reader_unchanged=True,actual_outer_production_flag_checked=True,
    mathematical_and_resource_predicates_unchanged=True,prior_attempts_reclassified=False)))
for p in new.glob('*.py'):ast.parse(p.read_bytes())
scope={'__file__':str((new/'derive.py').resolve()),'__name__':'forward_family_v2_whole_derivation'}
exec(compile((new/'derive.py').read_bytes(),str(new/'derive.py'),'exec'),scope)
proofs={}
for family in scope['FAMILIES']:
    _,numerical=scope['derive'](family);raw,proof=scope['derive_custody'](family)
    assert scope['functions'](raw)['read_reference']==scope['functions']((new/'basis-custody.py').read_bytes())['read_reference']
    assert proof['changed_functions']==['read']
    proofs[family]=dict(numerical=numerical,custody=proof)
Path('forward_families2504_v2_source_proof.json').write_bytes(encoded(proofs))
before=Path('forward_families2504_v1_stage_body.py').read_bytes();body=before.decode();stage_edits=[]
for a,b in [("ROOT=Path('/data/heptatorch-26f138-forward-families-exact2504-v1')","ROOT=Path('/data/heptatorch-26f138-forward-families-exact2504-v2')"),
            ("package=repo/'tests/forward_families_exact2504_v1'","package=repo/'tests/forward_families_exact2504_v2'")]:
    assert body.count(a)==1 and b not in body;body=body.replace(a,b);stage_edits.append(dict(before=a,after=b,count=1))
after=body.encode();inverse=after
for e in reversed(stage_edits):
    assert inverse.count(e['after'].encode())==1;inverse=inverse.replace(e['after'].encode(),e['before'].encode())
assert inverse==before
Path('forward_families2504_v2_stage_body.py').write_bytes(after);ast.parse(after)
Path('forward_families2504_v2_stage_inverse.json').write_bytes(encoded(dict(status='PASS_COMPLETE_V1_STAGE_BODY_INVERSE',
    original=identity(before),derived=identity(after),edits=stage_edits,whole_inverse_equal=True)))
files=[]
for p in sorted(new.iterdir()):
    if p.is_file():
        raw=p.read_bytes();files.append(dict(name=p.name,**identity(raw),content_base64=base64.b64encode(raw).decode()))
program=('PAYLOAD='+repr(dict(files=files))+'\n'+body).encode();ast.parse(program)
Path('forward_families2504_v2_stage_program.py').write_bytes(program)
print(json.dumps(dict(status='PASS_WHOLE_V1_SOURCE_INVERSE_AND_ALL_FIVE_UNCHANGED_CORE_READERS',files=len(files),program=identity(program))))
