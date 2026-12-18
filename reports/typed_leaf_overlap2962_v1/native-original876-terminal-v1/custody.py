#!/usr/bin/env python3
"""Preserve completed original876 sources and numerical originals; no execution."""
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path
import re
import shutil
import stat
import time
import traceback
import zipfile
ROOT = Path('/tmp/heptatorch-native2962-complete-original876-custody-c10d-v1')
SOURCE = Path('/tmp/heptatorch-overlap2962-original876-c10d-v1')
BASIS = Path('/tmp/heptatorch-readonly2929-original876-c10d-v2/original2848-basis')
MANIFEST = Path('/tmp/heptatorch-readonly2929-original876-c10d-v2/original-manifest.jsonl.gz')
NATIVE = Path('/tmp/heptatorch-typed-overlap2962-cold-c10d-v1/cold-v1/native/heptatorch')
QUALIFICATION = SOURCE / 'actual-v1/qualification.json'
CHUNK = 1 << 20
def need(value, message):
    if not value:
        raise AssertionError(message)
def metadata(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'original regular single-link file: '+str(path))
    return dict(device=s.st_dev, inode=s.st_ino, mode=stat.S_IMODE(s.st_mode), bytes=s.st_size, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns, links=s.st_nlink)
def full_pin(path):
    before=metadata(path)
    with path.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    need(metadata(path)==before,'stable whole original '+str(path))
    return dict(**before,sha256=digest)
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
def files_under(root,prefix):
    need(root.resolve(strict=True)==root and root.is_dir() and not root.is_symlink(),'canonical original directory')
    found={}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'no links in original source/evidence tree')
        if path.is_dir():
            continue
        meta=metadata(path)
        name=prefix+'/'+path.relative_to(root).as_posix()
        need(name not in found,'unique whole source path')
        found[name]=(path,meta)
    return found
