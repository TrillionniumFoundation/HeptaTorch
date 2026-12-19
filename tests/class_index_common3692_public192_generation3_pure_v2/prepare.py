"""Prepare the full original pure sources and explicit reference-environment successor."""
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
    report=dict(schema='heptatorch.common3692.public192-reference-rebound-pure-source-preparation.v1',status='FAIL_RETAINED',native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,original_fourteen_field_qualification=False)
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
        previous=cfg['basis_common3692_configuration']
        basis_raw=read(previous['basis_capsule_path']);overlay_raw=read(previous['overlay_path'])
        successor_raw=read(previous['successor_overlay_path'])
        original_namespace={'__name__':'complete_original_common3692_pure_component_materializer','__file__':str(root/'basis-bootstrap.py')}
        exec(compile(original,str(root/'basis-bootstrap.py'),'exec'),original_namespace)
        old_packed,old_plain,old_files=original_namespace['materialize_components'](previous)
        need(pin(old_plain)==dict(bytes=6849730,sha256='fc2081fc5bcb7a0c523d3a391ff5e4bb0b72ff55a58bb0f7315eda34eb8897dc')
             and pin(old_packed)==previous['capsule'] and len(old_files)==432,
             'entire original316-to408-to432 physical component and every unchanged original gate')
        files={}
        for name,text in old_files.items():
            target='source/basis-source/'+name[len('source/'):] if name.startswith('source/') else name
            need(target not in files,'unique relocation of every complete original source member')
            files[target]=text
        rebind_raw=A['reference_successor_overlay'].encode()
        need(pin(rebind_raw)==cfg['reference_successor_overlay'] and len(rebind_raw)<4194304,'whole explicit reference overlay under original component bound')
        rebound=json.loads(rebind_raw);need(type(rebound) is dict and len(rebound)==105,'all105 declared whole reference successor changes')
        for name,row in sorted(rebound.items()):
            path=Path(name);need(not path.is_absolute() and '..' not in path.parts and path.as_posix()==name,'contained whole current source member')
            need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'explicit whole current source edit')
            if row['before'] is None:need(name not in files,'new source absent from entire original')
            else:need(name in files and pin(files[name].encode())==row['before'],'every original source byte before adaptation')
            need(pin(row['content'].encode())==row['after'],'entire current source bytes after adaptation')
            files[name]=row['content']
        need(len(files)==534,'all518 current pure and16 resource wrapper files')
        plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
        need(pin(plain)==cfg['capsule_plain'],'whole predeclared534 source capsule')
        packed=gzip.compress(plain,mtime=0);cfg['capsule']=pin(packed)
        need(gzip.decompress(packed)==plain,'whole deterministic source transport roundtrip')
        write(Path(cfg['reference_successor_overlay_path']),rebind_raw)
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
        binding_spec=importlib.util.spec_from_file_location('ND192_complete_generation3_consumer_preflight',wrapper/'generation3_preflight.py')
        binding_module=importlib.util.module_from_spec(binding_spec);binding_spec.loader.exec_module(binding_module)
        binding_report=binding_module.check(cfg,source,wrapper)
        save(root/'binding-preflight.json',binding_report)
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
        for n,t in files.items():need(read(root/n)==t.encode(),'all534 source bytes unchanged')
        need(read(cfg['basis_capsule_path'])==basis_raw and read(cfg['overlay_path'])==overlay_raw,'physical components remain intact')
        need(read(cfg['successor_overlay_path'])==successor_raw,'whole current adaptation component unchanged')
        need(read(cfg['reference_successor_overlay_path'])==rebind_raw,'whole explicit reference successor component unchanged')
        report.update(status='PASS_COMPLETE_COMMON3692_PUBLIC192_REFERENCE_REBOUND_PURE_SOURCE_ONLY',files=534,source_files=518,wrapper_files=16,overlay_files=105,original_overlay_files=111,
            whole_original_common3692_source_files=423,whole_original_common3692_wrapper_files=9,old_current_custody_restored=False,historical_reference_unchanged=True,
            binding_preflight=pin(read(root/'binding-preflight.json')),bootstrap=pin(body),configuration=pin(read(root/'pure-config.json')),capsule=cfg['capsule'],capsule_plain=cfg['capsule_plain'],source_admission=pin(proof),
            source_process=result,whole_original_controller_inverse=True,all_original_source_process_resource_gates_preserved=True,
            cases=192,cycles=384,snapshots=2850,compared_fields=34200,source=cfg['comparison']['source'],native=cfg['comparison']['native'],pair=cfg['comparison']['pair'])
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']!='PASS_COMPLETE_COMMON3692_PUBLIC192_REFERENCE_REBOUND_PURE_SOURCE_ONLY')
if __name__=='__main__':raise SystemExit(main())
