#!/usr/bin/env python3
"""Archive two completed original trees; no new installation, cold build or application execution."""
import hashlib,json,os,shutil,signal,subprocess,time,traceback,zipfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1')
COLD=Path('/tmp/heptatorch-readonly2929-cold-c10d-v1')
INSTALL=Path('/tmp/heptatorch-fixed-python312-install-c10d-v1')
PACKAGE=ROOT/'package_evidence_v1.py'
def need(c,m):
    if not c:raise AssertionError(m)
def save(p,v):
    with p.open('x')as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def pin(p):
    a=p.stat()
    with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
    b=p.stat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns),'stable physical original')
    return dict(bytes=a.st_size,sha256=d)
def run(argv,path):
    path.mkdir(parents=True,exist_ok=False)
    save(path/'request.json',dict(argv=argv,timeout_seconds=1800))
    start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timeout=False
    try:out,err=p.communicate(timeout=1800)
    except subprocess.TimeoutExpired:
        timeout=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=20)
    (path/'stdout').write_bytes(out);(path/'stderr').write_bytes(err)
    result=dict(pid=p.pid,argv=argv,exit_code=p.returncode,timed_out=timeout,stdout_EOF=True,stderr_EOF=True,stdout=pin(path/'stdout'),stderr=pin(path/'stderr'),elapsed_seconds=time.monotonic()-start)
    save(path/'terminal.json',result)
    need(not timeout and p.returncode==0 and not err,'archive producer exit0 and both complete streams')
    return result
try:
    need(pin(PACKAGE)==dict(bytes=6541,sha256='38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598'),'original full archive producer')
    cold_report=COLD/'build/report.json'
    install_report=INSTALL/'result.json'
    need(pin(cold_report)==dict(bytes=12259,sha256='71b55760630bad0733d75569c56faaf76252b0140e91492afae89440702f575c'),'complete observed cold report')
    need(pin(install_report)==dict(bytes=1359,sha256='e04fff502ed8b102ace71a6b6a32dee7ab7adea70e25da50d25059e20a324270'),'complete observed environment report')
    need(json.loads(cold_report.read_bytes())['status']=='PASS_ACTUAL2925_AND2929_COLD_AND_COMPLETE_READERS_ONLY','known completed cold scope')
    need(json.loads(install_report.read_bytes())['status']=='PASS_COMPLETE_NEW_SYSTEM_BASE_FIXED_REFERENCE_INSTALLATION','known completed fresh environment scope')
    free=shutil.disk_usage(ROOT).free
    save(ROOT/'resource-before.json',dict(free_bytes=free,cpu_quota_percent=100,memory_max_bytes=1073741824))
    need(free>=6*(1<<30),'six GiB preservation space floor')
    rows=[]
    for name,origin in [
        ('HeptaTorch_Readonly2929_AndFrozen2925_TwoCold_CompleteOriginals_v1',COLD),
        ('HeptaTorch_FixedPython312_SystemBase_FreshInstall_CompleteOriginals_v1',INSTALL)]:
        output=ROOT/(name+'.tar.gz')
        terminal=run(['/usr/bin/python3.12','-I','-S','-B',str(PACKAGE),'--root',str(origin),'--output',str(output)],ROOT/'processes'/name)
        report_path=output.with_name(output.name+'.verification.json')
        verification=json.loads(report_path.read_bytes())
        need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and verification['exclusions']==[]
             and verification['all_original_paths_bytes_modes_and_links_retained']and verification['full_gzip_crc_read']
             and verification['original_inputs_unchanged']and not verification['numerical_qualification_added_by_packaging'],'whole original tree no exclusions')
        manifest=output.with_name(output.name+'.manifest.jsonl.gz')
        archive=ROOT/(name+'.zip')
        members=[output,manifest,report_path]
        before={p.name:pin(p)for p in members}
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as z:
            for member in members:z.write(member,arcname=member.name)
        with zipfile.ZipFile(archive)as z:
            need(set(z.namelist())==set(before)and len(z.infolist())==3,'exact three preserved archive members')
            for entry in z.infolist():
                with z.open(entry)as stream:
                    digest=hashlib.file_digest(stream,'sha256').hexdigest()
                need(dict(bytes=entry.file_size,sha256=digest)==before[entry.filename],'entire ZIP member CRC/EOF and SHA')
        need({p.name:pin(p)for p in members}==before,'all archive components unchanged')
        row=dict(name=name,original_root=str(origin),zip=dict(path=str(archive),**pin(archive)),members=before,complete_archive_verification=verification,actual_archive_terminal=terminal,Library_saved=False)
        save(ROOT/(name+'.receipt.json'),row);rows.append(row)
        print(json.dumps(dict(status='PASS_ONE_COMPLETED_TREE_ARCHIVED',name=name,zip=row['zip'],files=verification['files'],original_bytes=verification['original_bytes']),sort_keys=True),flush=True)
    result=dict(status='PASS_BOTH_COMPLETED_TREES_FULLY_ARCHIVED_AND_READ_BACK',archives=rows,new_native_application_executed=False,new_cold_executed=False,new_installation_executed=False,unknown_native4_restarted=False,Library_saved=False)
    save(ROOT/'report.json',result);print(json.dumps(dict(status=result['status'],archives=[r['zip']for r in rows]),sort_keys=True),flush=True)
except BaseException:
    save(ROOT/'failure.json',dict(status='FAIL_COMPLETED_TREE_PRESERVATION_RETAINED',traceback=traceback.format_exc(),original_roots_untouched=True,Library_saved=False));raise
