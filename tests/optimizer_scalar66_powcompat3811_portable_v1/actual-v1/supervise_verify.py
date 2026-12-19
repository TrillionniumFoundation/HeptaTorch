import pathlib,importlib.util,sys,json
R=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-publication-v1");P=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2")/'package/basis-process.py'
s=importlib.util.spec_from_file_location('portable3811_archive_original_supervisor',P);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
C=R/'verify-control';C.mkdir(exist_ok=False)
a=[sys.executable,'-I','-S','-B',str(R/'publication/restore.py'),'--verify-only','--report',str(R/'publication/complete-verification.json')]
(C/'request-intent.json').write_text(json.dumps(dict(argv=a,timeout_seconds=1200),sort_keys=True,indent=2)+'\n')
t=m.execute(a,C,1200,cwd=R)
(C/'terminal.json').write_text(json.dumps(t,sort_keys=True,indent=2)+'\n')
print(json.dumps(t,sort_keys=True),flush=True)
assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
assert not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
