#!/usr/bin/env python3
"""Run both complete original Torch populations with explicit AVX2 and shared locks."""
import argparse,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
P8=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
ORIGINAL_P8_OUT='OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")'
RESOURCE_SHA="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"ordinary fixed source "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input")
    return raw
def save(path,value):
    with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--resource-repository",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();root=args.repository.resolve(strict=True);resources=args.resource_repository.resolve(strict=True);out=args.output.absolute()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated coordinator")
    need("torch" not in sys.modules,"Torch only in original child producers")
    need(not out.exists(),"fresh complete reference output");out.mkdir(mode=0o700)
    report=dict(schema="heptatorch.unified3056.canonical-original-reference.v2",status="RUNNING",processes={},
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    started=time.monotonic();lockfds=[]
    try:
        source_lock=read(HERE/"source-lock.json");lock=json.loads(source_lock)
        files={root/name:expected for name,expected in {**lock["original_inputs"],**lock["derived_files"]}.items()}
        files[HERE/"source-lock.json"]=pin(source_lock)
        for path in (Path(__file__).resolve(),HERE/"check.py"):files[path]=pin(read(path))
        derivation_raw=read(HERE/"reference-v2-derivation.json")
        derivation=json.loads(derivation_raw)
        original=read(HERE/"run_reference.py");effective=original
        need(pin(original)==derivation["original"],"whole frozen v1 reference coordinator")
        for edit in derivation["edits"]:
            a,b=edit["before"].encode(),edit["after"].encode()
            need(effective.count(a)==edit["occurrences"] and b not in effective,"complete v2 coordinator forward")
            effective=effective.replace(a,b)
        need(effective==read(Path(__file__).resolve()) and pin(effective)==derivation["effective"],
             "whole effective v2 reference coordinator")
        inverse=effective
        for edit in reversed(derivation["edits"]):
            a,b=edit["before"].encode(),edit["after"].encode()
            need(inverse.count(b)==edit["occurrences"],"complete v2 coordinator inverse occurrences")
            inverse=inverse.replace(b,a)
        need(inverse==original,"all original v1 coordinator bytes recovered")
        need(pin(read(HERE/"oracle_env.py"))==derivation["environment_launcher"],"whole explicit AVX2 exec launcher")
        files[HERE/"run_reference.py"]=pin(original)
        files[HERE/"reference-v2-derivation.json"]=pin(derivation_raw)
        files[HERE/"oracle_env.py"]=derivation["environment_launcher"]
        resource_path=resources/"tools/ci/common2699_original_groups_v1/resource.py"
        process_path=resources/"tests/current_runtime_process.py"
        need(pin(read(resource_path))==dict(bytes=7709,sha256=RESOURCE_SHA),"complete original resource implementation")
        need(pin(read(process_path))==dict(bytes=9586,sha256=PROCESS_SHA),"complete original process implementation")
        files[resource_path]=pin(read(resource_path));files[process_path]=pin(read(process_path))
        before={str(path):pin(read(path)) for path in files}
        need(before=={str(path):expected for path,expected in files.items()},"all exact source inputs")
        save(out/"inputs-before.json",before)
        spec=importlib.util.spec_from_file_location("canonical3056_original_resource",resource_path)
        resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
        limits=dict(schema="heptatorch.unified3056.fresh-canonical-reference-budget.v1",
            startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,
            startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,
            group_output_cap_bytes=128<<20,stop_before_group_bytes=120<<20,
            sample_interval_seconds=2,timeout_seconds=240)
        first=resource.observation(out,out);save(out/"startup-resource.json",dict(profile=limits,actual=first))
        need(resource.violation(first,limits,startup=True) is None,"complete reference resource admission")
        lockpaths=(
            Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock"),
            Path("/tmp/HeptaTorch-common2778-desktop-discovery-source-v1/HeptaTorch/build/strict-oracle.lock"))
        candidates=[];absent=[];held=set();rows=[]
        for index,lockpath in enumerate(lockpaths):
            try:st=lockpath.lstat()
            except FileNotFoundError:
                need(index==1,"mandatory existing shared original Oracle lock D")
                absent.append(str(lockpath));continue
            need(stat.S_ISREG(st.st_mode) and not lockpath.is_symlink(),"existing original Oracle lock")
            candidates.append((st.st_dev,st.st_ino,str(lockpath),st))
        for device,inode,path,st in sorted(candidates,key=lambda row:row[:3]):
            lockpath=Path(path)
            lockfd=os.open(lockpath,os.O_RDONLY|os.O_NOFOLLOW);lockfds.append(lockfd)
            current=os.fstat(lockfd)
            need((current.st_dev,current.st_ino)==(device,inode),"same existing Oracle lock")
            duplicate=(device,inode) in held
            if not duplicate:
                fcntl.flock(lockfd,fcntl.LOCK_EX|fcntl.LOCK_NB);held.add((device,inode))
            rows.append(dict(path=path,device=device,inode=inode,exclusive=True,
                             created=False,shared_inode_already_locked=duplicate))
        need(any(row["path"]==str(lockpaths[0]) for row in rows),"mandatory shared D lock actually held")
        save(out/"oracle-lock.json",dict(exclusive=True,created=False,locks=rows,
            unique_locked_inodes=len(held),absent_legacy_paths=absent,
            mandatory_original_D_path=str(lockpaths[0])))
        def execute(name,argv,deadline,empty):
            local=dict(limits,timeout_seconds=deadline)
            receipt=resource.execute(argv,out/("control-"+name),deadline,out,out,local)
            report["processes"][name]=receipt
            need(receipt.get("started") and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True
                and receipt.get("stderr_EOF") is True and not receipt.get("resource_violation")
                and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
                and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup")
                and not receipt.get("execution_error"),"complete actual process "+name)
            if empty:need((out/("control-"+name)/"runner.stderr").read_bytes()==b"","complete empty pure stderr")
            print(json.dumps(dict(phase=name,status="PASS_COMPLETE_PROCESS",elapsed_seconds=receipt["elapsed_seconds"])),flush=True)
        execute("source-check",[sys.executable,"-I","-S","-B",str(HERE/"check.py"),"--repository",str(root),"--output",str(out/"source-check")],60,True)
        original=read(root/"tools/diagnostics/f64_nan_operand_order_v1/original-P8-reader.py")
        expected_p8="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY"
        for phase in ("before","after"):
            target=out/("P8-"+phase)
            replacement="OUT=Path("+json.dumps(str(target))+")"
            need(original.count(ORIGINAL_P8_OUT.encode())==1 and replacement.encode() not in original,"single output location specialization")
            effective=original.replace(ORIGINAL_P8_OUT.encode(),replacement.encode())
            need(effective.count(replacement.encode())==1 and effective.replace(replacement.encode(),ORIGINAL_P8_OUT.encode())==original,
                 "complete original physical Oracle reader inverse")
            compile(effective,str(out/("P8-"+phase+".py")),"exec",dont_inherit=True,optimize=0)
            with (out/("P8-"+phase+".py")).open("xb") as f:f.write(effective)
            save(out/("P8-"+phase+"-inverse.json"),dict(original=pin(original),effective=pin(effective),
                before=ORIGINAL_P8_OUT,after=replacement,occurrences=1,whole_original_inverse=True,
                all_12567_physical_members_and_three_loaded_members_unchanged=True))
            if phase=="after":continue
            execute("P8-before",[sys.executable,"-I","-B",str(out/"P8-before.py")],240,True)
            p8=json.loads(read(out/"P8-before/report.json"))
            need(p8["status"]==expected_p8 and p8["complete_installed_members"]==12567 and p8["all_inputs_unchanged"],"entire actual P8 before")
        python=P8/"environment/bin/python";oracle=P8/"source"
        for name,source,count in (("reference44","tests/f64_unary_input_matmul_v1/reference.py",44),
                                  ("reference20","tests/f64_partial_matmul_v1/reference.py",20)):
            execute(name,[sys.executable,"-I","-S","-B",str(HERE/"oracle_env.py"),str(python),str(root/source),"--oracle-repo",str(oracle),"--output",str(out/name)],240,False)
            value=json.loads(read(out/name/"reference.json"))
            need(value["status"]=="PASS" and value["cases"]==count and len(value["rows"])==count and not value["failed"],
                "complete original reference population")
            checks=value["oracle_provenance"]["checks"]
            need(value["oracle_provenance"]["status"]=="PASS" and len(checks)==11 and all(x is True for x in checks.values()),
                "every unchanged original provenance expression")
            need(value["actual_PyTorch_reference_executed"] and not value["native_executed"]
                and value["cpu_capability"]=="AVX2" and value["threads"]==1,"actual fixed Torch reference scope")
        execute("P8-after",[sys.executable,"-I","-B",str(out/"P8-after.py")],240,True)
        p8=json.loads(read(out/"P8-after/report.json"))
        need(p8["status"]==expected_p8 and p8["complete_installed_members"]==12567 and p8["all_inputs_unchanged"],"entire actual P8 after")
        after={str(path):pin(read(path)) for path in files};save(out/"inputs-after.json",after)
        need(after==before,"all exact source inputs unchanged")
        final=resource.observation(out,out)
        need(resource.violation(final,limits) is None,"complete final reference reserves")
        report.update(status="PASS_COMPLETE_ORIGINAL44_AND20_WITH_FULL_PHYSICAL_ORACLE",
            cases44=44,cases20=20,reference44=pin(read(out/"reference44/reference.json")),
            reference20=pin(read(out/"reference20/reference.json")),
            P8_before=pin(read(out/"P8-before/report.json")),P8_after=pin(read(out/"P8-after/report.json")),
            all_source_inputs_unchanged=True,original_eleven_provenance_checks_unchanged=True,
            actual_Torch_executed=True,explicit_AVX2_exec_launcher=True,
            mandatory_shared_oracle_lock_D=True,final_resource=final)
        return 0
    except BaseException:
        report.update(status="FAIL_COMPLETE_CANONICAL_REFERENCE_RETAINED",traceback=traceback.format_exc())
        raise
    finally:
        for lockfd in reversed(lockfds):os.close(lockfd)
        report["elapsed_seconds"]=time.monotonic()-started
        save(out/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("processes","traceback")}),flush=True)
if __name__=="__main__":raise SystemExit(main())
