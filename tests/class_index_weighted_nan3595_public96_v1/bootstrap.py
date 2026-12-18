"""Hydrate a frozen public source capsule and run its complete original supervision."""
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary capsule input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable capsule input');return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'entire create-only capsule output')
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated capsule controller')
    raw=sys.stdin.buffer.read();cfg=json.loads(raw);root=Path(cfg['root'])
    need(root.is_absolute() and '..' not in root.parts and not root.exists(),'fresh distinct controller output')
    root.mkdir(parents=True,exist_ok=False);write(root/'exact-config.json',raw)
    report=dict(schema='heptatorch.weighted-saved3595.public96-controller.v1',status='FAIL_RETAINED',
        admission_only=cfg['admission_only'],HIA_native_executed=False,Torch_executed=False,
        process_memory_accessed=False,numerical_qualification_granted=False,original_fourteen_field_qualification=False)
    try:
        packed=base64.b64decode(cfg['source_capsule_base64'],validate=True);need(pin(packed)==cfg['source_capsule'],'whole frozen source capsule')
        unpacked=gzip.decompress(packed);need(pin(unpacked)==cfg['source_capsule_plain'] and len(unpacked)<4194304,'entire exact source capsule decompressed')
        files=json.loads(unpacked);need(type(files) is dict and len(files)==95,'complete independent public source population')
        base_files=dict(files);base_manifest=json.loads(files['source-manifest.json'])
        need(pin(files['source-manifest.json'].encode())==cfg['base_source_manifest'] and set(files)==set(base_manifest['files'])|{'source-manifest.json'},'whole original95 capsule manifest')
        for name,body in base_files.items():
            part=Path(name);need(not part.is_absolute() and '..' not in part.parts and part.as_posix()==name and isinstance(body,str),'ordinary original capsule member')
            if name!='source-manifest.json':need(pin(body.encode())==base_manifest['files'][name],'every complete original capsule member '+name)
        delta=cfg['source_delta'];updates=cfg['source_updates']
        need(type(delta) is dict and set(delta)=={'removed','updated'} and type(delta['removed']) is dict and type(delta['updated']) is dict and
             type(updates) is dict and len(delta['removed'])==9 and len(updates)==len(delta['updated'])==60 and
             set(updates)==set(delta['updated']) and not(set(updates)&set(delta['removed'])),'complete declared whole-file successor')
        for name,wanted in delta['removed'].items():
            need(name in files and pin(files[name].encode())==wanted,'whole removed original member '+name);del files[name]
        for name,body in updates.items():
            row=delta['updated'][name];need(isinstance(body,str) and set(row)=={'before','after'},'whole updated member record')
            need((pin(files[name].encode()) if name in files else None)==row['before'] and pin(body.encode())==row['after'] and
                 row['before']!=row['after'],'entire successor input and output '+name);files[name]=body
        need(set(base_files)-set(files)==set(delta['removed']) and
             {name for name,body in files.items() if name not in base_files or base_files[name]!=body}==set(updates) and
             len(files)==131,'all and only declared successor changes')
        package=root/'source';manifest=json.loads(files['source-manifest.json'])
        need(pin(files['source-manifest.json'].encode())==cfg['source_manifest'] and set(files)==set(manifest['files'])|{'source-manifest.json'},'whole frozen manifest membership')
        for name,body in files.items():
            part=Path(name);need(not part.is_absolute() and '..' not in part.parts and part.as_posix()==name and isinstance(body,str),'ordinary declared capsule path')
            body=body.encode()
            if name!='source-manifest.json':need(pin(body)==manifest['files'][name],'complete capsule source '+name)
            write(package/name,body)
        write(root/'complete-source-capsule.json.gz',packed)
        supervisor=package/'current_runtime_process.py';need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original supervisor')
        spec=importlib.util.spec_from_file_location('weighted_public96_controller_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
        def execute(label,argv,budget):
            out=root/label;out.mkdir(parents=True,exist_ok=False)
            save(root/(label+'-request.json'),dict(argv=argv,timeout_seconds=budget,cwd=str(package)))
            result=P.execute(argv,out,budget,cwd=package);save(out/'terminal.json',result)
            for channel in ('stdout','stderr'):need(pin(read(out/('runner.'+channel)))==dict(bytes=result[channel+'_bytes'],sha256=result[channel+'_sha256']),'whole complete controller streams')
            report[label]=dict(terminal=pin(read(out/'terminal.json')),exit_code=result['exit_code'])
            need(result['started'] is True and result['exit_code']==0 and result['stdout_EOF'] is True and result['stderr_EOF'] is True and result['stderr_bytes']==0 and result['timeout_seconds']==budget and not any(result.get(k) for k in BAD),'complete original controller process '+label)
        execute('source-process',[sys.executable,'-I','-S','-B',str(package/'source_check.py'),'--report',str(root/'source-admission.json')],300)
        source=json.loads(read(root/'source-admission.json'));need(source['status']=='PASS_COMPLETE_PUBLIC96_SOURCE_AND_ORIGINAL_LITERAL_PLAN','complete actual public source admission')
        native_manifest=pin(read(package/'native-source-manifest.json'));need(native_manifest==cfg['native_manifest'],'whole public execution source manifest')
        command=[sys.executable,'-I','-S','-B',str(package/'run_native.py'),'--build-output',cfg['build_output'],
            '--supervisor',str(supervisor),'--repository',cfg['repository'],'--output',str(root/'observed'),
            '--manifest-sha256',native_manifest['sha256']]
        if cfg['admission_only']:command.append('--admission-only')
        execute('observation-process',command,3600)
        actual=json.loads(read(root/'observed/report.json'))
        wanted='PASS_RESOURCE_OBSERVED_PUBLIC_SOURCE_ADMISSION_ONLY' if cfg['admission_only'] else 'PASS_RESOURCE_OBSERVED_PUBLIC_WEIGHTED96_NATIVE_ONLY'
        need(actual['status']==wanted and actual['admission_only'] is cfg['admission_only'] and actual['source']==cfg['source'] and actual['native']==cfg['native'] and actual['pair']==cfg['pair'],'complete current-image observation or admission result')
        for name,body in files.items():need(read(package/name)==body.encode(),'all controller source inputs unchanged')
        report.update(status='PASS_COMPLETE_PUBLIC96_ADMISSION_ONLY' if cfg['admission_only'] else 'PASS_COMPLETE_PUBLIC96_NATIVE_CONTROLLER',
            source=cfg['source'],native=cfg['native'],pair=cfg['pair'],source_admission=pin(read(root/'source-admission.json')),
            observation=pin(read(root/'observed/report.json')),cases=actual['cases'],cycles=actual['cycles'],snapshots=actual['snapshots'],frames=actual['frames'],
            HIA_native_executed=not cfg['admission_only'],only_public_protocol_used=True,original_process_and_resource_gates_preserved=True)
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']=='FAIL_RETAINED')
if __name__=='__main__':raise SystemExit(main())
