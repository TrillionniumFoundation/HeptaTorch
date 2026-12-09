#!/usr/bin/env python3
"""Archive all declared raw files and every report-bound input, with repeated byte checks."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tarfile


def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def state(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def file_identity(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary single-link input')
    h=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(1<<20):h.update(chunk)
    after=path.lstat();need(state(before)==state(after),'input changed during hash')
    return dict(bytes=after.st_size,mode=stat.S_IMODE(after.st_mode),sha256=h.hexdigest()),state(after)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--expected-config-sha256',required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();config_raw=args.config.read_bytes();need(sha(config_raw)==args.expected_config_sha256,'trusted full archival scope')
    config=json.loads(config_raw);allowed=Path(config['allowed_root']).resolve(strict=True)
    args.output.mkdir(parents=True,exist_ok=False)
    entries={};paths={};identities={};roots={};directories={};bound={}
    def include(path,role,kind,root=None,expected=None):
        path=Path(path)
        need(path.is_absolute() and path.resolve(strict=True)==path and path.is_relative_to(allowed),'canonical in-scope source path')
        row,identity=file_identity(path)
        if expected is not None:
            need(row['sha256']==expected['sha256'] and row['bytes']==expected['bytes']
                 and row['mode']==expected['mode'],'every executed input retains full original bytes/mode')
        if path in paths:
            name=paths[path];need(entries[name]['sha256']==row['sha256'] and identities[path]==identity,'repeated role identity')
            return name
        name='files/'+str(len(entries)).zfill(8)
        entries[name]=dict(row,role=role,kind=kind,root=root,source_path=str(path));paths[path]=name;identities[path]=identity
        return name
    for label,directory in config['raw_roots'].items():
        base=Path(directory);need(base.resolve(strict=True)==base and base.is_dir() and not base.is_symlink(),'ordinary raw root')
        files=[];dirs=[]
        for path in sorted(base.rglob('*')):
            s=path.lstat();need(not path.is_symlink(),'raw links are not omitted or followed')
            if stat.S_ISREG(s.st_mode):
                need(path not in paths,'raw roots may not overlap');include(path,'raw/'+label+'/'+path.relative_to(base).as_posix(),'raw',label);files.append(path)
            else:
                need(stat.S_ISDIR(s.st_mode),'unsupported raw member');dirs.append(dict(path=path.relative_to(base).as_posix(),mode=stat.S_IMODE(s.st_mode)))
        roots[label]=dict(path=str(base),files=len(files),bytes=sum(entries[paths[p]]['bytes'] for p in files),
            mode=stat.S_IMODE(base.stat().st_mode),directories=dirs)
        directories[label]=[p.relative_to(base).as_posix() for p in files]
    for role,path in config.get('extra_files',{}).items():include(Path(path),'extra/'+role,'extra')
    reports={}
    for path,pin in config['bound_input_reports'].items():
        raw=Path(path).read_bytes();need(sha(raw)==pin['sha256'],'original complete report identity')
        report=json.loads(raw);need(report['status']==pin['status'],'original execution/readback status literal')
        include(Path(path),'report/'+str(len(reports)),'report')
        rows=report['inputs'];need(isinstance(rows,dict) and rows,'complete original bound-input inventory')
        for original,record in rows.items():
            need(isinstance(record,dict) and set(('bytes','mode','sha256'))<=record.keys(),'complete physical input record')
            expected={key:record[key] for key in ('bytes','mode','sha256')}
            need(original not in bound or bound[original]==expected,'conflicting original bound inputs')
            bound[original]=expected
            include(Path(original),'input/'+str(len(bound)).zfill(8),'bound-input',expected=expected)
        reports[path]=dict(sha256=sha(raw),status=report['status'],input_count=len(rows))
    manifest=dict(schema='heptatorch.complete-file-custody.v1',scope=config['scope'],roots=roots,members=entries,
        bound_inputs=bound,original_reports=reports,config_sha256=sha(config_raw),all_bound_input_bytes_included=True,
        native_executed_by_archiver=False,Torch_executed_by_archiver=False,old_results_not_reclassified=True)
    manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    (args.output/'MANIFEST.json').write_bytes(manifest_raw)
    archive=args.output/'complete.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6) as out:
        info=tarfile.TarInfo('MANIFEST.json');info.size=len(manifest_raw);info.mode=0o644;out.addfile(info,io.BytesIO(manifest_raw))
        for name,row in entries.items():
            path=Path(row['source_path']);need(state(path.lstat())==identities[path],'original file changed before archiving')
            info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=0o644
            with path.open('rb') as stream:out.addfile(info,stream)
            need(state(path.lstat())==identities[path],'original file changed during archiving')
    for path,name in paths.items():
        row,identity=file_identity(path)
        need(identity==identities[path] and all(row[k]==entries[name][k] for k in row),'every original file unchanged after archiving')
    for label,record in roots.items():
        base=Path(record['path'])
        files=[];dirs=[]
        for path in sorted(base.rglob('*')):
            s=path.lstat();need(not path.is_symlink(),'raw link appeared after archival read')
            if stat.S_ISREG(s.st_mode):files.append(path.relative_to(base).as_posix())
            else:
                need(stat.S_ISDIR(s.st_mode),'unsupported raw member appeared')
                dirs.append(dict(path=path.relative_to(base).as_posix(),mode=stat.S_IMODE(s.st_mode)))
        need(sorted(files)==sorted(directories[label]),'complete original raw-root file census unchanged')
        need(dirs==record['directories'] and stat.S_IMODE(base.stat().st_mode)==record['mode'],
             'complete raw directory census and modes unchanged')
    reader_path=Path(__file__).resolve().with_name('verify_archive.py')
    spec=importlib.util.spec_from_file_location('complete_custody_independent_stream_reader',reader_path)
    reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
    archive_sha=reader.digest(archive);verification=reader.verify(archive,archive_sha)
    (args.output/'verification.json').write_text(json.dumps(verification,sort_keys=True,indent=2)+'\n')
    (args.output/'config.json').write_bytes(config_raw)
    for name in ('package_archive.py','verify_archive.py'):
        (args.output/name).write_bytes(Path(__file__).resolve().with_name(name).read_bytes())
    receipt=dict(status='PASS_COMPLETE_RAW_ARCHIVE_AND_STREAMING_READBACK',archive=str(archive),archive_sha256=archive_sha,
        archive_bytes=archive.stat().st_size,manifest_sha256=sha(manifest_raw),original_files=len(entries),
        original_bytes=sum(row['bytes'] for row in entries.values()),bound_inputs=len(bound),
        roots=roots,verification_sha256=sha((args.output/'verification.json').read_bytes()),
        original_all_files_rechecked=True,old_numeric_status_preserved=True,numeric_execution_performed=False)
    (args.output/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:receipt[key] for key in ('status','archive','archive_sha256','archive_bytes','manifest_sha256',
        'original_files','original_bytes','bound_inputs','verification_sha256')},sort_keys=True),flush=True)


if __name__=='__main__':main()
