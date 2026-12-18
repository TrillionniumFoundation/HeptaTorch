#!/usr/bin/env python3
"""Preserve a terminal native252 run, exact frozen cold tree, and original receipts."""
from pathlib import Path, PurePosixPath
import argparse, base64, gzip, hashlib, json, lzma, os, re, shutil, stat, struct, sys, time, traceback, zipfile

JOB = '1a288b57abd-774e-4fac'
RUN = Path('/tmp/heptatorch-branch252-native2962-c10d-v1')
COLD = Path('/tmp/heptatorch-typed-overlap2962-cold-c10d-v1')
CAPSULE = Path('/tmp/heptatorch-branch252-native2962-fixed-sources-c10d-v1.tar.gz')
BINARY = COLD/'cold-v1/native/heptatorch'
BINDER = COLD/'repository/tests/typed_leaf_overlap2962_v1/binding.py'
NATIVE = {'bytes':11214848,'sha256':'40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'}
BINDER_PIN = {'bytes':11082,'sha256':'6142b7d60bc90a5aec6870e1df6fd8c4ec4666e04386a53a7156060dcf076527'}
FIELDS = ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')

def need(value, message):
    if not value:
        raise AssertionError(message)

def jbytes(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def save(path, value):
    with path.open('xb') as stream:
        stream.write(jbytes(value))

def digest_stream(stream):
    h=hashlib.sha256();size=0
    while True:
        chunk=stream.read(1<<20)
        if not chunk:
            return {'bytes':size,'sha256':h.hexdigest()}
        size+=len(chunk);h.update(chunk)

def physical(path):
    s=path.lstat()
    return {key:getattr(s,key) for key in FIELDS}

def file_record(path):
    before=physical(path)
    need(stat.S_ISREG(before['st_mode']), 'archive input must be a regular file: '+str(path))
    with path.open('rb') as stream:
        pin=digest_stream(stream)
    need(physical(path)==before and pin['bytes']==before['st_size'], 'stable full input: '+str(path))
    return dict(pin,mode=stat.S_IMODE(before['st_mode']),physical=before)

def pin(path):
    record=file_record(path)
    return {key:record[key] for key in ('bytes','sha256')}

def census(roots):
    records={}
    for label,root in roots.items():
        need(root.is_absolute() and root.resolve(strict=True)==root, 'exact canonical frozen root')
        all_paths=[root]
        if root.is_dir():
            for current,dirs,files in os.walk(root,followlinks=False):
                dirs.sort();files.sort()
                all_paths.extend(Path(current)/name for name in dirs+files)
        for path in all_paths:
            key=label if path==root else label+'/'+path.relative_to(root).as_posix()
            need(key not in records and not path.is_symlink(), 'unique non-symlink complete archive member')
            p=PurePosixPath(key)
            need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==key, 'canonical archive name')
            info=physical(path)
            if stat.S_ISDIR(info['st_mode']):
                records[key]={'kind':'directory','path':str(path),'bytes':0,'sha256':hashlib.sha256(b'').hexdigest(),'mode':stat.S_IMODE(info['st_mode']),'physical':info}
            else:
                records[key]=dict(file_record(path),kind='file',path=str(path))
    return dict(sorted(records.items()))

