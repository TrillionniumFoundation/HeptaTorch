#!/usr/bin/env python3
"""Derive a separate original270 entry after real2090 SOURCE and two cold builds.

The historical recipe/official reference and every numerical/Owner predicate
remain original inputs. This preparer never executes a candidate or Torch.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
OLD='tests/successor2044_inherited_v1'
NEW='tests/successor2090_inherited270_v1'
TOOL='tools/ci/inherited270_saved2090_v1'
KEYS=('bytes','sha256','git_blob_sha1')
SOURCE=dict(bytes=6586178,sha256='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df',
            git_blob_sha1='f2cd1aca73386a500e13656e6d0cb3c2eb06046a')
ORIGIN_SOURCE='7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
ORIGIN_IMAGE='061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'
UNBOUND='UNBOUND_NO_FORMAL_2090_SOURCE_OR_DUAL_COLD_AUTHORITY'

def need(ok,rule):
    if not ok:raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def encode(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()

def signature(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def read(path,expected=None):
    path=Path(os.path.abspath(path));need(path.resolve(strict=True)==path,'canonical complete input')
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'single-link ordinary complete input')
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb')as stream:
        need(signature(os.fstat(stream.fileno()))==signature(before),'same opened complete input')
        raw=stream.read()
        need(stream.read(1)==b''and signature(os.fstat(stream.fileno()))==signature(before),'complete input EOF')
    need(signature(path.lstat())==signature(before)and len(raw)==before.st_size,'stable full input identity')
    got=pin(raw)
    if expected is not None:
        target={'sha256':expected}if isinstance(expected,str)else expected
        need(all(got[k]==v for k,v in target.items()if k in KEYS),'whole fixed input '+str(path))
    return raw,dict(path=str(path),**got,mode=stat.S_IMODE(before.st_mode),physical=signature(before))

def load_module(path,name,expected):
    raw,_=read(path,expected);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);sys.modules[name]=value
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value

def relative(name):
    path=Path(name)
    need(not path.is_absolute()and '..'not in path.parts and path.as_posix()==name,'declared relative input path')
    return path

def replace(text,before,after,count=1):
    need(text.count(before)==count,'exact full edit before occurrence '+repr(before[:100]))
    result=text.replace(before,after)
    need(result.count(after)==count and result.replace(after,before)==text,'complete edit reverse')
    return result,dict(before=before,after=after,count=count)

def derive(parent,config,config_pin,actual):
    """Pure whole-source derivation. An UNBOUND preview cannot pass admission."""
    need(set(parent)==set(config['parent_package']),'all eleven original270 source members')
    for name,raw in parent.items():need(pin(raw)==config['parent_package'][name],'complete original body '+name)
    bound=actual['activation']
    active=bound.get('state')!='UNBOUND'
    if active:
        need(bound['state']=='BOUND_FROM_COMPLETE_SAME_RUN_2090_SOURCE_AND_DUAL_COLD'
             and bound['source']==SOURCE and bound['cases']==270 and bound['frames']==284
             and bound['native_sessions']==270 and bound['original_refusal_pairs']==14,
             'full actual2090 source/two cold binding before any image identity')
        image=bound['actual_elf']['sha256'];image_bytes=bound['actual_elf']['bytes']
        pair=actual['context']['full_pair']
        need(pair['equal_complete_artifacts']==120 and pair['functions']==2090
             and pair['units_per_build']==38,'actual120 complete artifacts of the same2090 pair')
        artifacts=dict(schema='heptatorch.inherited270.saved2090.actual-cold120.v1',
            artifact_count=120,artifacts=pair['original_complete_pair_result']['compared_artifacts'],
            actual_pair=bound['complete_receipts']['pair'],native=pair['native'])
    else:
        need(bound==dict(state='UNBOUND',reason=UNBOUND,source=SOURCE,actual_elf=None)
             and actual.get('context')is None,'explicit absent formal SOURCE/cold/image')
        image=image_bytes=None
        artifacts=dict(schema='heptatorch.inherited270.saved2090.actual-cold120.v1',
            artifact_count=120,artifacts={},actual_pair=None,native=None)
    files={'candidate-binding.json':encode(bound),'actual-cold120.json':encode(artifacts)}
    tools=dict(config['entry_tools']);tools['config.json']=config_pin
    rows={}
    def derived(destination,origin,changes):
        before=parent[origin];text=before.decode();saved=[]
        for a,b in changes:
            count=text.count(a);need(count>0,'present frozen full derivation endpoint')
            text,item=replace(text,a,b,count);saved.append(item)
        after=text.encode();reverse=text
        for item in reversed(saved):
            need(reverse.count(item['after'])==item['count'],'complete exact reverse occurrence')
            reverse=reverse.replace(item['after'],item['before'])
        need(reverse.encode()==before,'complete parent body reconstruction '+origin)
        files[destination]=after
        rows[destination]=dict(parent=origin,before=dict(pin(before),text=before.decode()),
            after=dict(pin(after),text=after.decode()),edits=saved)
    old=parent['admission2044.py'].decode()
    start=old.index('FROZEN = ');end=old.index('ADMISSION_DETAILS = {}',start)
    original_frozen=old[start:end]
    ancestor=json.loads(original_frozen[len('FROZEN = '):])
    frozen=dict(helper=dict(path=TOOL+'/binding.py',**tools['binding.py']),
        builder=ancestor['builder'],artifacts=dict(path=NEW+'/actual-cold120.json',**pin(files['actual-cold120.json'])),
        activation=dict(path=NEW+'/candidate-binding.json',**pin(files['candidate-binding.json'])),
        tools=tools)
    original_context=old[old.index('def current_context('):old.index('def admit_build(')]
    context="""def current_context(directory, bind):
    \"""Read same-run formal SOURCE/dual38; keep the full outer build predicates.\"""
    require(directory.name == "native" and directory.resolve(strict=True) == directory,
            "canonical original first cold directory")
    helper = module(ROOT / FROZEN["helper"]["path"], FROZEN["helper"], bind,
                    "inherited270_actual2090_formal_context")
    activation_path = ROOT / FROZEN["activation"]["path"]
    frozen(activation_path, FROZEN["activation"], bind)
    actual = helper.admit_context(directory, bind, activation_path, FROZEN["tools"])
    pair = actual["actual_context"]["full_pair"]
    artifacts = json.loads(frozen(ROOT / FROZEN["artifacts"]["path"], FROZEN["artifacts"], bind))
    require(artifacts["schema"] == "heptatorch.inherited270.saved2090.actual-cold120.v1"
            and artifacts["artifact_count"] == 120
            and artifacts["artifacts"] == pair["original_complete_pair_result"]["compared_artifacts"]
            and artifacts["native"] == pair["native"] == dict(bytes=IMAGE_BYTES, sha256=IMAGE)
            and pair["functions"] == actual["functions"] == FUNCTIONS
            and pair["units_per_build"] == UNITS and pair["compile_link_processes"] == 78,
            "all120 actual independently equal artifacts and newly frozen image")
    for name, expected in artifacts["artifacts"].items():
        raw = bind(directory / name, expected["sha256"])
        require(len(raw) == expected["bytes"], "whole actual artifact: " + name)
    ADMISSION_DETAILS[str(directory)] = dict(
        schema="heptatorch.inherited270.saved2090.complete-cold-admission.v1",
        status="PASS_BUILD_AND_SOURCE_ONLY", source_relation=actual["source_relation"],
        source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
        build_report_sha256=sha(bind(directory / "build.json")),
        cold_report_sha256=sha(bind(directory.parent / "report.json")),
        cold_artifact_count=120, original_input_count=66, original_generated_count=7,
        dual_tool_processes=78, formal_source_inputs=25,
        native_executed=False, numeric_qualification_transferred=False,
        default_runtime_changed=False)
    return actual["manifest_path"], actual["manifest_raw"], actual["manifest"]


"""
    derived('admission2090.py','admission2044.py',[
        ('"""Admit the observed Bool2044 cold build for separate inherited regressions.',
         '"""Admit own2090 formal SOURCE and two38 cold builds for original270.'),
        ('SOURCE = "'+ORIGIN_SOURCE+'"','SOURCE = "'+SOURCE['sha256']+'"'),
        ('SOURCE_BYTES = 6413558','SOURCE_BYTES = '+str(SOURCE['bytes'])),
        ('IMAGE = "'+ORIGIN_IMAGE+'"','IMAGE = '+repr(image)),
        ('IMAGE_BYTES = 7864320','IMAGE_BYTES = '+repr(image_bytes)),
        ('FUNCTIONS, UNITS = 2044, 37','FUNCTIONS, UNITS = 2090, 38'),
        (original_frozen,'FROZEN = '+json.dumps(frozen,sort_keys=True,indent=2)+'\n'),
        (original_context,context)])
    old_admit=old[old.index('def admit_build('):]
    new_admit=files['admission2090.py'].decode().split('def admit_build(',1)[1]
    need('def admit_build('+new_admit==old_admit,
         'complete original outer native object, process, stack and link admission unchanged')
    derived('binding.py','binding.py',[
        (OLD+'/admission2044.py',NEW+'/admission2090.py'),
        ('aa924fd89b01fe6e5cab02a93aecffa351225e7e8260d98a87314bb3cdfa8814',pin(files['admission2090.py'])['sha256'])])
    derived('current270.py','current270.py',[
        (OLD,NEW),('admission2044.py','admission2090.py'),
        ('235ac0bf8e36ee1802025bfc13712fb73a9f65ddfb410185c68b74f561ee281b',pin(files['binding.py'])['sha256'])])
    derived('admission270.py','admission270.py',[('from admission2044 import SOURCE, IMAGE','from admission2090 import SOURCE, IMAGE')])
    derived('qualify270.py','qualify270.py',[
        ('exact Bool2044 image','own formal2090 image'),
        ('admission2044','admission2090'),
        ('heptatorch.successor2044.inherited-base270','heptatorch.successor2090.inherited-base270'),
        ('table["functions"] == 2044 and table["units"] == 37','table["functions"] == 2090 and table["units"] == 38'),
        ('proof["functions"] == 2044','proof["functions"] == 2090'),
        ('proof["units"] == 37','proof["units"] == 38'),
        ('len(bodies) == 2044, "whole current2044 HIA body population"',
         'len(bodies) == 2090, "whole current2090 HIA body population"')])
    need(files['admission270.py'].split(b'\ndef require(',1)[1]
         ==parent['admission270.py'].split(b'\ndef require(',1)[1],
         'all original270 numeric, EOF, refusal and complete Owner reader functions byte-identical')
    files['source-derivation.json']=encode(dict(
        schema='heptatorch.inherited270.saved2090.complete-entry-derivation.v1',
        original_package=config['parent_package'],original_full_source_inputs=config['original_contract'],
        changed_modules=rows,unchanged_full_functions=dict(
            admission270='all five original functions',admission2090='entire original admit_build',
            current270='original source_tag, load and Owner/numeric runner predicates'),
        original_cases=270,original_frames=284,original_refusal_pairs=14,
        original_numeric_comparators_reference_and_Owner_predicates_unchanged=True,
        actual_original270=None,original_public_state283='OPEN_UNCHANGED'))
    old_contract=json.loads(parent['source-contract.json']);table=copy.deepcopy(old_contract)
    table['schema']='heptatorch.successor2090.inherited-base270-source.v1'
    table['source_sha256']=SOURCE['sha256'];table['native_sha256']=image
    table['native_bytes']=image_bytes;table['functions']=2090;table['units']=38
    table['actual_execution_binding']=pin(files['candidate-binding.json'])
    table['formal_build']=dict(SOURCE_inputs=25,cold_inputs=66,generated_inputs=7,
        per_cold_tools=39,dual_cold_tools=78,artifacts=120)
    table['repository_inputs']=dict(config['repository_inputs'])
    for name,expected in tools.items():table['repository_inputs'][TOOL+'/'+name]=expected
    table['runtime_files']={name:pin(raw)for name,raw in sorted(files.items())}
    table['actual_successor_native']=None;table['historical_default_replaced']=False
    table['status']='ACTUAL_BOUND_ORIGINAL270_UNEXECUTED'if active else UNBOUND
    need(table['scope']==old_contract['scope'] and table['denominators']==old_contract['denominators'],
         'all original group and remaining35/F64 denominators unchanged')
    files['source-contract.json']=encode(table)
    files['README.md']=("""# Own2090 original270 inherited group

This generated entry requires actual formal2090 SOURCE and two fresh38-unit
cold builds with all120 artifacts compared. The actual new ELF is frozen only
after the full unchanged formal reader returns. It starts no candidate itself.

The immutable original270 source archive, four original comparison functions,
ten subgroup recipes,270 numerical cases,284 frames,14 refusal pairs, full
Owner snapshots and all11 official provenance predicates remain unchanged.
The historical original800/2044 source relation and new2044/2090 relation are
both checked over whole bodies and complete byte inverses.

The original270 runner still uses the real private official Torch interpreter.
Its cold admission executes the unchanged formal reader in the real recorded
cold interpreter when needed, with truthful argv and separate read-only child
receipts. The original2701800-second outer deadline is not extended. The full
original object/compiler/stack/link admission function is byte-identical.

No old PASS, default application, other34 groups, separateF641124 or283 legacy
public-state Version result is migrated. Only this candidate's future actual
execution can qualify this one original group. Failures preserve all outputs.
""").encode()
    need(set(files)=={'admission2090.py','admission270.py','binding.py','current270.py','qualify270.py',
        'candidate-binding.json','actual-cold120.json','source-derivation.json','source-contract.json','README.md'},
        'exact ten-member successor entry')
    for name,raw in files.items():
        if name.endswith('.py'):ast.parse(raw,filename=name)
    return files,dict(schema='heptatorch.inherited270.saved2090.derivation-summary.v1',
        parent_members=len(parent),generated_members=len(files),module_inverses=sorted(rows),
        complete_original_admit_build_unchanged=True,all_original_physical_reader_functions_unchanged=True,
        cases=270,frames=284,native_sessions=270,original_refusal_pairs=14,
        oracle_provenance_checks=11,source_contract=pin(files['source-contract.json']),
        actual_original270=None,native_executed=False,Torch_executed=False)

