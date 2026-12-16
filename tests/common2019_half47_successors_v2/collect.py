"""Collect ten explicit Half47 successors under complete private custody."""
import argparse,contextlib,fcntl,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];TOP=ROOT.parent
ACTUAL=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1/repository")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
S=load(ACTUAL/"tests/common2019_half_cohort_v1/support.py","actual4066_unchanged_custody_support")
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--stage-sha256",required=True);args=parser.parse_args();out=args.output.absolute()
    S.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated wrapper")
    S.need(not out.is_relative_to(S.PREFIX)and not S.PREFIX.is_relative_to(out),"all output outside immutable prefix")
    S.space(out.parent);out.mkdir(exist_ok=False)
    stage_raw=S.read(TOP/"source-stage.json",args.stage_sha256);stage=json.loads(stage_raw)
    S.need(stage["status"]=="PREPARED_HALF47_WITH_TEN_EXPLICIT_SUCCESSORS_NOT_RUN","explicit source-only preparation")
    sys.path.insert(0,str(ROOT/"tests"))
    supervisor_path=ROOT/"tests/current_runtime_process.py";S.read(supervisor_path,S.SUPERVISOR)
    supervisor=load(supervisor_path,"half47_ten_original_process_supervisor")
    executions={};failures=[];before=None;manifest=None;fd=None;locked=False
    report=dict(schema="heptatorch.half47-ten.private-reference-collection.v1",status="RUNNING",
        original_shared4066_changed=False,additional_reference_pairs=10,original_control_positions=10,
        original_reference_budget_seconds=300,source_stage_sha256=args.stage_sha256,
        native_executed=False,host_expected_values_computed=False,executions=executions,failures=failures)
    def sources():
        expected=stage["files"]
        S.need({str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}==set(expected),"whole new producer source census")
        for name,row in expected.items():S.need(S.pin(ROOT/name)==row,"every frozen source bytes mode "+name)
        S.need(S.read(TOP/"source-stage.json")==stage_raw,"stage receipt unchanged")
        return dict(source_files=len(expected),all_current_sources_unchanged=True,original4066_source=S.source_census())
    def phase(label,argv,budget):
        d=out/(label+"-execution");d.mkdir();result=None
        try:
            with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
                result=supervisor.execute(argv,d,budget,cwd=ROOT,mirror_stderr=False)
        finally:
            if(d/"runner.json").is_file():executions[label]=json.loads(S.read(d/"runner.json"))
        S.need(result==executions.get(label),"complete original process record")
        for channel in("stdout","stderr"):
            raw=S.read(d/("runner."+channel),result[channel+"_sha256"])
            S.need(len(raw)==result[channel+"_bytes"],"complete process stream")
        S.need(result["started"]and result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]
            and not result["forced_cleanup"]and not result.get("timed_out")and not result.get("error")
            and not result.get("execution_error")and not result["cleanup_errors"]
            and not result["running_descendants_after_cleanup"]and not result["terminated_process_groups"]
            and result["stderr_bytes"]==0,"actual clean complete phase "+label)
        print(json.dumps(dict(phase=label,status="PASS_ORIGINAL_PROCESS",stdout_bytes=result["stdout_bytes"])),flush=True)
        return result
    def custody(label):
        checker=ROOT/"tests/common2019_base270_v1/reference.py";S.read(checker,S.CHECKER)
        phase(label,[str(S.PYTHON),"-I","-B",str(checker),"--prefix",str(S.PREFIX),"--manifest",str(S.MANIFEST),
            "--output",str(out/(label+".json"))],1200)
        row=json.loads(S.read(out/(label+".json")))
        S.need(row["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and row["wheel_members"]==12567
            and row["installation_files"]==17482 and row["complete_wheel_member_bytes_and_modes_verified"],"complete12567/17482 private custody")
        return row
    def lock_identity():
        path=S.PREFIX/"strict-oracle.lock";s=path.lstat();actual=os.fstat(fd);prefix=S.PREFIX.lstat()
        def row(v):return dict(device=v.st_dev,inode=v.st_ino,mode=v.st_mode,bytes=v.st_size,links=v.st_nlink,mtime_ns=v.st_mtime_ns,ctime_ns=v.st_ctime_ns)
        S.need(stat.S_ISREG(s.st_mode)and s.st_size==0 and s.st_nlink==1 and not path.is_symlink()
            and row(s)==row(actual)and(s.st_dev,s.st_ino)==(2067,37374457),"exact original35 reader lock inode")
        S.need(stat.S_ISDIR(prefix.st_mode)and not S.PREFIX.is_symlink()and(prefix.st_dev,prefix.st_ino)==(2067,37355623),"exact private prefix inode")
        return dict(path=str(path),lock=row(s),prefix=row(prefix),mode="LOCK_SH")
    try:
        report["sources_before"]=sources()
        fd=os.open(S.PREFIX/"strict-oracle.lock",os.O_RDONLY|os.O_NOFOLLOW)
        identity=lock_identity();fcntl.flock(fd,fcntl.LOCK_SH);locked=True
        S.need(lock_identity()==identity,"same lock and prefix after shared acquisition")
        report["lease_before"]=identity
        manifest=S.read(S.MANIFEST,S.MANIFEST_SHA);before=S.private_census()
        S.need(set(before)==set(json.loads(manifest))|{"strict-oracle.lock"},"whole original private file population")
        S.dump(out/"private-inventory-before.json",before);report["custody_before"]=custody("custody-before")
        ref=out/"reference"
        process=phase("reference",[str(S.PYTHON),"-B",str(ROOT/"tests/common2019_half47_successors_v2/reference.py"),"--output",str(ref)],300)
        S.dump(out/"reference-execution/process.json",process)
        from numeric_predicates.run import Inputs
        from common2019_half47_successors_v2.reference_reader import read_reference
        inputs=Inputs();observed=read_reference(ROOT,inputs,ref,out/"reference-execution");inputs.recheck()
        S.dump(out/"complete-reader-inputs.json",inputs.records)
        report["reference"]=dict(cases=10,report_sha256=observed["report_sha256"],process_sha256=observed["process_sha256"],
            full_argv_PID_source_inventory_and_all_raw_rows_blobs_replayed=True)
        report["status"]="PASS_COMPLETE_PRIVATE_HALF47_TEN_REFERENCE"
    except BaseException as e:
        report["status"]="FAIL";failures.append(dict(stage="collection",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    finally:
        try:
            if before is not None:
                report["custody_after"]=custody("custody-after");after=S.private_census()
                S.dump(out/"private-inventory-after.json",after)
                S.need(after==before and S.read(S.MANIFEST)==manifest,"all17482 complete physical identities unchanged")
                report["complete_private_before_after_equal"]=True
            report["sources_after"]=sources();S.need(report["sources_after"]==report["sources_before"],"all original/current sources unchanged")
            if fd is not None:
                report["lease_after"]=lock_identity();S.need(report["lease_after"]==identity,"same exact prefix and lock throughout")
        except BaseException as e:
            report["status"]="FAIL";failures.append(dict(stage="final-custody",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
        finally:
            if fd is not None:
                if locked:fcntl.flock(fd,fcntl.LOCK_UN)
                os.close(fd)
        S.dump(out/"report.json",report)
    print(json.dumps(dict(status=report["status"],reference=report.get("reference"),failures=failures),sort_keys=True),flush=True)
    return 0 if report["status"]=="PASS_COMPLETE_PRIVATE_HALF47_TEN_REFERENCE"and not failures else 1
if __name__=="__main__":raise SystemExit(main())
