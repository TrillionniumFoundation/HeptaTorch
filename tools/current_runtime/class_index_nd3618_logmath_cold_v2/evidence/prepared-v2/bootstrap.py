"""Materialize a complete frozen cold package and run the original resource gate."""
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable input');return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'whole create-only output')
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated exact cold controller')
    raw=sys.stdin.buffer.read();C=json.loads(raw);root=Path(C['root'])
    need(root.is_absolute() and '..' not in root.parts and not root.exists(),'fresh separate output root')
    root.mkdir(parents=True,exist_ok=False);write(root/'exact-config.json',raw)
    report=dict(schema='heptatorch.class-index-spatial3618.cold-controller.v2',status='FAIL_RETAINED',
        native_execution_performed=False,Torch_executed=False,process_memory_accessed=False,
        native_compilation_executed=False,public_numerical_qualification_granted=False,
        original_fourteen_field_qualification=False,full_PyTorch_rewrite_complete=False)
    try:
        packed=base64.b64decode(C['capsule_base64'],validate=True);need(pin(packed)==C['capsule'],'entire exact compressed source capsule')
        plain=gzip.decompress(packed);need(pin(plain)==C['capsule_plain'] and len(plain)<4194304,'complete bounded source capsule')
        files=json.loads(plain);need(type(files) is dict and len(files)==79,'all seventy-nine complete cold source files')
        manifest_raw=files['native-source-manifest.json'].encode();manifest=json.loads(manifest_raw)
        need(pin(manifest_raw)==C['native_source_manifest'] and set(files)==set(manifest['files'])|{'native-source-manifest.json'},'whole frozen cold manifest membership')
        need(manifest['source']==C['source'],'exact new source bytes')
        package=root/'source'
        for name,text in files.items():
            relative=Path(name);need(relative.as_posix()==name and not relative.is_absolute() and '..' not in relative.parts and type(text) is str,'ordinary declared source path')
            b=text.encode()
            if name!='native-source-manifest.json':need(pin(b)==manifest['files'][name],'every source member whole pin '+name)
            write(package/relative,b)
        write(root/'complete-source-capsule.json.gz',packed)
        supervisor=Path(C['arguments']['supervisor']);need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process supervisor')
        spec=importlib.util.spec_from_file_location('nan3595_original_controller_process',supervisor)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
        def execute(label,argv,budget):
            logs=root/label;logs.mkdir(parents=True,exist_ok=False)
            save(root/(label+'-request.json'),dict(argv=argv,cwd=str(root),timeout_seconds=budget))
            t=P.execute(argv,logs,budget,cwd=root,mirror_stderr=True);save(logs/'terminal.json',t)
            for name in ('stdout','stderr'):need(pin(read(logs/('runner.'+name)))==dict(bytes=t[name+'_bytes'],sha256=t[name+'_sha256']),'complete original controller stream')
            report[label]=dict(exit_code=t['exit_code'],terminal=pin(read(logs/'terminal.json')))
            need(t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not any(t.get(k) for k in BAD),'all unchanged original controller process predicates')
            return t
        check=execute('source-check-process',[sys.executable,'-I','-S','-B',str(package/'verify_build.py')],300)
        need(check['stdout_bytes']>0,'actual complete source verifier')
        argv=[sys.executable,'-I','-S','-B',str(package/'resource_build.py')]
        names=('parent','joint3471','weighted3483','previous3595','builder','compiler','linker','supervisor','repository')
        need(set(C['arguments'])==set(names),'complete unchanged original controller argument interface')
        for name in names:
            p=Path(C['arguments'][name]);need(p.is_absolute() and '..' not in p.parts,'absolute original build input')
            argv+=['--'+name,str(p)]
        argv+=['--output',str(root/'native-sampled-v1')]
        execute('build-process',argv,3900)
        outer=json.loads(read(root/'native-sampled-v1/report.json'))
        paired=json.loads(read(root/'native-sampled-v1/build/report.json'))
        need(outer['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and
             paired['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and
             outer['source']==paired['source']==C['source'] and outer['native']==paired['native'] and
             outer['paired_report']==pin(read(root/'native-sampled-v1/build/report.json')) and
             paired['complete_products_identical'] and paired['inputs_unchanged'] and paired['native_limits_unchanged'] and
             outer['all_inputs_unchanged'] and outer['all_original_resource_limits_preserved'] and
             outer['whole_original_resource_implementation_unchanged'] and outer['whole_original_supervisor_unchanged'],
             'entire original paired-resource qualification')
        proof=json.loads(read(root/'native-sampled-v1/build/source/source-admission.json'))
        need(proof['status']=='PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY' and proof['source']==C['source'] and
             proof['proof']['whole_parent_inverse'] and proof['proof']['all3618_original_SSA_checks'] and
             len(proof['negative_controls'])==16 and all(x['status']=='REJECTED' for x in proof['negative_controls']) and
             len(proof['proof']['complete_original_ND_negative_controls'])==19 and
             all(x['status']=='REJECTED' for x in proof['proof']['complete_original_ND_negative_controls']) and
             proof['proof']['all18_original_ND_functions_unchanged'],
             'actual H complete source gate')
        for name,text in files.items():need(read(package/name)==text.encode(),'whole final source reread '+name)
        need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole final original supervisor')
        report.update(status='PASS_SOURCE_AND_RESOURCE_OBSERVED_PAIRED_BUILD_ONLY',source=C['source'],native=paired['native'],
            pair=pin(read(root/'native-sampled-v1/build/report.json')),resource_outer=pin(read(root/'native-sampled-v1/report.json')),
            actual_source_proof=pin(read(root/'native-sampled-v1/build/source/source-admission.json')),
            functions=3618,units=paired['units'],sample_count=outer['sample_count'],native_compilation_executed=True,
            all_original_resource_limits_preserved=True,all_source_inputs_unchanged=True)
    except BaseException:report['error']=traceback.format_exc()
    save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report['status']!='PASS_SOURCE_AND_RESOURCE_OBSERVED_PAIRED_BUILD_ONLY')
if __name__=='__main__':raise SystemExit(main())
