"""Physical source bindings and complete portable207 identity; no claimed new build."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
CAPSULE='9cd0daea5d731495962fa0ae9784e81fc42aac465e321efde977a7248e52dfc2'

def physical(name,tag,bindings=None):
    path=HERE/name
    spec=importlib.util.spec_from_file_location(tag,path)
    module=importlib.util.module_from_spec(spec)
    module.__dict__.update(bindings or {})
    spec.loader.exec_module(module)
    if Path(module.__file__).resolve(strict=True)!=path.resolve(strict=True):
        raise AssertionError('physical module source path changed')
    return module

def setup(expected):
    c=physical('pure_common.py','half47_lowrank_complete_common_v5')
    inputs=c.source_manifest(HERE,expected)
    successor=physical('successor.py','half47_explicit_v6_source_inverse')
    successor.verify(c,HERE)
    d=physical('derive.py','half47_lowrank_whole_inverse_v5')
    for kind,basis,derived in (('owner','basis-owner736.py','owner-derived.py'),
                                ('native','basis-native.py','native-derived.py')):
        actual,proof=getattr(d,kind)(c.read(HERE/basis))
        c.need(c.read(HERE/derived)==actual,'complete current derivative equals exact original transformation')
        c.need(json.loads(c.read(HERE/(derived+'.inverse.json')))==proof,
               'complete forward and inverse proof equals all original source bytes')
    context=physical('basis-common.py','half47_original_complete_common_v5')
    view=physical('view_owner.py','half47_exact_lowrank_roles_v5')
    owner=physical('owner-derived.py','half47_exact_lowrank_owner_v5')
    owner.EXACT_LOW_RANK_ROLE=lambda snapshot,index,ordinary:view.half_role(owner,snapshot,index,ordinary)
    owner.EXACT_LOW_RANK_FE_PREDICATE=view.is_same_frame_half_view
    owner.EXACT_LOW_RANK_FE_BOUNDARY=lambda *args,**kwargs:view.same_frame_half_view(owner,*args,**kwargs)
    owner.bind_profile(SOURCE,IMAGE,2662)
    native=physical('native-derived.py','half47_unchanged_complete_native_v5',{'TRANSPORT_CONTEXT':context})
    cases=physical('basis-cases.py','half47_exact_original_eight_cases_v5')
    def bind(path,digest,size):
        return c.read(path,dict(bytes=size,sha256=digest))
    population,scope=cases.population(bind)
    c.need(len(population)==8,'all original four alias and four view slots')
    return SimpleNamespace(c=c,owner=owner,native=native,view=view,inputs=inputs,
                           population=population,population_scope=scope)

def capsule(bound,root,manifest):
    c=bound.c
    root=Path(root).resolve(strict=True)
    manifest=Path(manifest).resolve(strict=True)
    raw=c.read(manifest)
    c.need(c.bytes_pin(raw)==dict(bytes=86221,sha256=CAPSULE),'entire fixed original207 capsule manifest')
    value=json.loads(raw)
    c.need(value['functions']==2662 and value['units']==51 and len(value['members'])==207,
           'exact original capsule population')
    files=c.physical_files(root)
    c.need(set(files)==set(value['members']),'all and only original207 complete capsule files')
    rows={str(manifest):c.identity(manifest)}
    for name,expected in sorted(value['members'].items()):
        current=c.identity(files[name])
        c.need({k:current[k] for k in ('bytes','sha256','mode')}==
               {k:expected[k] for k in ('bytes','sha256','mode')},'complete original capsule bytes and modes')
        rows[str(files[name])]=current
    c.need(sum(r['bytes'] for k,r in rows.items() if k!=str(manifest))==84266020,
           'complete original capsule byte total')
    binary=root/'native/heptatorch';source=root/'native/runtime.hepta'
    c.need(rows[str(binary)]['sha256']==IMAGE and rows[str(source)]['sha256']==SOURCE,
           'one exact common2662 source and ELF')
    bound.owner.pin_profile(binary,source)
    return dict(root=str(root),manifest=str(manifest),inputs=rows,binary=str(binary),source=str(source),
        files=207,bytes=84266020,functions=2662,units=51,
        explicit_profile='Intel L9; fixed source and ELF; no automatic CPU dispatch',
        fresh_twenty_layer_build_replayed_here=False,old_capsule_runtime_PASS_transferred=False)
