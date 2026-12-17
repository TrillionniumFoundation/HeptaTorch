import pathlib,json,importlib.util,inspect,hashlib,sys
R=pathlib.Path('/dev/shm/heptatorch-common3128-f32-fixed32-r60-v1');S=R/'source'
CONTROL=pathlib.Path('/tmp/heptatorch-common3128-r60-controller');CONTROL.mkdir(exist_ok=True)
sp=importlib.util.spec_from_file_location('original_application_supervisor',S/'process.py');P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
source_index='602647f8f47abfc095e2db64df09bfda40d0edde0c9708de35db42b1a0a37cb6'
need=lambda v,m: None if v else (_ for _ in ()).throw(AssertionError(m))
authority=R/'authority';authority.mkdir();receipts={}
for stage,script,out in [('f32','run-f32.py','actual-f32-v1'),('fixed32','run32.py','actual32-v1')]:
 argv=[sys.executable,'-I','-S','-B',str(S/script),'--paired','/tmp/heptatorch-root-unified3128-r117-v1/paired','--source-index-sha256',source_index,'--output',str(R/out)]
 d=authority/stage;d.mkdir();inspect.signature(P.execute).bind(argv,d,1800,cwd=S,mirror_stderr=True)
 (d/'request-intent.json').write_text(json.dumps(dict(argv=argv,cwd=str(S),timeout_seconds=1800),sort_keys=True,indent=2)+'\n')
 r=P.execute(argv,d,1800,cwd=S,mirror_stderr=True);receipts[stage]=r
 need(r['argv']==argv and r['started'] and r['stdout_EOF'] and r['stderr_EOF'] and not r['forced_cleanup'] and not r.get('error') and not r.get('execution_error') and not r.get('cleanup_errors') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup'),'complete original process terminal')
 print(json.dumps(dict(stage=stage,exit_code=r['exit_code'],stdout_bytes=r['stdout_bytes'],stderr_bytes=r['stderr_bytes'])),flush=True)
summary=dict(schema='heptatorch.common3128-f32-fixed32.original-application.actual.v1',processes=receipts,all_exit_zero=all(r['exit_code']==0 for r in receipts.values()),full_pytorch_rewrite_complete=False)
(authority/'suite-terminal.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
argv=[sys.executable,'-I','-S','-B',str(CONTROL/'capture.py')];d=CONTROL/'capture-process';d.mkdir();inspect.signature(P.execute).bind(argv,d,900,cwd=CONTROL,mirror_stderr=True)
(d/'request-intent.json').write_text(json.dumps(dict(argv=argv,cwd=str(CONTROL),timeout_seconds=900),sort_keys=True,indent=2)+'\n')
capture=P.execute(argv,d,900,cwd=CONTROL,mirror_stderr=True)
need(capture['argv']==argv and capture['started'] and capture['exit_code']==0 and capture['stdout_EOF'] and capture['stderr_EOF'] and not capture['forced_cleanup'] and not capture.get('error') and not capture.get('cleanup_errors') and not capture.get('running_descendants_after_cleanup'),'complete archive independent restore actual')
print(json.dumps(dict(status='OBSERVED_ORIGINAL_F32_FIXED32_AND_COMPLETE_RAW_CAPTURE',all_exit_zero=summary['all_exit_zero'],capture_receipt=capture)),flush=True)
raise SystemExit(0 if summary['all_exit_zero'] else 1)
