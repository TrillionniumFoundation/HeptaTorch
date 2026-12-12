#!/usr/bin/env python3
"""Repair only post-preparation legacy source identities, with complete inverses."""
import ast,copy,hashlib,json,stat,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=Path("/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/prepared-v1/candidate")
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/post-failure-legacy-source-v1")
BASELINE=B/'original35-exact1247-three-source-domain-repair-v1/execution-v1/original35-complete/original35/native/references/frozen700'
PINS={'tests/current_runtime_legacy/run.py':'c9468a95aeb490bd503f33786d9e483fa484d5c114dd9ec86acf5b62210c2396',
'tests/current_runtime_legacy/sum32.py':'7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca',
'tests/current_runtime_fixtures.py':'a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b',
'tests/current_runtime_legacy/identity-proof.json':'cea99a513d9e85378eef24d6f6e3de163e95027dba402b911ea786ab8148cc38'}
ANCHOR="        configuration, frozen, dependencies, observer = frozen_sources(out, bind)\n"
EXTRA="        _explicit_adapter_path = ROOT / \"tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py\"\n        _explicit_adapter_raw = bind(_explicit_adapter_path, \"de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432\")\n        _explicit_spec = importlib.util.spec_from_file_location('original76_explicit_gradfn_observer_adapter', _explicit_adapter_path)\n        _explicit_adapter = importlib.util.module_from_spec(_explicit_spec)\n        exec(compile(_explicit_adapter_raw, str(_explicit_adapter_path), 'exec', dont_inherit=True, optimize=0), _explicit_adapter.__dict__)\n        configuration, frozen, dependencies, observer = _explicit_adapter.apply(configuration, frozen, dependencies, observer, out, bind)\n"
inputs={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
    if not v:raise AssertionError(m)
def read(path,pin=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'single regular original')
    raw=p.read_bytes();z=p.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(z),'input changed');need(pin is None or sha(raw)==pin,'full input SHA '+str(p))
    inputs[str(p)]={'bytes':len(raw),'sha256':sha(raw),'mode':stat.S_IMODE(z.st_mode)}
    return raw
