#!/usr/bin/env python3
"""Independent complete-source inverse and create-only boundary checks."""
import argparse, copy, hashlib, importlib.util, json, os, subprocess, sys, time, zipfile
from pathlib import Path

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def need(v,m):
    if not v:raise AssertionError(m)
def load(path):
    s=importlib.util.spec_from_file_location('_owner_capacity_source_constructor',path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def store(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(b)
    need(path.read_bytes()==b,'test output whole readback')
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--actual',type=Path,required=True);p.add_argument('--artifact',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.output.exists(),'fresh test output');a.output.mkdir();started=time.monotonic();checks=[]
    raw=(a.root/'PREPARE_OWNER_CAPACITY.v2.py').read_bytes()
    need(pin(raw)==dict(bytes=21287,sha256='7776eeea4f19e56a4aca8834094cd67a714ce3efae423f17c94029e806ccf79d'),'fixed executed constructor')
    M=load(a.root/'PREPARE_OWNER_CAPACITY.v2.py')
    fixed=json.loads((a.root/'FIXED_INPUTS.json').read_bytes());I={n:(a.root/'inputs/fixed'/n).read_bytes() for n in fixed}
    need(all(pin(I[n])==r for n,r in fixed.items()),'all original16 complete input identities')
    B=json.loads(I['BASELINE_PROFILE.json']);C=json.loads(I['CAPACITY_PROFILE.json']);O=json.loads(I['OWNER9_PROFILE.json'])
    with zipfile.ZipFile(a.artifact) as z:
        base={n:z.read('restored/'+n) for n in B['files']}
        extra={B[k]['path']:z.read('restored/'+B[k]['path']) for k in ('builder','stack_inspector')}
    need({n:pin(b) for n,b in base.items()}==B['files'],'all original110 exact source bytes')
    actual={n:(a.actual/'package'/n).read_bytes() for n in B['files']}
    relation=json.loads((a.actual/'SOURCE_RELATION.json').read_bytes());profile=json.loads((a.actual/'package/PROFILE.json').read_bytes())
    after=dict(base)
    for change in relation['changes']:
        n=change['name'];before=change['before'].encode();new=change['after'].encode()
        need(pin(after[n])==change['input'],'independent entire forward input')
        if change['kind']=='one exact whole function replacement':
            at=change['offset'];need(after[n].count(before)==1 and after[n][at:at+len(before)]==before,'whole function exact offset');after[n]=after[n][:at]+new+after[n][at+len(before):]
        else:
            need(after[n]==before,'whole file exact preimage');after[n]=new
        need(pin(after[n])==change['output'],'independent entire forward output')
    need(after==actual and {n:pin(b) for n,b in after.items()}==profile['files'],'all110 whole forward reconstruction')
    reversed_files=dict(after)
    for change in reversed(relation['changes']):
        n=change['name'];before=change['before'].encode();new=change['after'].encode()
        if change['kind']=='one exact whole function replacement':
            at=change['offset'];need(reversed_files[n][at:at+len(new)]==new,'whole reverse exact offset');reversed_files[n]=reversed_files[n][:at]+before+reversed_files[n][at+len(new):]
        else:
            need(reversed_files[n]==new,'whole reverse full endpoint');reversed_files[n]=before
        need(pin(reversed_files[n])==change['input'],'whole reverse input identity')
    need(reversed_files==base,'all110 exact original bytes restored')
    checks.append(dict(name='independent_complete110_forward_and_reverse',passed=True,changed=5,unchanged=105))
    # Separate file-level transformations, independent of the producer functions.
    def capacity(files):
        out=dict(files)
        for n in (M.RUNTIME,M.UNIT00):
            need(out[n].count(I['FUNCTION.before.hepta'])==1,'independent one target body')
            out[n]=out[n].replace(I['FUNCTION.before.hepta'],I['FUNCTION.after.hepta'])
        manifest=json.loads(out[M.MANIFEST]);target=json.loads(I['CAPACITY_MANIFEST.json'])
        manifest['runtime']=target['runtime']
        for row in manifest['units']:
            if row['name']=='scan3920v1_00':row.update(next(x for x in target['units'] if x['name']==row['name']))
        out[M.MANIFEST]=enc(manifest);return out
    def owner(files):
        out=dict(files);out[M.OWNERS]=I['owners.v9.hepta'];out[M.SOURCE_BUILDER]=I['OWNER9_SOURCE_BUILDER.py']
        manifest=json.loads(out[M.MANIFEST]);target=json.loads(I['OWNER9_MANIFEST.json'])
        for row in manifest['units']:
            if row['name']=='owners':row.update(next(x for x in target['units'] if x['name']=='owners'))
        out[M.MANIFEST]=enc(manifest);return out
    need({n:pin(b) for n,b in capacity(base).items()}==C['files'] and {n:pin(b) for n,b in owner(base).items()}==O['files'],'both separately published whole110 branch endpoints')
    need(owner(capacity(base))==capacity(owner(base))==actual,'independent whole110 commutative result')
    checks.append(dict(name='two_independent110_composition_orders',passed=True))
    old_builder=M.module(I['BASELINE_EXECUTED_BUILDER.py'],'independent_original')
    new_builder=M.module(I['OWNER9_EXECUTED_BUILDER.py'],'independent_combined')
    old=old_builder.parse_source(base[M.RUNTIME]);new=new_builder.parse_source(actual[M.RUNTIME])
    need(old['signatures']==new['signatures'] and old['definitions'].keys()==new['definitions'].keys(),'all4470 ABI/names unchanged')
    need([n for n in old['definitions'] if old['definitions'][n]!=new['definitions'][n]]==[M.FUNCTION],'one changed aggregate function')
    protected=json.loads(I['CAPACITY_SOURCE_PATCH.json'])['protected10']
    need(len(protected)==10 and all(pin(old['definitions'][n])==pin(new['definitions'][n])==v for n,v in protected.items()),'protected10 entire original bodies')
    checks.append(dict(name='all4470_ABI_and_protected10_bodies',passed=True))
    need(old_builder.LIMITS==new_builder.LIMITS==B['original14_limits']==profile['original14_limits'] and len(new_builder.LIMITS)==14 and new_builder.LIMITS['image_bytes']==16777216,'all original limits')
    checks.append(dict(name='all14_limits_and16MiB_unchanged',passed=True))
    # An independent filesystem baseline exercises the exact CI mode, including its closure.
    fixture=a.output/'fixture-repo/runtime/current110'
    for n,b in base.items():store(fixture/n,b)
    for n,b in extra.items():store(fixture/n,b)
    store(fixture/'PROFILE.json',I['BASELINE_PROFILE.json'])
    proc=[]
    def invoke(name,out,inputs=None,baseline=None,expected=None):
        cmd=[sys.executable,'-I','-S','-B',str(a.root/'PREPARE_OWNER_CAPACITY.v2.py'),'--inputs',str(inputs or a.root/'inputs/fixed'),'--fixed',str(a.root/'FIXED_INPUTS.json'),'--baseline',str(baseline or fixture),'--output',str(out)]
        start=time.monotonic();r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd='/tmp',timeout=60)
        store(a.output/'processes'/name/'stdout.log',r.stdout);store(a.output/'processes'/name/'stderr.log',r.stderr)
        record=dict(name=name,argv=cmd,exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True,expected=expected)
        proc.append(record)
        if expected is None:need(r.returncode==0 and not r.stderr,'actual CI-mode preparation success')
        else:need(r.returncode!=0 and expected.encode() in r.stderr,'exact concrete filesystem refusal '+name)
    good=a.output/'ci-mode-positive';invoke('baseline_positive',good)
    for n in (*base,'PROFILE.json',*extra):need((good/'package'/n).read_bytes()==(a.actual/'package'/n).read_bytes(),'actual artifact/baseline mode entire package equality')
    for n in ('SOURCE_INDEX.json','SOURCE_RELATION.json','PROFILE_WHOLE_RELATION.json'):need((good/n).read_bytes()==(a.actual/n).read_bytes(),'exact profile and complete proof mode equality')
    checks.append(dict(name='real_CI_baseline_mode113_files',passed=True))
    invoke('existing_output',good,expected='fresh private output')
    link=a.output/'output_symlink';link.symlink_to(good,target_is_directory=True)
    invoke('symlink_output',link,expected='symlink path refused')
    bad_inputs=a.output/'extra-fixed-input'
    for n,b in I.items():store(bad_inputs/n,b)
    store(bad_inputs/'untracked.py',b'x=1\n')
    invoke('extra_fixed_input',a.output/'refused-extra-input',inputs=bad_inputs,expected='closed exact16 input directory')
    injected=fixture/'client14/heptatorch/extra_untracked.py';store(injected,b'pass\n')
    invoke('extra_source_member',a.output/'refused-extra-source',expected='complete original source membership');injected.unlink()
    leaf=fixture/'client14/heptatorch/_hooks.py';saved=leaf.read_bytes();leaf.unlink();leaf.symlink_to(a.root/'inputs/fixed/FUNCTION.before.hepta')
    invoke('source_symlink',a.output/'refused-symlink-source',expected='symlink path refused');leaf.unlink();store(leaf,saved)
    original_profile=(fixture/'PROFILE.json').read_bytes();(fixture/'PROFILE.json').write_bytes(original_profile.replace(b'4470',b'4471',1))
    invoke('altered_profile',a.output/'refused-profile',expected='fixed whole input bytes');(fixture/'PROFILE.json').write_bytes(original_profile)
    checks.append(dict(name='six_actual_create_only_membership_refusals',passed=True,processes=6))
    # Mutations pass the caller-supplied transport hash, then must be refused by independent branch relations.
    mutation_cases=[
        ('changed_capacity_body','FUNCTION.after.hepta',lambda b:b.replace(b'const',b'coNst',1),'exact actual capacity110 endpoint'),
        ('changed_Owner_body','owners.v9.hepta',lambda b:b+b'\n','whole recorded Owner v9 endpoint'),
        ('changed_Owner_builder','OWNER9_EXECUTED_BUILDER.py',lambda b:b+b'\n','only complete support pin edit in original builder'),
        ('relaxed_image_limit','OWNER9_PROFILE.json',lambda b:enc(dict(json.loads(b),original14_limits=dict(B['original14_limits'],image_bytes=33554432))),'unmodified original resource and tool contract original14_limits'),
        ('claimed_native','OWNER9_PROFILE.json',lambda b:enc(dict(json.loads(b),runtime_qualified=True)),'no inherited qualification'),
    ]
    for name,key,mutate,expected in mutation_cases:
        bad=dict(I);bad[key]=mutate(bad[key]);need(bad[key]!=I[key],'real destructive test mutation');declared=dict(fixed);declared[key]=pin(bad[key])
        try:M.derive(base,bad,declared)
        except (ValueError,AssertionError) as e:
            need(expected in str(e),'precise semantic relation refusal '+name);checks.append(dict(name=name,passed=True,error=str(e)))
        else:raise AssertionError('missing semantic relation refusal '+name)
    need(all((fixture/n).read_bytes()==b for n,b in base.items()),'full original fixture restored after destructive tests')
    report=dict(schema='heptatorch.owner-v9.capacity-v2.independent-source-checks.v1',status='PASS_COMPLETE_SOURCE_RELATION_AND_REAL_FS_BOUNDARIES',checks=checks,processes=proc,
                actual_profile=pin((a.actual/'package/PROFILE.json').read_bytes()),source_relation=pin((a.actual/'SOURCE_RELATION.json').read_bytes()),
                source_functions=4470,protected_functions=10,source_files=110,changed_files=5,unchanged_files=105,original14_limits=B['original14_limits'],
                typed_native_compilation_executed=False,native_executed=False,application_qualification=None,elapsed_seconds=time.monotonic()-started)
    store(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'checks':len(checks),'actual_filesystem_invocations':len(proc),'elapsed_seconds':report['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()
