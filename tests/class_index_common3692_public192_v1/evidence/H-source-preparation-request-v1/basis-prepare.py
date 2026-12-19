"""Create-only transport preparation and full original public source gate; no numeric work."""
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole preparation input')
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable entire preparation input')
    return b
def write(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(mode);need(read(p)==b,'whole create-only preparation output')
def dump(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=sys.stdin.buffer.read();c=json.loads(raw);root=Path(c['root'])
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source environment')
need(root.is_absolute() and '..' not in root.parts and not root.exists(),'fresh source preparation root')
root.mkdir(parents=True,exist_ok=False);write(root/'exact-preparation-config.json',raw)
result=dict(schema='heptatorch.common3675.sdk-envelope-source-preparation.v2',status='FAIL_RETAINED',HIA_native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False)
try:
    packed=read(c['original_capsule_path']);need(pin(packed)==c['original_capsule'],'whole prior360 transport')
    plain=gzip.decompress(packed);need(pin(plain)==c['original_plain'],'whole prior360 source bytes')
    files=json.loads(plain);need(type(files) is dict and len(files)==360,'entire360 predecessor population')
    manifest=json.loads(files['source-manifest.json'])
    need(set(files)==set(manifest['files'])|{'source-manifest.json'},'whole original manifest membership')
    for n,want in manifest['files'].items():need(pin(files[n].encode())==want,'all original360 files before changes')
    need(set(c['patch'])=={'image_admission.py','source_check.py','common-core-inverses.json','native-source-manifest.json','source-manifest.json'},'only five source/envelope adaptations')
    for n,row in c['patch'].items():
        need(pin(files[n].encode())==row['before'] and pin(row['content'].encode())==row['after'],'whole explicit source adaptation')
        files[n]=row['content']
    newmanifest=json.loads(files['source-manifest.json'])
    need(set(files)==set(newmanifest['files'])|{'source-manifest.json'},'whole successor membership')
    for n,want in newmanifest['files'].items():need(pin(files[n].encode())==want,'every frozen successor source byte')
    plain=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
    need(pin(plain)==c['expected_plain'],'entire predeclared successor360 bytes')
    packed=gzip.compress(plain,compresslevel=9,mtime=0);need(gzip.decompress(packed)==plain,'complete deterministic lossless source transport')
    write(root/'complete-source-capsule.json.gz',packed)
    for n,s in files.items():
        part=Path(n);need(not part.is_absolute() and '..' not in part.parts and part.as_posix()==n,'ordinary exact source member')
        write(root/'source'/n,s.encode())
    seedraw=read(c['original_config_path']);need(pin(seedraw)==c['original_config'],'complete failed676a original config')
    seed=json.loads(seedraw);need(seed['admission_only'] is True and seed['root']==c['original_output_root'],'exact original admission intent')
    opacked=base64.b64decode(seed['source_overlay_base64'],validate=True);need(pin(opacked)==seed['source_overlay'],'complete old overlay transport')
    oraw=gzip.decompress(opacked);need(pin(oraw)==seed['source_overlay_plain'] and len(oraw)<4194304,'original overlay cap')
    overlay=json.loads(oraw);need(len(overlay)==15,'all15 original materialization changes')
    for n,row in c['patch'].items():
        need(n in overlay and overlay[n]['content'].encode()==json.loads(gzip.decompress(read(c['original_capsule_path'])))[n].encode(),'whole previous overlay content')
        overlay[n]['content']=row['content'];overlay[n]['after']=row['after']
    oraw=(json.dumps(overlay,sort_keys=True,separators=(',',':'))+'\n').encode();need(len(oraw)<4194304,'unchanged4MiB component bound')
    opacked=gzip.compress(oraw,compresslevel=9,mtime=0);need(gzip.decompress(opacked)==oraw,'entire new15 overlay')
    write(root/'source-overlay.json',oraw);write(root/'source-overlay.json.gz',opacked)
    seed.update(root=c['admission_output_root'],source_overlay_base64=base64.b64encode(opacked).decode(),source_overlay=pin(opacked),
        source_overlay_plain=pin(oraw),source_capsule=pin(packed),source_capsule_plain=pin(plain),
        source_manifest=pin(files['source-manifest.json'].encode()),native_manifest=pin(files['native-source-manifest.json'].encode()))
    configraw=dump(seed);write(root/'admission-config.json',configraw)
    native=dict(seed,admission_only=False,root=c['native_output_root']);nraw=json.dumps(native,sort_keys=True).encode();write(root/'native-config.json',nraw)
    bootstrap=c['bootstrap'].encode();need(pin(bootstrap)==dict(bytes=9605,sha256='13745f1fe8cff7b45806c98e802c87a85662ed58383d86fc70d9f65233457d24'),'whole original bounded controller')
    write(root/'bootstrap.py',bootstrap,0o600)
    supervisor=root/'source/current_runtime_process.py';need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original supervisor')
    spec=importlib.util.spec_from_file_location('common3675_original_source_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    control=root/'source-process';control.mkdir()
    argv=[sys.executable,'-I','-S','-B',str(root/'source/source_check.py'),'--report',str(root/'source-admission.json')]
    write(control/'request.json',dump(dict(argv=argv,timeout_seconds=300,cwd=str(root/'source'))))
    terminal=P.execute(argv,control,300,cwd=root/'source');write(control/'terminal.json',dump(terminal))
    for channel in ('stdout','stderr'):need(pin(read(control/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'whole original source streams')
    BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
    need(terminal['started'] is True and terminal['exit_code']==0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==300 and not any(terminal.get(k) for k in BAD),'complete original source process')
    proof=json.loads(read(root/'source-admission.json'));need(proof['status']=='PASS_COMPLETE_SPATIAL192_SOURCE_AND_ORIGINAL_PUBLIC_GATES' and len(proof['whole_transport_envelope_controls'])==10,'complete original source gates plus exact envelope checks')
    for n,s in files.items():need(read(root/'source'/n)==s.encode(),'all360 final complete source rereads')
    need(read(c['original_config_path'])==seedraw and pin(read(c['original_capsule_path']))==c['original_capsule'],'original failure inputs unchanged')
    result.update(status='PASS_COMPLETE360_SOURCE_GATES_AND_BOUNDED_ADMISSION_TRANSPORT',source_files=len(files),source_admission=pin(read(root/'source-admission.json')),
        source_capsule=pin(packed),source_capsule_plain=pin(plain),admission_config=pin(configraw),native_config=pin(nraw),bootstrap=pin(bootstrap),
        source_manifest=seed['source_manifest'],native_manifest=seed['native_manifest'],source_process=terminal,
        public_cases=192,public_cycles=384,public_snapshots=2850,source_only=True,admission_pending=True)
except BaseException:result['error']=traceback.format_exc()
write(root/'report.json',dump(result));print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(result['status']=='FAIL_RETAINED')
