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
    report=dict(schema='heptatorch.class-index-spatial.public192-controller.v1',status='FAIL_RETAINED',
        admission_only=cfg['admission_only'],HIA_native_executed=False,Torch_executed=False,
        process_memory_accessed=False,numerical_qualification_granted=False,original_fourteen_field_qualification=False)
    try:
        basis=Path(cfg['basis_capsule_path']);need(basis.is_absolute() and '..' not in basis.parts,'absolute original source capsule')
        packed=read(basis);need(pin(packed)==cfg['basis_source_capsule'],'whole original frozen source capsule')
        unpacked=gzip.decompress(packed);need(pin(unpacked)==cfg['basis_source_capsule_plain'] and len(unpacked)<4194304,'entire original source capsule and unchanged4MiB cap')
        files=json.loads(unpacked);need(type(files) is dict and len(files)==268,'complete original public source population')
        old_manifest=json.loads(files['source-manifest.json'])
        need(pin(files['source-manifest.json'].encode())==cfg['basis_source_manifest'] and set(files)==set(old_manifest['files'])|{'source-manifest.json'},'complete original capsule source membership')
        for name,want in old_manifest['files'].items():need(pin(files[name].encode())==want,'every original source byte before materialization')
        common_root=Path(cfg['common_package']);need(common_root.is_absolute() and '..' not in common_root.parts,'absolute complete current production package')
        common_raw=read(common_root/'native-source-manifest.json');need(pin(common_raw)==cfg['common_manifest'],'complete immutable common production manifest')
        common=json.loads(common_raw);need(len(common['files'])==86,'complete87-file common production population')
        common_bytes=0
        for name in sorted(set(common['files'])|{'native-source-manifest.json'}):
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary full common source path')
            raw=read(common_root/name);common_bytes+=len(raw)
            if name!='native-source-manifest.json':need(pin(raw)==common['files'][name],'whole frozen common production file')
            target='common-core3675/'+name;need(target not in files,'fresh independent complete source namespace');files[target]=raw.decode()
        need(common_bytes<4194304,'unchanged per-source-component4MiB bound')
        overlay_packed=base64.b64decode(cfg['source_overlay_base64'],validate=True);need(pin(overlay_packed)==cfg['source_overlay'],'whole exact overlay transport')
        overlay_raw=gzip.decompress(overlay_packed);need(pin(overlay_raw)==cfg['source_overlay_plain'] and len(overlay_raw)<4194304,'entire bounded overlay')
        overlay=json.loads(overlay_raw);need(len(overlay)==cfg['source_overlay_files'],'all and only declared adaptations')
        for name,row in overlay.items():
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary exact overlay path')
            need((name not in files and row['before'] is None) or (name in files and pin(files[name].encode())==row['before']),'whole existing source predecessor')
            need(isinstance(row['content'],str) and pin(row['content'].encode())==row['after'],'entire frozen successor source')
            files[name]=row['content']
        need(len(files)==360,'complete independent common consumer population')
        unpacked=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
        need(pin(unpacked)==cfg['source_capsule_plain'],'exact predeclared complete materialized source bytes')
        packed=gzip.compress(unpacked,compresslevel=9,mtime=0)
        need(pin(packed)==cfg['source_capsule'] and gzip.decompress(packed)==unpacked,'whole deterministic materialized source capsule')
        successor_packed=base64.b64decode(cfg['successor_overlay_base64'],validate=True);need(pin(successor_packed)==cfg['successor_overlay'],'whole common3692 successor overlay transport')
        successor_raw=gzip.decompress(successor_packed);need(pin(successor_raw)==cfg['successor_overlay_plain'] and len(successor_raw)<4194304,'unchanged4MiB new component bound')
        successor=json.loads(successor_raw);need(len(successor)==24,'all24 declared whole source adaptations')
        for name,row in successor.items():
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary exact new source path')
            need((name not in files and row['before'] is None) or (name in files and pin(files[name].encode())==row['before']),'whole original common3675 source predecessor')
            need(isinstance(row['content'],str) and pin(row['content'].encode())==row['after'],'entire fixed common3692 consumer source')
            files[name]=row['content']
        need(len(files)==374,'complete independent current3692 consumer population')
        unpacked=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
        need(pin(unpacked)==cfg['successor_source_capsule_plain'],'whole predeclared current374 source capsule')
        packed=gzip.compress(unpacked,compresslevel=9,mtime=0)
        need(pin(packed)==cfg['successor_source_capsule'] and gzip.decompress(packed)==unpacked,'complete deterministic current374 source transport')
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
        source=json.loads(read(root/'source-admission.json'));need(source['status']=='PASS_COMPLETE_SPATIAL192_SOURCE_AND_ORIGINAL_PUBLIC_GATES','complete actual public source admission')
        native_manifest=pin(read(package/'native-source-manifest.json'));need(native_manifest==cfg['native_manifest'],'whole public execution source manifest')
        command=[sys.executable,'-I','-S','-B',str(package/'run_native.py'),'--build-output',cfg['build_output'],
            '--supervisor',str(supervisor),'--repository',cfg['repository'],'--output',str(root/'observed'),
            '--manifest-sha256',native_manifest['sha256']]
        if cfg['admission_only']:command.append('--admission-only')
        execute('observation-process',command,3600)
        actual=json.loads(read(root/'observed/report.json'))
        wanted='PASS_RESOURCE_OBSERVED_PUBLIC_SOURCE_ADMISSION_ONLY' if cfg['admission_only'] else 'PASS_RESOURCE_OBSERVED_PUBLIC_SPATIAL192_NATIVE_ONLY'
        need(actual['status']==wanted and actual['admission_only'] is cfg['admission_only'] and actual['source']==cfg['source'] and actual['native']==cfg['native'] and actual['pair']==cfg['pair'],'complete current-image observation or admission result')
        for name,body in files.items():need(read(package/name)==body.encode(),'all controller source inputs unchanged')
        report.update(status='PASS_COMPLETE_SPATIAL192_ADMISSION_ONLY' if cfg['admission_only'] else 'PASS_COMPLETE_SPATIAL192_NATIVE_CONTROLLER',
            source=cfg['source'],native=cfg['native'],pair=cfg['pair'],source_admission=pin(read(root/'source-admission.json')),
            observation=pin(read(root/'observed/report.json')),cases=actual['cases'],cycles=actual['cycles'],snapshots=actual['snapshots'],frames=actual['frames'],
            HIA_native_executed=not cfg['admission_only'],only_public_protocol_used=True,original_process_and_resource_gates_preserved=True)
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']=='FAIL_RETAINED')
if __name__=='__main__':raise SystemExit(main())
