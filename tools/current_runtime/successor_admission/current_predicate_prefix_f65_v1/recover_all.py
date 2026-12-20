"""Complete source-prefix replay plus all preserved reader-development records."""
import argparse,hashlib,json,os,shutil,stat,subprocess,sys,time,traceback
from pathlib import Path,PurePosixPath

def need(ok,message):
    if not ok:raise ValueError("predicate complete recovery: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path):
    digest=hashlib.sha256();size=0
    with path.open("rb") as f:
        while block:=f.read(65536):digest.update(block);size+=len(block)
    return dict(bytes=size,sha256=digest.hexdigest())
def physical(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular complete file")
    return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,
                mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def safe(name):
    p=PurePosixPath(name)
    need(name==p.as_posix() and not p.is_absolute() and p.parts
         and all(part not in ("",".","..") for part in p.parts),"safe exact relative name")
    return p
def save(path,value):
    with path.open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent;start=time.monotonic()
    try:
        prefix=out/"prefix"
        command=[sys.executable,"-I","-S","-B",str(here/"verify.py"),"--output",str(prefix)]
        with (out/"prefix.stdout.bin").open("xb") as stdout,(out/"prefix.stderr.bin").open("xb") as stderr:
            child=subprocess.Popen(command,stdout=stdout,stderr=stderr);code=child.wait()
        terminal=dict(argv=command,pid=child.pid,exit_code=code,stdout_eof=True,stderr_eof=True,
            stdout=pin(out/"prefix.stdout.bin"),stderr=pin(out/"prefix.stderr.bin"),
            elapsed_seconds=time.monotonic()-start)
        save(out/"prefix-terminal.json",terminal)
        need(code==0 and terminal["stderr"]["bytes"]==0,"complete original source replay succeeds")
        prefix_report=json.loads((prefix/"report.json").read_text())
        need(prefix_report["status"]=="PASS_COMPLETE_RECOVERY_AND_INDEPENDENT_PREFIX_REPLAY"
             and prefix_report["source33_qualified"] is False,"limited source replay scope")
        configurations=[
            ("reader-v1","development/reader-v1-retention.json",
             "development/reader-v1-to-v2-inverse.json",
             here/"development/files/source/verify-v1.py",
             here/"development/reader-v2/files/source/verify-v2.py"),
            ("reader-v2","development/reader-v2/reader-v2-retention.json",
             "development/reader-v2/reader-v2-to-v3-inverse.json",
             here/"development/reader-v2/files/source/verify-v2.py",here/"verify.py")]
        development=[]
        for label,index_name,inverse_name,before_path,after_path in configurations:
            index=json.loads((here/safe(index_name)).read_text())
            need(index["schema"]=="heptatorch.predicate-prefix.reader-development.v1"
                 and index["qualification_granted"] is False and index["all_original_bytes_available"] is True,
                 "preserved development failure scope")
            rows=index["files"]
            need(len(rows)==index["member_count"] and len({row["path"] for row in rows})==len(rows)
                 and sum(row["bytes"] for row in rows)==index["logical_bytes"],"complete development denominator")
            root=out/label;root.mkdir();restored={}
            for row in rows:
                name=row["path"];safe(name);storage=row["storage"]
                if storage["kind"]=="complete-original-member":
                    source=prefix/"originals"/safe(storage["member"])
                elif storage["kind"]=="complete-compressed-archive":
                    source=prefix/"originals.tar.gz"
                else:
                    need(storage["kind"]=="published-file","explicit published member kind")
                    source=here/safe(storage["path"])
                prior=physical(source)
                need(pin(source)==dict(bytes=row["bytes"],sha256=row["sha256"])
                     and stat.S_IMODE(prior["mode"])==row["mode"],"whole source bytes and mode")
                target=root/safe(name);target.parent.mkdir(parents=True,exist_ok=True)
                with source.open("rb") as src,target.open("xb") as dst:
                    shutil.copyfileobj(src,dst,65536);dst.flush();os.fsync(dst.fileno())
                os.chmod(target,row["mode"])
                need(pin(target)==dict(bytes=row["bytes"],sha256=row["sha256"])
                     and stat.S_IMODE(target.stat().st_mode)==row["mode"] and physical(source)==prior,
                     "complete development member copied without modifying its input")
                restored[name]=dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"],
                    new_physical=physical(target),original_physical_is_provenance_only=row["original_physical"])
            need(len(restored)==index["member_count"],"all development originals restored")
            inverse=json.loads((here/safe(inverse_name)).read_text())
            before=before_path.read_bytes();after=after_path.read_bytes();value=before
            need(pin(before_path)==inverse["before"] and pin(after_path)==inverse["after"],"exact whole reader source versions")
            for row in inverse["edits"]:
                at=row["offset"];b=row["before"].encode();a=row["after"].encode()
                need(value[at:at+len(b)]==b,"whole forward reader anchor")
                value=value[:at]+a+value[at+len(b):]
            need(value==after,"complete forward reader equality")
            for row in reversed(inverse["edits"]):
                at=row["offset"];b=row["before"].encode();a=row["after"].encode()
                need(value[at:at+len(a)]==a,"whole inverse reader anchor")
                value=value[:at]+b+value[at+len(a):]
            need(value==before,"complete inverse reader equality")
            terminal=json.loads((root/"outer-control/terminal.json").read_text())
            need(terminal["exit_code"]==1 and terminal["stdout_eof"] and terminal["stderr_eof"]
                 and not terminal["timed_out"],"retained actual failed recovery terminal")
            for stream in ("stdout","stderr"):
                need(pin(root/"outer-control"/(stream+".bin"))==terminal[stream],"whole failed recovery stream")
            failure=json.loads((root/"attempt/failure.json").read_text())
            need(failure["status"]=="FAIL","development failure remains a failure")
            if label=="reader-v1":
                child_terminal=json.loads((root/"attempt/partition-control/terminal.json").read_text())
                need(child_terminal["exit_code"]==2
                     and b"the following arguments are required: --checker" in
                         (root/"attempt/partition-control/stderr.bin").read_bytes(),"missing argument failure retained")
            else:
                need(failure["exception"]=="FileNotFoundError"
                     and "observed-bodies" in failure["message"],"empty unarchived directory failure retained")
            save(out/(label+"-identities.json"),dict(files=restored,member_count=len(rows),
                complete_bytes_and_modes_restored=True,new_physical_identity_not_old_execution_identity=True))
            development.append(dict(name=label,member_count=len(rows),logical_bytes=index["logical_bytes"],
                status=index["status"],complete_bytes_and_modes_restored=True,
                whole_reader_forward_inverse_checked=True,qualification_granted=False))
        report=dict(schema="heptatorch.predicate-prefix.complete-portable-review.v1",
            status="PASS_COMPLETE_SOURCE_AND_DEVELOPMENT_RECOVERY",
            prefix_report=pin(prefix/"report.json"),prefix_originals=prefix_report["original_member_count"],
            prefix_cases=24,negative_controls=18,positive_expression_cells=47,
            preserved_source_refusals=3,preserved_reader_failures=development,
            complete_all_original_bytes_modes_and_fresh_identities=True,
            source_sha256=prefix_report["source_sha256"],source_functions=3752,
            normal_return_valid_reads_no_concurrent_mutation_premises=True,word_size_bits=64,
            source33_qualified=False,original35_qualified=False,global_owner_geometry_complete=False,
            full_predicate_population_qualified=False,default_promoted=False,full_rewrite_qualified=False,
            native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-start)
        save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except Exception as error:
        save(out/"failure.json",dict(status="FAIL",exception=type(error).__name__,message=str(error),
             traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start))
        raise
if __name__=="__main__":main()
