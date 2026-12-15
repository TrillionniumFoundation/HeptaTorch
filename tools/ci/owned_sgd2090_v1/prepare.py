#!/usr/bin/env python3
"""Derive a separate owned-SGD entry after real2090 SOURCE and two cold builds.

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
OLD='tests/successor2044_owned_sgd_v1/'
NEW='tests/successor2090_owned_sgd_v1'
TOOL='tools/ci/owned_sgd2090_v1'
KEYS=('bytes','sha256','git_blob_sha1')
SOURCE=dict(bytes=6586178,sha256='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df',
            git_blob_sha1='f2cd1aca73386a500e13656e6d0cb3c2eb06046a')
ORIGIN_SOURCE='7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
ORIGIN_IMAGE='061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'
PLAN=dict(bytes=9686,sha256='899e57decc8244e8f207bd3057814c27470b9e4a697b737326f4ed968b32b1a2',
          git_blob_sha1='4bcc19a2126d99a955b458862d302907c7807610')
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

def derive(parent,config,config_pin,source_bodies,activation):
    """Pure derivation; UNBOUND output is review-only and cannot activate native."""
    need(set(parent)==set(config['parent_package']),'complete original package population')
    for name,raw in parent.items():need(pin(raw)==config['parent_package'][name],'entire original source '+name)
    need(pin(parent['plan.json'])==PLAN,'original24 recipe and5 schedules retain their original SHA')
    actual=activation.get('state')!='UNBOUND'
    image=activation['actual_elf']['sha256']if actual else None
    image_bytes=activation['actual_elf']['bytes']if actual else None
    if actual:
        need(activation['state']=='BOUND_FROM_COMPLETE_SAME_RUN_2090_SOURCE_AND_DUAL_COLD'
             and activation['source']==SOURCE and activation['Version_exceptions_allowed']==0,
             'verified actual2090 activation required for executable constants')
    else:
        need(activation==dict(state='UNBOUND',reason=UNBOUND,source=SOURCE,actual_elf=None),
             'explicit missing actual image and authority in review draft')
    files=dict(parent);edits={}
    def edit(name,before,after,count=1):
        text,item=replace(files[name].decode(),before,after,count)
        files[name]=text.encode();edits.setdefault(name,[]).append(item)
    edit('common.py',"SOURCE = '"+ORIGIN_SOURCE+"'","SOURCE = '"+SOURCE['sha256']+"'")
    edit('common.py',"IMAGE = '"+ORIGIN_IMAGE+"'",'IMAGE = '+repr(image)+'\nIMAGE_BYTES = '+repr(image_bytes))
    edit('common.py',"need(value['source']['sha256']==SOURCE and value['native']['sha256']==IMAGE,'actual successor identities')",
         "need(value['source']['sha256']=='"+ORIGIN_SOURCE+"' and value['native']['sha256']=='"+ORIGIN_IMAGE+"','unchanged recipe origin, independent current2090 activation')")
    tools=dict(config['entry_tools']);tools['config.json']=config_pin
    edit('admission.py',"BASE_BINDING='235ac0bf8e36ee1802025bfc13712fb73a9f65ddfb410185c68b74f561ee281b'",'ENTRY_TOOLS='+repr(tools))
    edit('admission.py','heptatorch.successor2044.owned-sgd-source.v1','heptatorch.successor2090.owned-sgd-source.v1')
    before="""    binding=module(ROOT/'tests/successor2044_inherited_v1/binding.py',
                   'owned_sgd_actual37_cold_binding',BASE_BINDING)
    built,bodies=binding.bind_build(directory,expected,inputs)
    need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE
         and built['functions']==len(bodies)==2044 and len(built['units'])==37,
         'same exact actual source and full fresh37 build')"""
    after="""    helper=ROOT/'tools/ci/owned_sgd2090_v1'
    binding=module(helper/'binding.py','owned_sgd2090_full_actual_source_and_dual_cold',ENTRY_TOOLS['binding.py'])
    built,bodies,source_proof=binding.bind_build(directory,expected,inputs,
        HERE/'candidate-binding.json',helper/'source-policy.json',ENTRY_TOOLS)
    need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE
         and built['functions']==len(bodies)==2090 and len(built['units'])==38
         and source_proof['original_whole_source_inverse']and source_proof['candidate_whole_source_forward'],
         'same actual2090 SOURCE, both fresh38 builds, all120 artifacts and whole2044 ancestry')"""
    edit('admission.py',before,after)
    edit('admission.py',"roles['functions']==2044","roles['functions']==2090")
    edit('qualify.py','from common import HERE, IMAGE, ROOT, need, pin, plan, write',
         'from common import HERE, IMAGE, IMAGE_BYTES, ROOT, need, pin, plan, write')
    edit('qualify.py',"need(admitted_image['bytes']==7864320,'actual complete061d successor image')",
         "need(admitted_image['bytes']==IMAGE_BYTES,'actual complete2090 image frozen from its own two cold builds')")
    edit('qualify.py','all_actual_build_inputs_and117_artifacts_admitted','all_actual_build_inputs_and120_artifacts_admitted')
    edit('qualify.py','sources and117 artifacts unchanged','sources and120 artifacts unchanged')
    edit('pure.py',"need(admitted['native_sha256']==IMAGE and len(bodies)==2044,'exact actual37-object image and whole source')",
         "need(admitted['native_sha256']==IMAGE and len(bodies)==2090,'exact actual38-object image and whole2090 source')")
    edit('pure.py','fields and117 complete artifact identities unchanged','fields and120 complete artifact identities unchanged')
    for name,old,new in (
        ('qualify.py','heptatorch.successor2044.owned-sgd-native-capture.v1','heptatorch.successor2090.owned-sgd-native-capture.v1'),
        ('native_input.py','heptatorch.successor2044.owned-sgd-native-capture.v1','heptatorch.successor2090.owned-sgd-native-capture.v1'),
        ('pure.py','heptatorch.successor2044.owned-sgd-pure-replay.v1','heptatorch.successor2090.owned-sgd-pure-replay.v1'),
        ('pure_input.py','heptatorch.successor2044.owned-sgd-pure-replay.v1','heptatorch.successor2090.owned-sgd-pure-replay.v1'),
        ('run_comparison.py','heptatorch.successor2044.owned-sgd-independent-final-comparison.v1','heptatorch.successor2090.owned-sgd-independent-final-comparison.v1')):
        edit(name,old,new)
    roles=json.loads(parent['owner-role-source.json']);roles['functions']=2090;roles['source']=SOURCE
    for name in roles['roles']:roles['roles'][name]=dict(pin(source_bodies[name]),text=source_bodies[name].decode())
    files['owner-role-source.json']=encode(roles);files['candidate-binding.json']=encode(activation)
    changed=[name for name in parent if files[name]!=parent[name]];inverse={}
    for name in changed:
        before=parent[name];after=files[name]
        if name in edits:
            reconstructed=after.decode()
            for item in reversed(edits[name]):
                need(reconstructed.count(item['after'])==item['count'],'entire inverse endpoint '+name)
                reconstructed=reconstructed.replace(item['after'],item['before'])
            need(reconstructed.encode()==before,'whole original module reverse '+name)
        inverse[name]=dict(before=dict(pin(before),text=before.decode()),after=dict(pin(after),text=after.decode()),
            edits=edits.get(name),transform='whole JSON current source/13 roles replacement'if name=='owner-role-source.json'else'complete exact text replacements')
    files['source-derivation.json']=encode(dict(schema='heptatorch.owned-sgd2090-entry.whole-source-derivation.v1',
        original45_review=config['original45_review'],original_successful_recipe=PLAN,
        original_package_pins=config['parent_package'],changes=inverse,
        unchanged_names=sorted(set(parent)-set(changed)-{'README.md','source-contract.json'}),
        source_contract_transform='noncircular runtime/repository union and actual candidate activation with38/120 identities',
        historical_derivation_JSONs_retained_as_ancestors=True,all_numeric_and_Owner_predicates_unchanged=True,
        actual_native16=None,actual_long5=None,original_public_state283='OPEN_UNCHANGED'))
    old_contract=json.loads(parent['source-contract.json']);contract=copy.deepcopy(old_contract)
    contract['schema']='heptatorch.successor2090.owned-sgd-source.v1'
    contract['source_sha256']=SOURCE['sha256'];contract['native_sha256']=image;contract['native_bytes']=image_bytes
    contract['recipe_origin']=PLAN;contract['actual_execution_binding']=pin(files['candidate-binding.json'])
    contract['complete_build']=dict(functions=2090,units=38,tool_processes=39,dual_tool_processes=78,
        artifacts=120,formal_SOURCE_inputs=25,original_bound_inputs=66,original_generated_inputs=7)
    contract['status']='FROZEN_ACTUAL_SOURCE_AND_DUAL_COLD_NATIVE_ENTRY_UNEXECUTED'if actual else UNBOUND
    contract['repository_inputs']=dict(config['repository_inputs'])
    for name,expected in tools.items():contract['repository_inputs'][TOOL+'/'+name]=expected
    contract['runtime_files']={name:pin(raw)for name,raw in sorted(files.items())
        if name!='source-contract.json'and Path(name).suffix in('.py','.json','.jsonl')}
    need(contract['scope']==old_contract['scope']and contract['Version_exceptions_allowed']==0
         and contract['phase_timeouts']==old_contract['phase_timeouts']
         and contract['per_frame_timeout_seconds']==old_contract['per_frame_timeout_seconds']
         and contract['per_native_child_address_limit']==old_contract['per_native_child_address_limit'],
         'both original groups, zero Version exceptions and all original budgets')
    for name in ('actual_native16','actual_long5','actual_pure','actual_final_official_comparison'):
        need(contract[name]is None,'new candidate actual qualification remains unexecuted')
    files['source-contract.json']=encode(contract)
    files['README.md']=('''# Independent2090 Owned-SGD qualification entry

This generated entry requires same-run formal2090 SOURCE, two fresh38-unit cold
builds, all120 full artifacts and the exact newly discovered ELF. Its source/ELF
constants and activation freeze only after complete original-report replay.
The generator never runs the candidate.

The original899e57 plan remains byte-identical. Its2044/061d labels identify the
historical recipe, not this candidate. The current source-contract and external
candidate-binding identify the new image. All original16 cases and five
schedules64/64/64/64/32 retain every numeric, Version, rollback and whole Owner
assertion. No legacy283 public-state difference is waived or closed.

The original reference package remains at its real original repository path.
Use qualify.py, pure.py and run_comparison.py with their unchanged CLI, this
source-contract SHA and first/native/build.json SHA. Original24 and all five
schedules keep the original strict lock, private official install, complete11
custody and12567 before/after checks. A numerical PASS requires the independent
official comparison. No default application or full35 qualification transfers.

Historical derivation JSONs remain original ancestors. New source-derivation,
the13 current Owner role bodies and complete2044-to2090 source-policy identify
all successor changes. Outputs are exclusive; failures retain partial files
and original evidence. All actual qualification slots start null.
''').encode()
    need(files['plan.json']==parent['plan.json'],'recipe byte identity')
    need(set(files)==set(parent)|{'candidate-binding.json','source-derivation.json'},'exact new45-member package')
    for name,raw in files.items():
        if name.endswith('.py'):ast.parse(raw,filename=name)
    return files,dict(changed=sorted(n for n in parent if files[n]!=parent[n]),
        unchanged=sorted(n for n in parent if files[n]==parent[n]),
        added=['candidate-binding.json','source-derivation.json'],source_contract=pin(files['source-contract.json']),
        original_recipe=PLAN,selected_cases=16,reference_cases=24,schedules=5,scheduled_steps=288,
        Version_exceptions_allowed=0,native_executed=False,Torch_executed=False)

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
    need(config['schema']=='heptatorch.owned-sgd2090-entry.preparation-config.v1'
         and config['candidate']==SOURCE and config['target']==NEW,'fixed2090 source and separate namespace')
    target=repository/NEW;output=Path(os.path.abspath(args.output_report))
    need(target.parent.resolve(strict=True)==target.parent and not os.path.lexists(target),'absent package and canonical existing parent')
    need(output.parent.resolve(strict=True)==output.parent and not output.is_relative_to(repository)
         and not os.path.lexists(output),'new outside-checkout complete preparation report')
    for root in(args.formal_source,args.first,args.second):
        need(not output.is_relative_to(Path(root).resolve(strict=True)),'report outside original build/source evidence')
    tracked={str(config_path):config_record};written={};error=None
    report=dict(schema='heptatorch.owned-sgd2090-entry.preparation-result.v1',status='RUNNING',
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
        binding=load_module(HERE/'binding.py','owned_sgd2090_preparation_binding',config['entry_tools']['binding.py'])
        bridge=load_module(HERE/'source_bridge.py','owned_sgd2090_preparation_source_bridge',config['entry_tools']['source_bridge.py'])
        actual=binding.context(repository,args.formal_source,args.first,args.second,args.pair,args.expected_pair_sha256)
        source_proof,bodies=bridge.verify(read(repository/bridge.PARENT,bridge.PARENT_PIN)[0],
            read(repository/bridge.CANDIDATE,bridge.CANDIDATE_PIN)[0],
            json.loads(read(HERE/'source-policy.json',config['entry_tools']['source-policy.json'])[0]))
        bound=binding.activation(actual)
        parent={name:read(repository/OLD/relative(name),expected)[0]for name,expected in config['parent_package'].items()}
        files,derivation=derive(parent,config,pin(config_raw),bodies,bound)
        target.mkdir(mode=0o755)
        for name,raw in sorted(files.items()):
            path=target/relative(name);path.parent.mkdir(parents=True,exist_ok=True);written[name]=put(path,raw)
        observed=set()
        for path in target.rglob('*'):
            s=path.lstat();need(not stat.S_ISLNK(s.st_mode),'no generated source alias')
            if stat.S_ISDIR(s.st_mode):continue
            need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'single-link ordinary generated source')
            observed.add(path.relative_to(target).as_posix())
        need(observed==set(files),'entire generated45-member source population')
        for name,record in written.items():need(read(target/name)[1]==record,'all generated bytes/metadata unchanged')
        for name,record in tracked.items():need(read(name)[1]==record,'all original input bytes/metadata unchanged')
        need(binding.activation(binding.context(repository,args.formal_source,args.first,args.second,args.pair,
             args.expected_pair_sha256))==bound,'complete actual SOURCE/dual-cold unchanged after generation')
        report.update(status='PASS_ACTUAL_SOURCE_AND_DUAL_COLD_ENTRY_PREPARATION_ONLY',source_bridge=source_proof,
            activation=bound,derivation=derivation,source_manifest={n:pin(r)for n,r in sorted(files.items())},
            actual_native16=None,actual_long5=None,actual_pure=None,actual_official_comparison=None)
    except BaseException as caught:
        error=caught;report.update(status='FAIL',error=repr(caught),traceback=traceback.format_exc())
    report['complete_input_records']=tracked;report['created_source_records']=written
    report['partial_outputs_preserved']=error is not None
    result=put(output,encode(report));print(json.dumps(dict(status=report['status'],report=result),sort_keys=True),flush=True)
    if error is not None:raise error

if __name__=='__main__':main()
