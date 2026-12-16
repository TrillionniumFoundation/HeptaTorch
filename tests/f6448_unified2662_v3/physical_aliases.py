"""Retain the old single-link rule except for completely identified immutable reference aliases."""
import hashlib,json,stat,types
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f64-view-unified2662-v1')
REPO=ROOT/'repository'
SNAPSHOT=REPO/'build/pytorch-reference-installed'
POOL=Path('/data/heptatorch-26f138-signbit97-unknown2504-v1/repository/build/pytorch-reference-installed')
PRIVATE=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
OFFICIAL_ALIAS=Path('/data/heptatorch-26f138-signbit97-unknown2504-v4/repository/build/pytorch-reference-wheel.whl')
ALIAS4=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1')
ALIAS4_FILES={
 'build.py':dict(bytes=2076,sha256='73f7498d8535caec4346aa8b138d01239e85e0774c109bcc00714f1e5e3aebce'),
 'derived_reference_environment.py':dict(bytes=7839,sha256='50a7f3704f6dc720140e1ae9ba19d592ff6ec0d786aebb11938eb053c0e284a4'),
 'original_reference_environment.py':dict(bytes=7644,sha256='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'),
 'source-inverse.json':dict(bytes=1172,sha256='91ea7de10f8d0326d1ccead4834ba30c695a23c5527e736f30a938de9d081d5c'),
 'wheel_alias4.py':dict(bytes=8134,sha256='871e3cb3471a23ed18a4d702abd14852d92e443b3cd8053bf8c989fe0243e047'),
}
POOL_ROOTS=tuple(Path('/data/heptatorch-26f138-'+name+'/repository/build/pytorch-reference-installed') for name in (
 'f64-view-unified2629-v1','f64-view-unified2629-v2','f64-view-unified2662-v1',
 'forward-families-exact2504-v1','forward-families-exact2504-v2','forward-families-unified2662-v2',
 'signbit97-unknown2504-v1','signbit97-unknown2504-v2','signbit97-unknown2504-v3',
 'signbit97-unknown2504-v4','signbit97-unknown2504-v5','signbit97-unknown2504-v6'))
WHEEL_SHA='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
CUSTODY_SHA='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
_adapter=None
_proof=None
_records={}
_physical={}
_multi={}
def need(c,m):
    if not c:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def physical(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def ordinary(path):
    path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),'an exact ordinary physical reference path')
    s=path.lstat();need(stat.S_ISREG(s.st_mode),'regular reference entity');return s
def read(path,expected=None):
    path=Path(path);before=ordinary(path);raw=path.read_bytes();need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'every complete stable reference byte')
    need(expected is None or identity(raw)['sha256']==expected,'entire independent reference source/anchor identity')
    row=dict(**identity(raw),mode=stat.S_IMODE(before.st_mode));key=str(path)
    need(key not in _records or (_records[key]==row and _physical[key]==physical(before)),'repeated complete reference identity unchanged')
    _records[key]=row;_physical[key]=physical(before);return raw
