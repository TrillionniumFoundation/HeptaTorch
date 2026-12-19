"""Run the frozen independent public comparison with complete original supervision."""
import ast,base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary pure controller input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole pure controller input');return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'whole create-only pure controller output')
def save(p,v):
    b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();write(p,b);return pin(b)
def materialize_original_common3675_components(cfg):
    basis_raw=read(cfg['basis_capsule_path'])
    need(pin(basis_raw)==cfg['basis_capsule'],'entire original316 physical pure capsule')
    basis_plain=gzip.decompress(basis_raw)
    need(pin(basis_plain)==cfg['basis_capsule_plain'] and len(basis_plain)<4194304,'unchanged original4MiB component bound')
    files=json.loads(basis_plain);need(type(files) is dict and len(files)==316,'entire original316 source component')
    overlay_raw=read(cfg['overlay_path'])
    need(pin(overlay_raw)==cfg['overlay'] and len(overlay_raw)<4194304,'complete bounded successor source component')
    overlay=json.loads(overlay_raw);need(type(overlay) is dict and len(overlay)==111,'exact declared source changes')
    for name,row in sorted(overlay.items()):
        need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'whole explicit source edit')
        if row['before'] is None:need(name not in files,'new source member absent in complete original')
        else:need(name in files and pin(files[name].encode())==row['before'],'entire original source member before edit')
        need(pin(row['content'].encode())==row['after'],'entire successor source member after edit')
        files[name]=row['content']
    need(len(files)==408,'complete current399 pure sources and original9 wrapper')
    plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
    need(pin(plain)==cfg['capsule_plain'],'predeclared complete408 source bytes')
    packed=gzip.compress(plain,mtime=0)
    need(pin(packed)==cfg['capsule'],'entire predeclared component-derived pure capsule')
    need(read(cfg['basis_capsule_path'])==basis_raw and read(cfg['overlay_path'])==overlay_raw,'both complete physical components unchanged')
    return packed,plain,files
def materialize_original_common3692_components(cfg):
    previous=cfg['basis_common3675_configuration']
    old_packed,old_plain,files=materialize_original_common3675_components(previous)
    need(pin(old_plain)==dict(bytes=5555977,sha256='71bb7551fac4e827a7f5d3d77c186462d4bef3ba362e795941ab1f46908bc2f1') and len(files)==408,'entire original408 pure/controller component reproduced')
    successor_raw=read(cfg['successor_overlay_path'])
    need(pin(successor_raw)==cfg['successor_overlay'] and len(successor_raw)<4194304,'unchanged4MiB complete current source component')
    successor=json.loads(successor_raw)
    need(type(successor) is dict and len(successor)==cfg['successor_overlay_files'],'all and only declared complete source adaptations')
    for name,row in sorted(successor.items()):
        p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary complete current source member')
        need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'whole explicit current source edit')
        if row['before'] is None:need(name not in files,'new current source absent in full original')
        else:need(name in files and pin(files[name].encode())==row['before'],'entire original source bytes before adaptation')
        need(pin(row['content'].encode())==row['after'],'entire current source bytes after adaptation')
        files[name]=row['content']
    need(len(files)==432,'all423 current pure sources and unchanged9 resource wrapper sources')
    plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
    need(pin(plain)==cfg['capsule_plain'],'whole predeclared complete current432 source capsule')
    packed=gzip.compress(plain,mtime=0)
    need(pin(packed)==cfg['capsule'] and gzip.decompress(packed)==plain,'whole deterministic current source transport')
    need(read(cfg['successor_overlay_path'])==successor_raw,'all current component bytes unchanged')
    return packed,plain,files
