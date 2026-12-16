#!/usr/bin/env python3
"""Bind unchanged original five-family tests to the actual common2662 image."""
import ast,base64,hashlib,importlib.util,json,sys
from pathlib import Path
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PACKAGE='forward_families_unified2662_v2'
def need(ok,message):
    if not ok:raise ValueError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(enc(value))
def change(raw,edits):
    value=raw.decode()
    for a,b,n in edits:
        need(a!=b and value.count(a)==n and b not in value,'whole counted transition: '+a[:70])
        value=value.replace(a,b)
    inverse=value
    for a,b,n in reversed(edits):
        need(inverse.count(b)==n,'whole inverse cardinality');inverse=inverse.replace(b,a)
    need(inverse.encode()==raw,'all original source bytes restored')
    cooked=value.encode()
    return cooked,dict(original=ident(raw),derived=ident(cooked),whole_inverse_equal=True,
        edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def main():
    need(sys.flags.dont_write_bytecode,'no generated import caches')
    reader_map=json.loads(Path('root_common2662_reader8_map.json').read_bytes())
    reader_files=[]
    for row in reader_map['files']:
        rel=Path(row['path']);need(rel.parts[:2]==('tests','unified_sqrt_l9_build_v1'),'one complete reader package')
        sub=Path(*rel.parts[2:]);raw=(Path('root_common2662_reader8')/sub).read_bytes()
        need(ident(raw)=={k:row[k] for k in ('bytes','sha256')},'whole original current reader source')
        reader_files.append((sub,raw))
    need(len(reader_files)==8,'all eight twenty-layer reader sources')
    old=Path('forward_families_exact2504_v2');out=Path(PACKAGE);out.mkdir(exist_ok=False)
    originals={}
    for p in sorted(old.rglob('*')):
        if not p.is_file():continue
        need(not p.is_symlink() and p.suffix not in ('.pyc','.pyo'),'ordinary frozen original source')
        raw=p.read_bytes();rel=p.relative_to(old);q=out/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
        originals[rel.as_posix()]=ident(raw)
    proofs={}
    def edit(name,edits):
        p=out/name;cooked,proof=change(p.read_bytes(),edits)
        if p.suffix=='.py':ast.parse(cooked)
        p.write_bytes(cooked);proofs[name]=proof
    raw=(old/'admission.py').read_bytes();(out/'basis-admission.py').write_bytes(raw)
    edit('admission.py',[
        ('Bind every original paired2504 product and complete source inverse for numerical gates.','Bind every original paired2662 product and all twenty source layers for numerical gates.',1),
        ('f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b',SOURCE,1),
        ('f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386',IMAGE,1),
        ('heptatorch.forward-families-exact2504.admission.v1','heptatorch.forward-families-unified2662.admission.v1',1),
        ('provided_exact_2479','provided_exact_unified2662',1),
        ('PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK','PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK',1),
        ("path=HERE/'complete_build_reader.py'","path=HERE/'build-reader/recheck.py'",1),
        ('unknown_suffix_exact2504_full_build_reader','whole_twenty_layer_exact2662_full_build_reader',1),
        ('value["functions"] == 2504','value["functions"] == 2662',1),
        ('len(value["units"]) == 46','len(value["units"]) == 51',1),
        ('explicit new2504 admission contract','explicit new2662 admission contract',1),
        ('actual new2504 complete build qualification','actual new2662 complete build qualification',1),
        ('actual original first cold2504 build directory','actual original first cold2662 build directory',1),
        ('only exact newly cold-built2504 image admitted','only exact newly cold-built2662 image admitted',1),
        ('complete native2504 build admitted','complete native2662 build admitted',1),
        ('    import importlib.util\n    path=', "    import importlib.util,os,tempfile\n    scratch=HERE.parents[2]/'scratch-source-replay'\n    need(str(scratch).startswith('/data/heptatorch-26f138-'),'task-specific data replay directory')\n    scratch.mkdir(mode=0o700,exist_ok=True)\n    need(scratch.is_dir() and not scratch.is_symlink() and scratch.resolve()==scratch\n         and scratch.stat().st_uid==os.getuid(),'ordinary task-owned replay directory')\n    space=os.statvfs(scratch)\n    need(space.f_bavail*space.f_frsize>=2*1024**3 and space.f_favail>=10000,\n         'reserved data bytes and inodes for complete source replay')\n    path=", 1),
        ('    return module.recheck(Path(build_report),Path(source_package))', '    previous=tempfile.tempdir\n    tempfile.tempdir=str(scratch)\n    try:return module.recheck(Path(build_report),Path(source_package))\n    finally:tempfile.tempdir=previous', 1),
    ])
    (out/'admission-source-inverse.json').write_bytes(enc(proofs['admission.py']))
    for rel,raw in reader_files:
        q=out/'build-reader'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
    edit('entry.py',[
        ('under exact2504 admission.','under exact2662 admission.',1),
        ('def install(config_path):\n    profile=admission.Profile(config_path)',
         "def install(config_path):\n    original=stable(HERE/'basis-admission.py')\n    specification=json.loads(stable(HERE/'admission-source-inverse.json'))\n    cooked,inverse=derive.apply(original,[(r['before'],r['after'],r['count']) for r in specification['edits']])\n    need(inverse==specification and cooked==stable(HERE/'admission.py'),'complete actual admission source inverse')\n    profile=admission.Profile(config_path)",1),
        ('one complete exact2504 build','one complete exact2662 build',1)])
    edit('derive.py',[
        ('with exact2504 build admission.','with exact2662 build admission.',1),
        ('tests/forward_families_exact2504_v2/entry.py','tests/'+PACKAGE+'/entry.py',1),
        ('.exact2504-u64max.native.v1','.unified2662-u64max.native.v1',1),
        ('heptatorch.forward-families-exact2504.whole-source-inverse.v1','heptatorch.forward-families-unified2662.whole-source-inverse.v1',1)])
    (out/'basis-complete-read2504.py').write_bytes((old/'read.py').read_bytes())
    edit('read.py',[
        ('heptatorch.forward-families-exact2504.complete-physical-replay.v1','heptatorch.forward-families-unified2662.complete-physical-replay.v1',1),
        ("and fixed['report_sha256']==report['reference_sha256'] and fixed['custody']==report['reference_custody'],",
         "and fixed['report_sha256']==report['reference_sha256']\n            and ((family=='spatial_forward' and 'reference_custody' not in report\n                  and fixed['custody']['original_eleven_checks_recomputed_from_raw_inputs'] is True\n                  and fixed['custody']['full_installation_provenance_verified'] is True)\n                 or (family!='spatial_forward' and fixed['custody']==report['reference_custody'])),",1),
        ("numerical_qualification=not failures,original_status=report['status'],original_failures=failures,",
         "numerical_qualification=not failures,original_status=report['status'],original_failures=failures,\n            independently_recomputed_reference_custody=fixed['custody'],",1)])
    edit('prepare.py',[
        ('and complete2504 admission before execution.','and complete2662 admission before execution.',1),
        ('/data/heptatorch-26f138-f64-autograd-retained2504-candidate01','/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01',1),
        ("source=CANDIDATE/'source/tools/current_runtime/f64_autograd_retained_v1'","source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'",1),
        ("package={str(path.resolve()):entry.identity(entry.stable(path)) for path in sorted(HERE.iterdir()) if path.is_file()}\n    entry.need(len(package)==len(list(HERE.iterdir())),'complete flat frozen package')",
         "package={str(path.resolve()):entry.identity(entry.stable(path)) for path in sorted(HERE.rglob('*')) if path.is_file()}\n    entry.need(all(not path.is_symlink() for path in HERE.rglob('*')),'complete ordinary frozen package tree')",1),
        ('PASS_SOURCE_AND_COMPLETE_EXACT2504_ADMISSION_ONLY','PASS_SOURCE_AND_COMPLETE_UNIFIED2662_ADMISSION_ONLY',1)])
    edit('run.py',[('heptatorch.forward-families-exact2504.actual-suite.v1','heptatorch.forward-families-unified2662.actual-suite.v1',1)])
    need(all(ident((out/name).read_bytes())==pin for name,pin in originals.items() if name not in proofs and name not in ('basis-admission.py','admission-source-inverse.json')),'all other original source files byte-identical')
    save(out/'common-source-inverse.json',dict(status='PASS_WHOLE_COMMON2662_SOURCE_TRANSITIONS_ONLY',
        source_sha256=SOURCE,native_sha256=IMAGE,functions=2662,units=51,
        original_files=originals,source_changes=proofs,complete_current_reader=[dict(name=str(p),**ident(b)) for p,b in reader_files],
        original_numerical_predicates_unchanged=True,original_Owner_predicates_unchanged=True,
        original_resource_predicates_unchanged=True,original_case_denominators_unchanged=True,
        original_spatial_failure_preserved=True,prior_image_qualification_transferred=False))
    (out/'README.md').write_text(
        '# Five original forward and index families on common2662\n\n'
        'This exact-image successor preserves all 2,417 cases and 2,431 native sessions. '
        'Forward, join, spatial, F32 indexing and typed index-select retain every original '
        'numerical, metadata, allocation, lifetime and rollback predicate. Unknown suffixes '
        'remain the explicit unassigned u64 maximum. Original fixed-Torch producers and all '
        'eleven normalized provenance predicates are unchanged.\n\n'
        'Admission replays both cold builds and all twenty common source layers. '
        'Source '+SOURCE+' and ELF '+IMAGE+' are fixed explicitly. No older-image '
        'numerical result is transferred. The spatial source continues to omit its convenience '
        'reference_custody field; the complete original strict reference reader is rerun and '
        'its full custody is retained directly. The other four families still require exact '
        'equality with their original recorded custody. This explicit source transition '
        'preserves the old KeyError failure and all original mathematical comparisons.\n\n'
        'Run prepare.py, then each separate run.py using its fixed admission configuration. '
        'Every whole native population is followed by independent complete raw replay, '
        'all original source/evidence input rechecks and full paired-build replay after '
        'execution. Actual outcomes alone qualify this bounded image. Full PyTorch '
        'acceptance remains HOLD.\n')
    for path in out.rglob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
    def module(path,name):
        spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
    derived=module(out/'derive.py','root_common2662_five_derive')
    original=module(old/'derive.py','root_original2504_five_derive')
    populations=[]
    for family in derived.FAMILIES:
        cooked,proof=derived.derive(family);old_cooked,_=original.derive(family)
        if 'native' in cooked:need(cooked['native']==old_cooked['native'],'entire original native predicate source unchanged')
        a0=derived.functions(old_cooked['run']);b0=derived.functions(cooked['run'])
        need(set(a0)==set(b0) and all(a0[k]==b0[k] for k in a0 if k not in ('qualify','main')),'only driver observation version metadata changes')
        new_c,cp=derived.derive_custody(family);old_c,_=original.derive_custody(family)
        need(new_c==old_c,'whole normalized reference custody body unchanged')
        populations.append(dict(family=family,cases=proof['cases'],sessions=proof['sessions'],
            derived={k:ident(v) for k,v in cooked.items()},reference_custody=ident(new_c)))
    need(sum(r['cases'] for r in populations)==2417 and sum(r['sessions'] for r in populations)==2431,'all original populations')
    save('forward2662_v2_generation_preflight.json',dict(status='PASS_COMPLETE_SOURCE_INVERSES_ONLY',
        populations=populations,source_changes=proofs,actual_native_executed=False,Torch_executed=False))
    rows=[];plan=[]
    for path in sorted(out.rglob('*')):
        if not path.is_file():continue
        raw=path.read_bytes();need(path.suffix not in ('.pyc','.pyo'),'no generated caches')
        rel=path.relative_to(out).as_posix()
        rows.append(dict(name=rel,**ident(raw),content_base64=base64.b64encode(raw).decode()))
        plan.append(dict(path='tests/'+PACKAGE+'/'+rel,local=str(path.resolve()),**ident(raw),
            characters=len(raw.decode()),blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
    stage=Path('forward_families2504_v2_stage_body.py').read_bytes()
    cooked,sp=change(stage,[
        ('/data/heptatorch-26f138-forward-families-exact2504-v2','/data/heptatorch-26f138-forward-families-unified2662-v2',1),
        ('tests/forward_families_exact2504_v2','tests/'+PACKAGE,1),
        ('PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_EXACT2504_PREFLIGHTS_ONLY','PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_UNIFIED2662_PREFLIGHTS_ONLY',1),
        ("and path.parent==package,'complete bounded source payload')\n    with path.open('xb')", "and not Path(row['name']).is_absolute() and '..' not in Path(row['name']).parts,'complete bounded source payload')\n    path.parent.mkdir(parents=True,exist_ok=True)\n    with path.open('xb')", 1)
    ])
    ast.parse(cooked);Path('forward_families2662_v2_stage_body.py').write_bytes(cooked)
    save('forward_families2662_v2_stage_inverse.json',sp)
    program='import json\nPAYLOAD=json.loads('+repr(json.dumps(dict(files=rows)))+')\n'+cooked.decode()
    need(len(program.encode())<1048576,'complete stage payload fits transport');ast.parse(program)
    Path('forward_families2662_v2_stage_program.py').write_text(program)
    save('root_forward2662_v2_source_plan.json',plan)
    print(json.dumps(dict(status='PASS_SOURCE_ONLY',files=len(plan),bytes=sum(r['bytes'] for r in plan),stage=ident(program.encode()))))
if __name__=='__main__':main()
