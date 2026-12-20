#!/usr/bin/env python3
"""Restore the exact original Half2 candidate in a new root and run all original custody gates."""
import argparse,hashlib,importlib.util,json,os,shutil,stat,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=Path('/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1')
DONOR=Path('/var/tmp/HeptaTorch-original-live32-complete-oracle-assembly-v1/actual-v1/candidate')
OUTPUT=Path('/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/actual-v1')
SOURCE=Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first/runtime.hepta')
DIAG=Path('/var/tmp/HeptaTorch-typedrelu776-half2-custody-diagnosis-H-v1/report.json')
LOCATOR='build/original35-half-grad-factory-reference2.json'
def need(v,m):
    if not v:raise ValueError('explicit Half2 current custody: '+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
    with p.open('xb')as f:f.write(enc(v))
def identity(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and p.resolve(strict=True)==p,'ordinary independent input '+str(p))
    return [s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def digest(p):
    h=hashlib.sha256();size=0
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
    return dict(bytes=size,sha256=h.hexdigest())
def bound(p,expected):
    before=identity(p);raw=p.read_bytes()
    need(pin(raw)==expected and identity(p)==before,'complete immutable source '+str(p))
    return raw
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),'original isolated CPython3.12.16')
    os.umask(0o022);OUTPUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
    records=[];inputs=None;report=dict(schema='heptatorch.typedrelu776.half2.new-physical-custody.v1',status='RUNNING',
        original_candidate=str(OLD/'candidate'),new_candidate=str(OUTPUT/'candidate'),controlled_donor=str(DONOR),
        original_candidate_modified=False,donor_modified=False,old_physical_identity_reused=False,
        Torch_executed=False,native_executed=False,reference_resampled=False,original_reference_count=2)
    try:
        source_checker=load(HERE/'source_check.py','half2_current_complete_source_checker')
        report['binding_source_gate']=source_checker.verify()
        prior=bound(OLD/'report.json',dict(bytes=1370,sha256='8df1b7decfeb80dafcb85533e20b5862d73aea601dcf6d119467ba603e6aecf0'))
        need(prior==(HERE/'original-preparation-report.json').read_bytes(),'complete unchanged original preparation record')
        original_index=bound(OLD/'copy-index.json',dict(bytes=11104452,sha256='cea5b606f750a6a5d57dc23ec41ee73ec148d92ff9a22c9c1f53cfa168ad5c96'))
        index=json.loads(original_index);need(len(index['records'])==18842 and len(index['new_package'])==24,'entire original18842+24 population')
        need(sum(r['bytes']for r in index['records'])==1750264671,'whole original copied extent')
        diagnosis=bound(DIAG,dict(bytes=190208,sha256='bd70ed0a02cc250bf86747336a4f8fe1ed7b6ab6c27493e2691b6ddc75b5111c'))
        diag=json.loads(diagnosis);need(diag['original_index']==pin(original_index)and diag['original_rows']==18866 and
            diag['missing_member_count']==161 and diag['all_missing_donors_exact']is True and diag['bad_metadata']==[],
            'actual complete missing census and full original/donor byte comparison')
        missing={r['original']['path']:r for r in diag['missing']};need(len(missing)==161,'unique original missing roles')
        locator=bound(OLD/'candidate'/LOCATOR,dict(bytes=964,sha256='097b5735d0e767a13eac3212756317921f59cfc2030456b42cb94e1f2b90a808'))
        need(locator==(HERE/'original-locator.json').read_bytes(),'entire original reference locator unchanged')
        rows=index['records']+index['new_package']+[dict(path=LOCATOR,**pin(locator),mode=0o600)]
        names=[r['path']for r in rows];need(len(names)==len(set(names))==18867,'entire original population plus its one actual locator')
        expected_present=set(names)-set(missing)
        actual_present=set()
        for root,dirs,files in os.walk(OLD/'candidate',followlinks=False):
            for n in dirs:need(not(Path(root)/n).is_symlink(),'no original directory alias')
            for n in files:
                p=Path(root)/n;need(not p.is_symlink(),'no original file alias');actual_present.add(p.relative_to(OLD/'candidate').as_posix())
        need(actual_present==expected_present,'no additional missing or unlisted original candidate file')
        candidate=OUTPUT/'candidate';candidate.mkdir()
        for row in rows:
            rel=Path(row['path']);need(not rel.is_absolute()and'..'not in rel.parts,'exact safe original relative role')
            old=OLD/'candidate'/rel;source=old
            if row['path']in missing:
                need(not os.path.lexists(old),'keep original missing member absent')
                detail=missing[row['path']]
                need(detail['original']==row and detail['new_donor_path']==str(DONOR/rel),'one exact original index row and controlled donor role')
                source=DONOR/rel;need(identity(source)==detail['donor_physical'],'same actual complete read donor identity')
            before=identity(source)
            expected={k:row[k]for k in('bytes','sha256')}
            need(digest(source)==expected and before[3]==row['mode'],'entire original indexed member and exact mode '+row['path'])
            target=candidate/rel;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source,target,follow_symlinks=False)
            after=identity(target)
            need(digest(target)==expected and after[3]==row['mode']and after[6]==1 and identity(source)==before,
                 'complete independent copy with source unchanged '+row['path'])
            need(after[:2]!=before[:2],'independent target inode')
            records.append(dict(original_index_row=row,source_path=str(source),source_kind='actual_exact_donor'if row['path']in missing else'original_still_present',
                source_physical=before,target_path=str(target),target_physical=after,bytes=row['bytes'],sha256=row['sha256'],mode=row['mode']))
        need(len(records)==18867 and sum(r['source_kind']=='actual_exact_donor'for r in records)==161,'all original members and exact missing donor population')
        need({p.relative_to(candidate).as_posix()for p in candidate.rglob('*')if p.is_file()}==set(names),'complete new exact physical population')
        original_gate=bound(OLD/'source-check.json',dict(bytes=1631,sha256='341e27e2d5a5c01c4bb4aa7298dc2bdb9f58d21fc48f449620cdd6a4302beec2'))
        original_process=(HERE/'basis-process.py').read_bytes()
        need(pin(original_process)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process-tree supervisor')
        process=types.ModuleType('half2_original_process_supervisor');process.__file__=str(HERE/'basis-process.py')
        exec(compile(original_process,process.__file__,'exec',dont_inherit=True,optimize=0),process.__dict__)
        execution=OUTPUT/'original-source-execution';execution.mkdir()
        argv=[sys.executable,'-I','-S','-B',str(candidate/'tests/original35_half_grad_factory_control/check_source.py'),
            '--actual-source',str(SOURCE),'--output',str(OUTPUT/'original-source-check.json')]
        receipt=process.execute(argv,execution,1200,cwd=candidate,mirror_stderr=False);save(execution/'process.json',receipt)
        report['original_source_receipt']=receipt
        need(receipt['started']is True and receipt['exit_code']==0 and receipt['stdout_EOF']is receipt['stderr_EOF']is True and
             receipt['stderr_bytes']==0 and not any(receipt.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','terminated_process_groups')),
             'entire original1200 source process and complete clean streams')
        current_gate=(OUTPUT/'original-source-check.json').read_bytes();need(current_gate==original_gate,'entire actual original Half2 source report byte-for-byte')
        need((candidate/'tests/pinned_reference_custody.py').read_bytes()==(HERE/'basis-custody.py').read_bytes(),'original custody whole source remains unchanged')
        sys.path.insert(0,str(candidate/'tests'))
        from numeric_predicates.run import Inputs
        inputs=Inputs()
        for p in HERE.rglob('*'):
            if p.is_file():inputs.bind(p)
        reader=load(HERE/'reader.py','typedrelu776_half2_original_reader_new_physical_sources')
        reference=reader.read_locator(candidate,inputs)
        need(reference['report_sha256']=='72825d76e463ad259177e7e556e407a82878e8180fd58f589bc00c82f3e21523'and
             reference['locator']['process_sha256']=='777cada7163bd13341dc5f6dfe983a650226db25b67e56b51b6acaed3d2fea42',
             'same actual original Half2 mathematics and process unchanged')
        need(reference['custody']['original_eleven_checks_recomputed_from_raw_inputs']is True and
             reference['custody']['installed_wheel_members_verified']==12567 and
             reference['custody']['actual_mapped_torch_cpu_code_verified']is True and
             reference['original_report_and_all_physical_custody_records_unchanged']is True,
             'all original eleven predicates,12567 members, actual historic maps and both physical records')
        for row in records:
            source=Path(row['source_path']);target=Path(row['target_path']);expected={k:row[k]for k in('bytes','sha256')}
            need(identity(source)==row['source_physical']and digest(source)==expected and identity(target)==row['target_physical']and digest(target)==expected,
                 'all complete original/donor/target bytes and physical identities survived full custody')
            if row['source_kind']=='actual_exact_donor':need(not os.path.lexists(OLD/'candidate'/row['original_index_row']['path']),'old missing state still preserved')
        inputs.recheck()
        admission={k:v for k,v in reference.items()if k!='blob'}
        admission.update(schema='heptatorch.typedrelu776.half2.complete-current-reference-admission.v1',status='PASS_ORIGINAL_REFERENCE_AND_FULL_CURRENT_CUSTODY_ONLY',
            inputs=inputs.records,all_inputs_unchanged=True,source_report=pin(current_gate),source_binding=report['binding_source_gate'],
            original_index=pin(original_index),missing_diagnosis=pin(diagnosis),reference_resampled=False,Torch_executed=False,native_executed=False)
        save(OUTPUT/'reference-admission.json',admission)
        report.update(status='PASS_COMPLETE_ORIGINAL_HALF2_REFERENCE_CURRENT_PHYSICAL_RESTORATION',
            original_population=18867,restored_from_exact_donor=161,whole_new_candidate_bytes=sum(r['bytes']for r in records),
            original_source_report=pin(original_gate),current_source_report=pin(current_gate),
            full_current_reference_admission=digest(OUTPUT/'reference-admission.json'),
            fixed_reference_sha256=reference['report_sha256'],original_eleven_predicates=True,immutable_wheel_members=12567,
            original_reference_physical_maps_retained=True,all_complete_original_donor_target_bytes_rechecked=True,all_current_inputs_unchanged=True)
    except BaseException:report.update(status='FAIL',error=traceback.format_exc())
    finally:
        save(OUTPUT/'copy-index.json',dict(schema='heptatorch.typedrelu776.half2.explicit-current-physical-copy.v1',records=records))
        report.update(copy_index=digest(OUTPUT/'copy-index.json'),elapsed_seconds=time.monotonic()-started)
        if inputs is not None and report['status']=='FAIL':save(OUTPUT/'failed-admission-inputs.json',inputs.records)
        save(OUTPUT/'report.json',report)
        print(json.dumps({k:report.get(k)for k in('status','original_population','restored_from_exact_donor','immutable_wheel_members','full_current_reference_admission','error')},sort_keys=True),flush=True)
    return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
