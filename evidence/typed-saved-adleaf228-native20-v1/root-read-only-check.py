#!/usr/bin/env python3
"""Restore immutable native20 records and run the unchanged pure reader. Never run HIA or Torch."""
import argparse,ast,base64,hashlib,io,json,lzma,subprocess,sys,tarfile
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def body(row):
    raw=base64.b64decode(row['content'],validate=True)if row['encoding']=='base64'else row['content'].encode()
    got=pin(raw)
    for name in ('bytes','sha256','git_blob_sha1'):
        if name in row:need(got[name]==row[name],('complete original carrier',name))
    return raw
def source(row):
    raw=row['text'].encode();got=pin(raw)
    need(all(got[k]==row[k]for k in got),'complete original source')
    return raw
def safe_write(root,name,raw,mode=0o644):
    p=Path(name)
    need(not p.is_absolute()and '..'not in p.parts and str(p)==name,'ordinary source/member path')
    q=root/p;q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb')as f:f.write(raw)
    q.chmod(mode);return q
def restore(capsule,out):
    original={name:body(row)for name,row in capsule['files'].items()}
    manifest=json.loads(original['complete-manifest.json'])
    expected=manifest['members'];got={};raws={}
    with tarfile.open(fileobj=io.BytesIO(lzma.decompress(original['complete.tar.xz'])),mode='r:')as tf:
        for m in tf.getmembers():
            need(m.isfile()and m.name in expected and m.name not in got,'complete regular original archive namespace')
            raw=tf.extractfile(m).read();want=expected[m.name]
            ident=pin(raw)
            need(all(ident[k]==want[k]for k in ident)and m.mode==want['mode'],'whole original member bytes and mode')
            got[m.name]=dict(**ident,mode=m.mode)
            if out is not None:safe_write(out,m.name,raw,m.mode)
            if m.name.endswith('.py')or m.name.endswith('.json')or m.name.startswith('process/'):raws[m.name]=raw
    need(set(got)==set(expected)and len(got)==manifest['files']
         and sum(v['bytes']for v in got.values())==manifest['bytes'],'complete original manifest denominator')
    for name,raw in original.items():
        if name in got:need(pin(raw)=={k:got[name][k]for k in pin(raw)},'enclosed original report matches archive')
    receipt=json.loads(original['process/runner.json'])
    need(receipt==manifest['original_process'],'original whole process receipt is unchanged')
    for stream in ('stdout','stderr'):
        raw=original['process/runner.'+stream]
        need(receipt[stream+'_bytes']==len(raw)and receipt[stream+'_sha256']==pin(raw)['sha256'],'complete original child stream')
    return original,raws,dict(archive=pin(original['complete.tar.xz']),manifest=pin(original['complete-manifest.json']),
                             files=len(got),bytes=sum(v['bytes']for v in got.values()),members=got,
                             original_process=receipt)
