"""Complete fixed private installation and independent official wheel custody."""
import hashlib,importlib.util,json,stat,zipfile
from pathlib import Path,PurePosixPath
import reference_environment
from derive import need,identity,encoded
HERE=Path(__file__).resolve().parent
def original():
    path=HERE/'basis-wheel-custody.py';raw=path.read_bytes()
    need(identity(raw)['sha256']=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e','whole original independent wheel custodian')
    spec=importlib.util.spec_from_file_location('typedrelu_complete_original_wheel_custody',path)
    value=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),value.__dict__);return value
def mapped(prefix,name):
    parts=PurePosixPath(name).parts
    need(parts and not name.startswith('/') and '..' not in parts,'ordinary official wheel member')
    if parts[0].endswith('.data'):
        need(len(parts)>=3,'complete original wheel data scheme')
        base={'purelib':prefix/'lib/python3.12/site-packages','platlib':prefix/'lib/python3.12/site-packages',
              'scripts':prefix/'bin','headers':prefix/'include','data':prefix}[parts[1]]
        return base.joinpath(*parts[2:])
    return (prefix/'lib/python3.12/site-packages').joinpath(*parts)
def verify(repository,prefix):
    repo,prefix=Path(repository).resolve(strict=True),Path(prefix).resolve(strict=True)
    environment=reference_environment.verify(prefix);custody=original();wheel=prefix/'pytorch-reference-wheel.whl'
    def bind(path,pin=None):
        selected=wheel if Path(path)==repo/custody.WHEEL_ARCHIVE_PATH else Path(path)
        raw=selected.read_bytes();need(pin is None or identity(raw)['sha256']==pin,'complete original custody input');return raw
    anchor=custody.wheel_anchor(repo,bind);immutable=custody.immutable_members(anchor);members={}
    with zipfile.ZipFile(wheel) as archive:
        need(len(archive.namelist())==len(set(archive.namelist()))==13337,'whole independent official ZIP member census')
        for info in archive.infolist():
            if info.is_dir() or info.filename not in immutable:continue
            declared=immutable[info.filename];h=hashlib.sha256();size=0
            with archive.open(info) as stream:
                while True:
                    block=stream.read(1<<20)
                    if not block:break
                    h.update(block);size+=len(block)
            need(size==info.file_size==declared['bytes'] and h.hexdigest()==declared['sha256']
                and stat.S_IMODE(info.external_attr>>16)==declared['mode'],'complete original ZIP member bytes and mode')
            target=mapped(prefix,info.filename);need(target.is_relative_to(prefix),'all official members within fixed private prefix')
            wanted=dict(bytes=size,sha256=h.hexdigest(),mode=custody.installed_mode(declared))
            rel=target.relative_to(prefix).as_posix()
            need(environment['inventory'][rel]==wanted,'every actual installed official byte and mode equals independent ZIP anchor')
            members[info.filename]=dict(installed_path=str(target),**wanted)
    need(len(members)==12567 and sum(v['bytes'] for v in members.values())==751277549,'entire independent official immutable wheel population')
    anchor_path=repo/custody.WHEEL_MEMBER_PATH
    return dict(status='PASS_COMPLETE_FIXED_PRIVATE17481_AND_OFFICIAL_WHEEL12567',environment=environment,
        anchor=dict(path=str(anchor_path),**identity(anchor_path.read_bytes())),official_members=members,
        official_wheel=dict(path=str(wheel),**identity(wheel.read_bytes())),official_member_count=len(members),
        original_wheel_anchor_immutable_members_and_installed_mode_predicates_used=True,
        original_reference_producers_modified=False,native_executed=False,Torch_executed=False)
def read(profile,inputs):
    cfg=profile.config;root=Path(cfg['execution_directory']);path=root/'reference-custody.json'
    receipt=json.loads(inputs.bind(path));need(receipt['status']=='PASS_TWO_FRESH_ORIGINAL_REFERENCES_WITH_COMPLETE_CUSTODY','complete actual reference custody result')
    before_path=root/'complete-private-before.json';after_path=root/'complete-private-after.json'
    before=inputs.bind(before_path,receipt['before']['sha256']);after=inputs.bind(after_path,receipt['after']['sha256'])
    need(before==after and identity(before)==receipt['before']==receipt['after'],'every complete before/after private installation and official wheel report unchanged')
    expected=json.loads(before);actual=verify(profile.repository,Path(cfg['private_prefix']))
    need(actual==expected,'every complete actual private file and official ZIP member unchanged after reference execution')
    for rel,pin in actual['environment']['inventory'].items():
        target=Path(cfg['private_prefix'])/rel;raw=inputs.bind(target,pin['sha256'])
        need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')} and stat.S_IMODE(target.stat().st_mode)==pin['mode'],'complete private physical input and mode')
    inputs.bind(actual['anchor']['path'],actual['anchor']['sha256']);inputs.bind(actual['environment']['manifest']['path'],actual['environment']['manifest']['sha256'])
    for role,relative,script,cases,status in (
        ('relu','relu-reference','tests/typed_relu/reference.py',776,'OBSERVED_TYPED_RELU'),
        ('unary','unary-reference','tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_reference.py',15,'OBSERVED_TYPED_RELU_FIFTEEN_UNARY_CONTROLS')):
        reference=root/relative;execution=root/'processes'/(role+'-reference')
        process=json.loads(inputs.bind(execution/'process.json'));runner=json.loads(inputs.bind(execution/'runner.json'))
        report=json.loads(inputs.bind(reference/'report.json'))
        need(process==runner==receipt['processes'][role] and process['started'] is True and process['exit_code']==0
             and process['stdout_EOF'] and process['stderr_EOF'] and process['stderr_bytes']==0
             and not process['forced_cleanup'] and not process.get('timed_out') and not process.get('execution_error')
             and not process.get('error') and not process['cleanup_errors'] and not process['running_descendants_after_cleanup']
             and not process['terminated_process_groups'],'actual clean original reference process and both EOFs')
        need(process['argv']==[str(Path(cfg['private_prefix'])/'bin/python3.12'),'-B',str(profile.repository/script),'--output',str(reference)]
             and report['actual_process']['argv']==process['argv'] and report['actual_process']['pid']==process['pid']
             and report['status']==status and report['cases']==cases,'actual exact producer argv, PID and complete fresh population')
        for channel in ('stdout','stderr'):
            raw=inputs.bind(execution/('runner.'+channel),process[channel+'_sha256']);need(len(raw)==process[channel+'_bytes'],'complete actual process stream')
    need(receipt['native_executed'] is False and receipt['Torch_executed'] is True and receipt['original_reference_producers_unchanged'] is True,'reference-only actual execution scope')
    return receipt
