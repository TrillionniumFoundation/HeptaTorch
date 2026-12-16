"""Publish immutable complete public192 sources and source-only admission evidence."""
import argparse,base64,hashlib,json,shutil,stat,subprocess,sys
from pathlib import Path,PurePosixPath
REPO='TrillionniumFoundation/HeptaTorch'
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete source input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'stable complete input')
    return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode))
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
def git(args,raw=None):
    r=subprocess.run(['gh','api',*args],input=raw,capture_output=True,timeout=180)
    need(r.returncode==0,'complete immutable Git request: '+r.stderr.decode(errors='replace'));return json.loads(r.stdout)
def publish(path,name,out):
    rel=PurePosixPath(name);need(not rel.is_absolute() and '..' not in rel.parts,'bounded complete repository source path')
    raw,pin=whole(path);blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    created=git(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())))
    need(created['sha']==blob,'exact immutable source Git object')
    got=git(['repos/'+REPO+'/git/blobs/'+blob]);need(got['sha']==blob and got['size']==len(raw) and got['encoding']=='base64','complete source Git response')
    returned=base64.b64decode(got['content']);need(returned==raw,'all fetched source bytes equal actual original')
    target=out/'git-restored'/name;save(target,returned);target.chmod(pin['mode'])
    need(whole(target)[1]==pin and whole(path)[1]==pin,'complete original/restored bytes and modes')
    row=dict(path=name,desktop_path=str(path),blob_sha=blob,git_sha=blob,**pin,complete_git_readback_equal=True)
    print(json.dumps(dict(path=name,bytes=len(raw),blob_sha=blob)),flush=True);return row
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--package-name',required=True);p.add_argument('--expected-sources',type=int,required=True)
    p.add_argument('--controller',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    terminals=json.load(sys.stdin);need(set(terminals)=={a.controller},'exact actual source controller')
    control=terminals[a.controller];s=control['status']
    need(s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and not s['timed_out'],'complete actual source preflight terminal')
    for channel in ('stdout','stderr'):
        row=control['streams'][channel];need(row['offset']==0 and row['eof'] and row['size']==row['next_offset']==len(bytes.fromhex(row['bytes_hex']))==s['log_bytes'][channel]['seen']==s['log_bytes'][channel]['stored'] and s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None,'every observed source stream byte')
    a.output.mkdir(exist_ok=False);package=a.root/'repository/tests'/a.package_name
    cfg=json.loads(whole(a.root/'preflight/admission-config.json')[0]);complete=json.loads(whole(Path(cfg['complete_build_before']['path']))[0])
    need(cfg['family']=='public_f64_logical192' and cfg['cases']==192 and cfg['sessions']==196 and complete['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK'
        and complete['complete_files_rechecked']==1891 and complete['complete_reports_rechecked']==9
        and complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),'whole common2662 source-only scope')
    for path,pin in cfg['producers'].items():need(identity(whole(Path(path))[0])==pin,'every complete bound source producer unchanged')
    sources=sorted(p for p in package.rglob('*') if p.is_file());preflights=sorted(p for p in (a.root/'preflight').rglob('*') if p.is_file())
    need(len(sources)==a.expected_sources and len(preflights)==7,'complete source/preflight populations')
    rows=[(p,'tests/'+a.package_name+'/'+p.relative_to(package).as_posix()) for p in sources]
    prefix='validation/'+a.package_name
    rows.extend((p,prefix+'/preflight/'+p.relative_to(a.root/'preflight').as_posix()) for p in preflights)
    terminal_path=a.output/'complete-observed-source-terminal.json';save(terminal_path,encoded(terminals));rows.append((terminal_path,prefix+'/'+terminal_path.name))
    script=a.output/'publish_source.py';save(script,Path(__file__).read_bytes());rows.append((script,prefix+'/'+script.name))
    published=[publish(path,name,a.output) for path,name in rows]
    proof=dict(status='PASS_COMPLETE_COMMON2662_PUBLIC192_SOURCE_GIT_READBACK_ONLY',source_files=len(sources),preflight_files=len(preflights),complete_source_bindings=len(cfg['producers']),
        source_sha256=complete['source_sha256'],native_sha256=complete['native_sha256'],files=published,
        original_cases=192,native_sessions=196,packet_controls=18,actual_allocation_controls=2,
        numerical_qualification_claimed=False,previous_image_PASS_transferred=False,full35_join_claimed=False,full_project_status='HOLD')
    proof_path=a.output/'complete-source-git-proof.json';save(proof_path,encoded(proof));published.append(publish(proof_path,prefix+'/'+proof_path.name,a.output))
    result=dict(schema='heptatorch.public192.common2662.complete-source-publication.v1',status=proof['status'],files=published,
        source_files=len(sources),preflight_files=len(preflights),source_sha256=complete['source_sha256'],native_sha256=complete['native_sha256'],
        git_ref_modified=False,numerical_qualification_claimed=False,full35_join_claimed=False,full_project_status='HOLD')
    path=a.output/'publication-map.json';save(path,encoded(result));row=publish(path,prefix+'/source-publication-map.json',a.output)
    print(json.dumps(dict(status=result['status'],files=len(published),map_path=str(path),map_git_blob=row['blob_sha'],map_sha256=row['sha256'])),flush=True)
if __name__=='__main__':main()
