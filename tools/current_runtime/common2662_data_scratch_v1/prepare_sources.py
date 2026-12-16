#!/usr/bin/env python3
"""Preserve original predicates while moving only source-replay scratch to data."""
import ast,base64,hashlib,importlib.util,json
from pathlib import Path
from compose_fivefamily_unified2662 import change,ident,enc,need

TEMP_EDITS=[
    ('    import importlib.util\n    path=',
     "    import importlib.util,os,tempfile\n"
     "    scratch=HERE.parents[2]/'scratch-source-replay'\n"
     "    need(str(scratch).startswith('/data/heptatorch-26f138-'),'task-specific data replay directory')\n"
     "    scratch.mkdir(mode=0o700,exist_ok=True)\n"
     "    need(scratch.is_dir() and not scratch.is_symlink() and scratch.resolve()==scratch\n"
     "         and scratch.stat().st_uid==os.getuid(),'ordinary task-owned replay directory')\n"
     "    space=os.statvfs(scratch)\n"
     "    need(space.f_bavail*space.f_frsize>=2*1024**3 and space.f_favail>=10000,\n"
     "         'reserved data bytes and inodes for complete source replay')\n"
     "    path=",1),
    ('    return module.recheck(Path(build_report),Path(source_package))',
     "    previous=tempfile.tempdir\n"
     "    tempfile.tempdir=str(scratch)\n"
     "    try:return module.recheck(Path(build_report),Path(source_package))\n"
     "    finally:tempfile.tempdir=previous",1),
]

def main():
    generator=Path('compose_fivefamily_unified2662.py').read_bytes()
    text=generator.decode();edits=[]
    def replace(a,b,n):
        nonlocal text
        need(text.count(a)==n,'counted complete generator change '+a)
        text=text.replace(a,b);edits.append((a,b,n))
    replace("PACKAGE='forward_families_unified2662_v1'","PACKAGE='forward_families_unified2662_v2'",1)
    replace("/data/heptatorch-26f138-forward-families-unified2662-v1","/data/heptatorch-26f138-forward-families-unified2662-v2",1)
    replace("forward2662_generation_preflight.json","forward2662_v2_generation_preflight.json",1)
    for old,new in [('forward_families2662_stage_body.py','forward_families2662_v2_stage_body.py'),('forward_families2662_stage_inverse.json','forward_families2662_v2_stage_inverse.json'),('forward_families2662_stage_program.py','forward_families2662_v2_stage_program.py'),('root_forward2662_source_plan.json','root_forward2662_v2_source_plan.json')]:replace(old,new,1)
    marker="        ('complete native2504 build admitted','complete native2662 build admitted',1)])"
    inserted="        ('complete native2504 build admitted','complete native2662 build admitted',1),\n"+''.join('        '+repr(e)+',\n' for e in TEMP_EDITS)+"    ])"
    replace(marker,inserted,1)
    stage_marker="        ('PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_EXACT2504_PREFLIGHTS_ONLY','PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_UNIFIED2662_PREFLIGHTS_ONLY',1)])"
    a="and path.parent==package,'complete bounded source payload')\n    with path.open('xb')"
    b="and not Path(row['name']).is_absolute() and '..' not in Path(row['name']).parts,'complete bounded source payload')\n    path.parent.mkdir(parents=True,exist_ok=True)\n    with path.open('xb')"
    replace(stage_marker,"        ('PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_EXACT2504_PREFLIGHTS_ONLY','PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_UNIFIED2662_PREFLIGHTS_ONLY',1),\n        "+repr((a,b,1))+"\n    ])",1)
    inverse=text
    for a,b,n in reversed(edits):
        need(inverse.count(b)==n,'generator inverse cardinality');inverse=inverse.replace(b,a)
    need(inverse.encode()==generator,'whole original generator restored')
    ast.parse(text)
    Path('compose_fivefamily_unified2662_v2.py').write_text(text)
    Path('common2662_five_v2_generator_inverse.json').write_bytes(enc(dict(original=ident(generator),derived=ident(text.encode()),edits=[dict(before=a,after=b,count=n) for a,b,n in edits],whole_inverse_equal=True,reason='Nested source payload and explicit independent data scratch; all native and custody predicates unchanged; original v1 stage failure retained.')))

    view=Path('f64_view_unified2662_v1')
    original=(view/'basis-admission.py').read_bytes()
    old_spec=json.loads((view/'admission-source-inverse.json').read_bytes())
    old_edits=[(r['before'],r['after'],r['count']) for r in old_spec['edits']]
    before,proof=change(original,old_edits)
    need(before==(view/'admission.py').read_bytes() and proof==old_spec,'whole unpublished original admission')
    after,new_spec=change(original,old_edits+TEMP_EDITS)
    ast.parse(after)
    (view/'admission.py').write_bytes(after)
    (view/'admission-source-inverse.json').write_bytes(enc(new_spec))
    Path('f64_view2662_data_scratch_inverse.json').write_bytes(enc(dict(before=ident(before),after=ident(after),whole_original_inverse=new_spec,unpublished_source_only=True,all_case_predicates_unchanged=True)))
    rows=[];plan=[]
    for p in sorted(view.rglob('*')):
        if not p.is_file():continue
        need(p.suffix not in ('.pyc','.pyo'),'no generated caches')
        raw=p.read_bytes();rel=p.relative_to(view).as_posix()
        if p.suffix=='.py':ast.parse(raw)
        rows.append(dict(name=rel,**ident(raw),content_base64=base64.b64encode(raw).decode()))
        plan.append(dict(path='tests/'+view.name+'/'+rel,local=str(p.resolve()),**ident(raw),characters=len(raw.decode()),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
    body=Path('f64_view2662_stage_body.py').read_text()
    program='import json\nPAYLOAD=json.loads('+repr(json.dumps(dict(files=rows)))+')\n'+body
    ast.parse(program);need(len(program.encode())<1048576,'bounded complete transport')
    Path('f64_view2662_stage_program.py').write_text(program)
    Path('root_f64view2662_source_plan.json').write_bytes(enc(plan))
    print(json.dumps(dict(status='PASS_LOCAL_SOURCE_AND_GENERATOR_INVERSES_ONLY',view_files=len(plan),view_stage=ident(program.encode()),native_executed=False,Torch_executed=False)))

if __name__=='__main__':main()
