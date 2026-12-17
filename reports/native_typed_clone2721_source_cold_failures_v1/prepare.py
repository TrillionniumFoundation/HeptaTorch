#!/usr/bin/env python3
"""Freeze complete2721 source/cold products, actual4, and every captured failure."""
import base64
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import time

HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-typed-clone2721-candidate01')
OUTPUT=HERE.parent/'complete-v1'
SOURCE='34d782bc8bfbfe4bbdfd7c20e8d85bb4dc059581bc7135a067795796cc2725b6'
NATIVE='b6984c10aa3a96cdeb17fe9cb7039da3c9016ebbc8eaff7e7db943d55a984e7d'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary whole original file')
    raw=path.read_bytes();after=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'complete stable original read')
    return raw


def entry(path):
    return dict(mode=stat.S_IMODE(Path(path).lstat().st_mode),**pin(whole(path)))


def inventory(root):
    rows={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'no omitted symlink in complete original tree')
        if path.is_file():rows[path.relative_to(root).as_posix()]=entry(path)
        else:need(path.is_dir(),'only regular files or directories')
    return rows


def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+'\n')


def main():
    OUTPUT.mkdir(parents=True,exist_ok=False)
    actual_root=Path('/data/heptatorch-26f138-typed-clone4-reference-v1')
    failed_root=Path('/data/heptatorch-26f138-typed-clone2721-normal4-native-v3')
    roots=[ROOT,actual_root,failed_root,
        Path('/data/heptatorch-26f138-typed-clone2721-normal4-native-v1'),
        Path('/data/heptatorch-26f138-typed-clone2721-normal4-native-v2'),
        Path('/data/heptatorch-26f138-typed-clone2696-normal4-diagnostic-v1'),HERE]
    for root in roots:need(root.is_dir(),'each complete original root exists')
    roles=dict(build=str(ROOT/'paired-v1/report.json'),reader=str(ROOT/'complete-build-recheck-v1.json'),
        source=str(ROOT/'paired-v1/native-first/runtime.hepta'),binary=str(ROOT/'paired-v1/native-first/heptatorch'),
        failed_native=str(failed_root/'native4-v1/report.json'),actual=str(actual_root/'actual-private-v1/report.json'))
    build=json.loads(whole(roles['build']));reader=json.loads(whole(roles['reader']))
    need(build['source']['sha256']==SOURCE and build['native_sha256']==NATIVE and build['functions']==2721
        and build['complete_products_identical'] and build['paired_artifacts']==166,'exact actual2721 cold product')
    need(reader['source_inverse_regenerated'] and reader['counts']==dict(native_products=332,native_processes=108,coordinator_processes=4),
        'full independent2721 source and paired build reader')
    trees={str(root):inventory(root) for root in roots}
    originals={str(Path(root)/relative):record for root,rows in trees.items() for relative,record in rows.items()}
    documents=[build,json.loads(whole(roles['actual'])),json.loads(whole(roles['failed_native']))]
    for document in documents:
        for field in ('inputs','sources'):
            for path,expected in document.get(field,{}).items():
                need(pin(whole(path))=={k:expected[k] for k in ('bytes','sha256')},'each complete explicitly bound original source input')
                record=entry(path);need(path not in originals or originals[path]==record,'stable repeated source identity')
                originals[path]=record
    rows=[dict(original_path=path,member='originals/%06d.bin'%i,**record) for i,(path,record) in enumerate(sorted(originals.items()))]
    manifest=(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode()
    archive_path=OUTPUT/'complete-originals.tar.xz'
    with tarfile.open(archive_path,'x:xz',preset=6) as archive:
        info=tarfile.TarInfo('manifest.json');info.size=len(manifest);info.mode=0o644;info.mtime=0
        archive.addfile(info,io.BytesIO(manifest))
        for row in rows:
            raw=whole(row['original_path']);need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole original stable during archive')
            info=tarfile.TarInfo(row['member']);info.size=len(raw);info.mode=row['mode'];info.mtime=0
            archive.addfile(info,io.BytesIO(raw))
    compressed=whole(archive_path);encoded=base64.b64encode(compressed);parts=[]
    for offset in range(0,len(encoded),786432):
        raw=encoded[offset:offset+786432];name='complete-originals.tar.xz.base64-part%03d'%len(parts)
        (OUTPUT/name).write_bytes(raw);parts.append(dict(name=name,**pin(raw)))
    index=dict(schema='heptatorch.typed-clone2721.source-cold-failure-archive.v1',archive=pin(compressed),
        manifest=pin(manifest),parts=parts,originals=rows,roles=roles,trees=trees,
        complete_original_files=len(rows),complete_original_bytes=sum(r['bytes'] for r in rows),
        source_sha256=SOURCE,native_sha256=NATIVE,complete_source_and_elf=True,complete_current_cold_products=True,
        all_four_failed_native_raw_cas=True,full_actual_reference_custody=True,official_wheel_bytes_archived=False,
        native_numeric_qualified=False,parent_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(OUTPUT/'archive-index.json',index)
    argv=[sys.executable,'-I','-S','-B',str(HERE/'restore.py'),'--package',str(OUTPUT),'--output',str(OUTPUT/'full-restoration')]
    started=time.monotonic();child=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True)
    (OUTPUT/'reader-stdout.bin').write_bytes(child.stdout);(OUTPUT/'reader-stderr.bin').write_bytes(child.stderr)
    save(OUTPUT/'reader-process.json',dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,
        stdout=pin(child.stdout),stderr=pin(child.stderr),elapsed_seconds=time.monotonic()-started))
    need(child.returncode==0 and not child.stderr,'independent full original restore completed')
    restored=json.loads(whole(OUTPUT/'full-restoration/report.json'))
    for path,record in restored['originals'].items():
        need(whole(path)==whole(record['path']) and entry(path)['mode']==record['mode'],'every original byte and mode recovered')
    need(all(inventory(Path(root))==rows for root,rows in trees.items()),'all complete original trees unchanged')
    (OUTPUT/'archive-readback-original.json').write_bytes(whole(OUTPUT/'full-restoration/report.json'))
    for path in sorted(HERE.iterdir()):
        if path.is_file():(OUTPUT/path.name).write_bytes(whole(path))
    prefix='reports/native_typed_clone2721_source_cold_failures_v1/'
    files=[dict(local_path=str(path),path=prefix+path.name,**pin(whole(path))) for path in sorted(OUTPUT.iterdir())
           if path.is_file() and path.name!='complete-originals.tar.xz']
    for relative in ['tools/current_runtime/typed_clone_v1','tests/typed_clone_build_v1']:
        for path in sorted((ROOT/'source'/relative).iterdir()):
            need(path.is_file(),'all explicit native source files')
            files.append(dict(local_path=str(path),path=path.relative_to(ROOT/'source').as_posix(),**pin(whole(path))))
    save(OUTPUT/'upload-plan.json',dict(output=str(OUTPUT/'git-publication'),files=files))
    print(json.dumps(dict(status='PASS_COMPLETE_TYPED_CLONE2721_SOURCE_COLD_FAILURE_ARCHIVE_PREPARED',
        originals=len(originals),original_bytes=index['complete_original_bytes'],archive_bytes=len(compressed),
        publication_files=len(files),plan=pin(whole(OUTPUT/'upload-plan.json')),plan_path=str(OUTPUT/'upload-plan.json')),sort_keys=True))


if __name__=='__main__':
    main()
