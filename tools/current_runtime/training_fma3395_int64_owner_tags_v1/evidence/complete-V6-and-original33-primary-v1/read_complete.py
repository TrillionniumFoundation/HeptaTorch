#!/usr/bin/env python3
"""Read all original V6/33 evidence bytes; this is custody, never qualification."""
import argparse,hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE=(983318,'6c04c3b42da7c92f1122926ea3e1e38be1d4db742247bdf186301e508a008b6d')
TAR=(7608320,'5275f337ace01849a094188cbbce85b6ec47105736619d74e8e9bc24152d2e4b')
MANIFEST=(2238,'ab3fc87e03969662694c1ff2977f0d28e2ce5e3668403ee802687c6ad9b588e9')
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return len(b),sha(b)
def main():
    p=argparse.ArgumentParser();p.add_argument('--archive',required=True,type=Path);p.add_argument('--restored',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    need(__debug__ and not a.output.exists(),'isolated create-only verification')
    archive_before=a.archive.lstat();need(stat.S_ISREG(archive_before.st_mode) and archive_before.st_nlink==1,'ordinary complete archive')
    raw=a.archive.read_bytes();need(pin(raw)==ARCHIVE,'complete original compressed archive')
    d=zlib.decompressobj(31);tar=d.decompress(raw)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(tar)==TAR,'one complete gzip CRC/EOF and tar SHA')
    bodies={};records={}
    with tarfile.open(fileobj=io.BytesIO(tar),mode='r:')as tf:
        members=tf.getmembers();names=[m.name for m in members]
        need(len(names)==13 and len(set(names))==13,'all 13 unique members')
        for m in members:
            q=PurePosixPath(m.name);need(str(q)==m.name and not q.is_absolute() and '..'not in q.parts and m.isfile() and m.mode==0o644,'only normalized regular original members')
            b=tf.extractfile(m).read();need(len(b)==m.size,'full member read');bodies[m.name]=b;records[m.name]=dict(bytes=len(b),sha256=sha(b),mode=m.mode)
        need(pin(bodies['archive-manifest.json'])==MANIFEST,'full manifest original')
        mf=json.loads(bodies['archive-manifest.json']);need(set(bodies)==set(mf['files'])|{'archive-manifest.json'} and len(mf['files'])==12,'exact full original file set')
        for name,row in mf['files'].items():need(records[name]==row,'member bytes/SHA/mode '+name)
    actual_names={str(p.relative_to(a.restored))for p in a.restored.rglob('*')if p.is_file()or p.is_symlink()}
    need(actual_names==set(bodies),'no missing or extra restored original files')
    for name,b in bodies.items():
        p=a.restored/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==records[name]['mode']and p.resolve(strict=True)==p,'real restored original member')
        need(p.read_bytes()==b,'complete independent restored-file equality '+name)
    original=json.loads(bodies['original33-report.json']);stages=original['stages'];failures=[x['name']for x in stages if x['status']!='PASS_SOURCE_ADMISSION_ONLY']
    need(len(stages)==33 and len({x['name']for x in stages})==33 and failures==['actual-original35-constructor-observer-configure'],'all original 32/1 outcomes retained')
    need(original['status']=='FAIL_SOURCE_PREFLIGHT'and original['original35_qualified']is False and original['numerical_execution_performed']is False and original['native_executable_executed']is False,'no transfer of source/numeric qualification')
    need(a.archive.lstat()==archive_before and pin(a.archive.read_bytes())==ARCHIVE,'whole immutable archive after read')
    out=dict(schema='heptatorch.complete-I64-V6-and-original33-Primary-readback.v2',status='PASS_COMPLETE_ARCHIVE_CUSTODY_ONLY',archive=dict(bytes=ARCHIVE[0],sha256=ARCHIVE[1]),tar=dict(bytes=TAR[0],sha256=TAR[1]),members=records,all13_whole_member_bytes_modes_equal=True,original33=dict(stages=33,passes=32,failures=failures),native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    b=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode();a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(a.output.read_bytes()==b,'complete report readback');print(json.dumps(dict(status=out['status'],report_bytes=len(b),report_sha256=sha(b),members=13,original33_passes=32,original33_failures=1),sort_keys=True))
if __name__=='__main__':main()
