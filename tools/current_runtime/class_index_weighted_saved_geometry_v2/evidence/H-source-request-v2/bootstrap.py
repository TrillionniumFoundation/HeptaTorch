import hashlib, importlib.util, json, os, stat, sys, traceback
from pathlib import Path

def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary source')
    b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full source');return b
def save(p,d):
    with Path(p).open('x') as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')

need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source bootstrap')
C=json.load(sys.stdin);os.umask(0o022);root=Path(C['root']);root.mkdir(parents=True,exist_ok=False)
save(root/'request-config.json',C)
report=dict(schema='heptatorch.class-index-weighted.saved-geometry.H-source.v2',status='FAIL_RETAINED',Torch_executed=False,native_compilation_executed=False,numerical_qualification_transferred=False)
try:
    inputs={}
    def admit(p,want=None):
        b=read(p);v=pin(b)
        if want is not None:need(v==want,'whole physical pin '+str(p))
        inputs[str(Path(p).resolve())]=v;return b
    repository=root/'repository';directory=repository/'tools/current_runtime/class_index_weighted_saved_geometry_v2'
    directory.mkdir(parents=True,exist_ok=False)
    for name,row in sorted(C['files'].items()):
        rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained immutable source filename')
        b=row['content'].encode();need(pin(b)==row['pin'],'exact transported source')
        p=directory/rel;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
        p.chmod(0o644);admit(p,row['pin'])
    need(len(C['files'])==16,'complete original and saved-geometry source files')
    admit(C['parent'],C['parent_pin']);supervisor=Path(C['supervisor']);admit(supervisor,C['supervisor_pin'])
    spec=importlib.util.spec_from_file_location('weighted_original_source_supervisor',supervisor)
    P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    argv=[sys.executable,'-I','-S','-B',str(directory/'compose.py'),'--parent',C['parent'],'--output',str(root/'source-v1')]
    logs=root/'source-process';logs.mkdir(exist_ok=False)
    save(logs/'request.json',dict(argv=argv,cwd=str(repository),timeout_seconds=300))
    save(root/'complete-inputs.json',inputs)
    terminal=P.execute(argv,logs,300,cwd=repository,mirror_stderr=True);save(logs/'terminal.json',terminal)
    report['process']=terminal
    for stream in ('stdout','stderr'):
        need(pin(read(logs/('runner.'+stream)))==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'whole source process stream')
    need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original source process gate')
    candidate=admit(root/'source-v1/aggregate.hepta',C['source'])
    raw=read(root/'source-v1/source-admission.json');proof=json.loads(raw)
    need(proof['source']==C['source'] and proof['status']=='PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY' and proof['functions']==3483 and proof['all_inputs_unchanged'],'complete actual weighted source proof')
    need(proof['proof']['whole_parent_inverse'] and proof['proof']['all3483_original_SSA_checks'] and len(proof['negative_controls'])==19 and proof['proof']['whole_previous_source_inverse'] is True and all(x['status']=='REJECTED' for x in proof['negative_controls']),'all actual source gates')
    for p,v in inputs.items():need(pin(read(p))==v,'whole input reread')
    report.update(status='PASS_COMPLETE_WEIGHTED_H_SOURCE',source=pin(candidate),source_proof=pin(raw),functions=3483,all_inputs_unchanged=True,complete_input_count=len(inputs))
except BaseException:report['error']=traceback.format_exc()
save(root/'report.json',report)
print(json.dumps({k:report.get(k) for k in ('status','source','source_proof','functions','error')}),flush=True)
raise SystemExit(int(report['status']!='PASS_COMPLETE_WEIGHTED_H_SOURCE'))