def put(path,raw):
    path=Path(path);need(path.parent.resolve(strict=True)==path.parent,'canonical exclusive output parent')
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
    try:
        os.fchmod(fd,0o644);at=0
        while at<len(raw):
            count=os.write(fd,raw[at:]);need(count>0,'complete exclusive source write');at+=count
        os.fsync(fd)
    finally:os.close(fd)
    body,record=read(path,pin(raw));need(body==raw,'complete exclusive readback');return record

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),'isolated no-site no-bytecode Python3.12')
    parser=argparse.ArgumentParser()
    for name in ('repository','config','expected-config-sha256','formal-source','first','second','pair','expected-pair-sha256','output-report'):
        parser.add_argument('--'+name,required=True)
    args=parser.parse_args();repository=Path(os.path.abspath(args.repository))
    need(repository.resolve(strict=True)==repository and HERE.parents[2]==repository,'real repository and helper location')
    config_path=Path(os.path.abspath(args.config));need(config_path==HERE/'config.json','fixed configuration role')
    config_raw,config_record=read(config_path,args.expected_config_sha256);config=json.loads(config_raw)
    need(config['schema']=='heptatorch.inherited270.saved2090.preparation-config.v1'
         and config['candidate']==SOURCE and config['target']==NEW,'fixed2090 source and separate namespace')
    target=repository/NEW;output=Path(os.path.abspath(args.output_report))
    need(target.parent.resolve(strict=True)==target.parent and not os.path.lexists(target),'absent package and canonical existing parent')
    need(output.parent.resolve(strict=True)==output.parent and not output.is_relative_to(repository)
         and not os.path.lexists(output),'new outside-checkout complete preparation report')
    for root in(args.formal_source,args.first,args.second):
        need(not output.is_relative_to(Path(root).resolve(strict=True)),'report outside original build/source evidence')
    tracked={str(config_path):config_record};written={};error=None
    report=dict(schema='heptatorch.inherited270.saved2090.preparation-result.v1',status='RUNNING',
        argv=sys.argv,orig_argv=sys.orig_argv,interpreter=str(Path(sys.executable).resolve()),python=sys.version,
        repository=str(repository),target=str(target),native_executed=False,Torch_executed=False,
        original_public_state283='OPEN_UNCHANGED',Version_exceptions_allowed=0)
    try:
        for name,expected in config['repository_inputs'].items():
            _,record=read(repository/relative(name),expected);tracked[record['path']]=record
        for name,expected in config['entry_tools'].items():
            need(relative(name).parent==Path('.'),'flat complete helper input')
            _,record=read(HERE/name,expected);tracked[record['path']]=record
        need(config['entry_tools']['prepare.py']==pin(read(__file__)[0]),'entire actual preparer source frozen')
        binding=load_module(HERE/'binding.py','inherited270_saved2090_preparation_binding',config['entry_tools']['binding.py'])
        bridge=load_module(HERE/'source_bridge.py','inherited270_saved2090_preparation_source_bridge',config['entry_tools']['source_bridge.py'])
        actual=binding.context(repository,args.formal_source,args.first,args.second,args.pair,args.expected_pair_sha256)
        def capture(path,expected=None):
            raw,record=read(path,expected)
            need(record['path']not in tracked or tracked[record['path']]==record,'stable source-bridge input')
            tracked[record['path']]=record
            return raw
        source_proof,bodies=bridge.verify(repository,capture)
        bound=binding.activation(actual)
        parent={name:read(repository/OLD/relative(name),expected)[0]for name,expected in config['parent_package'].items()}
        files,derivation=derive(parent,config,pin(config_raw),dict(context=actual,activation=bound))
        target.mkdir(mode=0o755)
        for name,raw in sorted(files.items()):
            path=target/relative(name);path.parent.mkdir(parents=True,exist_ok=True);written[name]=put(path,raw)
        observed=set()
        for path in target.rglob('*'):
            s=path.lstat();need(not stat.S_ISLNK(s.st_mode),'no generated source alias')
            if stat.S_ISDIR(s.st_mode):continue
            need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'single-link ordinary generated source')
            observed.add(path.relative_to(target).as_posix())
        need(observed==set(files),'entire generated10-member source population')
        for name,record in written.items():need(read(target/name)[1]==record,'all generated bytes/metadata unchanged')
        for name,record in tracked.items():need(read(name)[1]==record,'all original input bytes/metadata unchanged')
        need(binding.activation(binding.context(repository,args.formal_source,args.first,args.second,args.pair,
             args.expected_pair_sha256))==bound,'complete actual SOURCE/dual-cold unchanged after generation')
        report.update(status='PASS_ACTUAL_SOURCE_AND_DUAL_COLD_ENTRY_PREPARATION_ONLY',source_bridge=source_proof,
            activation=bound,derivation=derivation,source_manifest={n:pin(r)for n,r in sorted(files.items())},
            actual_original270=None,all35_groups_qualified=False,F64_view1124_qualified=False)
    except BaseException as caught:
        error=caught;report.update(status='FAIL',error=repr(caught),traceback=traceback.format_exc())
    report['complete_input_records']=tracked;report['created_source_records']=written
    report['partial_outputs_preserved']=error is not None
    result=put(output,encode(report));print(json.dumps(dict(status=report['status'],report=result),sort_keys=True),flush=True)
    if error is not None:raise error

if __name__=='__main__':main()
