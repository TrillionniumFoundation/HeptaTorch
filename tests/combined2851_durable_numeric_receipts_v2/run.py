#!/usr/bin/env python3
"""One new durable exact2851 cohort, preserving the old94 refusals and all independent raw/strict gates."""
import argparse,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
BUILD_ROOT=Path('/data/heptatorch-combined2851-desktop-r53-v1')
REF94=Path('/data/heptatorch-root-typed-matmul94-reference-v1/actual94')
REF48=Path('/data/heptatorch-root-f64-matmul-ad48-reference-v1/actual')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary entire input '+str(p))
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input '+str(p));return b
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def simple(p):return {k:p[k] for k in ('bytes','sha256')}
def actual_receipt(folder,expected_argv=None,expected_exit=0):
    raw=read(folder/'runner.json');r=json.loads(raw)
    need(r['started'] is True and r['exit_code']==expected_exit and r['stdout_EOF'] is True and r['stderr_EOF'] is True
         and r['forced_cleanup'] is False and not r.get('execution_error') and not r.get('cleanup_errors')
         and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('timed_out'),
         'complete authoritative supervised terminal '+str(folder))
    if expected_argv is not None:need(r['argv']==expected_argv,'entire actual argv')
    for c in ('stdout','stderr'):need(pin(read(folder/('runner.'+c)))==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256']),'complete actual stream '+c)
    return r,pin(raw)
def admit_build():
    bound={}
    def bind(p,w=None):
        p=Path(p);b=read(p);q=pin(b)
        if w is not None:need(q==simple(w),'full frozen build input '+str(p))
        old=bound.setdefault(str(p),dict(**q,mode=stat.S_IMODE(p.stat().st_mode)));need(old==dict(**q,mode=stat.S_IMODE(p.stat().st_mode)),'stable complete build binding')
        return b
    identity=json.loads(read(HERE/'build-identity.json'));top_raw=bind(BUILD_ROOT/'report.json');top=json.loads(top_raw)
    need(top['status']=='PASS_NEW_DESKTOP_EXACT2851_TWO_COLD_BUILDS' and top['source']==dict(bytes=identity['source_bytes'],sha256=identity['source'])
         and top['native_sha256']==identity['image'] and top['units']==54 and top['products_each']==169
         and top['old_qualification_transferred'] is False,'completed exact new desktop build required')
    material=json.loads(bind(BUILD_ROOT/'materialization.json'))
    need(material['status']=='PASS_ALL24_COMPLETE_SOURCE_AND_PROJECT_INPUTS' and len(material['files'])==24,'full original new source24')
    for row in material['files']:
        p=BUILD_ROOT/row['relative_path'];b=bind(p,row)
        need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['blob']
             and stat.S_IMODE(p.stat().st_mode)==int(row['mode'],8)&0o777,'whole original Git byte and mode')
    pairraw=bind(BUILD_ROOT/'paired/report.json',top['paired_report']);pair=json.loads(pairraw)
    need(pair['status']=='PASS_TYPED_MATMUL2851_PAIRED_COLD_BUILD_ONLY' and pair['functions']==2851
         and pair['complete_parent_inverse'] is True and pair['complete_products_identical'] is True and pair['all_inputs_unchanged'] is True
         and pair['source']==top['source'] and pair['native_sha256']==identity['image'] and pair['paired_artifacts']==169
         and pair['runtime_qualified'] is False and pair['parent_runtime_qualification_transferred'] is False,'entire paired source/build qualification')
    need(set(pair['builds'])=={'native-first','native-second'},'both exact cold builds')
    for stage,b in pair['builds'].items():
        d=BUILD_ROOT/'paired'/stage;need(b['path']==str(d) and b['units']==54 and b['native_sha256']==identity['image'],'exact actual cold build path')
        need(set(b['artifacts'])=={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}-{'build.json'} and len(b['artifacts'])==169,'all and only169 actual products')
        for name,w in b['artifacts'].items():bind(d/name,w)
        br=json.loads(bind(d/'build.json',pair['child_reports'][stage]))
        need(br['status']=='PASS_NATIVE_BUILD_ONLY' and br['functions']==2851 and br['units_planned']==len(br['units'])==54
             and br['source_sha256']==identity['source'] and br['native_sha256']==identity['image']
             and br['objects_reused'] is False and br['all_inputs_unchanged'] is True and br['link_exit']==0,'complete actual independent cold predicates')
        for u in br['units']:need(u['compiler_exit']==0 and u['compiler_stderr_bytes']==0,'all54 actual native units')
        for path,w in br['inputs'].items():bind(path,w)
    need(pair['builds']['native-first']['artifacts']==pair['builds']['native-second']['artifacts'],'every actual product matches across independent cold runs')
    for path,w in pair['inputs'].items():bind(path,w)
    for name,w in pair['child_reports'].items():bind(w['path'],w)
    need([row['stage'] for row in pair['processes']]==['compose','partition','native-first','native-second'],'all four original inner paired stages in order')
    for row in pair['processes']:
        folder=BUILD_ROOT/'paired/processes'/row['stage']
        original_record=json.loads(bind(folder/'process.json'))
        need(original_record==row,'entire original paired row equals its physical process record including argv')
        need(row['exit_code']==0 and row['stdout_EOF'] is True and row['stderr_EOF'] is True
             and row['timed_out'] is False and row['stderr']['bytes']==0,'complete original inner child stage terminal')
        for c in ('stdout','stderr'):bind(folder/(c+'.bin'),row[c])
    for name,w in [('paired-authority',top['paired_receipt']),('f64ad2836-emission-authority',top['predecessor_emission_receipt'])]:
        receipt,q=actual_receipt(BUILD_ROOT/name);need(q==simple(w),'complete original outer process receipt');bind(BUILD_ROOT/name/'runner.json',w)
        for c in ('stdout','stderr'):bind(BUILD_ROOT/name/('runner.'+c))
    return dict(status='PASS_ENTIRE_NEW_DESKTOP2851_SOURCE_TWO_COLD_BUILDS_ALL338_PRODUCTS_AND_PROCESSES',
        source=top['source'],image=identity['image'],units_each=54,products_each=169,inputs=bound,new_build_or_Torch_executed=False),identity
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated actual controller')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);(out/'authority').mkdir();(out/'derived').mkdir()
    save(out/'request-intent.json',dict(argv=list(sys.orig_argv),cwd=os.getcwd(),source_index_sha256=a.source_index_sha256,build_root=str(BUILD_ROOT),Torch_reference_executed=False,original_unknown_build_not_restarted=True))
    process_raw=read(HERE/'process.py');need(pin(process_raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original9586 supervisor')
    sp=importlib.util.spec_from_file_location('combined2851_frozen_actual_process',HERE/'process.py');P=importlib.util.module_from_spec(sp);sys.modules[sp.name]=P;sp.loader.exec_module(P)
    stages=[]
    def execute(label,args,expected_exit=0,timeout=1800):
        d=out/'authority'/label;d.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
        save(d/'request.json',dict(argv=argv,cwd=str(HERE),timeout_seconds=timeout,expected_exit_for_explicit_scope=expected_exit))
        inspect.signature(P.execute).bind(argv,d,timeout,cwd=HERE,mirror_stderr=True)
        r=P.execute(argv,d,timeout,cwd=HERE,mirror_stderr=True)
        rr,rp=actual_receipt(d,argv,expected_exit);need(rr==r,'entire supervisor return and physical receipt')
        stages.append(dict(label=label,receipt=rp,exit_code=r['exit_code'],stdout_bytes=r['stdout_bytes'],stderr_bytes=r['stderr_bytes']))
        print(json.dumps(dict(stage=label,status='OBSERVED_COMPLETE_ORIGINAL_TERMINAL',**stages[-1])),flush=True)
        return r
    try:
        execute('source-preflight',[HERE/'verify-source.py','--source-index-sha256',a.source_index_sha256,'--output',out/'source-preflight.json'],timeout=300)
        build_before,identity=admit_build();save(out/'complete-build-before.json',build_before);build=BUILD_ROOT/'paired/native-first'
        index=json.loads(read(HERE/'source-index.json'))
        execute('native52',[HERE/'rankn52/probe.py','--build',build,'--source-index-sha256',pin(read(HERE/'rankn52/source-index.json'))['sha256'],'--output',out/'native52'])
        execute('pure52',[HERE/'pure52/pure.py','--native-directory',out/'native52','--observer-directory',HERE/'rankn52','--build-directory',build,'--output',out/'pure52'])
        execute('original94-preserved-failure',[HERE/'original94/probe.py','--build-directory',build,'--expected-source-sha256',identity['source'],'--output',out/'original94'],expected_exit=1)
        prior=json.loads(read(out/'original94/report.json'));expected=['reject-F64-grad-left','reject-F64-grad-right']
        need(prior['status']=='FAIL_NORMAL_CASES' and prior['cases']==len(prior['rows'])==94 and prior['failed_cases']==expected,'complete prior94 two actual failures retained')
        for row in prior['rows']:
            if row['name'] in expected:
                need(row['status']=='FAIL' and row['observed_matmul_status']==0 and 'wide or half matmul creates no hidden AD/view/input ownership edge' in row['error'],'actual old zero-AD predicate refuses new legitimate result')
            else:need(row['status']=='PASS_NORMAL_REQUEST_AND_COMPLETE_SELECTED_OWNER' and row['error'] is None,'all remaining original92 predicates unchanged')
        execute('expanded94-native',[HERE/'expanded94/probe.py','--build-directory',build,'--expected-source-sha256',identity['source'],'--output',out/'expanded94-native'])
        execute('expanded94-pure',[HERE/'pure94/pure.py','--native-directory',out/'expanded94-native','--observer-directory',HERE/'expanded94','--build-directory',build,'--output',out/'expanded94-pure'])
        execute('native-ad48',[HERE/'native-ad48/native48.py','--build',build,'--out',out/'native-ad48'])
        execute('derive-pure48',[HERE/'bind-ad-readers.py','--mode','pure48','--source-index-sha256',a.source_index_sha256,'--native-report',out/'native-ad48/report.json','--output',out/'derived/pure48'],timeout=300)
        execute('pure-ad48',[out/'derived/pure48/pure.py','--native-directory',out/'native-ad48','--observer-directory',HERE/'native-ad48','--build-directory',build,'--output',out/'pure-ad48'])
        suite94=json.loads(read(REF94/'report.json'))
        save(out/'original94-reference-identity-relocations.json',dict(original_to_local={k:k for k in sorted(set(suite94['inputs'])|set(suite94['fixed_sources']))},
             reference_qualification_reexecuted=False,current_private_environment_rechecked=False,whole_original_before_after_records_preserved=True,whole_fixed_reference_sources_preserved=True,
             exact_current_source_reference_root=str(REF94)))
        execute('derive-strict94',[HERE/'bind-fixed94.py','--source-index-sha256',a.source_index_sha256,'--native-report',out/'expanded94-native/report.json','--pure-report',out/'expanded94-pure/report.json','--output',out/'derived/strict94'],timeout=300)
        execute('fixed94-strict',[out/'derived/strict94/compare.py','--native-report',out/'expanded94-native/report.json','--pure-report',out/'expanded94-pure/report.json','--reference',REF94,'--reference-relocations',out/'original94-reference-identity-relocations.json','--native-sources',HERE/'expanded94','--output',out/'fixed94-strict'])
        suite48=json.loads(read(REF48/'report.json'))
        keys=set(suite48['inputs'])|set(suite48['fixed_sources'])|{suite48['before']['path'],suite48['after']['path']}
        save(out/'original48-reference-identity-relocations.json',{k:k for k in sorted(keys)})
        execute('derive-strict48',[HERE/'bind-ad-readers.py','--mode','strict48','--source-index-sha256',a.source_index_sha256,'--native-report',out/'native-ad48/report.json','--pure-report',out/'pure-ad48/report.json','--output',out/'derived/strict48'],timeout=300)
        execute('fixed48-strict',[out/'derived/strict48/compare.py','--variant','combined2851','--native-report',out/'native-ad48/report.json','--pure-report',out/'pure-ad48/report.json','--build-directory',build,'--native-sources',HERE/'native-ad48','--reference',REF48,'--reference-relocations',out/'original48-reference-identity-relocations.json','--output',out/'fixed48-strict'])
        build_after,_=admit_build();save(out/'complete-build-after.json',build_after);need(build_after==build_before,'every full original build product and input unchanged')
        execute('final-source-preflight',[HERE/'verify-source.py','--source-index-sha256',a.source_index_sha256,'--output',out/'final-source-preflight.json'],timeout=300)
        reports={}
        for name in ('native52','pure52','original94','expanded94-native','expanded94-pure','native-ad48','pure-ad48','fixed94-strict','fixed48-strict'):
            b=read(out/name/'report.json');j=json.loads(b);reports[name]=dict(report=pin(b),status=j['status'],cases=j.get('cases'),frames=j.get('frames'),fields=j.get('compared_fields'),forward_values=j.get('forward_values'))
        result=dict(status='PASS_NEW_DESKTOP2851_ORIGINAL52_BOUNDED94_AND_AD48_COMPLETE_RAW_AND_FIXED_STRICT',source=build_before['source'],image=identity['image'],source_index=pin(read(HERE/'source-index.json')),stages=stages,reports=reports,
            historical_original94_failure_retained=True,old_cloud_numerical_raw_restored=False,old_unknown_pure_session_restarted=False,old_build2124_request_restarted=False,
            new_Torch_executed=False,reference94_and48_reused_with_complete_original_custody=True,all_build_inputs_unchanged=True,
            original160_included=False,highrank_typed36_strict_included=False,full_pytorch_rewrite_complete=False)
        save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True);return 0
    except BaseException:
        result=dict(status='FAIL_PRESERVED_NEW_DESKTOP2851_NUMERICAL_COHORT',error=traceback.format_exc(),stages=stages,old_failures_or_unknown_history_not_rewritten=True,new_Torch_executed=False,full_pytorch_rewrite_complete=False)
        save(out/'failure.json',result);print(json.dumps(result,sort_keys=True),flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
