"""Preserve complete, terminal result directories with all-member readback."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import zipfile


def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular single-link source')
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,
                ctime_ns=s.st_ctime_ns,mode=stat.S_IMODE(s.st_mode))
def digest_file(path):
    h=hashlib.sha256();n=0
    with path.open('rb') as f:
        while True:
            block=f.read(1024*1024)
            if not block:break
            h.update(block);n+=len(block)
    return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--archive-name',required=True)
    ap.add_argument('--root',action='append',required=True,help='archive prefix=/complete/root')
    args=ap.parse_args()
    output=args.output.absolute();need(output.resolve()==output and not output.exists(),'fresh canonical destination')
    need(Path(args.archive_name).name==args.archive_name and args.archive_name.endswith('.zip'),'one plain ZIP filename')
    rows=[];roots=[];seen=set()
    for value in args.root:
        prefix,name=value.split('=',1);root=Path(name).absolute()
        need(prefix and Path(prefix).name==prefix and root.resolve()==root and root.is_dir(),'explicit regular root')
        need(not output.is_relative_to(root) and not root.is_relative_to(output),'archive disjoint from inputs')
        paths=sorted(root.rglob('*'))
        need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),'all source entries regular')
        roots.append(dict(prefix=prefix,path=str(root),files=sum(p.is_file() for p in paths)))
        for path in paths:
            if not path.is_file():continue
            member=prefix+'/'+path.relative_to(root).as_posix();need(member not in seen,'unique full archive member')
            seen.add(member);before=identity(path);pin=digest_file(path);need(identity(path)==before,'full source stable')
            need(pin['bytes']==before['bytes'],'complete source through EOF')
            rows.append(dict(name=member,path=str(path),mode=before['mode'],physical=before,**pin))
    total=sum(r['bytes'] for r in rows)
    need(shutil.disk_usage(output.parent).free>20*1024**3+2*total,'retain twenty GiB plus complete preservation capacity')
    output.mkdir()
    (output/'producer.py').write_bytes(Path(__file__).read_bytes())
    manifest=dict(schema='heptatorch.complete-terminal-roots.archive.v1',roots=roots,members=rows,
                  original_files=len(rows),original_bytes=total,no_original_outcome_reclassified=True)
    manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    (output/'manifest.json').write_bytes(manifest_raw)
    archive=output/args.archive_name
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for row in rows:
            path=Path(row['path']);need(identity(path)==row['physical'],'unchanged original before archive read')
            info=zipfile.ZipInfo(row['name']);info.create_system=3;info.external_attr=(stat.S_IFREG|row['mode'])<<16
            info.compress_type=zipfile.ZIP_DEFLATED
            h=hashlib.sha256();n=0
            with path.open('rb') as src,z.open(info,'w',force_zip64=True) as dst:
                while True:
                    block=src.read(1024*1024)
                    if not block:break
                    dst.write(block);h.update(block);n+=len(block)
            need(n==row['bytes'] and h.hexdigest()==row['sha256'] and identity(path)==row['physical'],
                 'complete unchanged original while archiving')
        info=zipfile.ZipInfo('manifest.json');info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16
        info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,manifest_raw)
    with zipfile.ZipFile(archive) as z:
        need(len(z.infolist())==len(rows)+1 and len(set(z.namelist()))==len(rows)+1,'entire exact archive census')
        for row in rows:
            info=z.getinfo(row['name']);need(stat.S_IMODE(info.external_attr>>16)==row['mode'],'complete original file mode')
            h=hashlib.sha256();n=0
            with z.open(info) as src:
                while True:
                    block=src.read(1024*1024)
                    if not block:break
                    h.update(block);n+=len(block)
            need(n==row['bytes'] and h.hexdigest()==row['sha256'],'every complete member SHA and CRC through EOF')
        need(z.read('manifest.json')==manifest_raw and z.testzip() is None,'whole manifest and every ZIP CRC')
    size=archive.stat().st_size
    with archive.open('rb') as f:
        f.seek(max(0,size-65557));tail=f.read();offset=tail.rfind(b'PK\x05\x06')
        need(offset>=0 and offset+22+struct.unpack_from('<H',tail,offset+20)[0]==len(tail),'complete ZIP EOCD through EOF')
    for row in rows:
        path=Path(row['path']);need(identity(path)==row['physical'] and digest_file(path)=={k:row[k] for k in ('bytes','sha256')},
                                  'all original inputs unchanged after full archive readback')
    result=dict(schema='heptatorch.complete-terminal-roots.readback.v1',status='PASS_ALL_MEMBERS_SHA_MODE_CRC_EOF_AND_UNCHANGED_INPUTS',
        archive=dict(path=str(archive),**digest_file(archive)),manifest=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw)),
        members=len(rows)+1,original_files=len(rows),original_bytes=total,roots=roots,
        no_original_outcome_reclassified=True,full_pytorch_rewrite_complete=False)
    save(output/'readback.json',result);print(json.dumps(result,sort_keys=True),flush=True)


if __name__=='__main__':main()
