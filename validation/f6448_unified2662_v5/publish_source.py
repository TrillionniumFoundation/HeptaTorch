"""Publish every immutable source path, with complete byte GET per distinct Git blob."""
import argparse,base64,hashlib,json,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
REPO='TrillionniumFoundation/HeptaTorch'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source file')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'whole stable source bytes')
    return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode))
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
def terminal(record):
    s=record['status'];need(s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and not s['timed_out'],'actual complete source preflight terminal')
    for channel in ('stdout','stderr'):
        v=record['streams'][channel];b=bytes.fromhex(v['bytes_hex'])
        need(v['offset']==0 and v['eof'] and v['size']==v['next_offset']==len(b)==s['log_bytes'][channel]['stored']==s['log_bytes'][channel]['seen'] and b.decode()==v['text'] and s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None,'every complete source preflight stream byte')
    need(record['streams']['stderr']['size']==0,'empty completed source stderr')
    return s
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for flag in ('root','output'):p.add_argument('--'+flag,type=Path,required=True)
    for flag in ('package','controller'):p.add_argument('--'+flag,required=True)
    p.add_argument('--family',choices=('f64_48','public_f64_logical192'),required=True)
    p.add_argument('--source-count',type=int,required=True);p.add_argument('--preflight-count',type=int,required=True)
    a=p.parse_args();observations=json.load(sys.stdin);need(set(observations)=={a.controller},'one exact source controller');s=terminal(observations[a.controller])
    package=a.root/'repository/tests'/a.package;preflight=a.root/'preflight'
    cfg=json.loads(whole(preflight/'admission-config.json')[0]);need(cfg['family']==a.family,'exact source family')
    complete_raw=whole(Path(cfg['complete_build_before']['path']))[0]
    need(identity(complete_raw)=={k:cfg['complete_build_before'][k] for k in ('bytes','sha256')},'whole bound paired build proof')
    complete=json.loads(complete_raw)
    need(complete['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK' and complete['source_sha256']==SOURCE and complete['native_sha256']==IMAGE and complete['complete_files_rechecked']==1891 and complete['complete_reports_rechecked']==9 and complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),'whole common2662 paired20 build')
    need(cfg['cases']==(48 if a.family=='f64_48' else 192),'original fixed family denominator')
    if a.family=='f64_48':
        admitted=json.loads(whole(preflight/'source-preflight.json')[0]);need(admitted['status']=='PASS_COMPLETE_CURRENT_SOURCE_AND_PAIRED_BUILD_ONLY' and admitted['source_files']==a.source_count+5 and not admitted['native_executed'] and not admitted['Torch_executed'] and not admitted['numerical_qualification'],'explicit source-only actual preflight')
    else:need(cfg['sessions']==196,'original public192 sessions')
    for path,pin in cfg['producers'].items():need(identity(whole(path)[0])==pin,'every complete configured source producer unchanged')
    sources=sorted(q for q in package.rglob('*') if q.is_file());preflights=sorted(q for q in preflight.rglob('*') if q.is_file())
    need(len(sources)==a.source_count and len(preflights)==a.preflight_count,'entire source and preflight populations')
    a.output.mkdir(exist_ok=False);prefix='validation/'+a.package
    planned=[(q,'tests/'+a.package+'/'+q.relative_to(package).as_posix()) for q in sources]+[(q,prefix+'/preflight/'+q.relative_to(preflight).as_posix()) for q in preflights]
    for name,raw in [('complete-source-controller.json',encoded(observations)),('publish_source.py',Path(__file__).read_bytes())]:
        q=a.output/name;save(q,raw);planned.append((q,prefix+'/'+name))
    cached={};cache_origins={};failures=[];published=[]
    def api(argv,raw=None):
        for attempt in range(4):
            r=subprocess.run(['gh','api',*argv],input=raw,capture_output=True,timeout=180)
            if r.returncode==0:return json.loads(r.stdout)
            failures.append(dict(argv=argv,attempt=attempt,exit_code=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode()))
            (a.output/'git-request-failures.json').write_bytes(encoded(failures))
            need(attempt<3 and any(str(n).encode() in r.stderr for n in (429,500,502,503,504)),'immutable Git request failed with complete original streams retained')
            time.sleep((1,3,9)[attempt])
    def publish(path,name):
        rel=PurePosixPath(name);need(not rel.is_absolute() and '..' not in rel.parts,'bounded repository path')
        raw,pin=whole(path);blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();new=blob not in cached
        if new:
            made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())))
            need(made['sha']==blob,'created complete immutable blob identity');got=api(['repos/'+REPO+'/git/blobs/'+blob])
            need(got['sha']==blob and got['size']==len(raw) and got['encoding']=='base64','whole fetched blob extent')
            cached[blob]=base64.b64decode(got['content']);cache_origins[blob]=name
        returned=cached[blob];need(returned==raw and identity(returned)==identity(raw),'all returned bytes equal this exact source path')
        restored=a.output/'git-restored'/name;save(restored,returned);restored.chmod(pin['mode'])
        need(whole(restored)[1]==pin and whole(path)[1]==pin,'every source path restored with complete original bytes and mode')
        return dict(path=name,desktop_path=str(path),blob_sha=blob,git_sha=blob,encoding='utf-8',**pin,complete_git_readback_equal=True,distinct_blob_GET_performed_here=new,complete_Git_GET_source_path=cache_origins[blob])
    for q,name in planned:
        published.append(publish(q,name))
        if len(published)%50==0:print(json.dumps(dict(event='COMPLETE_SOURCE_PATHS_RESTORED',paths=len(published),distinct_blob_GETs=len(cached))),flush=True)
    for q,name in planned:
        row=next(v for v in published if v['path']==name);need(whole(q)[1]=={k:row[k] for k in ('bytes','sha256','mode')},'all original complete source paths rechecked')
    need(sources==sorted(q for q in package.rglob('*') if q.is_file()) and preflights==sorted(q for q in preflight.rglob('*') if q.is_file()),'exact final source census')
    proof=dict(schema='heptatorch.common2662.complete-source-paths-and-distinct-full-Git-GET.v1',status='PASS_COMPLETE_SOURCE_AND_PREFLIGHT_GIT_READBACK_ONLY',source_files=len(sources),preflight_files=len(preflights),producer_files=len(cfg['producers']),complete_file_identities=published,distinct_complete_blob_GETs=len(cached),all_paths_individually_restored_and_reread=True,source_sha256=SOURCE,native_sha256=IMAGE,actual_source_preflight_terminal=s,numerical_qualification_claimed=False,all35_join_claimed=False,git_ref_modified=False,full_project_status='HOLD')
    q=a.output/'complete-source-git-proof.json';save(q,encoded(proof));published.append(publish(q,prefix+'/'+q.name))
    result=dict(schema='heptatorch.common2662.complete-source-publication.r3.v1',status=proof['status'],files=published,source_files=len(sources),preflight_files=len(preflights),distinct_complete_blob_GETs=len(cached),complete_git_request_failures=failures,source_sha256=SOURCE,native_sha256=IMAGE,numerical_qualification_claimed=False,previous_image_PASS_transferred=False,all35_join_claimed=False,git_ref_modified=False,full_project_status='HOLD')
    q=a.output/'publication-map.json';save(q,encoded(result));row=publish(q,prefix+'/source-publication-map.json')
    print(json.dumps(dict(status=result['status'],files=len(published),distinct_blob_GETs=len(cached),map=row)),flush=True)
if __name__=='__main__':main()
