"""Explicit POSIX creation-mask profile; execute the entire unchanged v6 installer on a fresh prefix."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX=HERE.parent
def need(x,m):
    if not x:raise ValueError(m)
def identity(p):
    s=p.stat()
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    t=p.stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode),"physical source changed")
    return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def save(p,v):
    with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"unchanged real isolated install")
    need(PREFIX==Path("/tmp/HeptaTorch-common2778-desktop-oracle-v7"),"explicit new P7 physical prefix")
    need(sys.argv[1:]==["--execute"] and not (PREFIX/"environment").exists(),"fresh actual installation, no failed environment resume")
    profile=json.loads((HERE/"profile.json").read_bytes())
    need(profile["required_creation_mask"]==0o022 and profile["original_mode_predicate_unchanged"]
      and profile["no_existing_installed_file_chmod"] and profile["new_prefix"]==str(PREFIX),"exact declared process creation-mask profile")
    before={str(p):identity(p) for p in HERE.iterdir() if p.is_file()}
    for path,pin in profile["complete_original_v6_producers"].items():
        p=PREFIX/path;row=identity(p);need(row["bytes"]==pin["bytes"] and row["sha256"]==pin["sha256"],"whole original v6 producer unchanged")
        before[str(p)]=row
    installer=PREFIX/"install_dependencies.py";before[str(installer)]=identity(installer)
    need(before[str(installer)]["sha256"]=="58d76654b7d61ce69f3b9cbb6971f938edf27d6ef936005a549f7e6f43110326","entire actual P6 installer bytes, no source predicate edit")
    spec=importlib.util.spec_from_file_location("whole_unchanged_v6_installer_new_P7",installer)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    old=os.umask(0o022)
    need(os.umask(0o022)==0o022,"real current process umask explicitly set")
    output=PREFIX/"permissions-execution";output.mkdir(exist_ok=False)
    save(output/"start.json",dict(profile=profile,actual_launcher_argv=list(sys.orig_argv),prior_observed_creation_mask=old,
       actual_current_creation_mask=0o022,original_installer_function="main",actual_source=str(installer),
       inherited_child_creation_mask_declared=True,old_P6_reclassified=False,source_inputs=before))
    try:
        module.main()
        result=json.loads((PREFIX/"report.json").read_bytes())
        need(result["status"]=="PASS_FRESH_OFFICIAL_ORACLE_INSTALLATION","all original eleven predicates and real pip stages must pass")
        need(all(identity(Path(p))==pin for p,pin in before.items()),"every original/new producer physically unchanged")
        save(output/"report.json",dict(status="PASS_FRESH_ORIGINAL_ORACLE_WITH_EXPLICIT_0022_CREATION_MASK",
           original_installation_report=identity(PREFIX/"report.json"),actual_current_creation_mask=0o022,
           whole_original_installer_unchanged=True,all_original_modes_and_eleven_predicates_unchanged=True,
           manual_installed_file_permission_repair=False,old_P6_failure_retained=True,
           source_inputs=before,native_numeric_qualification=False))
    except BaseException:
        save(output/"failure.json",dict(status="FAIL_FRESH_P7_ORACLE_PRESERVED",traceback=traceback.format_exc(),
           old_P6_unchanged=True,manual_installed_file_permission_repair=False))
        raise
    finally:
        prior=os.umask(old)
        save(output/"creation-mask-final.json",dict(observed_before_restoration=prior,restored_prior_mask=old,
           global_or_other_process_mask_changed=False))
if __name__=="__main__":main()
