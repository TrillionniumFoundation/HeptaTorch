#!/usr/bin/env python3
"""Copy every fixed site byte to a new local physical entity without installation."""
import argparse,hashlib,json,os,stat,time,traceback,zlib
from pathlib import Path,PurePosixPath
SOURCE=Path('/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/reference-download/site-v2')
MANIFEST=Path('/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json')
MANIFEST_PIN=(5195588,'87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352')
FILES=15400
BYTES=794430212
BLOCK=1048576
def need(v,m):
    if not v:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular physical site file')
    return[str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
    with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only output')
    need(p.read_bytes()==b,'whole output readback')
def population(root):
    names=[]
    for directory,dirs,files in os.walk(root,followlinks=False):
        for n in dirs:need(not(Path(directory)/n).is_symlink(),'no symlink directory')
        for n in files:
            p=Path(directory)/n;physical(p);names.append(p.relative_to(root).as_posix())
    need(len(names)==len(set(names)),'unique population');return set(names)
def digest_stream(p,size):
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(size).encode()+b'\0');n=0
    with p.open('rb')as f:
        while True:
            b=f.read(BLOCK)
            if not b:break
            n+=len(b);need(n<=size,'bounded complete source extent');h.update(b);g.update(b)
    need(n==size,'exact complete extent');return dict(bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest())
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--destination',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();report=dict(schema='heptatorch.fixed-torch215.full-local-site-copy.v1',status='FAIL',Torch_executed=False,native_or_VM_executed=False,source=str(SOURCE),destination=str(a.destination/'site'),model_resources_not_consumed=True,original_reference_limits_unchanged=dict(CPU_seconds=90,worker_wall_seconds=120,outer_seconds=150,AS_bytes=2147483648),source_physical_identity_inherited=False)
    rows={};dest_manifest={};mb=b''
    try:
        need(SOURCE.is_dir()and not SOURCE.is_symlink(),'exact fixed source directory');before_manifest=physical(MANIFEST);mb=MANIFEST.read_bytes();need((len(mb),hashlib.sha256(mb).hexdigest())==MANIFEST_PIN and physical(MANIFEST)==before_manifest,'whole stable original fixed manifest');expected=json.loads(mb)
        need(len(expected)==FILES and sum(r['bytes']for r in expected.values())==BYTES,'exact original population and bytes')
        for name,r in expected.items():
            p=PurePosixPath(name);need(name==p.as_posix()and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts and type(r['bytes'])is int and 0<=r['bytes']<=BYTES and len(r['sha256'])==64,'normalized original file/content entry')
        need(population(SOURCE)==set(expected),'complete original population, no omissions/extras')
        a.destination.mkdir(exist_ok=False);dest=a.destination/'site';dest.mkdir();need(os.statvfs(dest).f_bavail*os.statvfs(dest).f_frsize>BYTES+67108864,'new local destination has full declared capacity')
        for index,(name,want)in enumerate(sorted(expected.items())):
            src=SOURCE/name;target=dest/name;original_physical=physical(src);need(int(original_physical[3])==want['bytes'],'actual source extent')
            target.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(want['bytes']).encode()+b'\0');n=0
            with src.open('rb')as rf,target.open('xb')as wf:
                while True:
                    chunk=rf.read(BLOCK)
                    if not chunk:break
                    n+=len(chunk);need(n<=want['bytes']and wf.write(chunk)==len(chunk),'complete bounded copy');h.update(chunk);g.update(chunk)
                wf.flush()
            need(n==want['bytes']and h.hexdigest()==want['sha256']and physical(src)==original_physical,'whole fixed source bytes and unchanged physical entity')
            os.chmod(target,stat.S_IMODE(int(original_physical[2])))
            content=dict(bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest());new_physical=physical(target)
            need(digest_stream(target,n)==content and physical(target)==new_physical,'complete newly copied bytes independently reread')
            need(original_physical[:2]!=new_physical[:2],'distinct actual physical file')
            rows[name]=dict(content=content,source_physical_decimal_strings=original_physical,destination_physical_decimal_strings=new_physical)
            dest_manifest[name]=dict(bytes=n,sha256=content['sha256'],git_blob_sha=content['git_blob_sha'],physical_decimal_strings=new_physical)
            if index%1024==0:print(json.dumps(dict(copied_files=index+1,total_files=FILES)),flush=True)
        need(population(SOURCE)==population(dest)==set(expected),'both final complete populations')
        for name,row in rows.items():need(physical(SOURCE/name)==row['source_physical_decimal_strings']and physical(dest/name)==row['destination_physical_decimal_strings'],'all original/new physical identities unchanged after complete copy')
        need(MANIFEST.read_bytes()==mb and physical(MANIFEST)==before_manifest,'whole final original manifest unchanged')
        projection=lambda mapping:enc([[n,r['bytes'],r['sha256']]for n,r in sorted(mapping.items())])
        need(projection(expected)==projection(dest_manifest),'exact complete source/new content projection; no metadata or shebang edits')
        dm=enc(dest_manifest);cb=enc(dict(schema='heptatorch.fixed-torch215.full-copy-census.v1',source=str(SOURCE),destination=str(dest),original_manifest=pin(mb),files=rows,count=len(rows),bytes=sum(r['content']['bytes']for r in rows.values())))
        put(a.destination/'LOCALIZED_SITE_MANIFEST.json',dm);put(a.destination/'COMPLETE_COPY_CENSUS.json',cb)
        compressed=zlib.compress(cb,9);put(a.destination/'COMPLETE_COPY_CENSUS.json.zlib',compressed);need(zlib.decompress(compressed)==cb,'whole compressed census roundtrip')
        report.update(status='PASS_COMPLETE_SAME_BYTES_NEW_PHYSICAL_SITE',files=FILES,bytes=BYTES,source_manifest=pin(mb),destination_manifest=dict(path=str(a.destination/'LOCALIZED_SITE_MANIFEST.json'),content=pin(dm)),complete_copy_census=dict(path=str(a.destination/'COMPLETE_COPY_CENSUS.json'),content=pin(cb)),complete_copy_census_zlib=dict(path=str(a.destination/'COMPLETE_COPY_CENSUS.json.zlib'),content=pin(compressed)),ordered_content_projection=pin(projection(expected)),all_file_bytes_copied_and_independently_read=True,both_complete_populations_checked=True,source_and_destination_final_physical_reread=True,no_installation_or_dependency_changes=True,no_system_dynamic_library_closure_claim=True)
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());report['completed_files']=len(rows)
        if rows:put(a.output/'PARTIAL_COPY_CENSUS.json',enc(rows))
    finally:
        report['elapsed_seconds']=time.monotonic()-started;put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ['status','files','bytes','completed_files','elapsed_seconds','failure']}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_SAME_BYTES_NEW_PHYSICAL_SITE'else 1
if __name__=='__main__':raise SystemExit(main())
