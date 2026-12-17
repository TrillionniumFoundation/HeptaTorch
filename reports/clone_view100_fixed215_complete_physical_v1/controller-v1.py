#!/usr/bin/env python3
"""Freeze every completed original100 reference/source file and independently restore its bytes and modes."""
import hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest())
def save(path,value):
    with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    root=Path(__file__).resolve().parent
    payload=json.loads((root/'request.json').read_bytes())
    original=Path('/data/heptatorch-clone-view100-fixed215-reference-v1')
    report_raw=(original/'actual-v1-supervised/report.json').read_bytes()
    need(pin(report_raw)['sha256']=='9a447e4c352a18fcfacd983fc932bb0e865fc6935b1e59b3b52c9fb61258d106','complete fixed actual100 whole terminal report')
    need(json.loads(report_raw)['status']=='PASS_ORIGINAL100_ACTUAL_FIXED_TORCH_AND_COMPLETE_PURE_REFERENCE','original actual and independent pure completed')
    process_path=original/'repository/tests/fixed_torch_ci_v2/basis-process.py'
    raw=process_path.read_bytes()
    need(len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','entire original pidfd supervisor9586')
    spec=importlib.util.spec_from_file_location('original100_complete_capture_process',process_path)
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    receipts={}
    def run(name,argv,timeout):
        directory=root/'processes'/name
        inspect.signature(process.execute).bind(argv,directory,timeout,cwd=root,mirror_stderr=True)
        receipt=process.execute(argv,directory,timeout,cwd=root,mirror_stderr=True)
        receipts[name]=receipt
        need(receipt['argv']==argv and receipt['started'] and receipt['exit_code']==0
             and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
             and not receipt.get('forced_cleanup') and not receipt.get('timed_out')
             and not receipt.get('error') and not receipt.get('execution_error')
             and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups')
             and not receipt.get('running_descendants_after_cleanup'),'actual complete physical capture/restore terminal')
        return receipt
    packet=root/'package'
    run('capture',['/usr/bin/python3','-I','-S','-B',str(root/'capture.py'),'--root',str(original),'--output',str(packet)],1800)
    packet_raw=(packet/'packet.json').read_bytes();data=json.loads(packet_raw)
    run('independent-no-original-path-restore',['/usr/bin/python3','-I','-S','-B',str(root/'restore.py'),'--package',str(packet),'--packet-sha256',pin(packet_raw)['sha256'],'--output',str(root/'restored')],1800)
    restore=json.loads((root/'restored-restore-report.json').read_bytes())
    need(restore['files']==data['file_count'] and restore['audit']==dict(original_path_read_attempts=0,process_attempts=0),'all physical originals independently restored')
    report=dict(status='PASS_COMPLETE_ORIGINAL100_REFERENCE_SOURCE_AND_PROCESS_RAW_PHYSICAL_CAPTURE',
        original_root=str(original),original_actual_report=pin(report_raw),package=data,
        original_whole_authority=payload['original_actual_authority'],processes=receipts,
        restore=restore,new_native_execution=False,new_Torch_execution=False,
        original_environment_prefix_copied=False,original_observed_custody_reports_included=True,
        underlying17467_environment_files_archived=False,previous_failure_or_unknown_changed=False,
        full_PyTorch_qualified=False)
    save(root/'report.json',report)
    files=[root/'controller.py',root/'capture.py',root/'restore.py',root/'request.json',root/'report.json',root/'restored-restore-report.json']
    files+=sorted((root/'processes').rglob('*'))
    files+=[p for p in packet.rglob('*') if p.name!='complete.tar.xz']
    rows=[]
    prefix='reports/clone_view100_fixed215_complete_physical_v1'
    for path in files:
        if path.is_file():
            raw=path.read_bytes()
            rows.append(dict(path=prefix+'/'+path.relative_to(root).as_posix(),local_path=str(path),mode=format(path.stat().st_mode&0o777,'06o'),**pin(raw)))
    save(root/'pending-publication-map.json',dict(schema='heptatorch.immutable-pending-complete-physical-publication.v1',files=rows,all_paths=len(rows),unique_objects=len({r['blob'] for r in rows}),native_or_reference_reexecuted=False,main_ref_not_modified=True))
    print(json.dumps(dict(status=report['status'],files=data['file_count'],logical_bytes=data['logical_bytes'],archive=data['archive'],pending=pin((root/'pending-publication-map.json').read_bytes())),sort_keys=True),flush=True)
    return 0
if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as e:
        path=Path(__file__).resolve().parent/'failure.json'
        if not path.exists():save(path,dict(status='FAIL_COMPLETE_REFERENCE100_PHYSICAL_CAPTURE',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),new_native_execution=False,new_Torch_execution=False))
        raise
