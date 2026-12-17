#!/usr/bin/env python3
"""Supervise one new complete pure replay; native and fixed Torch are never executed here."""
import sys,os,argparse,hashlib,importlib.util,inspect,json,stat,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SCOPES={
 'clone54':(54,7994,15988,'PASS_ALL54_COMPLETE_F64_CLONE_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY'),
 'unary216':(216,31976,63952,'PASS_ALL216_COMPLETE_F64_UNARY_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY')}
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary complete supervision input')
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete supervision input')
    return raw
def save(path,value):
    with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated supervisor')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--variant',choices=tuple(SCOPES),required=True);p.add_argument('--source-index-sha256',required=True);p.add_argument('--native-report-sha256',required=True)
    for name in ('native-directory','observer-directory','build-directory','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--timeout',type=int,default=5400);a=p.parse_args();need(a.timeout>0,'positive bounded timeout')
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    save(out/'request-intent.json',dict(argv=list(sys.orig_argv),cwd=os.getcwd(),variant=a.variant,native_report_sha256=a.native_report_sha256,source_index_sha256=a.source_index_sha256,native_rerun=False,Torch_rerun=False,previous_unknown_jobs_not_restarted=True))
    need(pin(read(HERE/'process.py'))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original9586 supervisor')
    s=importlib.util.spec_from_file_location('complete2846_pure_actual_supervisor',HERE/'process.py');P=importlib.util.module_from_spec(s);sys.modules[s.name]=P;s.loader.exec_module(P)
    stages=[]
    def execute(name,args,timeout):
        folder=out/(name+'-authority');folder.mkdir()
        argv=[sys.executable,'-I','-S','-B',*map(str,args)];save(folder/'request.json',dict(argv=argv,cwd=str(HERE),timeout_seconds=timeout))
        inspect.signature(P.execute).bind(argv,folder,timeout,cwd=HERE,mirror_stderr=True)
        r=P.execute(argv,folder,timeout,cwd=HERE,mirror_stderr=True)
        need(r==json.loads(read(folder/'runner.json')) and r['argv']==argv and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('execution_error') and not r.get('error') and not r.get('cleanup_errors') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('timed_out'),'entire authoritative process terminal')
        for c in ('stdout','stderr'):need(pin(read(folder/('runner.'+c)))==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256']),'complete original process stream')
        stages.append(dict(name=name,exit_code=r['exit_code'],receipt=pin(read(folder/'runner.json')),stdout_bytes=r['stdout_bytes'],stderr_bytes=r['stderr_bytes']))
        need(r['exit_code']==0,'actual complete child failed: '+name)
        return r
    try:
        execute('source-preflight',[HERE/'preflight.py','--source-index-sha256',a.source_index_sha256,'--output',out/'source-preflight.json'],300)
        execute('derive',[HERE/'derive.py','--variant',a.variant,'--source-index-sha256',a.source_index_sha256,'--native-report',a.native_directory/'report.json','--native-report-sha256',a.native_report_sha256,'--observer-directory',a.observer_directory,'--build-directory',a.build_directory,'--output',out/'derived'],600)
        binding_raw=read(out/'derived/binding.json');binding=json.loads(binding_raw)
        need(binding['status']=='PASS_COMPLETE_SOURCE_AND_NEW_REPORT_BINDING_ONLY' and binding['variant']==a.variant and binding['whole_inverse'] is True and binding['all_nonmain_functions_byte_identical'] is True and binding['original_native_report']['sha256']==a.native_report_sha256 and binding['audit']==dict(process_attempts=0,torch_import_attempts=0),'whole successful source derivation')
        need(pin(read(out/'derived/pure.py'))==binding['derived'],'entire derived pure reader')
        execute('pure',[out/'derived/pure.py','--native-directory',a.native_directory,'--observer-directory',a.observer_directory,'--build-directory',a.build_directory,'--output',out/'pure'],a.timeout)
        raw=read(out/'pure/report.json');j=json.loads(raw);count,frames,owners,status=SCOPES[a.variant]
        need(j['status']==status and j['cases']==count and j['frames']==frames and j['Owner_endpoints']==owners and j['audit']==dict(process_attempts=0,torch_import_attempts=0) and j['error'] is None and j['complete_original_case_reports_equal'] is True and j['all_inputs_unchanged'] is True and j['native_executed'] is False and j['Torch_executed'] is False and j['original_report']==binding['original_native_report'],'every original case frame and complete Owner independently replayed')
        need(pin(read(out/'derived/pure.py'))==binding['derived'] and pin(read(out/'derived/binding.json'))==pin(binding_raw),'entire frozen new reader and binding unchanged')
        execute('final-source-preflight',[HERE/'preflight.py','--source-index-sha256',a.source_index_sha256,'--output',out/'final-source-preflight.json'],300)
        need(read(out/'source-preflight.json')==read(out/'final-source-preflight.json'),'every original frozen source unchanged')
        result=dict(status='PASS_SUPERVISED_EXACT2846_COMPLETE_PURE',variant=a.variant,cases=count,frames=frames,Owner_endpoints=owners,physical_files=j['physical_files'],logical_Owner_bytes=j['logical_Owner_bytes'],source=j['source'],native=j['native'],original_native_report=j['original_report'],pure_report=pin(raw),binding=pin(binding_raw),stages=stages,audit=j['audit'],native_reexecuted=False,Torch_reexecuted=False,fixed_Torch_strict_join_completed=False,full_pytorch_rewrite_complete=False)
        save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True);return 0
    except BaseException:
        result=dict(status='FAIL_PRESERVED_NEW_EXACT2846_PURE',variant=a.variant,error=traceback.format_exc(),stages=stages,native_or_Torch_executed=False,previous_failures_or_unknown_not_reclassified=True,full_pytorch_rewrite_complete=False)
        save(out/'failure.json',result);print(json.dumps(result,sort_keys=True),flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
