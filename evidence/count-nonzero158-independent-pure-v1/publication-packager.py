#!/usr/bin/env python3
"""Create a new physical source/results package; never run product or reviewed code."""
import argparse,base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path,PurePosixPath
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
Q=B/'HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_pure_v1'
P=B/'publication-count158-independent-pure-code-actual-v1'
PROD_PREFIX='tools/current_runtime/rankn_i64_count_nonzero_pure_v1/'
EV_PREFIX='evidence/count-nonzero158-independent-pure-v1/'
CONTRACT='62823f44f6f9b0f2134162f32ac1fea6c359a2b819c4b1bf90b08dc858871a2f'
def need(v,m):
    if not v:raise AssertionError(m)
def sha(v):return hashlib.sha256(v).hexdigest()
def git(v):return hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
    p=Path(path).absolute();need(p.resolve(strict=True)==p,'no symlink ancestor: '+str(p))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary single-link file')
        chunks=[]
        while True:
            r=os.read(fd,1<<20)
            if not r:break
            chunks.append(r)
        z=os.fstat(fd)
    finally:os.close(fd)
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
    raw=b''.join(chunks);need(key(a)==key(z) and len(raw)==a.st_size,'whole stable read')
    return raw,stat.S_IMODE(a.st_mode)
def record(raw,mode):return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),source_mode=mode)
def write(path,raw,mode=0o600):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
    path.chmod(mode);need(read(path)==(raw,mode),'exact newly written payload')
def relative(name):
    p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and '..'not in p.parts and '.'not in p.parts,'safe exact relative path');return p
