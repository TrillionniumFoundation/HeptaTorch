"""Restore every complete source-only evidence file from fixed Git chunks."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path,PurePosixPath
import stat
import tarfile

HERE=Path(__file__).resolve().parent


def need(value,message):
    if not value:raise ValueError('complete parameter evidence: '+message)


def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output
    need(__debug__ and out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists(),
         'new output directory with all predicates enabled')
    manifest=json.loads((HERE/'evidence.json').read_bytes())
    parts=[]
    for row in manifest['chunks']:
        name=row['path'];need(Path(name).name==name,'bounded chunk filename')
        raw=(HERE/name).read_bytes();need(pin(raw)==dict(bytes=row['bytes'],sha256=row['sha256']),'whole chunk')
        parts.append(raw)
    encoded=b''.join(parts)
    need(pin(encoded)==manifest['base64'],'complete encoded archive')
    archive=base64.b64decode(encoded,validate=True)
    need(pin(archive)==manifest['archive'],'complete compressed archive')
    expected={row['path']:row for row in manifest['members']}
    need(len(expected)==len(manifest['members'])==manifest['complete_files'],'unique complete member denominator')
    seen=[];total=0
    os.umask(0o022);out.mkdir(mode=0o755)
    with lzma.LZMAFile(io.BytesIO(archive),'rb') as compressed:
        with tarfile.open(fileobj=compressed,mode='r|') as tar:
            for member in tar:
                name=member.name;relative=PurePosixPath(name)
                need(not relative.is_absolute() and '..' not in relative.parts and str(relative)==name,
                     'bounded canonical member path')
                need(member.isfile() and not member.issym() and not member.islnk() and name in expected
                     and name not in seen and member.mode==0o644,'one complete regular member')
                raw=tar.extractfile(member).read();row=expected[name]
                need(member.size==len(raw) and pin(raw)==dict(bytes=row['bytes'],sha256=row['sha256']),
                     'entire original member bytes')
                path=out/Path(name);path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as stream:stream.write(raw)
                os.chmod(path,0o644);s=path.lstat()
                need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
                     and path.read_bytes()==raw,'whole extracted member readback')
                seen.append(name);total+=len(raw)
        # Consume the remaining XZ stream to validate its footer and CRC.
        while compressed.read(1024*1024):pass
    need(set(seen)==set(expected) and total==manifest['complete_file_bytes'],'all complete original members restored')
    need({str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()}==set(expected),'whole restored file census')
    print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_EVIDENCE_READBACK_ONLY',complete_files=len(seen),
        complete_file_bytes=total,archive=manifest['archive'],native_execution_performed=False),sort_keys=True))


if __name__=='__main__':main()