def save(path,raw):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o600)
def dump(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();save(path,raw);return raw
def change(raw,a,b):
    a=a.encode() if isinstance(a,str) else a;b=b.encode() if isinstance(b,str) else b
    need(a!=b and raw.count(a)==1 and b not in raw,'unique complete literal change')
    return raw.replace(a,b,1),dict(before=a.decode(),after=b.decode(),count=1)
def inverse(raw,edits):
    for e in reversed(edits):
        a=e['before'].encode();b=e['after'].encode();need(e['count']==1 and raw.count(b)==1,'full inverse occurrence')
        raw=raw.replace(b,a,1)
    return raw
need(not Q.exists(),'new independent directory only');Q.mkdir()
before={r:read(P/r,h) for r,h in PINS.items()}
old_proof=json.loads(before['tests/current_runtime_legacy/identity-proof.json'])
need(old_proof['schema']=='heptatorch.current-runtime.legacy-identity.v2' and old_proof['comparison_predicate_or_expected_value_edits']==[],'original exact proof')
a=ANCHOR.encode();full=(ANCHOR+EXTRA).encode()
old_run=before['tests/current_runtime_legacy/run.py']
need(old_run.count(full)==1,'complete already-existing observer insertion')
pre_adapter=old_run.replace(full,a,1)
row=old_proof['files']['tests/current_runtime_legacy/run.py']
need(sha(pre_adapter)==row['derived_sha256'] and len(pre_adapter)==row['derived_bytes'],'old proof exactly predates this adapter')
adapter_path=P/'tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py'
read(adapter_path,'de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432')
root_before='ROOT = Path(__file__).resolve().parents[2]'
root_after='ROOT = Path('+repr(str(P))+')'
after={};edits={}
after['tests/current_runtime_legacy/run.py'],e=change(old_run,root_before,root_after);edits['tests/current_runtime_legacy/run.py']=[e]
sum_raw=before['tests/current_runtime_legacy/sum32.py']
sum_raw,e1=change(sum_raw,root_before,root_after)
sum_raw,e2=change(sum_raw,'LEGACY_RUNNER_SHA = "'+row['derived_sha256']+'"','LEGACY_RUNNER_SHA = "'+sha(after['tests/current_runtime_legacy/run.py'])+'"')
after['tests/current_runtime_legacy/sum32.py']=sum_raw;edits['tests/current_runtime_legacy/sum32.py']=[e1,e2]
new_proof=copy.deepcopy(old_proof)
new_proof['files']['tests/current_runtime_legacy/run.py']['edits'].append(dict(before=ANCHOR,after=ANCHOR+EXTRA,count=1))
for rel in ['tests/current_runtime_legacy/run.py','tests/current_runtime_legacy/sum32.py']:
    rr=new_proof['files'][rel];rr['edits'].extend(edits[rel]);rr['derived_bytes']=len(after[rel]);rr['derived_sha256']=sha(after[rel])
    original=read(BASELINE/rel,rr['original_sha256'])
    need(inverse(after[rel],rr['edits'])==original,'full actual original700 inverse '+rel)
    save(Q/'before/original700'/rel,original)
proof_raw=(json.dumps(new_proof,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
after['tests/current_runtime_legacy/identity-proof.json']=proof_raw
edits['tests/current_runtime_legacy/identity-proof.json']=[dict(before=before['tests/current_runtime_legacy/identity-proof.json'].decode(),after=proof_raw.decode(),count=1)]
fx,e=change(before['tests/current_runtime_fixtures.py'],"LEGACY_PROOF_SHA = '"+PINS['tests/current_runtime_legacy/identity-proof.json']+"'","LEGACY_PROOF_SHA = '"+sha(proof_raw)+"'")
after['tests/current_runtime_fixtures.py']=fx;edits['tests/current_runtime_fixtures.py']=[e]
for rel,raw in after.items():
    need(inverse(raw,edits[rel])==before[rel],'full immediate predecessor inverse '+rel)
    save(Q/rel,raw);save(Q/'before/current'/rel,before[rel])
    if rel.endswith('.py'):compile(raw,str(Q/rel),'exec',dont_inherit=True,optimize=0)
def make_fixture(raw=fx):
    m=types.ModuleType('independent_legacy_fixtures');m.__file__=str(Q/'tests/current_runtime_fixtures.py')
    exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
module=make_fixture();actual_proof=module.verify_legacy_sources(Q,BASELINE)
need(actual_proof==new_proof,'actual unchanged validator checks complete new proof')
old_ast=ast.parse(before['tests/current_runtime_fixtures.py']);new_ast=ast.parse(fx)
functions=lambda tree:{n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
need(functions(old_ast)==functions(new_ast),'entire original verifier predicates unchanged')
negative=[]
def reject(label,mutate):
    pr=copy.deepcopy(new_proof);files=dict(after);mutate(pr,files)
    pr_raw=(json.dumps(pr,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    m=make_fixture();m.LEGACY_PROOF_SHA=sha(pr_raw);original_read=m.read
    def supplied(path,expected=None,inputs=None):
        rel=str(Path(path).relative_to(Q)) if Path(path).is_relative_to(Q) else None
        data=pr_raw if rel=='tests/current_runtime_legacy/identity-proof.json' else files.get(rel)
        if data is None:return original_read(path,expected,inputs)
        m.require(expected is None or m.sha(data)==expected,'mutant complete pinned bytes')
        return data
    m.read=supplied
    try:m.verify_legacy_sources(Q,BASELINE)
    except (AssertionError,ValueError,KeyError) as error:negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',exception_type=type(error).__name__,message=str(error)))
    else:raise AssertionError('bad legacy identity admitted: '+label)
run_rel='tests/current_runtime_legacy/run.py';sum_rel='tests/current_runtime_legacy/sum32.py'
reject('prior_runner_pin',lambda p,f:p['files'][run_rel].update(derived_sha256=old_proof['files'][run_rel]['derived_sha256']))
reject('prior_sum32_pin',lambda p,f:p['files'][sum_rel].update(derived_sha256=PINS[sum_rel]))
reject('missing_runner',lambda p,f:p['files'].pop(run_rel))
reject('extra_file',lambda p,f:p['files'].update({'unrequested.py':copy.deepcopy(p['files'][run_rel])}))
reject('comparison_edit_declared',lambda p,f:p.update(comparison_predicate_or_expected_value_edits=['changed']))
reject('comparison_edit_in_row',lambda p,f:p['files'][run_rel].update(comparison_predicate_or_expected_value_edits=['changed']))
reject('inverse_flag_false',lambda p,f:p['files'][run_rel].update(whole_source_inverse_exact=False))
reject('size_changed',lambda p,f:p['files'][run_rel].update(derived_bytes=p['files'][run_rel]['derived_bytes']+1))
reject('inverse_count_changed',lambda p,f:p['files'][run_rel]['edits'][-1].update(count=2))
reject('adapter_edit_omitted',lambda p,f:p['files'][run_rel]['edits'].pop(-2))
reject('unexpected_ast_claim',lambda p,f:p['files'][run_rel].update(identity_wrapper_AST_changes=[]))
def mutate_numeric(p,f):
    raw=f[run_rel];old=b'"expected_cases": 76';need(raw.count(old)==1,'numeric mutant exact')
    raw=raw.replace(old,b'"expected_cases": 75',1);f[run_rel]=raw
    p['files'][run_rel].update(derived_sha256=sha(raw),derived_bytes=len(raw))
reject('actual_numeric_denominator_changed',mutate_numeric)
need(len(negative)==12,'all source rejections')
derivation=dict(schema='heptatorch.original35.postfailure-legacy-complete-source-inverse.v1',
 original_prepared_root=str(P),original_failure_job='1a2685259d5-10ced-bcb6',
 files={rel:dict(original_path=str(P/rel),original_bytes=len(before[rel]),original_sha256=sha(before[rel]),
 derived_bytes=len(after[rel]),derived_sha256=sha(after[rel]),edits=edits[rel],whole_file_byte_inverse=True) for rel in after},
 complete_original700_identity_proof_preserved=True,comparison_predicate_or_expected_value_edits=[],
 already_present_explicit_gradfn_adapter_bound=True,original_76_cases=76,original_sum32_cases=32,
 original_per_suite_timeout_unchanged=True,original_native_expectations_unchanged=True,
 old_failure_reclassified=False,old_pass_transferred=False,native_executed=False,Torch_executed=False)
deriv_raw=dump(Q/'derivation.json',derivation)
contract=dict(schema='heptatorch.original35.postfailure-legacy-source-contract.v1',
 source_sha256='241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6',
 native_sha256='f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b',
 original_prepared_root=str(P),local_inputs={rel:dict(bytes=len(raw),sha256=sha(raw)) for rel,raw in after.items()},
 derivation_sha256=sha(deriv_raw),native_qualification_transferred=False)
contract_raw=dump(Q/'source-contract.json',contract)
for path,row in list(inputs.items()):read(path,row['sha256'])
report=dict(status='PASS_COMPLETE_LEGACY_IDENTITY_REPAIR_SOURCE_ONLY',schema='heptatorch.original35.postfailure-legacy-source-report.v1',
 source_contract_sha256=sha(contract_raw),derivation_sha256=sha(deriv_raw),positive_complete_inverses=6,
 actual_original_verifier_executed=True,complete_original_verifier_functions_byte_ast_identical=True,
 rejections=negative,rejection_count=len(negative),inputs=inputs,
 original_source_unchanged=True,native_executed=False,Torch_executed=False,
 preparation206_reexecuted=False,numerical_case_denominators=dict(original76=76,sum32=32))
report_raw=dump(Q/'report.json',report)
print(json.dumps(dict(status=report['status'],report_sha256=sha(report_raw),report_bytes=len(report_raw),
 contract_sha256=sha(contract_raw),derivation_sha256=sha(deriv_raw),rejections=len(negative)),sort_keys=True))