def transport(raw,path):
    packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,'whole zlib inverse')
    entries=[]
    for i,start in enumerate(range(0,len(packed),45000)):
        part=packed[start:start+45000];b64=base64.b64encode(part);name='chunk-%04d.b64'%i
        write(path/name,b64)
        entries.append(dict(name=name,bytes=len(part),sha256=sha(part),base64_bytes=len(b64),base64_sha256=sha(b64)))
    index=dict(schema='heptatorch.publication.zlib45000-transport.v1',encoding='zlib9/base64',original_bytes=len(raw),original_sha256=sha(raw),original_git_blob_sha1=git(raw),bytes=len(packed),sha256=sha(packed),chunk_directory=str(path),chunks=entries)
    data=encode(index);write(path/'index.json',data);return dict(path=str(path/'index.json'),**record(data,0o600))
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'original isolated packaging interpreter')
    raw,_=read(a.config);need(sha(raw)==a.expected_config_sha256,'complete exact configuration')
    cfg=json.loads(raw);need(cfg['schema']=='heptatorch.count158.pure-code-actual-package-inputs.v1','config schema')
    need(cfg['publication_root']==str(P) and cfg['source_root']==str(Q),'fixed publication/source roots')
    sc,sm=read(Q/'source-contract.json');need(sha(sc)==CONTRACT,'actual frozen20 contract')
    contract=json.loads(sc);names=set(contract['local_inputs'])|{'source-contract.json'}
    actual={p.relative_to(Q).as_posix()for p in Q.rglob('*')if p.is_file()}
    need(actual==names and len(names)==20,'full20 source census')
    files={};source_records={};inputs={}
    for name in sorted(names):
        relative(name);b,m=read(Q/name);rec=record(b,m)
        if name!='source-contract.json':need({k:rec[k]if k!='mode' else m for k in contract['local_inputs'][name]}==contract['local_inputs'][name],'full source bytes/mode '+name)
        files[PROD_PREFIX+name]=(b,m,str(Q/name));source_records[name]=rec;inputs[str(Q/name)]=rec
    for row in cfg['evidence']:
        name=EV_PREFIX+row['name'];relative(name);need(name not in files,'duplicate package entry')
        need(set(row)in({'name','path','bytes','sha256'},{'name','path','bytes','sha256','mode'},{'name','text','bytes','sha256','mode'}),'exact evidence item schema')
        if 'path'in row:
            b,m=read(row['path']);src=row['path'];inputs[src]=record(b,m)
        else:b=row['text'].encode('utf-8');m=row['mode'];src='inline-reviewed-config'
        need(len(b)==row['bytes'] and sha(b)==row['sha256'] and ('mode'not in row or m==row['mode']),'whole evidence '+name)
        files[name]=(b,m,src)
    external=[]
    for group in cfg['external_output_roots']:
        root=Path(group['root']);need(root.resolve(strict=True)==root,'ordinary external root')
        actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
        need(actual==set(group['exact_names']),'exact unchanged external output census')
        rows=[]
        for name in sorted(actual):
            relative(name);b,m=read(root/name);rows.append(dict(path=name,**record(b,m)));inputs[str(root/name)]=record(b,m)
        external.append(dict(root=str(root),files=rows,embedded_in_this_increment=False))
    external_scope=dict(schema='heptatorch.count158.pure-publication-external-raw-boundary.v1',
        current_source_files=20,source_contract_sha256=CONTRACT,pure_output_roots=external,
        native_record_root=cfg['native_record_root'],native_record_files=29985,
        original_reference_observations_sha256=contract['reference']['observations_sha256']if 'reference'in contract and 'observations_sha256'in contract['reference']else cfg['reference_observations_sha256'],
        large_native_Owner_frames_and_reference_not_embedded=True,all_raw_offline_restoration_claimed=False,
        source_or_native_or_reference_reexecuted=False)
    files[EV_PREFIX+'external-raw-boundary.json']=(encode(external_scope),0o600,'generated-from-full-stable-output-reads')
    cb,cm=read(__file__);files[EV_PREFIX+'publication-packager.py']=(cb,cm,str(Path(__file__).absolute()))
    files[EV_PREFIX+'publication-inputs.json']=(raw,read(a.config)[1],str(Path(a.config).absolute()))
    # All original paths are validated before creating the new publication directory.
    need(not P.exists(),'create-only independent publication')
    P.mkdir();tree=[];members=[]
    for name,(b,m,src)in sorted(files.items()):
        relative(name);text=b.decode('utf-8');need(text.encode('utf-8')==b,'lossless UTF8 source/evidence')
        dest=P/'payload'/name;write(dest,b,m)
        members.append(dict(path=name,mode='100644',bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),input_path=str(dest),source_path=src,source_mode=m))
        tree.append(dict(path=name,mode='100644',type='blob',content=text))
    manifest=dict(schema='heptatorch.count158.pure-code-results-publication.v1',files=members,
        source_files=20,source_contract_sha256=CONTRACT,pure_job_id=cfg['pure_job_id'],source_job_id='1a26c613c97-10ced-ff03',
        numerical_qualification_transferred=False,native_or_Torch_or_HIA_execution_by_packager=False,
        all_original_production_and_record_paths_unchanged=True,raw_native_reference_and_large_pure_metadata_external=True)
    mb=encode(manifest);tb=encode(tree);write(P/'manifest.json',mb);write(P/'tree-entries.json',tb)
    # Verify whole physical payload again and all original source names/bytes/modes.
    for row in members:
        b,m=read(row['input_path']);need(record(b,m)=={k:row[k]for k in('bytes','sha256','git_blob_sha1','source_mode')},'complete payload readback')
    need({p.relative_to(Q).as_posix()for p in Q.rglob('*')if p.is_file()}==names,'source census unchanged')
    for name,r in source_records.items():
        b,m=read(Q/name);need(record(b,m)==r,'all frozen20 source bytes/modes unchanged')
    for src,r in inputs.items():
        b,m=read(src);need(record(b,m)==r,'all consumed original files unchanged')
    mt=transport(mb,P/'transport'/'manifest');tt=transport(tb,P/'transport'/'tree')
    report=dict(status='PASS_COMPLETE20_PURE_CODE_AND_ACTUAL_SMALL_RESULTS_PHYSICAL_PACKAGE',files=len(members),source_files=20,
        payload_bytes=sum(r['bytes']for r in members),manifest=dict(path=str(P/'manifest.json'),**record(mb,0o600)),
        tree=dict(path=str(P/'tree-entries.json'),**record(tb,0o600)),manifest_transport=mt,tree_transport=tt,
        complete_payload_readback=True,original_sources_unchanged=True,all_raw_offline_restoration_claimed=False,
        native_Torch_or_numerical_rerun=False)
    write(P/'report.json',encode(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--expected-config-sha256',required=True);main(p.parse_args())
