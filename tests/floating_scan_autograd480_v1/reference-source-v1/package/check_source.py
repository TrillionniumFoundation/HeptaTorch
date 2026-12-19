#!/usr/bin/env python3
"""Admit complete new scan480 cases and whole original11/custody wrappers without executing Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,math,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
CASE_PIN=dict(bytes=372587,sha256='307b268c2b52144dd775cfd246af799b099310f94941ce0ba883d5e5387b7602')
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
NORMALIZE=(('leaf-view-ad','scan-ad'),('leaf_view_ad','scan_ad'),('LEAF_VIEW_AD','SCAN_AD'),('PUBLIC84','PUBLIC480'),('public16','public480'),('ordinary leaf-view autograd','floating cumulative-scan autograd'))
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary0644 closed source')
    b=p.read_bytes();t=p.lstat()
    need(len(b)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole source');return b
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,d):
    need(pin(old)==d['original'] and pin(new)==d['derived'],'complete inverse identities');s=old.decode()
    for e in d['changes']:
        need(s.count(e['before'])==e['count'] and e['count']>0,'exact full forward occurrence');s=s.replace(e['before'],e['after'])
    need(s.encode()==new,'whole forward bytes')
    for e in reversed(d['changes']):
        need(s.count(e['after'])==e['count'],'exact full reverse occurrence');s=s.replace(e['after'],e['before'])
    need(s.encode()==old,'whole reverse bytes')
def normalize(s):
    for a,b in NORMALIZE:s=s.replace(a,b)
    return s
def between(s,a,b):
    need(s.count(a)==1 and s.count(b)==1,'unique protected whole boundaries');return s[s.index(a):s.index(b)]
def logical(g,width):
    sh=g['shape'];st=g['strides'];off=g['offset'];raw=bytes.fromhex(g['storage_hex']);n=math.prod(sh)
    need(type(g['is_view']) is bool and len(sh)==len(st)<=5 and all(type(x)is int and x>=0 for x in sh+st) and type(off)is int and off>=0,'complete ordinary nonnegative geometry')
    need(len(raw)%width==0 and n<=297,'bounded whole initialized storage')
    need(not n or off+sum((d-1)*s for d,s in zip(sh,st))+1<=len(raw)//width,'full addressed extent inside own storage')
    need(off<=len(raw)//width or not n,'empty ordinary offset')
    if not g['is_view']:need(sh==[len(raw)//width] and st==[1] and off==0,'ordinary plain dense leaf')
    out=[]
    for i in range(n):
        k=i;p=off
        for d,s in reversed(list(zip(sh,st))):p+=(k%d)*s;k//=d
        out.append(int.from_bytes(raw[p*width:(p+1)*width],'little'))
    return out
def validate_plan(plan,bases,casepin):
    need(casepin==CASE_PIN and plan['case_source']==CASE_PIN,'whole frozen new240 inputs')
    need(plan['schema']=='heptatorch.scan-ad480.reference-plan.v1' and plan['base_case_count']==len(bases)==240 and plan['operations']==['cumprod','cumsum'] and plan['expected_case_count']==480,'complete two operation populations')
    need(plan['original_tensor_fields']==FIELDS and plan['expected_snapshot_count']==5976 and plan['expected_backward_success']==928 and plan['expected_saved_errors']==16,'complete14 and real event populations')
    zero_lanes=nonfinite=rank5=overlap=0
    for i,c in enumerate(bases):
        need(c['index']==i and c['dtype'] in (0,4) and c['kind'] in ('normal','saved_input','saved_output'),'ordered complete base case')
        width={0:4,4:8}[c['dtype']];x=logical(c['input'],width);logical(c['seed'],width)
        shape=c['input']['shape'];rank=len(shape);axis=c['axis']
        need(c['seed']['shape']==shape and type(axis)is int and ((rank==0 and axis==0 and c['dim']in(0,-1))or(rank>0 and 0<=axis<rank and c['dim']in(axis,axis-rank))),'same seed shape and exact normalized axis')
        inner=math.prod(shape[axis+1:]);extent=shape[axis] if rank else 1;outer=math.prod(shape[:axis]);mask=(1<<(width*8-1))-1
        counts=[sum((x[(lane//inner)*extent*inner+j*inner+lane%inner] if rank else x[0])&mask==0 for j in range(extent)) for lane in range(outer*inner if rank else 1)]
        need(c['zero_counts']==counts,'every full logical lane zero census')
        zero_lanes+=sum(n>0 for n in counts);rank5+=rank==5;overlap+=any(v==0 and d>1 for d,v in zip(shape,c['input']['strides']))
        exponent=0x7f800000 if width==4 else 0x7ff0000000000000
        nonfinite+=sum((v&exponent)==exponent for v in x)
        need(c['kind']=='normal' if i<224 else c['kind']!='normal','224 forward/two-backward and16 mutation geometry population')
    need(zero_lanes>0 and nonfinite>0 and rank5==8 and overlap>0,'real zero/nonfinite/rank5/zero-stride cases retained')
    expected=[]
    for oi,op in enumerate(('cumprod','cumsum')):
        for c in bases:
            view=int(c['input']['is_view']);normal=c['kind']=='normal'
            expected.append(dict(index=oi*240+c['index'],source_index=c['index'],operation=op,expected_snapshots=11+3*view if normal else 8+2*view if op=='cumprod' else 13+3*view,successful_backward=2 if normal or op=='cumsum' else 0,expected_saved_errors=int(not normal and op=='cumprod')))
    need(plan['rows']==expected and sum(r['expected_snapshots']for r in expected)==5976 and sum(r['successful_backward']for r in expected)==928 and sum(r['expected_saved_errors']for r in expected)==16,'all480 exact stage expectations')
    return dict(zero_lanes=zero_lanes,nonfinite_logical_words=nonfinite,rank5_base_cases=rank5,overlapping_base_cases=overlap)
def rejected(name,fn):
    try:fn()
    except(ValueError,AssertionError,KeyError,TypeError):return dict(control=name,status='REJECTED')
    raise ValueError('accepted negative control '+name)
def check():
    ixraw=read(HERE/'source-index.json');ix=json.loads(ixraw)
    need(ix['schema']=='heptatorch.scan-ad480.reference-source.v1','explicit new reference schema')
    need(not any(p.is_symlink() for p in HERE.rglob('*')),'no source symlink')
    need({p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}==set(ix['files'])|{'source-index.json'},'exact recursive closed source population')
    inputs={}
    for n,p in ix['files'].items():
        need(not Path(n).is_absolute() and '..'not in Path(n).parts and '\\'not in n,'ordinary relative path')
        raw=read(HERE/n);need(pin(raw)==p,'entire source '+n);inputs[n]=raw
        if n.endswith('.py'):ast.parse(raw,filename=n)
    B=module(HERE/'basis-original/check_source.py','scan480_original84_source_gate');basis_report=B.check()
    need(basis_report['status']=='PASS_LEAF_VIEW_AD_REFERENCE_SOURCE_ONLY' and basis_report['cases']==84 and len(basis_report['negative_controls'])==9,'unchanged complete preceding19 source gate and all controls')
    for n in ('run.py','collect.py'):inverse(inputs['basis-original/'+n],inputs[n],json.loads(inputs[n[:-3]+'-inverse.json']))
    old=normalize(inputs['basis-original/run.py'].decode());new=inputs['run.py'].decode()
    need(between(old,'def main():','        cases_raw=T.read(HERE/"cases.json");')==between(new,'def main():','        cases_raw=T.read(HERE/"cases.json");'),'whole supervisor/original11/custody/lock/worker/streams/provenance unchanged')
    need(between(old,'        T.unchanged(provenance["inputs"]);','        result.update(')==between(new,'        T.unchanged(provenance["inputs"]);','        result.update('),'all original input rereads unchanged')
    need(old[old.index('    except BaseException:result["error"]'):]==new[new.index('    except BaseException:result["error"]'):],'whole supervisor failure and return policy unchanged')
    old=normalize(inputs['basis-original/collect.py'].decode());new=inputs['collect.py'].decode()
    need(between(old,'def main():','    raw=T.read(HERE/"cases.json");')==between(new,'def main():','    raw=T.read(HERE/"cases.json");'),'whole actual original eleven execution unchanged')
    need(between(old,'        report["observer"]','        report.update(')==between(new,'        report["observer"]','        report.update('),'actual PID/argv/CPU/RNG/audit and rereads unchanged')
    need(old[old.index('    except BaseException:report["error"]'):]==new[new.index('    except BaseException:report["error"]'):],'whole collector failure policy unchanged')
    sd=json.loads(inputs['snapshot-inverse.json']);driver=inputs['driver.py'].decode();basis=inputs['basis-original/driver.py'].decode()
    a=between(basis,'    def snapshot(t):\n','    row=dict(');b=between(driver,'    def snapshot(t):\n','    row=dict(')
    need(sd['basis_driver']==pin(inputs['basis-original/driver.py']) and sd['derived_driver']==pin(inputs['driver.py']) and a==sd['original_complete_snapshot'] and b==sd['derived_complete_snapshot'],'whole snapshot identities')
    inverse(a.encode(),b.encode(),dict(original=sd['original_snapshot'],derived=sd['derived_snapshot'],changes=sd['changes']))
    for text in ('torch.cumprod(x,dim=spec[\'dim\'])','torch.cumsum(x,dim=spec[\'dim\'])','y.backward(seed,retain_graph=retain)','y.backward(seed,retain_graph=False)','with torch.no_grad():changed=target.fill_(1.25)','modified by an inplace operation','tensor=raw.as_strided'):
        need(text in driver,'real public operation retained '+text)
    P=module(HERE/'expand.py','scan480_actual_frozen_expander');doc=json.loads(inputs['cases.json']);cases=P.expand(doc);plan=json.loads(inputs['reference-plan.json'])
    coverage=validate_plan(plan,doc['cases'],pin(inputs['cases.json']));need(len(cases)==480 and cases[240]['operation']=='cumsum' and cases[0]['operation']=='cumprod','explicit complete independent operation expansion')
    contract=json.loads(inputs['contract.json']);oldcontract=json.loads(inputs['basis-original/contract.json'])
    keys=('current_complete_custody_before_and_after_required','environment','environment_actual_complete_originals_commit','environment_complete_read_after_admission_commit','environment_root','existing_original_lock_held_across_observation','fixed_build_commit','fixed_torch_version','official_members','original_child_timeout_seconds','original_eleven_predicates_unchanged','private_files','reference_outer_timeout_seconds')
    need(all(contract[k]==oldcontract[k] for k in keys) and contract['original_child_timeout_seconds']==1200 and contract['reference_outer_timeout_seconds']==3600,'all original provenance and execution budgets')
    need(contract['case_source']==CASE_PIN and contract['plan']==pin(inputs['reference-plan.json']) and contract['original_tensor_fields']==FIELDS and contract['comparison']==dict(policy='exact_all14_fields_and_all_F32_F64_words',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True,nan_payload_exact=True),'all exact new public comparison policies')
    need(pin(inputs['environment-identity.json'])==contract['environment'],'entire original generation3 environment')
    controls=[]
    for key in ('expected_case_count','expected_snapshot_count','expected_backward_success','expected_saved_errors'):
        p=copy.deepcopy(plan);p[key]-=1;controls.append(rejected(key,lambda:validate_plan(p,doc['cases'],CASE_PIN)))
    for name in ('missing-field','order','operation','mutation-policy','case-index','rank5','storage-extent','seed-shape','axis'):
        p=copy.deepcopy(plan);c=copy.deepcopy(doc['cases'])
        if name=='missing-field':p['original_tensor_fields'].pop()
        elif name=='order':p['rows'].reverse()
        elif name=='operation':p['operations'].reverse()
        elif name=='mutation-policy':p['rows'][-1]['expected_saved_errors']=1
        elif name=='case-index':c[0]['index']=1
        elif name=='rank5':c[104]['input']['shape']=[1]
        elif name=='storage-extent':c[4]['input']['storage_hex']=''
        elif name=='seed-shape':c[4]['seed']['shape']=[2]
        else:c[4]['axis']=1
        controls.append(rejected(name,lambda:validate_plan(p,c,CASE_PIN)))
    d=json.loads(inputs['run-inverse.json'])
    controls.append(rejected('original1200-timeout',lambda:inverse(inputs['basis-original/run.py'],inputs['run.py'].replace(b'"timeout_seconds":1200',b'"timeout_seconds":1199'),d)))
    controls.append(rejected('frozen-whole240-bytes',lambda:validate_plan(plan,doc['cases'],dict(bytes=CASE_PIN['bytes']+1,sha256=CASE_PIN['sha256']))))
    for n,b in inputs.items():need(read(HERE/n)==b,'whole source reread')
    need(read(HERE/'source-index.json')==ixraw,'whole index reread')
    return dict(status='PASS_SCAN_AD_REFERENCE_SOURCE_ONLY',files=len(ix['files'])+1,cases=480,base_geometries=240,operations=['cumprod','cumsum'],planned_snapshots=5976,successful_backward=928,saved_refusals=16,fields=14,source_manifest=pin(ixraw),case_source=CASE_PIN,whole_controller_inverses=True,original11_and_custody_blocks_unchanged=True,original_child_timeout_seconds=1200,original_outer_timeout_seconds=3600,negative_controls=controls,coverage=coverage,basis_complete_source_report=basis_report,Torch_executed=False,native_executed=False,numerically_qualified=False,original_Owner_tables_qualified=False,original35_qualified=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only execution')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check()
    with a.output.open('xb')as f:f.write(encode(r))
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
