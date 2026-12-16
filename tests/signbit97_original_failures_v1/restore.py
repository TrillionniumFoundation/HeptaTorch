#!/usr/bin/env python3
"""Restore complete historical failure files and validate their original process joins."""
import argparse,base64,gzip,hashlib,json,stat
from pathlib import Path,PurePosixPath
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('index','bundle','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();iraw=args.index.read_bytes();traw=args.bundle.read_bytes();index=json.loads(iraw)
    need(index['status']=='PRESERVED_SIX_ORIGINAL_FAILURES_ZERO_NATIVE_FRAMES' and index['old_attempts_reclassified'] is False,
        'exact unchanged failure index')
    need(identity(traw)==index['transport'] and traw.endswith(b'\n'),'whole transport identity')
    packed=base64.b64decode(traw[:-1],validate=True);need(base64.b64encode(packed)+b'\n'==traw,'canonical transport')
    decoded=gzip.decompress(packed);need(identity(decoded)==index['decoded'],'whole original envelope identity')
    bundle=json.loads(decoded);need(bundle['schema']=='heptatorch.signbit97.original-six-attempts.complete-primary-files.v2','fixed lossless CAS schema')
    need(bundle['attempts']==index['attempts'] and bundle['originals']==index['originals'],'full original census equality')
    objects={}
    for key,record in bundle['objects'].items():
        need(record['encoding'] in ('utf-8','base64'),'explicit original file encoding')
        raw=record['content'].encode('utf-8') if record['encoding']=='utf-8' else base64.b64decode(record['content'],validate=True)
        need(identity(raw)=={k:record[k] for k in ('bytes','sha256')} and key==record['sha256'],'whole deduplicated original bytes')
        objects[key]=raw
    need(len(objects)==index['unique_objects']==45 and sum(map(len,objects.values()))==index['unique_object_bytes'],'entire unique object census')
    rows=bundle['originals'];need(len(rows)==index['original_files']==74 and sum(row['original']['bytes'] for row in rows)==index['original_bytes'],
        'all complete original files and logical bytes')
    need(set(objects)=={r['object'] for r in rows} and len({r['path'] for r in rows})==len(rows),'all objects used and original paths unique')
    actual={(r['version'],r['variant']) for r in rows};expected={(v,p) for v in (1,2,4) for p in ('original-opcodes','u64max-successor')}
    need(actual==expected and len(index['attempts'])==6,'all six actual attempts; source-only version3 excluded')
    attempts=[];restored=[];args.output.mkdir(parents=True,exist_ok=False)
    for attempt in index['attempts']:
        version,variant=attempt['version'],attempt['variant'];selection=[r for r in rows if (r['version'],r['variant'])==(version,variant)]
        files={r['relative']:objects[r['object']] for r in selection};need(len(files)==len(selection),'unique names within each original attempt')
        native=json.loads(files['native/report.json']);suite=json.loads(files['report.json'])
        need(native['status']==suite['status']=='FAIL' and native['frames']==native['checks']==0
            and native.get('error')==attempt['native_error'] and attempt['actual_native_frames']==0,'all original failures retained')
        processes=[]
        for folder in ('processes/native','native/reference-execution'):
            if folder+'/process.json' not in files:continue
            process=json.loads(files[folder+'/process.json'])
            need(process==json.loads(files[folder+'/runner.json']) and process['started']
                and process['exit_code'] in (0,1) and process['stdout_EOF'] and process['stderr_EOF']
                and not process['forced_cleanup'] and not process.get('timed_out') and not process.get('error')
                and not process.get('execution_error') and not process['cleanup_errors']
                and not process['terminated_process_groups'] and not process['running_descendants_after_cleanup'],
                'complete original terminal child and cleanup state')
            for stream in ('stdout','stderr'):
                need(identity(files[folder+'/runner.'+stream])==dict(bytes=process[stream+'_bytes'],sha256=process[stream+'_sha256']),
                    'full original '+stream+' bytes match the actual receipt')
            need(files[folder+'/runner.stderr']==b'','empty original stderr')
            if folder=='processes/native':
                need(process['exit_code']==1 and suite['stages']==[dict(stage='native',receipt=process)],'whole suite/native process join')
                request=json.loads(files[folder+'/request.json']);need(request['argv']==process['argv'] and request['timeout_seconds']==process['timeout_seconds'],'actual request and receipt join')
            else:
                intent=json.loads(files[folder+'/reference-intent.json'])
                need(intent['argv']==process['argv'] and intent['timeout_seconds']==process['timeout_seconds'],'actual reference intent join')
                for role,name in (('python','supervisor-python.bin'),('script','supervisor-script.py')):
                    record=intent['supervisor'][role];need(identity(files[folder+'/'+name])=={k:record[k] for k in ('bytes','sha256')},'whole actual reference supervisor entity')
            processes.append(dict(folder=folder,exit_code=process['exit_code'],stdout_bytes=process['stdout_bytes'],stderr_bytes=process['stderr_bytes']))
        need(processes and processes[0]['folder']=='processes/native','actual failed native wrapper process retained')
        for row in selection:
            relative=PurePosixPath(row['relative']);need(not relative.is_absolute() and relative.parts and '..' not in relative.parts
                and str(relative)==row['relative'] and '\\' not in row['relative'],'normalized safe original relative path')
            raw=objects[row['object']];need(identity(raw)==row['original'],'whole original file member identity')
            path=args.output/('v'+str(version))/variant/Path(*relative.parts);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as stream:stream.write(raw)
            path.chmod(row['mode']);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==row['mode'],'literal restored original bytes and mode')
            restored.append(dict(version=version,variant=variant,relative=row['relative'],**row['original']))
        attempts.append(dict(version=version,variant=variant,actual_native_frames=0,native_error=attempt['native_error'],processes=processes))
    need(args.index.read_bytes()==iraw and args.bundle.read_bytes()==traw,'whole restore inputs unchanged')
    result=dict(status='PASS_ALL74_ORIGINAL_FAILURE_FILES_AND_ACTUAL_PROCESS_JOINS',original_files=len(restored),
        original_bytes=index['original_bytes'],unique_objects=len(objects),index=identity(iraw),bundle=identity(traw),
        all_originals=restored,attempts=attempts,old_attempts_reclassified=False,numerical_qualification=False,
        raw_Owner_archive_claimed=False,full_pytorch_rewrite_complete=False)
    (args.output/'restore-verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','original_files','original_bytes','unique_objects')}))
if __name__=='__main__':main()
