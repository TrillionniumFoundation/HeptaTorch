"""Preserve complete actual profile files and physical inputs without rewriting them."""
import argparse,hashlib,json,os,stat,sys,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
    if not ok:raise ValueError('complete E48 profile originals: '+message)
def physical(s):return {k:getattr(s,k) for k in FIELDS}
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def record(path,expected=None):
    path=Path(path);s=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)
         and s.st_nlink==1,'ordinary canonical complete original: '+str(path))
    digest=hashlib.sha256();size=0
    with path.open('rb') as f:
        need(physical(os.fstat(f.fileno()))==physical(s),'same opened original')
        while chunk:=f.read(1<<20):digest.update(chunk);size+=len(chunk)
        need(physical(os.fstat(f.fileno()))==physical(s),'same complete opened original')
    need(physical(path.lstat())==physical(s) and size==s.st_size,'entire unchanged original')
    row=dict(path=str(path),bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical_identity=physical(s))
    if expected is not None:
        need(size==expected['bytes'] and row['sha256']==expected['sha256'],'original full length and SHA256')
        if 'mode' in expected:need(row['mode']==expected['mode'],'original mode')
        old=expected.get('physical_identity',expected.get('physical'))
        if old is not None:need(row['physical_identity']==old,'original physical identity')
    return row
def parse(path,digest=None):
    row=record(path)
    need(digest is None or row['sha256']==digest,'entire explicit JSON digest')
    def pairs(items):
        value={}
        for k,v in items:
            need(k not in value,'unique original JSON keys');value[k]=v
        return value
    def bad(x):raise ValueError('non-finite original JSON: '+x)
    with path.open('rb') as f:value=json.load(f,object_pairs_hook=pairs,parse_constant=bad)
    need(record(path)==row,'entire parsed original unchanged')
    return value,row
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(path.read_bytes()==raw,'whole saved metadata')
def main():
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('execution-root','output'):ap.add_argument('--'+name,type=Path,required=True)
    for name in ('expected-report-sha256','expected-consumer-lock-sha256'):ap.add_argument('--'+name,required=True)
    a=ap.parse_args();root=a.execution_root.resolve(strict=True);out=a.output
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated asserted original archive process')
    need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_relative_to(root),'new independent complete archive root')
    lock,lock_record=parse(HERE/'inputs.json',a.expected_consumer_lock_sha256)
    need(set(lock['files'])=={'execute.py','preserve.py'},'entire original execution consumer')
    expected={str(HERE/'inputs.json'):lock_record}
    def add(path,row=None):
        path=Path(path);value=record(path,row)
        if str(path) in expected:need(expected[str(path)]==value,'one unchanged complete original identity')
        expected[str(path)]=value
    for name,row in lock['files'].items():add(HERE/name,row)
    report,report_record=parse(root/'report.json',a.expected_report_sha256);add(root/'report.json',report_record)
    accepted=report['status']=='PASS_ISOLATED_PAIR_E48_TWO_COLD_PROFILE_EXECUTION_ONLY'
    need(accepted or report['status']=='FAIL_ISOLATED_PAIR_E48_PROFILE_EXECUTION','explicit actual success or failure')
    if accepted:
        need(report['complete_inputs_before']==report['complete_inputs_after'],'complete original wrapper input equality')
        for path,row in report['complete_inputs_before'].items():add(path,row)
        current,current_record=parse(root/'original-profile/profile.json',report['original_profile']['sha256'])
        add(root/'original-profile/profile.json',report['original_profile'])
        for path,row in current['complete_physical_input_records'].items():add(path,row)
        admission,admission_record=parse(root/'original-profile/admission.json',report['original_admission']['sha256'])
        add(root/'original-profile/admission.json',report['original_admission'])
        need(admission['status']=='PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY'
             and admission['complete_original_pair']['compared_files']==96
             and admission['complete_original_pair']['actual_artifacts_compared_byte_for_byte'] is True
             and admission['complete_original_pair']['shared_artifact_inodes_rejected'] is True,
             'original complete actual pair verdict without changes')
        for field in ('inputs','complete_caller_inputs'):
            for path,row in admission[field].items():add(path,row)
        child=Path(admission['complete_source_reader_child']['directory'])
        for p in sorted(child.rglob('*')):
            need(not p.is_symlink(),'ordinary original source-child archive paths')
            if p.is_file():add(p)
        del admission,current
    plan_path=root/'execution-plan.json'
    if plan_path.is_file():
        plan,_=parse(plan_path)
        for path,row in plan['complete_inputs'].items():add(path,row)
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'ordinary entire execution output tree')
        if p.is_file():add(p)
    add(Path(sys.executable).resolve(strict=True))
    out.mkdir(mode=0o755,exist_ok=False);os.umask(0o022)
    archive=out/'complete-originals.zip';payloads={};rows=[]
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
        for path,row in sorted(expected.items()):
            payload='payload/'+row['sha256'];item=dict(row,payload=payload);rows.append(item)
            if payload in payloads:
                need(payloads[payload]['bytes']==row['bytes'],'one complete content-addressed payload');continue
            p=Path(path);before=p.lstat();need(physical(before)==row['physical_identity'],'original before archive')
            info=zipfile.ZipInfo(payload,date_time=(1980,1,1,0,0,0));info.create_system=3
            info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
            digest=hashlib.sha256();count=0
            with p.open('rb') as src,z.open(info,'w',force_zip64=True) as dst:
                need(physical(os.fstat(src.fileno()))==physical(before),'same archive source descriptor')
                while block:=src.read(1<<20):dst.write(block);digest.update(block);count+=len(block)
                need(physical(os.fstat(src.fileno()))==physical(before),'whole archive source descriptor')
            need(count==row['bytes'] and digest.hexdigest()==row['sha256']
                 and physical(p.lstat())==physical(before),'whole original archive stream')
            payloads[payload]=dict(bytes=count,sha256=digest.hexdigest())
        inventory=encoded(dict(schema='heptatorch.noalias3485.profile-complete-originals.v1',files=rows,
            original_execution_status=report['status'],numerical_qualification_transferred=False))
        info=zipfile.ZipInfo('complete-file-manifest.json',date_time=(1980,1,1,0,0,0));info.create_system=3
        info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,inventory)
    archive.chmod(0o644)
    with zipfile.ZipFile(archive) as z:
        need(set(z.namelist())==set(payloads)|{'complete-file-manifest.json'}
             and len(z.namelist())==len(payloads)+1,'exact complete archive population')
        need(z.read('complete-file-manifest.json')==inventory,'complete original identity manifest')
        for name,row in payloads.items():
            digest=hashlib.sha256();count=0
            with z.open(name) as f:
                while block:=f.read(1<<20):digest.update(block);count+=len(block)
            need(count==row['bytes'] and digest.hexdigest()==row['sha256'],'every full member SHA256, CRC and EOF')
    for path,row in expected.items():need(record(Path(path),row)==row,'all complete original inputs unchanged after archive')
    write(out/'complete-file-manifest.json',inventory)
    result=dict(schema='heptatorch.noalias3485.profile-complete-originals-verification.v1',
        status='PASS_COMPLETE_ORIGINAL_PROFILE_EXECUTION_ARCHIVE_ONLY',original_execution_status=report['status'],
        archive=record(archive),original_files=len(rows),original_bytes=sum(r['bytes'] for r in rows),
        unique_payloads=len(payloads),all_full_member_crc_eof_sha256_verified=True,
        all_original_physical_identities_modes_and_complete_bytes_verified=True,
        native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False)
    write(out/'report.json',encoded(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