def main():
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=a.bundle.read_bytes();b=json.loads(raw);out=a.output.resolve();need(not out.exists(),'new root review directory');out.mkdir(parents=True)
    native=json.loads(b['native_review']);pure=json.loads(b['pure_review']);cap=json.loads(b['actual_capsule'])
    sdk=json.loads(b['original_sdk']);cold=json.loads(b['cold_report'])
    nfiles=native['files'];pfiles=pure['files']
    source_pins={}
    for category,rows in (('native',nfiles),('pure',pfiles)):
        for name,row in rows.items():
            data=source(row);source_pins[category+'/'+name]=pin(data)
            if name.endswith('.py'):ast.parse(data,filename=category+'/'+name)
    need(len(nfiles)==24 and len(pfiles)==3,'complete24+3 actual source corpus')
    original,raws,transport=restore(cap,out/'original')
    need(transport['files']==823 and transport['bytes']==28022605,'whole native20 archive')
    for name,row in nfiles.items():
        rawsource=source(row)
        need(raws['execution-source/'+name]==rawsource and raws['native/source/'+name]==rawsource,
             ('both original source copies equal proposed full body',name))
    report=json.loads(original['native/report.json']);preflight=json.loads(raws['native/preflight.json'])
    need(report['status']=='PASS_NATIVE_ADLEAF_OWNER_ONLY'and report['complete_plan_run']is True
         and report['completed_cases']==report['original_plan_cases']==20 and report['errors']==[]
         and report['build']==preflight['build'],'complete original successful report and before binding')
    need(report['build']['historical_cold_report']==cold,'entire original cold report equals frozen actual native input')
    artifacts=report['build']['artifacts'];binding=cold['full_native_binding']['all123_artifacts']
    need(len(artifacts)==125 and len(binding['artifacts'])==123,'all original artifacts plus manifest and build report')
    for name,row in binding['artifacts'].items():
        need(artifacts[name]['bytes']==row['bytes']and artifacts[name]['sha256']==row['sha256'],
             ('actual native input equals its own cold artifact',name))
    need(artifacts['heptatorch']['bytes']==8232960
         and artifacts['heptatorch']['sha256']=='3fde3373607de32281bdcd3ec391b57c797ae2aa5b00398a465731c9d9b79732'
         and artifacts['heptatorch']['mode']==0o500,'actual original ELF and execution mode')
    need(sdk['nativeFirst']['session_id']==43720 and sdk['nativeFinal']['exit_code']==0
         and sdk['pureFinal']['exit_code']==0,'original native/pure terminal SDKs retained')
    native_final=json.loads(sdk['nativeFinal']['output'])
    need(native_final['process']==transport['original_process']
         and native_final['manifest']==pin(original['complete-manifest.json'])
         and {k:native_final['archive'][k]for k in pin(original['complete.tar.xz'])}==pin(original['complete.tar.xz']),
         'original final SDK binds the entire original process/archive')
    need(transport['original_process']['exit_code']==0 and transport['original_process']['started']is True
         and transport['original_process']['stdout_EOF']is True and transport['original_process']['stderr_EOF']is True
         and transport['original_process']['forced_cleanup']is False
         and transport['original_process']['cleanup_errors']==[]
         and transport['original_process']['running_descendants_after_cleanup']==[]
         and transport['original_process']['timeout_seconds']==2400,'original complete clean supervision')
    failures=[]
    for label,key in (('gradient-acquisition','first_failure'),('lowrank-fill-interface','second_failure')):
        f=json.loads(b[key]);fo,fr,ft=restore(f,None);oldreport=json.loads(fo['native/report.json'])
        need(oldreport['status']=='FAILED'and oldreport['completed_cases']==0
             and oldreport['build']['historical_cold_report']==cold
             and oldreport['build']['artifacts']['heptatorch']['sha256']==artifacts['heptatorch']['sha256'],
             'original failed harness used the same actual product/cold')
        failures.append(dict(label=label,transport=ft,original_errors=oldreport['errors']))
    manifest=json.loads(nfiles['source-manifest.json']['text'])
    need(set(manifest['files'])==set(nfiles)-{'source-manifest.json'},'complete actual source manifest names')
    for name,row in manifest['files'].items():
        need(row['bytes']==nfiles[name]['bytes']and row['sha256']==nfiles[name]['sha256'],'complete actual source manifest pins')
    grad=json.loads(nfiles['gradient-publication-observer-inverse.json']['text'])
    fill=json.loads(nfiles['lowrank-fill-interface-inverse.json']['text'])
    inverse_checks={}
    for name,d in (('gradient-observer',grad),('lowrank-fill',fill)):
        changed=d['before']
        for e in d['edits']:
            count=e.get('count',changed.count(e['before']))
            need(changed.count(e['before'])==count and count>0,'all exact forward occurrences')
            changed=changed.replace(e['before'],e['after'])
        need(changed==d['after'],'whole observer/driver forward')
        restored=changed
        for e in reversed(d['edits']):restored=restored.replace(e['after'],e['before'])
        need(restored==d['before'],'whole observer/driver inverse')
        inverse_checks[name]=dict(before=pin(d['before'].encode()),after=pin(d['after'].encode()))
    need(grad['after']==fill['before'] and fill['after']==nfiles['native/adleaf_core.py']['text'],'whole two-failure correction chain')
    for name,row in pfiles.items():safe_write(out/'pure-source',name,source(row))
    command=[sys.executable,'-I','-S','-B',str(out/'pure-source/replay.py'),
             '--native',str(out/'original/native'),'--output',str(out/'pure-result')]
    done=subprocess.run(command,capture_output=True,timeout=900,check=False)
    safe_write(out,'pure-process/stdout',done.stdout);safe_write(out,'pure-process/stderr',done.stderr)
    process=dict(argv=command,exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr))
    safe_write(out,'pure-process/receipt.json',(json.dumps(process,sort_keys=True,indent=2)+'\n').encode())
    need(done.returncode==0,('unchanged pure reader',done.returncode,done.stderr.decode(errors='replace')))
    actual_raw=(out/'pure-result/report.json').read_bytes();actual=json.loads(actual_raw)
    old_raw=pure['original_result_text'].encode();old=json.loads(old_raw)
    need(len(old_raw)==pure['original_result_identity']['bytes']
         and pin(old_raw)['sha256']==pure['original_result_identity']['sha256'],'whole original pure report')
    need({k:v for k,v in actual.items()if k!='complete_inputs'}=={k:v for k,v in old.items()if k!='complete_inputs'},
         'entire logical pure result unchanged; new physical file observations remain separate')
    need(json.loads(done.stdout)['counts']==actual['counts']and actual['status']=='PASS_FULL_NATIVE_RECORD_REPLAY_ONLY','actual pure result matches stdout')
    result=dict(schema='heptatorch.root-adleaf228-native20-complete-read-only-review.v1',
                status='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_UNCHANGED_PURE_REPLAY',
                bundle=pin(raw),source_files=source_pins,transport=transport,full_original_failures=failures,
                own_cold_report=pin(b['cold_report'].encode()),all123_native_artifact_identities_bound=True,
                whole_failure_correction_inverses=inverse_checks,actual_pure_process=process,
                actual_pure_report=pin(actual_raw),original_pure_report=pin(old_raw),counts=actual['counts'],
                logical_result_whole_equal=True,restored_physical_metadata_not_attributed_to_original=True,
                native_executed=False,Torch_executed=False,official_reference=None,native_reference_comparison=None,
                current_main_228_integration='OPEN',full_pytorch_rewrite_complete=False)
    safe_write(out,'root-report.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(status=result['status'],files=transport['files'],bytes=transport['bytes'],
                         failure_archives=[dict(label=x['label'],files=x['transport']['files'])for x in failures],
                         source_files=len(source_pins),counts=actual['counts']),sort_keys=True))
if __name__=='__main__':main()