def private_alias_adapter():
    global _adapter
    if _adapter is None:
        for name,pin in ALIAS4_FILES.items():need(identity(read(ALIAS4/name,pin['sha256']))==pin,'all five exact already-verified alias4 source files')
        path=ALIAS4/'wheel_alias4.py';module=types.ModuleType('f6448_exact_private_v2_wheel_alias4');module.__file__=str(path)
        exec(compile(read(path,ALIAS4_FILES[path.name]['sha256']),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);_adapter=module
    return _adapter
def wheel_group(names,expected_physical=None):
    names=tuple(names);need(len(set(names))==len(names),'distinct complete wheel names')
    first=ordinary(names[0]);pin=physical(first)
    need(first.st_nlink==len(names) and first.st_size==209530490 and stat.S_IMODE(first.st_mode)==0o600,'exact complete wheel link population, mode and extent')
    if expected_physical is not None:need((first.st_dev,first.st_ino)==expected_physical,'the recorded exact private wheel physical identity')
    for path in names:
        need(physical(ordinary(path))==pin,'every known wheel name is the same complete physical inode')
        need(identity(read(path,WHEEL_SHA))==dict(bytes=209530490,sha256=WHEEL_SHA),'every full immutable wheel alias byte')
        _multi[str(path)]=names
    return dict(names=list(map(str,names)),physical=list(pin),sha256=WHEEL_SHA,all_names_and_bytes_verified=True)
def initialize():
    global _proof
    if _proof is not None:return _proof
    adapter=private_alias_adapter()
    private4=adapter.aliases()
    wheel4=wheel_group(adapter.ALIASES,(2067,37374456))
    official=wheel_group((PRIVATE/'pytorch-reference-wheel.whl',OFFICIAL_ALIAS),(2067,5111880))
    detached=wheel_group((ROOT/'detached-pytorch-reference-wheel.whl',REPO/'build/pytorch-reference-wheel.whl'))
    need(detached['physical'][:2]!=official['physical'][:2] and detached['physical'][:2]!=wheel4['physical'][:2],'the current view preparer uses a separate original wheel snapshot')
    copy=json.loads(read(ROOT/'detached-wheel-copy.json','5a1dabe3caad2cbf4b1dc83ef1a91a36238ff435b26c87eaac51270ba102bf8b'))
    need(copy==dict(original=dict(path=str(PRIVATE/'pytorch-reference-wheel.whl'),bytes=209530490,mode=384,sha256=WHEEL_SHA),
        detached=dict(path=str(ROOT/'detached-pytorch-reference-wheel.whl'),bytes=209530490,mode=384,sha256=WHEEL_SHA),different_inode=True,private_original_modified=False),'the entire actual original detached-wheel copy proof')
    source_path=REPO/'tests/pinned_reference_custody.py';source=read(source_path,CUSTODY_SHA)
    custody=types.ModuleType('f6448_original_complete_shared_snapshot_custody');custody.__file__=str(source_path)
    exec(compile(source,str(source_path),'exec',dont_inherit=True,optimize=0),custody.__dict__)
    anchor=custody.wheel_anchor(REPO,read);members=custody.immutable_members(anchor)
    need(len(members)==12567 and sum(m['bytes'] for m in members.values())==751277549,'all original immutable official wheel members')
    process_root=ROOT/'prepare-original-installed';request=json.loads(read(process_root/'request.json','4d0166da33b97a0910e1a58132b919c939bdf1a01c544b67065f9b8e787541d7'))
    argv=[str(PRIVATE/'bin/python3.12'),'-I','-B',str(source_path),'--prepare-installed','--repository',str(REPO),
        '--wheel',str(ROOT/'detached-pytorch-reference-wheel.whl'),'--snapshot-pool',str(POOL)]
    need(request==dict(argv=argv,cwd=str(REPO),timeout_seconds=1200),'the actual unchanged original shared-pool preparer request')
    process=json.loads(read(process_root/'process.json'));need(process==json.loads(read(process_root/'runner.json')) and process['argv']==argv and process['timeout_seconds']==1200,'actual complete shared-pool process receipt')
    need(process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and not process['stderr_bytes']
        and not process['forced_cleanup'] and not process.get('timed_out') and not process.get('error') and not process.get('execution_error')
        and not process['cleanup_errors'] and not process['running_descendants_after_cleanup'] and not process['terminated_process_groups'],'whole actual clean completed pool preparation')
    streams={name:read(process_root/('runner.'+name),process[name+'_sha256']) for name in ('stdout','stderr')}
    need(all(len(streams[k])==process[k+'_bytes'] for k in streams) and not streams['stderr'],'all complete original preparation stream bytes')
    need(json.loads(streams['stdout'])==dict(schema='heptatorch.pinned-reference.shared-installed-preparation.v1',official_wheel_sha256=WHEEL_SHA,
        official_member_anchor_sha256=custody.WHEEL_MEMBERS,installed_members=12567,installed_bytes=751277549,Torch_executed=False,native_executed=False),'entire original shared-installed preparation outcome')
    inventory={}
    need(len(POOL_ROOTS)==12 and SNAPSHOT in POOL_ROOTS and POOL in POOL_ROOTS,'the twelve fixed complete snapshot consumer roots')
    for name,member in sorted(members.items()):
        paths=tuple(root/name for root in POOL_ROOTS);first=ordinary(POOL/name);pin=physical(first)
        need(first.st_nlink==12 and first.st_size==member['bytes'] and stat.S_IMODE(first.st_mode)==custody.installed_mode(member),
            'only one original fixed immutable member with twelve exact shared snapshot names')
        for path in paths:need(physical(ordinary(path))==pin,'all twelve names of this original member explain its entire hardlink population')
        for root in (SNAPSHOT,POOL):
            path=root/name;raw=read(path,member['sha256'])
            need(len(raw)==member['bytes'] and _records[str(path)]['mode']==custody.installed_mode(member),'whole installed snapshot and pool bytes equal the independent original anchor')
            _multi[str(path)]=paths
        inventory[name]=dict(bytes=member['bytes'],sha256=member['sha256'],mode=custody.installed_mode(member),physical=list(pin))
    for path,pin in _physical.items():need(physical(ordinary(path))==pin,'all alias source, wheel, snapshot and pool entities survived the complete read')
    _proof=dict(schema='heptatorch.f6448.exact-original-shared-reference-aliases.v1',original_custodian_sha256=CUSTODY_SHA,
        original_prepare_installed_hardlink_contract_used=True,all_other_files_still_require_one_link=True,
        immutable_members=12567,immutable_member_bytes=751277549,complete_consumer_and_pool_bytes_read=1502555098,
        fixed_pool_roots=list(map(str,POOL_ROOTS)),all_twelve_names_per_member_verified=True,
        all_twelve_names_share_the_same_fully_hashed_physical_inode=True,other_snapshot_names_separately_rehashed=False,
        complete_member_inventory=identity(encoded(inventory)),complete_additional_inputs=len(_records),complete_input_inventory=identity(encoded(_records)),
        private_v2_exact_four_aliases=private4,private_v2_wheel=wheel4,official_private_exact_two_aliases=official,current_view_detached_exact_two_aliases=detached,
        actual_preparation_process=process,all_original_member_bytes_modes_and_source_predicates_preserved=True,
        prior_FAILED_physical_qualification_reclassified=False,native_executed=False,Torch_executed=False,processes_executed=False)
    return _proof
def shared_alias(path,info):
    initialize();path=Path(path).absolute();key=str(path)
    if key not in _multi:return False
    expected=_physical[key];need(physical(info)==expected,'the actual reader input is exactly the preverified shared entity')
    need(all(physical(ordinary(name))==expected for name in _multi[key]),'every exact alias name and link count is unchanged at each physical input read')
    return True
def bind(inputs):
    proof=initialize()
    for path,pin in sorted(_records.items()):
        raw=inputs.bind(path,pin['sha256']);need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')} and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode']
            and physical(ordinary(path))==_physical[path],'all exact additional native and pure input bytes/modes/entities rebound')
    return proof