def validate_original_owner_population():
    actual=RUN/'full252/actual'
    report_path=actual/'report.json'
    snapshots_path=actual/'owner-snapshots.json'
    if not actual.is_dir():
        return {'native_actual_directory_present':False,'full_owner_population_joined':False}
    report=json.loads(report_path.read_bytes()) if report_path.is_file() else None
    snapshots=json.loads(snapshots_path.read_bytes()) if snapshots_path.is_file() else None
    observed={}
    if snapshots is not None:
        for row in snapshots:
            identity={key:row[key] for key in ('bytes','sha256')}
            key=identity['sha256']
            need(key not in observed or observed[key]==identity, 'all repeated Owner observations have the same complete payload')
            observed[key]=identity
    owner_root=actual/'owners'
    actual_keys={}
    if owner_root.is_dir():
        for path in sorted(owner_root.iterdir()):
            need(path.is_file() and re.fullmatch(r'[0-9a-f]{64}\.bin\.gz',path.name) is not None, 'one exact Owner CAS file')
            before=file_record(path)
            with gzip.open(path,'rb') as stream:
                payload=digest_stream(stream)
            need(payload['sha256']==path.name[:-7], 'entire raw Owner SHA after complete gzip CRC and EOF')
            need(file_record(path)==before, 'Owner file physical identity unchanged')
            actual_keys[payload['sha256']]=payload
    if snapshots is not None:
        need(actual_keys==observed, 'all and only observed Owner raw payloads are present')
    if report is not None and snapshots is not None:
        need(report['complete_owner_files']==len(observed) and report['owner_snapshots']==len(snapshots)
             and report['owner_logical_bytes']==sum(row['bytes'] for row in snapshots),
             'original report joins every full Owner observation and CAS')
    return {'native_actual_directory_present':True,'original_report_present':report is not None,
            'full_owner_population_joined':snapshots is not None,'unique_owner_files':len(actual_keys),
            'unique_raw_owner_bytes':sum(row['bytes'] for row in actual_keys.values()),
            'owner_observations':None if snapshots is None else len(snapshots),
            'logical_owner_bytes':None if snapshots is None else sum(row['bytes'] for row in snapshots)}

