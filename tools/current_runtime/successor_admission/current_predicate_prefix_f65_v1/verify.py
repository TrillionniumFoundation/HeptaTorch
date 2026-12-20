"""Restore every original and replay both preserved refusals and conditional prefix checks."""
import argparse,base64,gzip,hashlib,json,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath

def need(value,message):
    if not value:raise ValueError("current predicate prefix recovery: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=sha(raw))
def physical(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),"regular complete file")
    return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(path,value):
    with path.open("x") as f:
        json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
def safe(name):
    p=PurePosixPath(name)
    need(not p.is_absolute() and name==p.as_posix() and p.parts
         and all(x not in ("",".","..") for x in p.parts),"canonical relative path")
    return p

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    try:
        manifest=json.loads((here/"archive-manifest.json").read_text())
        transport=json.loads((here/"transport-index.json").read_text())
        scope=json.loads((here/"STATUS.json").read_text())
        need(manifest["schema"]=="heptatorch.current-predicate-prefix.complete-originals.v1"
             and transport["schema"]=="heptatorch.current-predicate-prefix.transport.v1","exact package schemas")
        rows=manifest["files"]
        need(len(rows)==manifest["member_count"] and sum(r["bytes"] for r in rows)==manifest["logical_bytes"],
             "complete original denominator")
        need(len({r["path"] for r in rows})==len(rows),"unique members")
        for row in rows:
            safe(row["path"]);need(type(row["mode"]) is int and 0<=row["mode"]<=0o777,"plain mode")
        expected={r["path"]:r for r in rows}
        archive=out/"originals.tar.gz";digest=hashlib.sha256();size=0
        with archive.open("xb") as target:
            for part in transport["parts"]:
                path=here/safe(part["path"]);raw=path.read_bytes()
                need(pin(path)==dict(bytes=part["bytes"],sha256=part["sha256"]),"whole encoded part")
                need(raw.endswith(b"\n"),"one final base64 newline")
                decoded=base64.b64decode(raw[:-1],validate=True)
                need(len(decoded)==part["decoded_bytes"] and sha(decoded)==part["decoded_sha256"]
                     and part["offset"]==size,"whole contiguous decoded part")
                target.write(decoded);digest.update(decoded);size+=len(decoded)
            target.flush();os.fsync(target.fileno())
        need(dict(bytes=size,sha256=digest.hexdigest())==transport["archive"]
             and transport["archive"]==scope["archive"],"whole compressed archive")
        digest=hashlib.sha256();size=0
        with gzip.open(archive,"rb") as f:
            while True:
                block=f.read(65536)
                if not block:break
                digest.update(block);size+=len(block)
                need(size<=transport["raw_tar"]["bytes"],"bounded raw archive")
        need(dict(bytes=size,sha256=digest.hexdigest())==transport["raw_tar"],"whole tar and gzip trailer")
        originals=out/"originals";originals.mkdir();recovered={}
        with tarfile.open(archive,mode="r|gz") as t:
            for member in t:
                need(member.isfile() and member.name in expected and member.name not in recovered,"declared regular tar member")
                row=expected[member.name]
                need(member.size==row["bytes"] and member.mode==row["mode"],"member size and mode")
                path=originals/safe(member.name);path.parent.mkdir(parents=True,exist_ok=True)
                digest=hashlib.sha256();size=0
                with t.extractfile(member) as source,path.open("xb") as target:
                    while True:
                        block=source.read(65536)
                        if not block:break
                        target.write(block);digest.update(block);size+=len(block)
                    target.flush();os.fsync(target.fileno())
                os.chmod(path,row["mode"])
                need(size==row["bytes"] and digest.hexdigest()==row["sha256"],"whole restored contents")
                recovered[member.name]=dict(bytes=size,sha256=digest.hexdigest(),mode=row["mode"],
                    new_physical=physical(path),original_physical_is_provenance_only=row["original_physical"])
        need(set(recovered)==set(expected),"all original members restored")
        def recheck():
            for name,row in recovered.items():
                path=originals/name
                need(pin(path)==dict(bytes=row["bytes"],sha256=row["sha256"])
                     and stat.S_IMODE(path.stat().st_mode)==row["mode"]
                     and physical(path)==row["new_physical"],"complete restored bytes/modes/physical identities unchanged")
        recheck()
        save(out/"restore-identities.json",dict(files=recovered,member_count=len(recovered),
            new_physical_identity_not_original_execution_identity=True))

        work=originals/"work";inputs=originals/"inputs"
        original_source_files={p.name for p in (work/"source").iterdir()}
        need({p.name for p in (here/"source").iterdir()}==original_source_files,
             "exact exposed complete source inventory")
        for path in (here/"source").iterdir():
            need(path.is_file() and path.read_bytes()==(work/"source"/path.name).read_bytes(),
                 "exposed source equals complete original")
        need((here/"PROOF.md").read_bytes()==(work/"PROOF.md").read_bytes(),"complete theorem text")
        for exposed,original in scope["exposed_evidence"].items():
            need((here/safe(exposed)).read_bytes()==(originals/safe(original)).read_bytes(),
                 "published evidence equals complete original")
        for field in ("old_api_or_preflight_callback_modified","frozen_GuardVM_modified",
                      "entire_view_or_inherited_validator_readonly_qualified","inherited_error_frame_complete",
                      "source33_qualified","original35_qualified","population_provenance_complete",
                      "owner_geometry_complete","default_promoted","full_rewrite_qualified",
                      "native_executed","Torch_executed","original_four_kind_derivative_succeeded"):
            need(scope[field] is False,"qualification boundary remains false")
        need(scope["source_sha256"]=="f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903"
             and scope["source_functions"]==3752 and scope["word_size_bits"]==64,"exact F65 source scope")
        need(pin(work/"typed-prefix-f65-v2/result.json")==scope["prefix_result"]
             and pin(work/"controls-prefix-f65-v1/report.json")==scope["controls"],"whole claimed result pins")
        proof=json.loads((work/"typed-prefix-f65-v2/result.json").read_text())
        need(proof["status"]=="PASS_TYPED_SCAN_PREFIX_COMPONENT"
             and proof["result"]["base_case_count"]==24
             and proof["result"]["source33_qualified"] is False
             and proof["result"]["full_48_predicate_population_qualified"] is False,
             "exact limited prefix result")
        controls=json.loads((work/"controls-prefix-f65-v1/report.json").read_text())
        need(controls["status"]=="PASS" and controls["control_count"]==18 and controls["passed_controls"]==18
             and len(controls["controls"])==18 and all(x["passed"] for x in controls["controls"])
             and controls["positive_semantic_cell_count"]==47
             and len(controls["positive_semantic_cells"])==47,"all frozen controls and expression cells")
        def terminal_check(folder,expected_code):
            terminal=json.loads((folder/"terminal.json").read_text())
            need(terminal["exit_code"]==expected_code and not terminal["timed_out"]
                 and terminal["stdout_eof"] and terminal["stderr_eof"]
                 and terminal["stderr"]["bytes"]==0,"complete expected terminal")
            for stream in ("stdout","stderr"):
                need(pin(folder/(stream+".bin"))==terminal[stream],"whole process stream")
            return terminal
        cases=[
            ("original","run_original.py","original-f65-v1","original-f65-control-v1",1,
             "FAIL_UNCHANGED_PREDICATE_COMPONENT"),
            ("partition","run_partition.py","partition-f65-v1","partition-f65-control-v1",1,
             "FAIL_KIND_PARTITION_PREDICATE_COMPONENT"),
            ("whole-readonly","run_typed.py","typed-f65-v1","typed-f65-control-v1",1,
             "FAIL_TYPED_SCAN_PREDICATE_COMPONENT"),
            ("prefix","run_typed_prefixes_v2.py","typed-prefix-f65-v2","typed-prefix-f65-control-v2",0,
             "PASS_TYPED_SCAN_PREFIX_COMPONENT"),
            ("controls","run_prefix_controls.py","controls-prefix-f65-v1","controls-prefix-f65-control-v1",0,
             "PASS")]
        old_work=scope["exact_old_paths"]["work"]
        old_inputs=str(Path(scope["exact_old_paths"]["basis"]).parent)
        path_map={old_work:str(work),old_inputs:str(inputs)}
        def relocate(path):
            for before,after in path_map.items():
                if path==before or path.startswith(before+"/"):return after+path[len(before):]
            raise ValueError("unclosed original input path: "+path)
        def check_input_custody(old_folder,new_folder):
            before=json.loads((old_folder/"complete-input-identities.json").read_text())
            after=json.loads((new_folder/"complete-input-identities.json").read_text())
            need(before["full_bytes_modes_and_physical_identities_rechecked"] is True
                 and after["full_bytes_modes_and_physical_identities_rechecked"] is True
                 and before["input_count"]==after["input_count"]
                 and len(before["files"])==before["input_count"],"complete recorded input count")
            need({relocate(p) for p in before["files"]}==set(after["files"]),"every original input has a fresh complete copy")
            rows=[]
            for old_path,old_row in before["files"].items():
                new_path=relocate(old_path);new_row=after["files"][new_path];p=Path(new_path)
                name=p.relative_to(originals).as_posix();whole=recovered[name]
                need({k:old_row[k] for k in ("bytes","sha256")}=={k:new_row[k] for k in ("bytes","sha256")}
                     ==pin(p),"every complete original and new input content agrees")
                old_phys=whole["original_physical_is_provenance_only"]
                fresh_phys=physical(p)
                ordered=lambda d:[d["dev"],d["ino"],d["mode"],d["nlink"],d["bytes"],d["mtime_ns"],d["ctime_ns"]]
                need(old_row["physical"]==ordered(old_phys),"recorded original execution input still matches original seal")
                need(new_row["physical"]==ordered(fresh_phys),"recorded fresh execution input has its own complete physical identity")
                rows.append(dict(original=old_path,restored=new_path,bytes=old_row["bytes"],
                                 sha256=old_row["sha256"],original_and_new_physical_recorded=True))
            return rows
        replay=[]
        for label,script,old_result,old_control,expected_code,expected_status in cases:
            terminal_check(work/old_control,expected_code)
            result_dir=out/(label+"-replay");control_dir=out/(label+"-control")
            argv=[sys.executable,"-I","-S","-B",str(work/"source"/script),
                  "--basis",str(inputs/"basis"),"--source",str(inputs/"source-current.hepta")]
            if label=="controls":
                argv += ["--expected",str(work/"typed-prefix-f65-v2/result.json")]
            else:
                argv += ["--sha256",scope["source_sha256"],"--functions","3752",
                         "--canonical",str(inputs/"source-canonical.hepta")]
            if label=="partition":argv += ["--checker",str(work/"source/predicates_kind_partition.py")]
            argv += ["--output",str(result_dir)]
            command=[sys.executable,"-I","-S","-B",str(work/"source/supervise_prefix.py"),
                     "--control",str(control_dir),"--"]+argv
            began=time.monotonic()
            stdout_path=out/(label+"-supervisor.stdout.bin");stderr_path=out/(label+"-supervisor.stderr.bin")
            with stdout_path.open("xb") as stdout,stderr_path.open("xb") as stderr:
                child=subprocess.Popen(command,stdout=stdout,stderr=stderr);code=child.wait()
            terminal=dict(argv=command,pid=child.pid,exit_code=code,elapsed_seconds=time.monotonic()-began,
                stdout_eof=True,stderr_eof=True,stdout=pin(stdout_path),stderr=pin(stderr_path))
            save(out/(label+"-supervisor-terminal.json"),terminal)
            need(code==expected_code and terminal["stderr"]["bytes"]==0,"fresh exact expected process outcome")
            terminal_check(control_dir,expected_code)
            original_folder=work/old_result
            outputs=[]
            compare_files=["report.json"] if label=="controls" else ["report.json","complete-exception-observations.json"]
            for name in compare_files:
                original=(original_folder/name).read_bytes();actual=(result_dir/name).read_bytes()
                need(actual==original,"whole replay output equality: "+label+"/"+name)
                outputs.append(dict(path=name,**pin(result_dir/name),whole_byte_equal=True))
            if label!="controls":
                original=(original_folder/"result.json").read_bytes();actual=(result_dir/"result.json").read_bytes()
                value=json.loads(actual)
                need(value["status"]==expected_status,"original expected status retained")
                if expected_code==0:
                    need(actual==original,"whole positive result equality")
                    outputs.append(dict(path="result.json",**pin(result_dir/"result.json"),whole_byte_equal=True))
                else:
                    need(value["result"]["exception"]=="ValueError","actual preserved refusal is ValueError")
                    trace=value["result"]["traceback"]
                    for before,after in path_map.items():trace=trace.replace(after,before)
                    value["result"]["traceback"]=trace
                    normalized=json.dumps(value,indent=2,sort_keys=True).encode()+b"\n"
                    need(normalized==original,"whole expected-failure result agrees after only explicit directory relocation")
                    outputs.append(dict(path="result.json",original=pin(original_folder/"result.json"),
                        fresh=pin(result_dir/"result.json"),whole_equal_after_exact_traceback_path_relocation=True,
                        allowed_path_map=path_map,normalized_sha256=sha(normalized)))
                old_bodies={p.name:p.read_bytes() for p in (original_folder/"observed-bodies").glob("*")}
                new_bodies={p.name:p.read_bytes() for p in (result_dir/"observed-bodies").glob("*")}
                expected_names={n+".hepta" for n in json.loads((original_folder/"report.json").read_text())["observed_functions"]}
                need(set(old_bodies)==set(new_bodies)==expected_names,"exact complete observed body inventory, including the empty set")
                need(new_bodies==old_bodies,"every complete observed body unchanged")
            else:
                need(json.loads((result_dir/"report.json").read_text())["status"]==expected_status,"control status")
                original_controls={p.relative_to(original_folder/"control-sources").as_posix():p.read_bytes()
                    for p in (original_folder/"control-sources").rglob("*") if p.is_file()}
                fresh_controls={p.relative_to(result_dir/"control-sources").as_posix():p.read_bytes()
                    for p in (result_dir/"control-sources").rglob("*") if p.is_file()}
                need(fresh_controls==original_controls,"every original counterexample and isolated mutant source reproduced")
            custody=check_input_custody(original_folder,result_dir)
            save(out/(label+"-complete-input-comparison.json"),dict(files=custody,count=len(custody)))
            replay.append(dict(name=label,expected_exit_code=expected_code,actual_exit_code=code,
                               original_status=expected_status,outputs=outputs,complete_input_count=len(custody)))
        recheck()
        report=dict(schema="heptatorch.current-predicate-prefix.portable-review.v1",
            status="PASS_COMPLETE_RECOVERY_AND_INDEPENDENT_PREFIX_REPLAY",
            original_member_count=len(rows),original_logical_bytes=manifest["logical_bytes"],
            archive=transport["archive"],raw_tar=transport["raw_tar"],
            complete_bytes_modes_and_new_physical_identities_checked=True,replay=replay,
            source_sha256=scope["source_sha256"],source_functions=3752,word_size_bits=64,
            prefix_cases=24,negative_controls=18,positive_expression_cells=47,
            preserved_expected_failures=3,old_api_or_preflight_callback_modified=False,
            frozen_GuardVM_modified=False,source33_qualified=False,original35_qualified=False,
            population_provenance_complete=False,owner_geometry_complete=False,
            full_predicate_population_qualified=False,default_promoted=False,full_rewrite_qualified=False,
            native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-start)
        save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except Exception as error:
        save(out/"failure.json",dict(status="FAIL",exception=type(error).__name__,
            message=str(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start))
        raise
if __name__=="__main__":main()
