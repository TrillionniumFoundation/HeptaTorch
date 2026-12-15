#!/usr/bin/env python3
"""One complete migration case, or its full original pure replay, with disk rows.

This explicit local diagnostic does not replace formal same-run cold admission.
No Torch is imported and no numerical comparison is substituted.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import resource
import shutil
import stat
import sys
import traceback

IMAGE='061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'
REFERENCE='27aef9bc42178addbe119b38e7a94d987f926c1f7061b714c1265b52c3a4ddce'
CHANGED={'state_binding.py':'bf3dd06b92950f10c7bdc4045489c6edc814b2f72e84b09e77cb46ae88df8e10',
'state_lifecycle.py':'d0d1305ce4d6864833f3ce841792ebeeb2c2aa7cad2d6f4d08ad26b7eb819ff4',
'schedule_native.py':'53bd1df070149fa1258d1525b11a25252ad078515a852df425fba8b5ad3c7498'}
STREAM={'stream_rows.py':'2e2348ee045a60e57fe5f88be1a36fde0e612d84ceb95dd878241b946d6d083e',
'stream_inputs.py':'c2f734bd07d9d4f7eb0b55cab2e40500f9ce87fcd3ad4ee1208e5cb30a1d0b95',
'stream_capture.py':'7f32fdab117982808908063b4a2958769977b4db344bc5c1eee0c1158edba30f'}

def need(ok,message):
    if not ok:raise AssertionError(message)

def identity(path):
    path=Path(path).absolute();a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary complete immutable diagnostic input')
    fields=lambda x:[x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns]
    h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(a.st_size).encode()+b'\0');size=0
    with path.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b);g.update(b);size+=len(b)
    need(fields(a)==fields(path.lstat()) and size==a.st_size,'whole input bytes and metadata unchanged')
    return dict(bytes=size,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest(),metadata=fields(a))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase',choices=('native','pure'),required=True);p.add_argument('--index',type=int,required=True)
    for name in ('package','binary','reference','directory','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'original diagnostic flags')
    need(1<=a.index<=5,'one original whole schedule')
    package=a.package.resolve(strict=True);here=Path(__file__).resolve().parent
    binary=a.binary.resolve(strict=True);reference=a.reference.resolve(strict=True)
    image=identity(binary);original=identity(reference)
    need(image['bytes']==7864320 and image['sha256']==IMAGE,'complete exact existing diagnostic image')
    need(original['bytes']==3401363 and original['sha256']==REFERENCE,'whole original actual official five')
    for name,pin in CHANGED.items():need(identity(package/name)['sha256']==pin,'frozen migration body '+name)
    for name,pin in STREAM.items():need(identity(here/name)['sha256']==pin,'frozen full-stream body '+name)
    before=(package/'replay_record.py').read_text()
    after=(here/'stream_replay_record.py').read_text()
    old='from record_io import census\n';new='from stream_inputs import census\n'
    need(before.count(old)==1 and after==before.replace(old,new,1) and after.replace(new,old,1)==before,
         'only census full-byte I/O changes in original complete replay; every predicate unchanged')
    directory=a.directory.absolute();output=a.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists() and not output.is_symlink(),'new independent output')
    need(not output.is_relative_to(package) and not output.is_relative_to(directory),'separate full replay journal and records')
    need(directory.parent.resolve(strict=True)==directory.parent,'canonical record parent')
    if a.phase=='native':
        need(not directory.exists() and not directory.is_symlink(),'new native record directory only')
        need(shutil.disk_usage(directory.parent).free>=2*(1<<30),'two GiB free for complete bounded diagnostic; no truncated fallback')
    else:need(directory.resolve(strict=True)==directory and directory.is_dir(),'complete original record directory')
    frozen={}
    for path in sorted(package.rglob('*')):
        s=path.lstat();need(stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode),'no aliases in source package')
        if stat.S_ISREG(s.st_mode):frozen[str(path)]=identity(path)
    for path in [here/name for name in STREAM]+[Path(__file__).resolve(),here/'stream_replay_record.py',binary,reference]:
        frozen[str(path)]=identity(path)
        if path.suffix=='.py':ast.parse(path.read_bytes(),filename=str(path))
    output.mkdir()
    sys.path.insert(0,str(package));sys.path.insert(0,str(here))
    from common import plan,write
    from schedule_native import run
    from stream_capture import framework
    from stream_inputs import StreamInputs
    from stream_replay_record import ReplaySession,compare_capture
    observed=json.loads(reference.read_bytes())
    need(observed['status']=='OBSERVED' and observed['cases']==5 and observed['steps']==288,'all actual original official records')
    need([len(x['steps'])for x in observed['rows']]==[64,64,64,64,32],'complete original schedule lengths')
    recipes=plan()['independent_groups']['original_schedule5']['schedules']
    recipe,expected=recipes[a.index-1],observed['rows'][a.index-1]
    inputs=StreamInputs([directory/'observations.json'])
    context=framework(output/'journals')
    report=dict(schema='heptatorch.public-state-migration.bounded-single-diagnostic.v1',
        status='RUNNING',phase=a.phase,index=a.index,actual_original_argv=list(sys.orig_argv),
        actual_native=image,actual_original_reference=original,frozen_inputs=frozen,
        qualification=False,new_cold_executed=False,Torch_executed=False,native_executed=a.phase=='native',
        original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,
        official_numeric_comparison='PENDING_ORIGINAL_TORCH_ISCLOSE',
        full_old_state_alias_Saved_lifetime=True,complete_structural_storage='one full compressed row per frame, exact original JSON output')
    record=None
    try:
        replay=ReplaySession(directory,inputs)if a.phase=='pure'else None
        row,record=run(context,binary if replay is None else None,directory,a.index,recipe,expected,replay_session=replay)
        need(row['status']=='PASS_PUBLIC_STATE_MIGRATION_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC','entire original migration recipe')
        need(len(row['steps'])==recipe['steps'] and record.session.poll()==0,'complete whole schedule and actual EOF')
        need(row['reclamation']['complete_eight_tables_reclaimed']is True,'all eight tables reclaimed')
        report.update(case=row['case'],steps=len(row['steps']),frames=row['frames'],full_Owner_captures=row['full_owner_captures'],
            rollback_bytes=row['rollback_bytes'],actual_original_pid=record.session.pid,final_eight_tables_reclaimed=True,
            case_report=identity(directory/'case-report.json'),journal=identity(record.structural.path))
        if replay is not None:
            report['pure']=compare_capture(record,replay,row)
            need(inputs.recheck()==[],'all complete original case input bytes and identities retained')
        report['status']='PASS_BOUNDED_COMPLETE_MIGRATION_'+a.phase.upper()+'_ONE_ORIGINAL_SCHEDULE'
    except BaseException as error:
        report.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        traceback.print_exc(file=sys.stderr)
    finally:
        if record is not None:record.structural.finish()
        changed=[]
        for path,pin in frozen.items():
            try:
                if identity(path)!=pin:changed.append(dict(path=path,error='full source identity changed'))
            except BaseException as error:changed.append(dict(path=path,error=repr(error)))
        report['changed_inputs']=changed
        if changed:report['status']='FAIL'
        report['max_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report['complete_read_inputs']=inputs.records
        body=write(output/'report.json',report)
        print(json.dumps({k:report.get(k)for k in ('status','phase','index','steps','frames','full_Owner_captures','rollback_bytes','max_rss_kib')},sort_keys=True),flush=True)
    return 1 if report['status']=='FAIL'else 0
if __name__=='__main__':raise SystemExit(main())