def materialize_components(cfg):
    old_packed,old_plain,old_files=materialize_original_common3692_components(cfg['basis_common3692_configuration'])
    need(pin(old_plain)==dict(bytes=6849730,sha256='fc2081fc5bcb7a0c523d3a391ff5e4bb0b72ff55a58bb0f7315eda34eb8897dc') and len(old_files)==432,'entire original423-source and9-wrapper execution capsule')
    files={}
    for name,text in old_files.items():
        target='source/basis-source/'+name[len('source/'):] if name.startswith('source/') else name
        need(target not in files,'unique complete original source relocation')
        files[target]=text
    overlay_raw=read(cfg['reference_successor_overlay_path'])
    need(pin(overlay_raw)==cfg['reference_successor_overlay'] and len(overlay_raw)<4194304,'whole reference successor under unchanged component bound')
    overlay=json.loads(overlay_raw);need(type(overlay) is dict and len(overlay)==105,'all and only105 declared whole reference adaptations')
    for name,row in sorted(overlay.items()):
        path=Path(name);need(not path.is_absolute() and '..' not in path.parts and path.as_posix()==name,'contained complete successor source')
        need(type(row) is dict and set(row)=={'before','after','content'} and type(row['content']) is str,'explicit whole source edit')
        if row['before'] is None:need(name not in files,'new source absent from entire original')
        else:need(name in files and pin(files[name].encode())==row['before'],'all whole original bytes before adaptation')
        need(pin(row['content'].encode())==row['after'],'all current reference-source bytes')
        files[name]=row['content']
    need(len(files)==534,'all518 current pure sources and16 complete resource wrapper inputs')
    plain=(json.dumps(files,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
    need(pin(plain)==cfg['capsule_plain'],'whole predeclared current execution source bytes')
    packed=gzip.compress(plain,mtime=0)
    need(pin(packed)==cfg['capsule'] and gzip.decompress(packed)==plain,'complete deterministic current source transport')
    need(read(cfg['reference_successor_overlay_path'])==overlay_raw,'all current source component bytes unchanged')
    return packed,plain,files

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure controller')
    raw=sys.stdin.buffer.read();cfg=json.loads(raw);root=Path(cfg['root']);need(root.is_absolute() and '..' not in root.parts and not root.exists(),'fresh distinct pure output')
    root.mkdir(parents=True,exist_ok=False);write(root/'exact-config.json',raw)
    report=dict(schema='heptatorch.class-index-spatial.public192-pure-controller-reference-rebound.v1',status='FAIL_RETAINED',
        HIA_native_executed=False,Torch_executed=False,process_memory_accessed=False,
        public_numerical_qualification_granted=False,original_fourteen_field_qualification=False)
    try:
        packed,plain,files=materialize_components(cfg)
        for name,text in files.items():
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name and isinstance(text,str),'ordinary frozen pure capsule member')
            write(root/name,text.encode())
        write(root/'complete-pure-source-capsule.json.gz',packed)
        source=root/'source';wrapper=root/'wrapper'
        for directory,manifest_name,wanted in ((source,'source-manifest.json',cfg['source_manifest']),(wrapper,'wrapper-manifest.json',cfg['wrapper_manifest'])):
            manifest_raw=read(directory/manifest_name);need(pin(manifest_raw)==wanted,'whole frozen execution manifest')
            manifest=json.loads(manifest_raw)
            need({p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()}==set(manifest['files'])|{manifest_name},'exact frozen execution population')
            for name,want in manifest['files'].items():need(pin(read(directory/name))==want,'every frozen execution file')
        inverse=json.loads(read(wrapper/'run-pure-inverse.json'));basis=read(wrapper/'basis-run-native.py');derived=read(wrapper/'run_pure.py')
        need(pin(basis)==inverse['original'] and pin(derived)==inverse['derived'] and inverse['whole_original_inverse'] is True,'whole original resource wrapper identity')
        text=basis.decode()
        for edit in inverse['edits']:
            need(text.count(edit['before'])==edit['count'],'whole resource wrapper forward edit count');text=text.replace(edit['before'],edit['after'])
        need(text.encode()==derived,'whole derived pure resource wrapper')
        for edit in reversed(inverse['edits']):
            need(text.count(edit['after'])==edit['count'],'whole resource wrapper inverse edit count');text=text.replace(edit['after'],edit['before'])
        need(text.encode()==basis,'every original resource wrapper byte recovered')
        binding_spec=importlib.util.spec_from_file_location('ND192_complete_generation3_consumer_preflight',wrapper/'generation3_preflight.py')
        binding_module=importlib.util.module_from_spec(binding_spec);binding_spec.loader.exec_module(binding_module)
        binding_report=binding_module.check(cfg,source,wrapper)
        save(root/'binding-preflight.json',binding_report)
        supervisor=wrapper/'current_runtime_process.py';need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original pure supervisor')
        comparison=cfg['comparison'];need(comparison['cases']==192 and comparison['cycles']==384 and comparison['snapshots']==2850 and comparison['compared_fields']==34200 and comparison['original_fourteen_field_qualification'] is False,'independent exact public96 scope')
        comparison_pin=save(root/'comparison-config.json',comparison)
        spec=importlib.util.spec_from_file_location('public96_pure_original_controller_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
        def execute(label,argv,budget):
            directory=root/label;directory.mkdir(parents=True,exist_ok=False)
            save(root/(label+'-request.json'),dict(argv=argv,cwd=str(source),timeout_seconds=budget))
            value=P.execute(argv,directory,budget,cwd=source);save(directory/'terminal.json',value)
            for channel in ('stdout','stderr'):need(pin(read(directory/('runner.'+channel)))==dict(bytes=value[channel+'_bytes'],sha256=value[channel+'_sha256']),'whole pure controller stream')
            report[label]=dict(terminal=pin(read(directory/'terminal.json')),exit_code=value['exit_code'])
            need(value['started'] is True and value['exit_code']==0 and value['stdout_EOF'] is True and value['stderr_EOF'] is True and value['stderr_bytes']==0 and value['timeout_seconds']==budget and not any(value.get(k) for k in BAD),'complete original pure controller gates')
        execute('source-process',[sys.executable,'-I','-S','-B',str(source/'source_check.py'),'--report',str(root/'source-admission.json')],300)
        need(json.loads(read(root/'source-admission.json'))['status']=='PASS_COMPLETE_SPATIAL192_PURE_SOURCE_ONLY','entire actual pure source gate')
        argv=[sys.executable,'-I','-S','-B',str(wrapper/'run_pure.py'),'--build-output',comparison['build_output'],'--supervisor',str(supervisor),
            '--repository',cfg['repository'],'--output',str(root/'observed'),'--source',str(source),'--config',str(root/'comparison-config.json'),
            '--config-sha256',comparison_pin['sha256'],'--manifest-sha256',cfg['source_manifest']['sha256']]
        execute('pure-process',argv,3600)
        result_raw=read(root/'observed/report.json');result=json.loads(result_raw)
        need(result['status']=='PASS_RESOURCE_OBSERVED_SPATIAL192_EXACT_PURE_ONLY' and result['public_numerical_qualification_granted'] is True and
             result['original_fourteen_field_qualification'] is False and result['HIA_native_executed'] is False and result['Torch_executed'] is False and
             result['process_memory_accessed'] is False and result['reference_environment_rebound'] is True and result['old_current_custody_restored'] is False and result['historical_fixed_reference_unchanged'] is True and all(result[k]==comparison[k] for k in ('source','native','pair')),'complete exact public qualification with original sampled resources')
        for name,text in files.items():need(read(root/name)==text.encode(),'all whole pure execution sources unchanged')
        report.update(status='PASS_COMPLETE_SPATIAL192_EXACT_PURE_CONTROLLER',source=comparison['source'],native=comparison['native'],pair=comparison['pair'],
            cases=result['cases'],cycles=result['cycles'],snapshots=result['snapshots'],frames=result['frames'],compared_fields=result['compared_fields'],
            pure_observed=pin(result_raw),source_admission=pin(read(root/'source-admission.json')),comparison_config=comparison_pin,binding_preflight=pin(read(root/'binding-preflight.json')),
            entire_original_resource_wrapper_inverse=True,original_process_and_resource_gates_preserved=True,
            public_numerical_qualification_granted=True,original_fourteen_field_qualification=False,
            reference_environment_rebound=True,old_current_custody_restored=False,historical_fixed_reference_unchanged=True,
            reference_environment=result['reference_environment'])
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']!='PASS_COMPLETE_SPATIAL192_EXACT_PURE_CONTROLLER')
if __name__=='__main__':raise SystemExit(main())
