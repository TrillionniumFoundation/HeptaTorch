#!/usr/bin/env python3
"""Restore all 322 frozen2925 members after a confirmed RAM reset; never alter raw reports."""
import gzip,hashlib,json,os,stat,tarfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ZIP=ROOT/'HeptaTorch_GeneralRank2925_RecapturedCold_Complete55Objects_Originals_v2.zip'
EXPECTED='c46a205fe3102e25898e7d01d328025ecd3752839a11b1771664a7c83b57d4ea'
PREFIX=Path('/dev/shm/heptatorch-generalrank2925-recovery-v2')
def digest(path):
    with Path(path).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,message):
    if not ok:raise AssertionError(message)
need(ZIP.stat().st_size==19075549 and digest(ZIP)==EXPECTED,'whole fixed official Library ZIP')
observed=[];seen=set()
with zipfile.ZipFile(ZIP)as z:
    names=z.namelist();need(len(names)==len(set(names))==3,'three exact unique original ZIP members')
    vn=next(n for n in names if n.endswith('.verification.json'));verification=json.loads(z.read(vn))
    manifest=z.read(verification['manifest']['name'])
    need(len(manifest)==verification['manifest']['bytes'] and hashlib.sha256(manifest).hexdigest()==verification['manifest']['sha256'],'entire original manifest')
    rows=[json.loads(x)for x in manifest.splitlines()];byname={x['path']:x for x in rows}
    need(len(rows)==len(byname)==322,'all original member rows')
    archive=verification['archive'];h=hashlib.sha256();total=0
    with z.open(archive['name'])as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk);total+=len(chunk)
    need(total==archive['bytes']and h.hexdigest()==archive['sha256'],'whole compressed original tar and ZIP CRC/EOF')
    with z.open(archive['name'])as f,gzip.GzipFile(fileobj=f)as gz,tarfile.open(fileobj=gz,mode='r|')as t:
        for member in t:
            need(member.name in byname and member.name not in seen,'exact unique tar path')
            seen.add(member.name);row=byname[member.name]
            need(member.mode==row['mode'],'entire member mode')
            path=Path(row['source_path']);need(path.is_absolute() and path.is_relative_to(PREFIX),'owned frozen source path')
            need(not path.is_symlink(),'no substituted symlink')
            if row['type']=='directory':
                need(member.isdir(),'original directory type')
                if path.exists():need(path.is_dir()and stat.S_IMODE(path.stat().st_mode)==row['mode'],'existing directory exact mode')
                else:path.mkdir(parents=True);path.chmod(row['mode'])
                observed.append(dict(path=member.name,restored_path=str(path),type='directory',mode=row['mode']))
                continue
            need(row['type']=='file' and member.isfile() and member.size==row['bytes'],'original regular file size')
            stream=t.extractfile(member);path.parent.mkdir(parents=True,exist_ok=True)
            old=path.exists()
            if old:need(path.is_file()and path.stat().st_size==row['bytes']and digest(path)==row['sha256']and stat.S_IMODE(path.stat().st_mode)==row['mode'],'only exact existing restored original')
            h=hashlib.sha256();size=0
            target=None if old else path.open('xb')
            try:
                for chunk in iter(lambda:stream.read(1048576),b''):
                    h.update(chunk);size+=len(chunk)
                    if target:target.write(chunk)
            finally:
                if target:target.close()
            need(size==row['bytes']and h.hexdigest()==row['sha256'],'every complete original file SHA')
            if not old:path.chmod(row['mode'])
            st=path.stat();need(st.st_size==size and digest(path)==row['sha256']and stat.S_IMODE(st.st_mode)==row['mode'],'entire restored physical file readback')
            observed.append(dict(path=member.name,restored_path=str(path),type='file',mode=row['mode'],bytes=size,sha256=row['sha256'],device=st.st_dev,inode=st.st_ino,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns))
        while gz.read(1048576):pass
    need(seen==set(byname),'all 322 members consumed')
need(digest(ZIP)==EXPECTED,'whole input unchanged')
report=dict(status='PASS_COMPLETE2925_NEW_PHYSICAL_RESTORATION_ONLY',entries=len(observed),files=sum(x['type']=='file'for x in observed),raw_bytes=sum(x.get('bytes',0)for x in observed),all_SHA_modes_types_ZIP_gzip_CRC_EOF=True,all_original_reports_unmodified=True,source_native_recompiled=False,numeric_reexecuted=False,old_failed_raw_recovered=False,original_archive=dict(path=str(ZIP),bytes=ZIP.stat().st_size,sha256=EXPECTED),physical_members=observed)
(ROOT/'cold-restoration.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items()if k!='physical_members'},sort_keys=True))
