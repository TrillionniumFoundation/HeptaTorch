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
result=dict(schema='heptatorch.common3692.public192-source-preparation.v1',status='FAIL_RETAINED',HIA_native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False)
try:
    packed=read(c['original_capsule_path']);need(pin(packed)==c['original_capsule'],'whole prior360 transport')
    plain=gzip.decompress(packed);need(pin(plain)==c['original_plain'],'whole prior360 source bytes')
    files=json.loads(plain);need(type(files) is dict and len(files)==360,'entire360 predecessor population')
    manifest=json.loads(files['source-manifest.json'])
    need(set(files)==set(manifest['files'])|{'source-manifest.json'},'whole original manifest membership')
    for n,want in manifest['files'].items():need(pin(files[n].encode())==want,'all original360 files before changes')
    need(set(c['patch'])=={'README.md','actual-image-report-lock.json','basis-common3675/actual-image-report-lock.json','basis-common3675/config.json','basis-common3675/image-authority-sdk.json','basis-common3675/image-complete-streams-sdk.json','basis-common3675/image_admission.py','basis-common3675/native-source-manifest.json','basis-common3675/public_image_prefix.py','basis-common3675/source-manifest.json','basis-common3675/source_check.py','common3692-source-inverses.json','common_source_admission.py','config.json','current-cold-source-manifest.json','current-source-proof.json','image-authority-sdk.json','image-complete-streams-sdk.json','image-stream-tail-sdk.json','image_admission.py','native-source-manifest.json','public_image_prefix.py','source-manifest.json','source_check.py'},'all24 complete current source adaptations')
    for n,row in c['patch'].items():
        need((n not in files and row['before'] is None) or (n in files and pin(files[n].encode())==row['before']),'whole original common source predecessor')
        need(pin(row['content'].encode())==row['after'],'whole explicit current source adaptation')
        files[n]=row['content']
    newmanifest=json.loads(files['source-manifest.json'])
    need(set(files)==set(newmanifest['files'])|{'source-manifest.json'},'whole successor membership')
    for n,want in newmanifest['files'].items():need(pin(files[n].encode())==want,'every frozen successor source byte')
    plain=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
    need(pin(plain)==c['expected_plain'],'entire predeclared successor374 bytes')
    packed=gzip.compress(plain,compresslevel=9,mtime=0);need(gzip.decompress(packed)==plain,'complete deterministic lossless source transport')
    write(root/'complete-source-capsule.json.gz',packed)
    for n,s in files.items():
        part=Path(n);need(not part.is_absolute() and '..' not in part.parts and part.as_posix()==n,'ordinary exact source member')
        write(root/'source'/n,s.encode())
    seedraw=read(c['original_config_path']);need(pin(seedraw)==c['original_config'],'complete actual previous6843 native config')
    seed=json.loads(seedraw);need(seed['admission_only'] is False and seed['root']==c['original_output_root'],'exact original admission intent')
    opacked=base64.b64decode(seed['source_overlay_base64'],validate=True);need(pin(opacked)==seed['source_overlay'],'complete old overlay transport')
    oraw=gzip.decompress(opacked);need(pin(oraw)==seed['source_overlay_plain'] and len(oraw)<4194304,'original overlay cap')
    overlay=json.loads(oraw);need(len(overlay)==15,'all15 original materialization changes')
    previous_files=json.loads(gzip.decompress(read(c['original_capsule_path'])))
    for n,row in overlay.items():need(previous_files[n].encode()==row['content'].encode(),'entire unchanged original15 source overlay')
    successor=c['patch'];oraw=(json.dumps(successor,sort_keys=True,separators=(',',':'))+'\n').encode()
    need(len(oraw)<4194304 and len(successor)==24,'unchanged4MiB component bound and full24 current adaptations')
    opacked=gzip.compress(oraw,compresslevel=9,mtime=0);need(gzip.decompress(opacked)==oraw,'entire current24 overlay')
    write(root/'successor-source-overlay.json',oraw);write(root/'successor-source-overlay.json.gz',opacked)
    seed.update(root=c['admission_output_root'],admission_only=True,successor_overlay_base64=base64.b64encode(opacked).decode(),successor_overlay=pin(opacked),
        successor_overlay_plain=pin(oraw),successor_source_capsule=pin(packed),successor_source_capsule_plain=pin(plain),
        source_manifest=pin(files['source-manifest.json'].encode()),native_manifest=pin(files['native-source-manifest.json'].encode()),
        build_output=c['current_build_output'],repository=c['current_repository'],source=c['source'],native=c['native'],pair=c['pair'])
    configraw=dump(seed);write(root/'admission-config.json',configraw)
    native=dict(seed,admission_only=False,root=c['native_output_root']);nraw=json.dumps(native,sort_keys=True).encode();write(root/'native-config.json',nraw)
    bootstrap=c['bootstrap'].encode();need(pin(bootstrap)==dict(bytes=11110,sha256='690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35'),'whole current bounded controller')
    inverse=c['bootstrap_inverse'];previous=c['original_bootstrap'].encode()
    need(pin(previous)==dict(bytes=9605,sha256='13745f1fe8cff7b45806c98e802c87a85662ed58383d86fc70d9f65233457d24') and inverse['original']==pin(previous) and inverse['derived']==pin(bootstrap),'complete original controller endpoints')
    forward=previous.decode();reverse=bootstrap.decode()
    for e in inverse['edits']:
        need(forward.count(e['before'])==e['count'],'whole controller forward occurrence');forward=forward.replace(e['before'],e['after'])
    for e in reversed(inverse['edits']):
        need(reverse.count(e['after'])==e['count'],'whole controller inverse occurrence');reverse=reverse.replace(e['after'],e['before'])
    need(forward.encode()==bootstrap and reverse.encode()==previous,'entire original controller and all budgets preserved')
    write(root/'bootstrap-inverse.json',dump(inverse));write(root/'original-bootstrap.py',previous,0o600)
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
    proof=json.loads(read(root/'source-admission.json'));need(proof['status']=='PASS_COMPLETE_SPATIAL192_SOURCE_AND_ORIGINAL_PUBLIC_GATES' and len(proof['whole_transport_envelope_controls'])==15 and len(proof['new_source_proof_controls'])==4 and all(r['status']=='REJECTED' for r in proof['new_source_proof_controls']),'complete original source gates plus exact envelope checks')
    for n,s in files.items():need(read(root/'source'/n)==s.encode(),'all374 final complete source rereads')
    need(read(c['original_config_path'])==seedraw and pin(read(c['original_capsule_path']))==c['original_capsule'],'original failure inputs unchanged')
    result.update(status='PASS_COMPLETE374_SOURCE_GATES_AND_BOUNDED_ADMISSION_TRANSPORT',source_files=len(files),source_admission=pin(read(root/'source-admission.json')),
        source_capsule=pin(packed),source_capsule_plain=pin(plain),admission_config=pin(configraw),native_config=pin(nraw),bootstrap=pin(bootstrap),
        source_manifest=seed['source_manifest'],native_manifest=seed['native_manifest'],source_process=terminal,
        public_cases=192,public_cycles=384,public_snapshots=2850,source_only=True,admission_pending=True)
except BaseException:result['error']=traceback.format_exc()
write(root/'report.json',dump(result));print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(result['status']=='FAIL_RETAINED')
