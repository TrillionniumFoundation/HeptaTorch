"""Capture every physical v5 failure and v6 native/pure original without reexecution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
FIXED=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
V5=Path('/data/heptatorch-half47-lowrank8-common2662-v5')
V6=Path('/data/heptatorch-half47-lowrank8-common2662-v6-recovery-v1')
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    raw=(FIXED/'common.py').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
        raise AssertionError('whole original common')
    spec=importlib.util.spec_from_file_location('lowrank_capture_complete_common',FIXED/'common.py')
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    need=c.need
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(status='RUNNING',native_reexecuted=False,Torch_executed=False,
        original47_qualified=False,original239_qualified=False,processes=[],
        outer_h_terminal_independently_joined_here=False)
    try:
        need(sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,'real isolated capture controller')
        inputs=c.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(c.source_manifest(FIXED,FIXED_MANIFEST))
        inputs.update(c.source_manifest(V5/'source','c39cfe977187023e7d318bbb83797c6672019edd29cc2a2d34c9a5510d2672e7'))
        inputs.update(c.source_manifest(V6/'source','9f76135157b8ff7875a946fd7f492da48ef9d42c6862d7de9d1a601035439be8'))
        original_groups={}
        originals={}
        for label,root in (('environment',V5),('observation',V6),('producer',FIXED)):
            files=c.physical_files(root)
            original_groups[label]=dict(root=str(root),files=len(files),names=sorted(files))
            for path in files.values():originals[str(path)]=c.identity(path)
        prior=json.loads(c.read(V5/'execution-v1/failure-report.json'))
        need(prior['status']=='FAIL_PRESERVED_NATIVE8_SUPERVISION','entire old actual v5 failure preserved')
        current=json.loads(c.read(V6/'execution-v1/report.json'))
        need(current['status']=='PASS_NATIVE8_AND_COMPLETE_INDEPENDENT_OWNER_REPLAY'
             and current['original47_qualified'] is False and current['original239_qualified'] is False
             and current['actual_Torch_compared'] is False and len(current['processes'])==2,
             'complete v6 finite native and pure scope')
        for row in current['processes']:
            directory=V6/'execution-v1'/('process-'+row['name'][:-3])
            receipt=json.loads(c.read(directory/'runner.json'))
            intent=json.loads(c.read(directory/'request-intent.json'))
            need(receipt==row['receipt'] and c.complete_receipt(receipt,intent['argv']),
                 'both original actual native-controller and independent pure-controller terminals')
            for channel in ('stdout','stderr'):
                need(c.simple(c.identity(directory/('runner.'+channel)))==
                     dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                     'every complete original native/pure stdout and stderr')
        native=json.loads(c.read(V6/'execution-v1/native/report.json'))
        pure=json.loads(c.read(V6/'execution-v1/pure/report.json'))
        need(native['status']=='PASS_EIGHT_REAL_NATIVE_PROCESSES_COMPLETE_OWNER_AND_LIFETIME'
             and pure['status']=='PASS_ALL_EIGHT_FULL_NATIVE_OWNER_AND_RAW_FRAME_REPLAY'
             and native['native_cases']==len(native['cases'])==len(pure['cases'])==8
             and sum(row['frames'] for row in pure['cases'])==232
             and sum(row['complete_owner_captures'] for row in pure['cases'])==550
             and pure['process_attempts']==[],
             'all actual8/232frames/550complete captures and independent zero-process replay')
        process=c.module(FIXED/'basis-process.py','lowrank_capture_original_pidfd',
            dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        def execute(name,command,timeout):
            directory=out/'processes'/name;directory.mkdir(parents=True,exist_ok=False)
            intent=dict(argv=command,cwd=str(out))
            c.save(directory/'request-intent.json',intent)
            receipt=process.execute(command,directory,timeout,cwd=out,mirror_stderr=False)
            report['processes'].append(dict(name=name,intent=intent,receipt=receipt))
            need(c.complete_receipt(receipt,command) and json.loads(c.read(directory/'runner.json'))==receipt,
                 'whole actual archive or packet-only-restore process terminal')
            for channel in ('stdout','stderr'):
                need(c.simple(c.identity(directory/('runner.'+channel)))==
                     dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                     'both complete capture/restore actual streams')
        package=out/'package'
        execute('capture',[sys.executable,'-I','-S','-B',str(FIXED/'freeze.py'),
            '--environment',str(V5),'--observation',str(V6),'--output',str(package)],900)
        archive=json.loads(c.read(package/'archive.json'));files=json.loads(c.read(package/'files.json'))
        need(archive['file_count']==files['file_count']==len(originals)
             and archive['logical_bytes']==sum(row['bytes'] for row in originals.values())
             and {r['original_path'] for r in files['files']}==set(originals),
             'every selected physical original exactly once')
        for row in files['files']:
            need({k:row[k] for k in ('bytes','sha256','mode','identity','nlink')}==
                 {k:originals[row['original_path']][k] for k in ('bytes','sha256','mode','identity','nlink')},
                 'every original complete byte identity and mode')
        execute('packet-only-restore',[sys.executable,'-I','-S','-B',str(HERE/'packet_only.py'),
            '--package',str(package),'--manifest-sha256',c.identity(package/'archive.json')['sha256'],
            '--output',str(out/'restored')],900)
        restored=json.loads(c.read(out/'restored-restore-report.json'))
        audited=json.loads(c.read(out/'restored-no-original-access.json'))
        need(restored['files']==len(originals) and restored['logical_bytes']==archive['logical_bytes']
             and restored['original_absolute_paths_read'] is False and restored['qualification_replayed'] is False
             and audited['original_access_or_process_attempts']==[],
             'all full original bytes/modes restored with original trees inaccessible and no qualification replay')
        for row in files['files']:
            found=c.identity(out/'restored'/row['path'])
            need(c.simple(found)==c.simple(row) and found['mode']==row['mode'],
                 'every full restored file and original mode independently reread')
        c.unchanged(originals);c.unchanged(inputs)
        for label,group in original_groups.items():
            need(sorted(c.physical_files(group['root']))==group['names'],'all original physical populations unchanged')
        report.update(status='PASS_ALL_V5_FAILURE_AND_V6_NATIVE8_PURE_ORIGINALS_CAPTURED_AND_PACKET_RESTORED',
            complete_original_files=len(originals),complete_original_bytes=archive['logical_bytes'],
            all_original_inputs=originals,original_groups=original_groups,source_inputs=inputs,archive=archive,
            complete_packet_restore=c.identity(out/'restored-restore-report.json'),
            explicit_no_original_access_audit=c.identity(out/'restored-no-original-access.json'),
            prior_v5_remains_failed=True,current_v6_scope='native8/232frames/550completeOwner; no actualTorch join',
            original_physical_inputs_unchanged=True)
        c.save(out/'report.json',report)
        print(json.dumps({k:report[k] for k in ('status','complete_original_files','complete_original_bytes')}),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_COMPLETE_LOW_RANK_CAPTURE',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        c.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
