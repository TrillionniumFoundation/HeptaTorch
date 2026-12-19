"""Prepare every frozen public pure source and execute its full original source gate."""
import ast,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole preparation input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole preparation input');return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'create-only whole preparation output')
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only preparation')
    raw=sys.stdin.buffer.read();A=json.loads(raw);root=Path(A['root']);need(root.is_absolute() and not root.exists(),'fresh source preparation')
    root.mkdir(parents=True,exist_ok=False);write(root/'exact-request.json',raw)
    report=dict(schema='heptatorch.common3692.public192-pure-source-preparation.v1',status='FAIL_RETAINED',native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,original_fourteen_field_qualification=False)
    try:
        cfg=A['configuration'];original=A['basis_bootstrap'].encode();body=A['bootstrap'].encode();inv=A['inverse']
        need(pin(original)==inv['original'] and pin(body)==inv['derived'] and inv['whole_original_inverse'] is True,'complete original controller identity')
        text=original.decode()
        for e in inv['edits']:
            need(text.count(e['before'])==e['count'],'complete controller forward edit');text=text.replace(e['before'],e['after'])
        need(text.encode()==body,'complete candidate controller')
        for e in reversed(inv['edits']):
            need(text.count(e['after'])==e['count'],'complete controller reverse edit');text=text.replace(e['after'],e['before'])
        need(text.encode()==original,'entire original controller recovered')
        ast.parse(body);write(root/'basis-bootstrap.py',original);write(root/'bootstrap.py',body);save(root/'bootstrap-inverse.json',inv)
        current_configuration=cfg;cfg=cfg['basis_common3675_configuration']
        overlay_raw=read(cfg['overlay_path']);need(pin(overlay_raw)==cfg['overlay'] and len(overlay_raw)<4194304,'complete bounded successor source component')
        basis_raw=read(cfg['basis_capsule_path']);need(pin(basis_raw)==cfg['basis_capsule'],'entire original316 physical capsule')
        plain=gzip.decompress(basis_raw);need(pin(plain)==cfg['basis_capsule_plain'] and len(plain)<4194304,'original component bound preserved')
        files=json.loads(plain);need(type(files) is dict and len(files)==316,'entire original316 source members')
        overlay=json.loads(overlay_raw);need(type(overlay) is dict and len(overlay)==111,'complete exact successor population')
        for name,row in sorted(overlay.items()):
            need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'whole declared source edit')
            if row['before'] is None:need(name not in files,'new member absent in original')
            else:need(name in files and pin(files[name].encode())==row['before'],'entire old member before edit')
            need(pin(row['content'].encode())==row['after'],'entire new member after edit')
            files[name]=row['content']
        need(len(files)==408,'all399 pure and9 wrapper files')
        plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
        need(pin(plain)==cfg['capsule_plain'],'complete frozen408 source bytes')
        packed=gzip.compress(plain,mtime=0);cfg['capsule']=pin(packed)
        need(pin(plain)==dict(bytes=5555977,sha256='71bb7551fac4e827a7f5d3d77c186462d4bef3ba362e795941ab1f46908bc2f1'),'whole original408 source remains fixed')
        cfg=current_configuration
        successor_raw=A['successor_overlay'].encode()
        need(pin(successor_raw)==cfg['successor_overlay'] and len(successor_raw)<4194304,'complete current component with unchanged4MiB bound')
        successor=json.loads(successor_raw)
        need(type(successor) is dict and len(successor)==cfg['successor_overlay_files'],'entire declared current adaptation population')
        for name,row in sorted(successor.items()):
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary complete current source member')
            need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'whole current source edit')
            if row['before'] is None:need(name not in files,'current member absent in original')
            else:need(name in files and pin(files[name].encode())==row['before'],'whole original member before current edit')
            need(pin(row['content'].encode())==row['after'],'whole current member after edit')
            files[name]=row['content']
        need(len(files)==432,'all423 current pure and9 unchanged wrapper files')
        plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
        need(pin(plain)==cfg['capsule_plain'],'entire frozen432 current source bytes')
        packed=gzip.compress(plain,mtime=0);cfg['capsule']=pin(packed)
        write(Path(cfg['successor_overlay_path']),successor_raw)
        namespace={'__name__':'common3692_pure_component_materializer','__file__':str(root/'bootstrap.py')}
        exec(compile(body,str(root/'bootstrap.py'),'exec'),namespace)
        actual=namespace['materialize_components'](cfg)
        need(actual==(packed,plain,files),'independent complete original/controller component replay')
        write(root/'complete-pure-source-capsule.json.gz',packed);save(root/'pure-config.json',cfg)
        for name,text in files.items():
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name and type(text) is str,'ordinary frozen source member')
            write(root/name,text.encode())
        source=root/'source';wrapper=root/'wrapper'
        for directory,manifest_name,wanted in ((source,'source-manifest.json',cfg['source_manifest']),(wrapper,'wrapper-manifest.json',cfg['wrapper_manifest'])):
            b=read(directory/manifest_name);need(pin(b)==wanted,'whole frozen manifest')
            manifest=json.loads(b);need({p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()}==set(manifest['files'])|{manifest_name},'whole exact source membership')
            for n,w in manifest['files'].items():need(pin(read(directory/n))==w,'every whole frozen source member')
        supervisor=wrapper/'current_runtime_process.py'
        need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original process supervisor')
        spec=importlib.util.spec_from_file_location('public192_pure_original_source_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        argv=[sys.executable,'-I','-S','-B',str(source/'source_check.py'),'--report',str(root/'source-admission.json')]
        output=root/'source-process';output.mkdir();save(root/'source-process-request.json',dict(argv=argv,cwd=str(source),timeout_seconds=300))
        result=P.execute(argv,output,300,cwd=source);save(output/'terminal.json',result)
        for channel in ('stdout','stderr'):need(pin(read(output/('runner.'+channel)))==dict(bytes=result[channel+'_bytes'],sha256=result[channel+'_sha256']),'whole original source streams')
        BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
        need(result['started'] is True and result['exit_code']==0 and result['stdout_EOF'] is True and result['stderr_EOF'] is True and result['stderr_bytes']==0 and result['timeout_seconds']==300 and not any(result.get(k) for k in BAD),'every original source process predicate')
        proof=read(root/'source-admission.json');R=json.loads(proof)
        need(R['status']=='PASS_COMPLETE_SPATIAL192_PURE_SOURCE_ONLY' and (R['cases'],R['cycles'],R['snapshots'],R['compared_fields'])==(192,384,2850,34200) and R['original_fourteen_field_qualification'] is False,'full unchanged pure source gate completed')
        for n,t in files.items():need(read(root/n)==t.encode(),'all432 source bytes unchanged')
        need(read(cfg['basis_capsule_path'])==basis_raw and read(cfg['overlay_path'])==overlay_raw,'physical components remain intact')
        need(read(cfg['successor_overlay_path'])==successor_raw,'whole current adaptation component unchanged')
        report.update(status='PASS_COMPLETE_COMMON3692_PUBLIC192_PURE_SOURCE_ONLY',files=432,source_files=423,wrapper_files=9,overlay_files=cfg['successor_overlay_files'],original_overlay_files=111,
            bootstrap=pin(body),configuration=pin(read(root/'pure-config.json')),capsule=cfg['capsule'],capsule_plain=cfg['capsule_plain'],source_admission=pin(proof),
            source_process=result,whole_original_controller_inverse=True,all_original_source_process_resource_gates_preserved=True,
            cases=192,cycles=384,snapshots=2850,compared_fields=34200,source=cfg['comparison']['source'],native=cfg['comparison']['native'],pair=cfg['comparison']['pair'])
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']!='PASS_COMPLETE_COMMON3692_PUBLIC192_PURE_SOURCE_ONLY')
if __name__=='__main__':raise SystemExit(main())
