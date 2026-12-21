"""Seal complete ordinary-task originals as a lossless, deduplicated byte archive."""
import argparse
import base64
import gzip
import hashlib
import io
import json
import os
import stat
import tarfile
import time
from pathlib import Path

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(path):return {key:getattr(path.lstat(),key)for key in FIELDS}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--config',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    start=time.monotonic();config=json.loads(a.config.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
    rows=[];objects={};seen=set()
    for entry in config['roots']:
        base=Path(entry['source']).resolve(strict=True);label=entry['label']
        assert label and not Path(label).is_absolute() and '..'not in Path(label).parts
        for source in sorted(base.rglob('*')):
            if not source.is_file():continue
            rel=source.relative_to(base).as_posix()
            if any(rel==x or rel.startswith(x+'/') for x in entry.get('exclude_prefixes',[])):continue
            if any(rel.endswith(x)for x in entry.get('exclude_suffixes',[])):continue
            assert not source.is_symlink()
            name=label+'/'+rel;assert name not in seen;seen.add(name)
            old=physical(source);assert stat.S_ISREG(old['st_mode'])
            raw=source.read_bytes();assert old==physical(source);identity=pin(raw)
            rows.append({'path':name,'source':str(source),'mode':stat.S_IMODE(old['st_mode']),**identity,'physical':old})
            if identity['sha256'] in objects:
                previous=objects[identity['sha256']]
                assert previous['bytes']==len(raw) and Path(previous['source']).read_bytes()==raw
            else:objects[identity['sha256']]={'source':str(source),'bytes':len(raw),'physical':old}
    index={'schema':'heptatorch.loadstate.complete-originals.v1','files':rows,'file_count':len(rows),
           'total_original_bytes':sum(r['bytes']for r in rows),'unique_objects':len(objects),
           'unique_bytes':sum(r['bytes']for r in objects.values()),'roots':config['roots']}
    (a.output/'originals.json.gz').write_bytes(gzip.compress(enc(index),mtime=0))
    archive=a.output/'complete-originals.tar.xz'
    with tarfile.open(archive,'w:xz',preset=6)as out:
        for digest,row in sorted(objects.items()):
            path=Path(row['source']);assert physical(path)==row['physical'];raw=path.read_bytes()
            assert pin(raw)=={'bytes':row['bytes'],'sha256':digest}and physical(path)==row['physical']
            info=tarfile.TarInfo('objects/'+digest);info.mode=0o444;info.size=len(raw);info.mtime=0
            out.addfile(info,io.BytesIO(raw))
    with tarfile.open(archive,'r:xz')as inp:
        members=inp.getmembers();assert [x.name for x in members]==['objects/'+x for x in sorted(objects)]
        for member in members:
            digest=member.name.split('/')[1];row=objects[digest];path=Path(row['source'])
            assert member.isfile()and member.mode==0o444 and member.size==row['bytes']
            raw=inp.extractfile(member).read();assert pin(raw)=={'bytes':row['bytes'],'sha256':digest}
            assert physical(path)==row['physical']and path.read_bytes()==raw and physical(path)==row['physical']
    for row in rows:
        source=Path(row['source']);assert physical(source)==row['physical']
        assert pin(source.read_bytes())=={key:row[key]for key in ('bytes','sha256')}
        assert physical(source)==row['physical']
    raw=archive.read_bytes();part_dir=a.output/'parts';part_dir.mkdir();parts=[]
    for n,offset in enumerate(range(0,len(raw),45000)):
        binary=raw[offset:offset+45000];text=base64.b64encode(binary)+b'\n';name=f'parts/{n:04d}.b64'
        (a.output/name).write_bytes(text);assert base64.b64decode(text,validate=False)==binary
        parts.append({'path':name,**pin(text),'decoded_bytes':len(binary),'decoded_sha256':pin(binary)['sha256'],
                      'git_oid':hashlib.sha1(b'blob '+str(len(text)).encode()+b'\0'+text).hexdigest(),'mode':'100644'})
    table={'schema':'heptatorch.loadstate.complete-cas.v1','archive':pin(raw),
           'index':{'path':'originals.json.gz',**pin((a.output/'originals.json.gz').read_bytes())},
           'file_count':len(rows),'total_original_bytes':index['total_original_bytes'],
           'unique_objects':len(objects),'unique_bytes':index['unique_bytes'],'parts':parts,
           'all_original_bytes_mode_physical_unchanged':True,'native_executed':False,'compiler_executed':False,'Torch_executed':False}
    (a.output/'archive.json').write_bytes(enc(table))
    report={key:table[key]for key in ('archive','file_count','total_original_bytes','unique_objects','unique_bytes')}
    report.update(status='PASS_COMPLETE_CAS_ROUNDTRIP',parts=len(parts),elapsed_seconds=time.monotonic()-start)
    (a.output/'seal-report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
