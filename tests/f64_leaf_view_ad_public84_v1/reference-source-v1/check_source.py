#!/usr/bin/env python3
"""Admit original84 and unchanged original11/custody execution boundaries."""
import argparse,ast,copy,hashlib,json,math,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary0644 source')
    raw=path.read_bytes();t=path.lstat()
    need(len(raw)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode','st_nlink')),'whole stable input')
    return raw
def inverse(old,new,d):
    need(pin(old)==d['original'] and pin(new)==d['derived'],'whole inverse pins')
    s=old.decode()
    for e in d['changes']:
        need(s.count(e['before'])==e['count'] and e['count']>0,'whole forward count');s=s.replace(e['before'],e['after'])
    need(s.encode()==new,'whole forward source')
    for e in reversed(d['changes']):
        need(s.count(e['after'])==e['count'],'whole reverse count');s=s.replace(e['after'],e['before'])
    need(s.encode()==old,'whole reverse source')
def normalize_basis(s):
    for before,after in (('adam-f32-step-boundary','leaf-view-ad'),('adam_f32_step_boundary','leaf_view_ad'),('ADAM_F32_STEP_BOUNDARY','LEAF_VIEW_AD'),('PUBLIC16','PUBLIC84'),('default-dtype Adam-family','ordinary leaf-view autograd')):
        s=s.replace(before,after)
    return s
def between(s,start,end):
    need(s.count(start)==1 and s.count(end)==1,'unique complete protected boundaries')
    return s[s.index(start):s.index(end)]
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
CASE_PIN=dict(bytes=26784,sha256='6480672335a595ba0c5f97bf3666505fb987af74028cb34cdcc25c803feb63ea')
def validate_plan(plan,cases,case_pin):
    need(case_pin==CASE_PIN and plan['case_source']==CASE_PIN,'entire original84 case file')
    need(plan['schema']=='heptatorch.leaf-view-ad84.reference-plan.v1' and len(cases)==plan['expected_case_count']==84,'complete original84')
    need(plan['original_tensor_fields']==FIELDS and plan['expected_snapshot_count']==504 and plan['expected_backward_success']==72 and plan['expected_saved_errors']==12,'complete14 and event census')
    want=[]
    for index,c in enumerate(cases):
        need(c['index']==index and c['dtype'] in (0,4) and len(c['shape']) in (0,1,2) and math.prod(c['shape'])==len(c['values']),'entire ordinary original case')
        need(c['opcode']==dict(clone=18,add_self=1,mul_self=3)[c['operation']] and all(type(v) in (int,float) and math.isfinite(v) for v in c['values']),'real public clone or binary kind')
        need(not c.get('saved_mutation') or c['requires_grad'] and c['operation']=='mul_self','actual Saved input')
        want.append(dict(index=index,expected_snapshots=2+(2 if c['is_view'] else 0)+(2+(2 if c['is_view'] else 0) if c.get('saved_mutation') else 4+(4 if c['is_view'] else 0) if c['requires_grad'] else 0),
                         successful_backward=2 if c['requires_grad'] and not c.get('saved_mutation') else 0,expected_saved_errors=int(c.get('saved_mutation',False))))
    need(plan['rows']==want and sum(x['expected_snapshots'] for x in want)==504 and sum(x['successful_backward'] for x in want)==72 and sum(x['expected_saved_errors'] for x in want)==12,'every declared stage census')
def rejected(label,fn):
    try:fn()
    except (ValueError,KeyError,AssertionError):return dict(control=label,status='REJECTED')
    raise ValueError('negative control accepted: '+label)
def check():
    ixraw=read(HERE/'source-index.json');ix=json.loads(ixraw)
    need(ix['schema']=='heptatorch.leaf-view-ad84.reference-source.v1','new closed source schema')
    need(not any(p.is_symlink() for p in HERE.rglob('*')),'no nested source symlinks')
    need({p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}==set(ix['files'])|{'source-index.json'} and len(ix['files'])+1==19,'closed19 complete sources')
    inputs={}
    for name,want in ix['files'].items():
        need(not Path(name).is_absolute() and '..' not in Path(name).parts and '\\' not in name,'relative source path')
        raw=read(HERE/name);need(pin(raw)==want,'entire input '+name);inputs[name]=raw
        if name.endswith('.py'):ast.parse(raw,filename=name)
    oldindex=json.loads(inputs['basis-source-index.json'])
    expected={
      'run.py':dict(bytes=9410,sha256='c43a4edc65485e03c6c6e4153c8f0331dbd96ac725e4816a0362b281b5a01bc0'),
      'collect.py':dict(bytes=5168,sha256='6c4b6c7fd892e6187ceedce56a532d0a1faf818d16dcc17aeada1e59c9616fc3'),
      'driver.py':dict(bytes=9237,sha256='88dc96568d3c979ba72addbd6d14d1e8a17b5af91e845afd592cf958bde81fe3')}
    for name,want in expected.items():
        need(pin(inputs['basis-'+name])==want==oldindex['files'][name],'fixed actual generation3 basis '+name)
    for name in ('run.py','collect.py'):
        inverse(inputs['basis-'+name],inputs[name],json.loads(inputs[name[:-3]+'-inverse.json']))
    old=normalize_basis(inputs['basis-run.py'].decode());new=inputs['run.py'].decode()
    need(between(old,'def main():','        cases_raw=T.read(HERE/"cases.json");')==between(new,'def main():','        cases_raw=T.read(HERE/"cases.json");'),'entire supervisor parser, originals, custody lock, all process/stream/provenance gates unchanged')
    need(between(old,'        T.unchanged(provenance["inputs"]);','        result.update(')==between(new,'        T.unchanged(provenance["inputs"]);','        result.update('),'all original physical input rereads unchanged')
    need(old[old.index('    except BaseException:result["error"]'):]==new[new.index('    except BaseException:result["error"]'):],'entire failure/report/return policy unchanged')
    old=normalize_basis(inputs['basis-collect.py'].decode());new=inputs['collect.py'].decode()
    need(between(old,'def main():','    raw=T.read(HERE/"cases.json");')==between(new,'def main():','    raw=T.read(HERE/"cases.json");'),'actual original11 execution and complete source reads unchanged')
    need(between(old,'        report["observer"]','        report.update(')==between(new,'        report["observer"]','        report.update('),'RNG, actual argv/PID, audit, CPU and input rereads unchanged')
    need(old[old.index('    except BaseException:report["error"]'):]==new[new.index('    except BaseException:report["error"]'):],'entire actual collector failure/report/return unchanged')
    driver=inputs['driver.py'].decode();basis=inputs['basis-driver.py'].decode();sd=json.loads(inputs['snapshot-inverse.json'])
    original=between(basis,'    def snapshot(t):\n','    def inventory():\n')
    need(sd['basis_driver']==pin(inputs['basis-driver.py']) and sd['derived_driver']==pin(inputs['driver.py']) and sd['original_complete_snapshot']==original and sd['original_snapshot']==pin(original.encode()) and driver.count(original)==1,'whole original14 actual snapshot body unchanged')
    need("y=x+x" in driver and "y=x*x" in driver and "y=x.clone()" in driver and "x=reshaped.transpose(0,0)" in driver and "with torch.no_grad():changed=x.fill_(1.25)" in driver,'real same object, view and actual inplace paths')
    need("y.backward(seed,retain_graph=retain)" in driver and "y.backward(seed,retain_graph=False)" in driver and "modified by an inplace operation" in driver,'actual normal backward and Saved RuntimeError')
    plan=json.loads(inputs['reference-plan.json']);cases=json.loads(inputs['cases.json'])['cases'];validate_plan(plan,cases,pin(inputs['cases.json']))
    contract=json.loads(inputs['contract.json']);oldcontract=json.loads(inputs['basis-contract.json'])
    keys=('current_complete_custody_before_and_after_required','environment','environment_actual_complete_originals_commit','environment_complete_read_after_admission_commit','environment_root','existing_original_lock_held_across_observation','fixed_build_commit','fixed_torch_version','official_members','original_child_timeout_seconds','original_eleven_predicates_unchanged','private_files','reference_outer_timeout_seconds')
    need(all(contract[k]==oldcontract[k] for k in keys) and contract['original_child_timeout_seconds']==1200 and contract['reference_outer_timeout_seconds']==3600,'all original provenance/resource contract values')
    need(contract['original_case_source']==CASE_PIN and contract['plan']==pin(inputs['reference-plan.json']) and contract['original_tensor_fields']==FIELDS and contract['comparison']==dict(policy='exact_all14_fields_and_all_finite_F32_F64_words',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),'all exact public comparison requirements')
    need(pin(inputs['environment-identity.json'])==contract['environment']==dict(bytes=1837,sha256='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'),'entire fixed generation3 environment')
    controls=[]
    for name in ('missing-case','missing-field','snapshot-count','backward-count','saved-count','saved-row','order'):
        bad=copy.deepcopy(plan)
        if name=='missing-case':bad['expected_case_count']-=1
        elif name=='missing-field':bad['original_tensor_fields'].pop()
        elif name=='snapshot-count':bad['expected_snapshot_count']-=1
        elif name=='backward-count':bad['expected_backward_success']-=1
        elif name=='saved-count':bad['expected_saved_errors']-=1
        elif name=='saved-row':bad['rows'][-1]['expected_saved_errors']=0
        else:bad['rows'].reverse()
        controls.append(rejected(name,lambda:validate_plan(bad,cases,CASE_PIN)))
    d=json.loads(inputs['run-inverse.json'])
    controls.append(rejected('original1200-timeout',lambda:inverse(inputs['basis-run.py'],inputs['run.py'].replace(b'"timeout_seconds":1200',b'"timeout_seconds":1199'),d)))
    controls.append(rejected('Saved-snapshot-count',lambda:validate_plan(plan,cases,dict(bytes=CASE_PIN['bytes']+1,sha256=CASE_PIN['sha256']))))
    for name,raw in inputs.items():need(read(HERE/name)==raw,'entire input reread')
    need(read(HERE/'source-index.json')==ixraw,'entire index reread')
    return dict(status='PASS_LEAF_VIEW_AD_REFERENCE_SOURCE_ONLY',files=19,cases=84,planned_snapshots=504,successful_backward=72,saved_refusals=12,fields=14,source_manifest=pin(ixraw),case_source=CASE_PIN,whole_controller_inverses=True,whole_original_snapshot_preserved=True,original11_and_custody_blocks_unchanged=True,original_child_timeout_seconds=1200,original_outer_timeout_seconds=3600,negative_controls=controls,Torch_executed=False,native_executed=False,numerically_qualified=False,original_Owner_tables_qualified=False,original35_qualified=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only execution')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();report=check()
    with a.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
