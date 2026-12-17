"""New prefix and explicit creation-mask launcher; all v6 installation and verification bodies remain frozen."""
import ast,hashlib,importlib.util,json,os,shutil,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=Path("/tmp/HeptaTorch-common2778-desktop-pip-cache-source-v6-prepared-proof-v2")
NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v7")
DIAG=Path("/tmp/HeptaTorch-common2778-P6-immutable-diagnosis-v1")
def need(x,m):
    if not x:raise ValueError(m)
def save(p,v):
    with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
def ident(p):
    s=p.stat()
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    t=p.stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode),"source changed")
    return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def derive():
    lock=json.loads((HERE/"source-lock.json").read_bytes());source={}
    for name,pin in lock["original_v6_sources"].items():
        raw=(BASE/name).read_bytes();need(len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"],"all original v6 bytes")
        source[name]=raw
    for name,pin in lock["new_sources"].items():
        raw=(HERE/name).read_bytes();need(len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"],"all new creation-mask sources")
    raw=source["prepare_dependencies.py"];text=raw.decode()
    old='/tmp/HeptaTorch-common2778-desktop-oracle-v6';new=str(NEW)
    need(text.count(old)==2 and new not in text,"only two fixed target-prefix occurrences")
    text=text.replace(old,new);need(text.replace(new,old).encode()==raw,"whole original v6 preparation inverse")
    def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    a,b=bodies(raw.decode()),bodies(text)
    need(a.keys()==b.keys() and [n for n in a if a[n]!=b[n]]==["prepare_derivation"],"only declared prefix inside prepare specialization changes")
    proof=dict(original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
      changes=[[old,new,2]],whole_original_inverse=True,all_v6_pipeline_and_pip_installer_bodies_unchanged=True)
    compile(text,str(BASE/"prepare_dependencies.py")+":new-P7","exec",dont_inherit=True)
    return text,proof,lock
def main():
    need(not NEW.exists(),"new P7 prefix only")
    text,proof,lock=derive()
    diag=json.loads((DIAG/"report.json").read_bytes())
    need(diag["status"]=="COMPLETE_READ_ONLY_ORIGINAL_MEMBER_DIAGNOSIS" and diag["members"]==12567
      and diag["content_mismatches"]==0 and diag["mode_only"]==12567
      and diag["mode_pairs"]=={"0600/0644":12405,"0711/0755":162}
      and diag["original_failure_retained"] and diag["original_installation_umask_not_recorded"],"actual full P6 failure, no invented historical umask")
    for name,key in (("all-installed-members.json","full_members"),("all-differences.json","full_differences")):
        need(ident(DIAG/name)==diag[key],"entire original full diagnosis")
    module=types.ModuleType("whole_v6_prepare_only_new_P7_prefix")
    module.__file__=str(BASE/"prepare_dependencies.py")
    exec(compile(text,str(BASE/"prepare_dependencies.py")+":new-P7","exec",dont_inherit=True),module.__dict__)
    module.main()
    out=NEW/"permissions";out.mkdir()
    for name in ("prepare_permissions.py","launch_permissions.py","source-lock.json","P6_readonly_diagnosis.py"):
        shutil.copy2(HERE/name,out/name)
    shutil.copy2(DIAG/"report.json",out/"original-P6-full-diagnosis-report.json")
    save(out/"preparation-inverse.json",proof)
    save(out/"profile.json",dict(schema="heptatorch.common2778.explicit-install-creation-mask.v1",new_prefix=str(NEW),
       original_failed_prefix="/tmp/HeptaTorch-common2778-desktop-oracle-v6",
       original_P6_diagnosis=ident(DIAG/"report.json"),required_creation_mask=0o022,
       original_mode_predicate_unchanged=True,no_existing_installed_file_chmod=True,
       original_eleven_predicates_unchanged=True,original_deadlines_120_600_180_240_unchanged=True,
       original_resource_floors_unchanged=True,complete_original_v6_producers=lock["original_v6_sources"],
       actual_Oracle_installation_started=False,Oracle_qualification=False))
    need(ident(NEW/"install_dependencies.py")["sha256"]=="58d76654b7d61ce69f3b9cbb6971f938edf27d6ef936005a549f7e6f43110326","entire installed supervisor body remains byte identical to P6")
    print(json.dumps(dict(status="PASS_FRESH_P7_PREPARED_WITH_ORIGINAL_INSTALLER_AND_EXPLICIT_UMASK_LAUNCHER",
      prefix=str(NEW),old_P6_failure_retained=True,Oracle_qualification=False)),flush=True)
if __name__=="__main__":main()