def qualification(receipt_root):
    terminal=json.loads((receipt_root/'native-terminal.json').read_bytes())
    streams=json.loads((receipt_root/'native-streams.json').read_bytes())
    need(terminal['job_id']==streams['job_id']==JOB and terminal.get('state') in ('succeeded','failed','cancelled','timed_out'),
         'one authoritative original native terminal')
    need(terminal.get('output_complete') is True and terminal.get('output_durable') is True
         and streams['stdout']['eof'] is True and streams['stderr']['eof'] is True,
         'original complete durable process streams')
    for name in ('stdout','stderr'):
        row=streams[name];raw=bytes.fromhex(row['bytes_hex'])
        need(row['offset']==0 and row['next_offset']==row['size']==len(raw) and row['text'].encode()==raw,
             'complete original outer stream bytes')
        with (receipt_root/('native-outer.'+name)).open('xb') as stream:
            stream.write(raw)
    wrapper_path=RUN/'full252/report.json'
    wrapper=json.loads(wrapper_path.read_bytes()) if wrapper_path.is_file() else None
    actual_path=RUN/'full252/actual/report.json'
    actual=json.loads(actual_path.read_bytes()) if actual_path.is_file() else None
    accepted=(wrapper is not None and wrapper.get('status')=='PASS_BOUND_FULL252_NATIVE_REFERENCE_GATE')
    if accepted:
        need(terminal['state']=='succeeded' and terminal['exit_code']==0 and not terminal['timed_out']
             and streams['stderr']['size']==0 and actual is not None, 'complete native process success')
        need(actual['status']=='PASS_FULL252_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE'
             and actual['cases']==actual['planned_cases']==252 and actual['planned_backward_calls']==756
             and not actual['failures'] and actual['complete252_reference_population_passed'] is True
             and actual['all_unique_owner_payloads_completely_reread'] is True
             and actual['whole_original_owner_predicates_preserved'] is True
             and actual['Torch_executed'] is False and actual['native']==NATIVE, 'complete original native252 qualification')
        need(wrapper['complete252_qualified'] is True and wrapper['whole_binding_equal'] is True
             and wrapper['report']==pin(actual_path), 'original wrapper binds the whole actual report')
        before=RUN/'full252/binding-before.json';after=RUN/'full252/binding-after.json'
        need(before.read_bytes()==after.read_bytes()
             and wrapper['binding_before']==pin(before) and wrapper['binding_after']==pin(after),
             'all original before and after build fields and bytes equal')
    return {'native252_qualified_by_original_gate':accepted,'original_wrapper_status':None if wrapper is None else wrapper.get('status'),
            'original_actual_status':None if actual is None else actual.get('status'),
            'cases_completed':None if actual is None else actual.get('cases'),
            'planned_cases':None if actual is None else actual.get('planned_cases'),
            'frames':None if actual is None else actual.get('frames'),
            'original_wrapper_report':None if wrapper is None else pin(wrapper_path),
            'original_actual_report':None if actual is None else pin(actual_path)}

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated preservation only')
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--receipt-payload',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists() and args.output.parent.resolve(strict=True)==args.output.parent, 'fresh independent custody root')
    free=os.statvfs(args.output.parent).f_bavail*os.statvfs(args.output.parent).f_frsize
    need(free>=20*(1<<30), 'twenty GiB custody output floor')
    need(pin(BINARY)==NATIVE and pin(BINDER)==BINDER_PIN, 'same original full image and binder')
    payload_before=file_record(args.receipt_payload)
    payload=json.loads(args.receipt_payload.read_bytes())
    need(payload['native_job_id']==JOB and payload['native_request_key']=='heptatorch-branch252-native2962-full252-c10d-v1', 'original stable native identity')
    args.output.mkdir();receipt=args.output/'original-receipts';receipt.mkdir()
    for row in payload['files']:
        name=row['name'];need(PurePosixPath(name).name==name and name not in ('.','..'), 'single receipt basename')
        raw=base64.b64decode(row['base64'],validate=True)
        need(len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'], 'complete original receipt bytes')
        with (receipt/name).open('xb') as stream:stream.write(raw)
        (receipt/name).chmod(row['mode'])
    shutil.copyfile(__file__,receipt/'executed-preservation.py');(receipt/'executed-preservation.py').chmod(0o644)
    shutil.copyfile(args.receipt_payload,receipt/'original-receipt-payload.json');(receipt/'original-receipt-payload.json').chmod(0o644)
    q=qualification(receipt)
    owner=validate_original_owner_population()
    if q['native252_qualified_by_original_gate']:
        need(owner.get('original_report_present') is True and owner.get('full_owner_population_joined') is True,
             'successful native qualification requires the complete original Owner ledger and exact CAS join')
    for name,source in [('actual252-report.json.gz',RUN/'full252/actual/report.json'),
                        ('source-gate-report.json.gz',RUN/'source-check/report.json')]:
        if source.is_file():
            before=file_record(source)
            with source.open('rb') as inp,(args.output/name).open('xb') as out:
                with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=6) as encoded:
                    shutil.copyfileobj(inp,encoded,1<<20)
            with gzip.open(args.output/name,'rb') as stream:
                need(digest_stream(stream)=={k:before[k]for k in ('bytes','sha256')}, 'entire delivered report gzip CRC/EOF')
            need(file_record(source)==before, 'original report unchanged')
    roots={'run':RUN,'cold':COLD,'original-receipts':receipt,'source-capsule':CAPSULE}
    original=census(roots)
    manifest={'schema':'heptatorch.branch252-native2962.complete-original-file-manifest.v1',
              'native_job_id':JOB,'root_paths':{key:str(value)for key,value in roots.items()},
              'files':original,'file_count':sum(row['kind']=='file'for row in original.values()),
              'directory_count':sum(row['kind']=='directory'for row in original.values()),
              'regular_bytes':sum(row['bytes']for row in original.values())}
    raw_manifest=jbytes(manifest);(args.output/'complete-file-manifest.json').write_bytes(raw_manifest)
    archive_path=args.output/'HeptaTorch_Branch252_Native2962_CompleteOriginals_v1.zip'
    with zipfile.ZipFile(archive_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as archive:
        for name,row in original.items():
            directory=row['kind']=='directory'
            item=zipfile.ZipInfo(name+'/' if directory else name,date_time=(2026,1,1,0,0,0))
            item.create_system=3;item.external_attr=((stat.S_IFDIR if directory else stat.S_IFREG)|row['mode'])<<16
            if directory:
                item.external_attr|=0x10;archive.writestr(item,b'')
            else:
                item.compress_type=zipfile.ZIP_DEFLATED;item._compresslevel=6
                with archive.open(item,'w',force_zip64=True) as out,Path(row['path']).open('rb') as inp:
                    shutil.copyfileobj(inp,out,1<<20)
        item=zipfile.ZipInfo('complete-file-manifest.json',date_time=(2026,1,1,0,0,0))
        item.create_system=3;item.external_attr=(stat.S_IFREG|0o644)<<16;item.compress_type=zipfile.ZIP_DEFLATED
        archive.writestr(item,raw_manifest,compresslevel=6)
    zip_before=file_record(archive_path)
    with archive_path.open('rb') as inp:
        inp.seek(-22,2);ending=inp.read()
    need(ending[:4]==b'PK\x05\x06' and ending[-2:]==b'\x00\x00', 'exact physical ZIP EOF and no appended data')
    with zipfile.ZipFile(archive_path,'r') as archive:
        infos=archive.infolist()
        need(len(infos)==len(original)+1 and len({item.filename for item in infos})==len(infos), 'exact complete member population')
        expected={name+'/'if row['kind']=='directory'else name:row for name,row in original.items()}
        for item in infos:
            with archive.open(item,'r') as stream:
                actual=digest_stream(stream)
            if item.filename=='complete-file-manifest.json':
                need(actual=={'bytes':len(raw_manifest),'sha256':hashlib.sha256(raw_manifest).hexdigest()}
                     and (item.external_attr>>16)==(stat.S_IFREG|0o644), 'whole in-archive manifest')
                continue
            need(item.filename in expected,'no unexpected ZIP member')
            row=expected.pop(item.filename)
            need(actual=={k:row[k] for k in ('bytes','sha256')}
                 and (item.external_attr>>16)==((stat.S_IFDIR if row['kind']=='directory'else stat.S_IFREG)|row['mode']),
                 'whole member bytes, mode and CRC at EOF')
        need(not expected and not archive.comment, 'no omitted original file')
    need(file_record(archive_path)==zip_before, 'stable complete ZIP during readback')
    need(census(roots)==original and file_record(args.receipt_payload)==payload_before, 'complete original source/cold/native/receipt census physically unchanged')
    xz=archive_path.with_suffix('.zip.xz')
    with archive_path.open('rb') as inp,lzma.open(xz,'xb',preset=3,check=lzma.CHECK_CRC64) as out:
        shutil.copyfileobj(inp,out,1<<20)
    xz_before=file_record(xz)
    with lzma.open(xz,'rb') as stream:
        need(digest_stream(stream)=={k:zip_before[k] for k in ('bytes','sha256')}, 'complete XZ CRC/EOF reconstructs every original ZIP byte')
    need(file_record(xz)==xz_before and file_record(archive_path)==zip_before, 'compressed and original archive bytes unchanged')
    result={'status':'PASS_COMPLETE_NATIVE252_ORIGINALS_CUSTODY','qualification':q,'owner':owner,
            'source_files':manifest['file_count'],'source_directories':manifest['directory_count'],
            'source_bytes':manifest['regular_bytes'],'complete_zip':zip_before,'complete_xz':xz_before,
            'manifest':pin(args.output/'complete-file-manifest.json'),
            'reports':{p.name:pin(p)for p in args.output.glob('*-report.json.gz')},
            'all_original_files_and_modes_reread':True,'all_original_physical_identities_unchanged':True,
            'Torch_or_native_rerun':False,'new_cold_build_executed':False}
    save(args.output/'preservation-report.json',result)
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':
    try:
        main()
    except BaseException:
        print(json.dumps({'status':'FAIL_COMPLETE_NATIVE252_ORIGINALS_CUSTODY',
                          'traceback':traceback.format_exc(),'Torch_or_native_rerun':False}),flush=True)
        raise

