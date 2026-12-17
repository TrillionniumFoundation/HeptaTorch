"""Publish the complete original48 common2662 gate sources and source-only preflight, without refs."""
import base64,hashlib,json,shutil,stat,subprocess,sys
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f6448-unified2662-v3')
PACKAGE=ROOT/'repository/tests/f6448_unified2662_v3'
OUT=Path('/data/heptatorch-26f138-f6448-unified2662-source-publication-v3')
REPOSITORY='TrillionniumFoundation/HeptaTorch'
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
def stable(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source file');raw=p.read_bytes();z=p.stat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'whole stable source bytes');return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode))
def publish(p,name):
    raw,pin=stable(p);blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();gh=shutil.which('gh');need(gh,'existing authenticated Git CLI')
    proc=subprocess.run([gh,'api','--method','POST','repos/'+REPOSITORY+'/git/blobs','--input','-'],input=encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=120)
    need(proc.returncode==0 and json.loads(proc.stdout)['sha']==blob,'complete created Git source blob')
    got=subprocess.run([gh,'api','repos/'+REPOSITORY+'/git/blobs/'+blob],capture_output=True,timeout=120);need(got.returncode==0,'complete source blob retrieval');doc=json.loads(got.stdout)
    need(doc['encoding']=='base64' and doc['size']==len(raw),'whole returned source extent');data=base64.b64decode(doc['content']);need(data==raw and identity(data)==identity(raw),'every exact source byte read back from Git')
    restored=OUT/'git-readback'/name;save(restored,data);restored.chmod(pin['mode']);need(stable(restored)[1]==pin,'exact restored source bytes and mode')
    row=dict(path=name,blob_sha=blob,git_sha=blob,desktop_path=str(p),encoding='utf-8',complete_git_readback_equal=True,**pin);print(json.dumps(dict(event='COMPLETE_SOURCE_GIT_READBACK',path=name,blob_sha=blob,bytes=len(raw))),flush=True);return row
def main():
    terminals=json.loads(sys.stdin.buffer.read());need(set(terminals)=={'1a280ec5911-10ced-229c5'},'exact actual complete source preflight controller')
    record=terminals['1a280ec5911-10ced-229c5'];s=record['status'];need(s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and not s['timed_out'],'actual complete source preflight terminal')
    for channel in ('stdout','stderr'):
        row=record['streams'][channel];need(row['offset']==0 and row['eof'] and row['size']==row['next_offset']==len(bytes.fromhex(row['bytes_hex']))==s['log_bytes'][channel]['stored']==s['log_bytes'][channel]['seen'] and s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None,'every observed source preflight stream byte')
    OUT.mkdir(exist_ok=False);cfg=json.loads(stable(ROOT/'preflight/admission-config.json')[0]);preflight=json.loads(stable(ROOT/'preflight/source-preflight.json')[0]);need(preflight['status']=='PASS_COMPLETE_CURRENT_SOURCE_AND_PAIRED_BUILD_ONLY' and preflight['source_files']==142 and not preflight['native_executed'] and not preflight['Torch_executed'] and not preflight['numerical_qualification'],'explicit full source-only qualification')
    rows=[]
    sources=sorted(p for p in PACKAGE.rglob('*') if p.is_file());need(len(sources)==137,'all137 immutable original48 gate source files')
    for path in sources:rows.append((path,'tests/f6448_unified2662_v3/'+path.relative_to(PACKAGE).as_posix()))
    preflights=sorted(p for p in (ROOT/'preflight').rglob('*') if p.is_file());need(len(preflights)==8,'all complete preflight and executed derivation files')
    for path in preflights:rows.append((path,'validation/f6448_unified2662_v3/preflight/'+path.relative_to(ROOT/'preflight').as_posix()))
    for path,pin in cfg['producers'].items():need(identity(stable(Path(path))[0])==pin,'all142 original and executed source bindings unchanged')
    controls=OUT/'observed-source-controller-terminal.json';save(controls,encoded(terminals));rows.append((controls,'validation/f6448_unified2662_v3/observed-source-controller-terminal.json'))
    self_source=OUT/'publish_source.py';save(self_source,Path(__file__).read_bytes());rows.append((self_source,'validation/f6448_unified2662_v3/publish_source.py'))
    published=[]
    for path,name in rows:published.append(publish(path,name))
    proof=dict(status='PASS_ALL_COMPLETE_ORIGINAL48_GATE_SOURCE_BYTES_FROM_GIT',source_files=137,preflight_files=8,executed_source_bindings=142,git_files=len(published),complete_current_build_files=1891,current_source_sha256=preflight['source_sha256'],current_native_sha256=preflight['native_sha256'],actual_source_preflight_terminal=s,complete_file_identities=published,native_qualification_claimed=False,Torch_executed_by_preflight=False,all35_qualified=False,full_project_status='HOLD')
    proofpath=OUT/'complete-source-git-proof.json';save(proofpath,encoded(proof));published.append(publish(proofpath,'validation/f6448_unified2662_v3/complete-source-git-proof.json'))
    for path,_ in rows:
        old=next(row for row in published if row['desktop_path']==str(path));need(stable(path)[1]=={k:old[k] for k in ('bytes','sha256','mode')},'every complete original source remains unchanged')
    result=dict(schema='heptatorch.f6448.unified2662.complete-source-publication-map.v1',status='PASS_COMPLETE_SOURCE_AND_PREFLIGHT_GIT_READBACK_ONLY',files=published,source_files=137,preflight_files=8,source_sha256=preflight['source_sha256'],native_sha256=preflight['native_sha256'],native_qualification_claimed=False,previous_image_qualification_transferred=False,git_ref_modified=False,all35_qualified=False,full_project_status='HOLD')
    path=OUT/'publication-map.json';save(path,encoded(result));row=publish(path,'validation/f6448_unified2662_v3/source-publication-map.json')
    print(json.dumps(dict(status=result['status'],files=len(published),map_path=str(path),map_git_blob=row['blob_sha'],map_sha256=row['sha256'])),flush=True)
if __name__=='__main__':main()
