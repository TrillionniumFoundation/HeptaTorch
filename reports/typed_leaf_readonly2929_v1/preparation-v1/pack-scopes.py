#!/usr/bin/env python3
"""Freeze explicit complete scopes and independently read every archive member."""
import argparse,gzip,hashlib,json,stat,tarfile,zipfile
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def read(stream):
    h=hashlib.sha256();n=0
    for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk);n+=len(chunk)
    return dict(bytes=n,sha256=h.hexdigest())
def physical(path):
    path=Path(path);s=path.lstat();out=dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,mode=stat.S_IMODE(s.st_mode))
    if stat.S_ISREG(s.st_mode):out.update(type='file',**pin(path))
    elif stat.S_ISDIR(s.st_mode):out.update(type='directory',bytes=0)
    else:raise AssertionError('unsupported original member type: '+str(path))
    return out
def save(path,value):Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def pack(spec):
    out=Path(spec['output']);out.mkdir(parents=True,exist_ok=False)
    name=spec['name'];need(name and Path(name).name==name,'single archive basename')
    scopes=[(x['name'],Path(x['source']).resolve(strict=True))for x in spec['scopes']]
    rows=[]
    for prefix,source in scopes:
        need(not Path(prefix).is_absolute()and '..'not in Path(prefix).parts,'safe logical archive scope')
        paths=[source,*sorted(source.rglob('*'))]if source.is_dir()else[source]
        for path in paths:
            rel=prefix if path==source else prefix+'/'+str(path.relative_to(source))
            rows.append(dict(path=rel,source_path=str(path),**physical(path)))
    need(len({x['path']for x in rows})==len(rows),'unique complete archive member paths')
    manifest=out/(name+'.manifest.jsonl')
    manifest.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'for x in rows))
    archive=out/(name+'.tar.gz')
    with archive.open('xb')as dest,gzip.GzipFile(fileobj=dest,mode='wb',compresslevel=6,mtime=0)as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT)as t:
        for row in rows:
            member=tarfile.TarInfo(row['path']);member.mode=row['mode'];member.mtime=row['mtime_ns']/1e9
            if row['type']=='directory':member.type=tarfile.DIRTYPE;member.size=0;t.addfile(member)
            else:
                member.type=tarfile.REGTYPE;member.size=row['bytes']
                with Path(row['source_path']).open('rb')as f:t.addfile(member,f)
    count=0
    with gzip.open(archive,'rb')as gz:
        with tarfile.open(fileobj=gz,mode='r|')as t:
            for member in t:
                need(count<len(rows),'no extra tar member');row=rows[count]
                need(member.name==row['path']and member.mode==row['mode'],'exact member path and mode')
                if row['type']=='directory':need(member.isdir(),'directory type')
                else:
                    need(member.isfile()and member.size==row['bytes'],'regular member size')
                    need(read(t.extractfile(member))=={k:row[k]for k in ['bytes','sha256']},'entire original member SHA '+row['path'])
                count+=1
        while gz.read(1048576):pass
    need(count==len(rows),'all exact original members')
    for row in rows:need(physical(row['source_path'])=={k:v for k,v in row.items()if k not in ['path','source_path']},'every physical input unchanged through archive')
    verification=dict(status='PASS_COMPLETE_EXPLICIT_SCOPES_ARCHIVE_READBACK',entries=len(rows),files=sum(x['type']=='file'for x in rows),directories=sum(x['type']=='directory'for x in rows),raw_file_bytes=sum(x['bytes']for x in rows),all_SHA_modes_types_gzip_CRC_EOF=True,all_physical_inputs_before_after_unchanged=True,all_selected_directories_complete_without_exclusions=True,archive=dict(name=archive.name,**pin(archive)),manifest=dict(name=manifest.name,**pin(manifest)),scopes=spec['scopes'],producer=pin(Path(__file__)),qualification_from_archive_alone=False,context=spec.get('context',{}))
    proof=out/(name+'.verification.json');save(proof,verification)
    zip_path=out/(name+'.zip');parts=[archive,manifest,proof]
    with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as z:
        for path in parts:z.write(path,path.name)
    with zipfile.ZipFile(zip_path)as z:
        need(z.namelist()==[p.name for p in parts],'exact three outer ZIP members')
        for path in parts:
            with z.open(path.name)as f:need(read(f)==pin(path),'whole ZIP member CRC and EOF')
    ready=dict(status='PASS_COMPLETE_ARCHIVE_READY_FOR_LIBRARY',path=str(zip_path),**pin(zip_path),entries=len(rows),files=verification['files'],raw_file_bytes=verification['raw_file_bytes'],Library_created=False,context=spec.get('context',{}))
    save(out/'archive-ready.json',ready);return ready
if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--spec',type=Path,required=True);a=p.parse_args();print(json.dumps(pack(json.loads(a.spec.read_bytes())),sort_keys=True),flush=True)
