"""Check complete current FE/constructor source domains under original bounds."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import time
import types

HERE=Path(__file__).resolve().parent


def need(value,message):
    if not value:raise ValueError(message)


def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def source_gate(expected):
    raw=(HERE/'source-lock.json').read_bytes()
    need(pin(raw)['sha256']==expected,'complete frozen owner-domain source lock')
    lock=json.loads(raw);names={r['path'] for r in lock['files']}
    need(len(names)==len(lock['files']) and {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}==names|{'source-lock.json'},'complete closed source population')
    for r in lock['files']:
        p=HERE/r['path'];s=p.lstat()
        need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
             and stat.S_IMODE(s.st_mode)==r['mode']==0o644,'whole regular source modes')
        need(pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')},'whole frozen source '+r['path'])
    return raw


def load(path,read,role):
    raw=read(path);m=types.ModuleType(role);m.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source','canonical','support','output'):ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--expected-source-lock-sha256',required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all assertions and original isolated no-site interpreter contract')
    started=time.monotonic();lock=source_gate(a.expected_source_lock_sha256);inputs={}
    def read(path,*expected):
        path=Path(path);raw=path.read_bytes()
        if str(path) in inputs:need(inputs[str(path)]==raw,'same complete bound input')
        inputs[str(path)]=raw
        if expected:need(pin(raw)['sha256']==expected[0],'complete original dependency '+str(path))
        return raw
    F=load(HERE/'current_fe_domains.py',read,'retained800_current_FE_actual')
    S=load(HERE/'basis-fe97/source_domains.py',read,'retained800_complete_FE_basis')
    source=read(a.source);canonical=read(a.canonical);support=read(a.support)
    need(support==read(HERE/'basis-constructor/rng03.hepta'),'actual whole linked support equals complete original')
    actual=S.functions(source);historical=S.functions(canonical)
    owner=json.loads(read(HERE/'basis-fe97/owner-contract.json'))
    tomb=json.loads(read(HERE/'basis-fe97/tombstone-contract.json'))
    fe=F.prove_bodies(source,canonical,support,owner,tomb,S.selected_names(owner,tomb),bind=read)
    fe_raw=(json.dumps(fe,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with (a.output.parent/'FE-complete-source-report.json').open('xb') as stream:stream.write(fe_raw)
    print(json.dumps(dict(stage='all99_current_FE_source_domains_and_original18_refusals',status=fe['status'],complete_report=pin(fe_raw))),flush=True)
    original=load(HERE/'basis-constructor/project.py',read,'retained800_original_constructor_contract')
    data=original.contract(read)
    published_raw=read(HERE/'basis-constructor/published-profile.json',original.PROFILE_SHA)
    need(len(published_raw)==data['profile']['bytes'],'complete original published profile')
    published=json.loads(published_raw)
    domain=load(HERE/'constructor_domain.py',read,'retained800_current_constructor_domain')
    pins_path=HERE/'basis-constructor/constructor-domain-pins.json'
    partition_path=HERE/'basis-constructor/fe_partition.py'
    guard_path=HERE/'basis-constructor/bounded_guard.py'
    read(pins_path,domain.PINS_SHA);read(partition_path,domain.PARTITION_SHA)
    read(guard_path,'573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6')
    selected,construct=domain.semantic_domain(actual,historical,published['function_pins'],
        tuple(data['constructor_names']),published,data,pins_path=pins_path,
        partition_path=partition_path,guard_path=guard_path)
    need(len(selected)==27 and construct['private_base_domain']['completed_leaves']==24,
         'complete original27 bodies and all24 original private-base partition leaves')
    domain_raw=(json.dumps(construct,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (a.output.parent/'constructor-domain-complete-report.json').open('xb') as stream:stream.write(domain_raw)
    print(json.dumps(dict(stage='all27_complete_current_constructor_domains',status='PASS_SOURCE_DOMAIN_ONLY',complete_report=pin(domain_raw))),flush=True)
    prior=load(HERE/'basis-constructor/constructor.py',read,'retained800_complete_original_constructor_reader')
    transition=read(HERE/'basis-constructor/constructor_transition.py',prior.TRANSITION)
    adapted,inverse=prior.source_reader(transition)
    source_only=types.ModuleType('retained800_original_constructor_three_source_inverses')
    source_only.__file__=str(HERE/'basis-constructor/constructor_transition.py')
    original_binding=load(HERE/'basis-constructor/binding.py',read,'retained800_whole_original_binding')
    saved_binding=sys.modules.get('binding')
    sys.modules['binding']=original_binding
    try:
        exec(compile(adapted,source_only.__file__,'exec',dont_inherit=True,optimize=0),source_only.__dict__)
    finally:
        if saved_binding is None:sys.modules.pop('binding',None)
        else:sys.modules['binding']=saved_binding
    oldpins,oldproof=source_only.checked_transition(canonical,historical,published['function_pins'],tuple(data['constructor_names']))
    need(oldpins=={n:S.sha(historical[n]) for n in data['constructor_names']}
         and oldproof['constructor_reverse_edits']==data['required_reverse_edits']
         and oldproof['observed_helper_pins']==data['expected_helpers']
         and oldproof['previously_qualified_runtime_result_transferred'] is False,
         'all three complete unchanged original constructor reverse edits')
    P=domain.load_partition(partition_path);G=P.load_guard(guard_path)
    pins=json.loads(read(pins_path));controls=[]
    def reject(name,before,after):
        body=actual['private_tensor'].decode();need(body.count(before)==1,'one complete negative mutation')
        mutant=dict(actual,private_tensor=body.replace(before,after,1).encode())
        try:domain.private_base_proof(mutant,G,P,pins)
        except (AssertionError,ValueError,RuntimeError) as error:
            controls.append(dict(name=name,rejected=True,error_type=type(error).__name__,message=str(error)))
        else:raise ValueError('unrefused current wrapper corruption '+name)
    reject('wrong-original-incarnation','call(s,node,inc) {"function":"owned_rankn_adam_previous_private_tensor"}',
           'call(s,node,node) {"function":"owned_rankn_adam_previous_private_tensor"}')
    reject('wrong-inherited-branch','accepted:bool = compare.ne(inherited,zero)',
           'accepted:bool = compare.eq(inherited,zero)')
    reject('wrong-preserved-return','block done(value:u64)\n  ret(value)\n',
           'block done(value:u64)\n  wrong:u64 = const() {"value":0}\n  ret(wrong)\n')
    reject('write-before-original-call','block start(s:mutbuf,node:u64,inc:u64)\n',
           'block start(s:mutbuf,node:u64,inc:u64)\n  bad:u64 = call(s,node,inc) {"function":"putw"}\n')
    need(len(controls)==4 and all(r['rejected'] for r in controls),'all four new private-wrapper corruptions rejected')
    constructor_raw=(json.dumps(dict(constructor=construct,original_constructor_transition=oldproof,original_constructor_reader_inverse=inverse,new_private_wrapper_controls=controls),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (a.output.parent/'constructor-complete-source-report.json').open('xb') as stream:stream.write(constructor_raw)
    print(json.dumps(dict(stage='all27_current_constructor_domains_and_original_three_inverses',status='PASS_SOURCE_DOMAIN_ONLY',private_leaves=24,new_controls=4,probability_controls=5,complete_report=pin(constructor_raw))),flush=True)
    need(source_gate(a.expected_source_lock_sha256)==lock,'complete source package final reread')
    for path,raw in inputs.items():need(Path(path).read_bytes()==raw,'whole final input reread '+path)
    result=dict(schema='heptatorch.original35.retained800-owner-domain-actual-source.v1',
        status='PASS_ALL99_FE_AND_ALL27_CONSTRUCTOR_SOURCE_DOMAINS_ONLY',
        source_lock=pin(lock),actual_source=pin(source),canonical_source=pin(canonical),linked_support=pin(support),
        FE=fe,constructor=construct,original_constructor_transition=oldproof,
        original_constructor_reader_inverse=inverse,new_private_wrapper_controls=controls,
        full_source_inputs={p:pin(b) for p,b in sorted(inputs.items())},
        elapsed_seconds=time.monotonic()-started,original_groups=35,original_cases=16365,
        original_F64_cases=1124,original_F64_sessions=1175,native_execution_performed=False,
        Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb') as f:f.write(raw)
    print(json.dumps(dict(status=result['status'],report=pin(raw),FE_refusals=18,constructor_refusals=4)),flush=True)


if __name__=='__main__':main()
