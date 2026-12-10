#!/usr/bin/env python3
"""Materialize and check every archived component file, including single-link identity."""
import hashlib, io, json, os, stat, subprocess, sys, tarfile, time, traceback
from pathlib import Path
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d/integrated-activation1052/publication-components-v2')
EVID=BASE/'repository/evidence/integrated-activation1052-components-20261210'
OUT=BASE/'complete-member-roundtrip-v1'
CORE=[sys.executable,'-I','-S','-B']
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(path,value):
    with path.open('x') as f:json.dump(value,f,sort_keys=True,indent=2);f.write('\n')
def stage(name,argv,expected):
    stdout,stderr=OUT/(name+'.stdout'),OUT/(name+'.stderr')
    started=time.monotonic()
    with stdout.open('xb') as o,stderr.open('xb') as e:
        p=subprocess.run([str(x) for x in argv],stdin=subprocess.DEVNULL,stdout=o,stderr=e,check=False)
    row=dict(name=name,argv=[str(x) for x in argv],exit_code=p.returncode,seconds=time.monotonic()-started,
             stdout_sha256=digest(stdout),stderr_sha256=digest(stderr),stdout_EOF=True,stderr_EOF=True)
    dump(OUT/(name+'.process.json'),row)
    assert (p.returncode==0)==expected,name
    return row

assert sys.version_info[:2]==(3,12) and sys.flags.isolated and not sys.flags.optimize
OUT.mkdir(exist_ok=False)
(OUT/'executed-controller.py').write_bytes(Path(__file__).read_bytes())
try:
    index=json.loads((EVID/'archive-index.json').read_bytes())
    assert index['complete_archive_decompressed_and_hashed'] is True
    archive=Path(index['archive_path']); restore=EVID/'restore-archive.py'
    assert digest(archive)==index['archive_sha256'] and digest(restore)==index['restore_sha256']
    results=[stage('complete-positive-restoration',[*CORE,restore,'--archive',archive,
             '--expected-archive-sha256',index['archive_sha256'],'--output',OUT/'restored'],True)]
    original=(BASE.parent/'publication-components-v1/file-manifest.json').read_bytes()
    assert sha(original)==index['file_inventory_sha256']
    inventory=json.loads(original)
    root=OUT/'restored/records'; rows=inventory['files']
    actual={p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file() or p.is_symlink()}
    assert set(actual)=={r['path'] for r in rows} and len(actual)==index['files']==61147
    inodes=set()
    for number,row in enumerate(rows):
        p=actual[row['path']]; st=p.lstat()
        assert stat.S_ISREG(st.st_mode) and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==row['mode']
        assert st.st_size==row['bytes'] and digest(p)==row['sha256'],row['path']
        identity=(st.st_dev,st.st_ino); assert identity not in inodes,row['path'];inodes.add(identity)
        if number%10000==0:print(json.dumps(dict(stage='restored-byte-mode-inode-check',files=number,total=len(rows))),flush=True)
    results.append(stage('existing-output-refused',[*CORE,restore,'--archive',archive,
             '--expected-archive-sha256',index['archive_sha256'],'--output',OUT/'restored'],False))
    assert digest(OUT/'restored/file-manifest.json')==index['file_inventory_sha256']
    script=restore.read_bytes()
    def bad_archive(label,name,special=False):
        payload=b'controlled archive refusal fixture\n'; h=sha(payload)
        manifest=dict(files=[dict(path=name,bytes=len(payload),sha256=h,mode=0o644)])
        path=OUT/(label+'.tar.xz')
        with tarfile.open(path,mode='w:xz') as tar:
            for n,raw in [('file-manifest.json',(json.dumps(manifest)+'\n').encode()),
                          ('restore.py',script),('blobs/'+h,payload)]:
                info=tarfile.TarInfo(n);info.size=len(raw);info.mode=0o644
                tar.addfile(info,io.BytesIO(raw))
            if special:
                info=tarfile.TarInfo('forbidden-link');info.type=tarfile.SYMTYPE;info.linkname='owned-control-target'
                tar.addfile(info)
        return path
    outside=OUT/'escape-must-not-exist'
    for name,member,special in [('parent-escape','../escape-must-not-exist',False),
                                ('absolute-escape',str(outside),False),
                                ('symlink-member','runtime/controlled-file',True)]:
        p=bad_archive(name,member,special)
        results.append(stage(name+'-refused',[*CORE,restore,'--archive',p,
                 '--expected-archive-sha256',digest(p),'--output',OUT/(name+'-output')],False))
        assert not outside.exists()
        assert not (OUT/(name+'-output')/'escape-must-not-exist').exists()
    assert digest(archive)==index['archive_sha256'] and digest(restore)==index['restore_sha256']
    report=dict(schema='heptatorch.complete-component-archive.physical-restoration.v1',
        status='PASS_EVERY_RESTORED_FILE_BYTE_MODE_AND_INDEPENDENT_INODE',
        archive_sha256=index['archive_sha256'],file_inventory_sha256=index['file_inventory_sha256'],
        restore_sha256=index['restore_sha256'],files=len(rows),unique_regular_inodes=len(inodes),
        raw_bytes=sum(r['bytes'] for r in rows),all_original_paths_and_bytes_restored=True,
        every_file_regular_single_link=True,every_file_mode_exact=True,
        full_restored_directory_materialized=True,complete_member_roundtrip_executed=True,
        actual_negative_controls=['existing-output','parent-escape','absolute-escape','symlink-member'],
        processes=results,native_ELF_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    dump(OUT/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','archive_sha256','files','unique_regular_inodes','raw_bytes')}),flush=True)
except BaseException:
    dump(OUT/'failure.json',dict(status='FAIL',traceback=traceback.format_exc()))
    raise