def main():
    need(not ROOT.exists(),'fresh custody directory')
    need(full_pin(QUALIFICATION)['sha256']=='9844cf6e27d7d02c43dfd949f7040d796bff6e07d2f06c306e56ea5003950918'
         and QUALIFICATION.stat().st_size==208571,'exact completed original876 report')
    qualification=json.loads(QUALIFICATION.read_bytes())
    need(qualification['status']=='PASS_ACTUAL2962_COMPLETE_ORIGINAL4_32_24_816'
         and qualification['total_native_cases']==876 and qualification['frames']==35892
         and qualification['owner_observations']==130764,'one complete actual original876 execution')
    need(qualification['source_sha256']=='6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24'
         and qualification['native_sha256']=='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625','fixed source and native image')
    need(len(qualification['terminals'])==4 and all(t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF']
         and not t['timed_out'] and t['stderr']['bytes']==0 for t in qualification['terminals']),'all four original child terminals')
    native=full_pin(NATIVE)
    need(native['bytes']==11214848 and native['sha256']==qualification['native_sha256'],'complete exact executed native image')
    files=files_under(SOURCE,'original876') | files_under(BASIS,'original2848-basis')
    files['original2848-manifest.jsonl.gz']=(MANIFEST,metadata(MANIFEST))
    files['native/heptatorch']=(NATIVE,metadata(NATIVE))
    total=sum(m['bytes'] for _,m in files.values())
    need(shutil.disk_usage(ROOT.parent).free>=2*total+20*(1<<30),'complete ZIP and XZ capacity with twenty GiB reserve')
    ROOT.mkdir(mode=0o700)
    (ROOT/'executed.py').write_text(globals()['_source'])
    report=dict(status='RUNNING_COMPLETE_ORIGINAL876_CUSTODY',schema='heptatorch.complete-original876-custody.v1',
        input_roots=[str(SOURCE),str(BASIS)], original_cases=876,original_frames=35892,original_owner_observations=130764,
        full_PyTorch_rewrite_complete=False,new_native_or_Torch_execution=False,
        actual_cold_parent_object_corpus_included=False,fixed_wheel_and_installed_environment_included=False,
        original_numeric_qualification_reexecuted=False,all_original_source_and_numerical_files_included=True)
    begin=time.monotonic()
    try:
        archive=ROOT/'HeptaTorch_Native2962_CompleteOriginal876_SourcesAndOriginals_v1.zip'
        records={};owner_members=0
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED,allowZip64=True) as output:
            for name,(path,initial) in sorted(files.items()):
                need(metadata(path)==initial,'original before read matches initial inventory')
                info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
                info.create_system=3;info.external_attr=(stat.S_IFREG|initial['mode'])<<16
                h=hashlib.sha256();n=0
                with path.open('rb') as source, output.open(info,'w',force_zip64=True) as target:
                    while True:
                        block=source.read(CHUNK)
                        if not block:
                            break
                        h.update(block);n+=len(block);target.write(block)
                need(n==initial['bytes'] and metadata(path)==initial,'whole stable original archived')
                record=dict(bytes=n,sha256=h.hexdigest(),mode=initial['mode'],source_path=str(path),physical=initial)
                if path.parent.name=='owners' and re.fullmatch(r'[0-9a-f]{64}\.bin\.gz',path.name):
                    inner=hashlib.sha256();inner_n=0
                    with gzip.open(path,'rb') as source:
                        while True:
                            block=source.read(CHUNK)
                            if not block:
                                break
                            inner.update(block);inner_n+=len(block)
                    need(inner.hexdigest()==path.name[:64],'entire Owner payload filename SHA and gzip CRC/EOF')
                    need(metadata(path)==initial,'original Owner gzip unchanged')
                    record['owner_payload']=dict(bytes=inner_n,sha256=inner.hexdigest(),complete_gzip_CRC_EOF=True)
                    owner_members+=1
                records[name]=record
        need(len(records)==len(files) and sum(r['bytes'] for r in records.values())==total,'whole original file population archived')
        zip_pin=full_pin(archive)
        with zipfile.ZipFile(archive) as check:
            need(len(check.infolist())==len(records) and set(check.namelist())==set(records),'complete archive member set')
            for info in check.infolist():
                expected=records[info.filename];h=hashlib.sha256();n=0
                with check.open(info) as stream:
                    while True:
                        block=stream.read(CHUNK)
                        if not block:
                            break
                        h.update(block);n+=len(block)
                need(n==expected['bytes'] and h.hexdigest()==expected['sha256']
                     and stat.S_IMODE(info.external_attr>>16)==expected['mode'],'each complete ZIP member hash/mode/CRC/EOF')
        manifest=dict(schema='heptatorch.complete-original876-custody.manifest.v1',archive=zip_pin,
            complete_original_file_count=len(records),total_original_file_bytes=total,files=records)
        save(ROOT/'complete-files-manifest.json',manifest)
        packed=archive.with_suffix('.zip.xz')
        with archive.open('rb') as source,lzma.open(packed,'xb',preset=6) as target:
            shutil.copyfileobj(source,target,CHUNK)
        h=hashlib.sha256();n=0
        with lzma.open(packed,'rb') as stream:
            while True:
                block=stream.read(CHUNK)
                if not block:
                    break
                h.update(block);n+=len(block)
        need(n==zip_pin['bytes'] and h.hexdigest()==zip_pin['sha256'],'entire XZ decoded ZIP CRC/EOF and SHA')
        after=files_under(SOURCE,'original876') | files_under(BASIS,'original2848-basis')
        after['original2848-manifest.jsonl.gz']=(MANIFEST,metadata(MANIFEST));after['native/heptatorch']=(NATIVE,metadata(NATIVE))
        need(set(after)==set(files),'unchanged entire original file population')
        for name,(path,initial) in files.items():
            need(after[name][1]==initial and full_pin(path)['sha256']==records[name]['sha256'],'every original whole input unchanged after custody')
        need(shutil.disk_usage(ROOT).free>=20*(1<<30),'twenty GiB output reserve remains')
        report.update(status='PASS_COMPLETE_ORIGINAL876_FILES_ZIP_XZ_AND_OWNER_GZIP_READBACK',
            complete_original_files=len(records),total_original_file_bytes=total,whole_owner_gzip_members=owner_members,
            zip=zip_pin,xz=full_pin(packed),manifest=full_pin(ROOT/'complete-files-manifest.json'),
            all_original_files_unchanged=True,all_archive_members_complete_CRC_EOF=True,elapsed_seconds=time.monotonic()-begin)
    except BaseException:
        report.update(status='FAIL_COMPLETE_ORIGINAL876_CUSTODY_RETAINED',error=traceback.format_exc())
        raise
    finally:
        save(ROOT/'report.json',report)
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':
    main()
