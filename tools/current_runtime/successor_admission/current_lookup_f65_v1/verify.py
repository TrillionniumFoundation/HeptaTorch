"""Restore all original bytes/modes, then replay the frozen source checks."""
import argparse,base64,gzip,hashlib,json,os,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath

def need(value,message):
    if not value:raise ValueError("current lookup recovery: "+message)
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
        need(manifest["schema"]=="heptatorch.current-lookup.complete-originals.v1"
             and transport["schema"]=="heptatorch.current-lookup.transport.v1","exact package schemas")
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
        for path in (here/"source").glob("*.py"):
            need(path.read_bytes()==(originals/"source"/path.name).read_bytes(),"exposed source equals original")
        need((here/"PROOF.md").read_bytes()==(originals/"PROOF.md").read_bytes(),"whole theorem text")
        for folder in ("actual-v1","control-v1","prefix-actual-v1","prefix-control-v1"):
            for path in (here/"evidence"/folder).iterdir():
                need(path.is_file() and path.read_bytes()==(originals/folder/path.name).read_bytes(),
                     "published evidence equals complete original")
        def terminal_check(folder):
            terminal=json.loads((folder/"terminal.json").read_text())
            need(terminal["exit_code"]==0 and not terminal["timed_out"]
                 and terminal["stdout_eof"] and terminal["stderr_eof"]
                 and terminal["stderr"]["bytes"]==0,"complete successful terminal")
            for stream in ("stdout","stderr"):
                need(pin(folder/(stream+".bin"))==terminal[stream],"whole process stream")
        for folder in ("control-v1","prefix-control-v1"):terminal_check(originals/folder)
        for field in ("source33_qualified","original35_qualified","population_provenance_complete",
                      "owner_geometry_complete","default_promoted","full_rewrite_qualified","native_executed","Torch_executed"):
            need(scope[field] is False,"qualification boundary remains false")
        proof=json.loads((originals/"actual-v1/proof.json").read_text())
        need(proof["source_sha256"]=="f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903"
             and proof["source_functions"]==3752,"exact current source")
        need(len(proof["original_gate_rejections"])==2
             and all(r["outcome"]=="REJECTED" for r in proof["original_gate_rejections"]),"original refusals retained")
        negative=json.loads((originals/"actual-v1/controls.json").read_text())
        need(negative["count"]==26 and len(negative["controls"])==26
             and all(r["outcome"]=="REJECTED" for r in negative["controls"]),"every original control rejected")
        for name,relative in (("proof","actual-v1/proof.json"),("controls","actual-v1/controls.json"),
                              ("prefix_proof","prefix-actual-v1/proof.json")):
            need(pin(originals/relative)==scope[name],"full scope proof pin")
        replay=[]
        for label,script,old_folder,expected_files in (
            ("main","run.py","actual-v1",("proof.json","controls.json")),
            ("prefix","prove_error_prefix.py","prefix-actual-v1",("proof.json",))):
            result_dir=out/(label+"-replay");control_dir=out/(label+"-control")
            command=[sys.executable,"-I","-S","-B",str(originals/"source/supervise.py"),
                "--control",str(control_dir),"--",sys.executable,"-I","-S","-B",
                str(originals/"source"/script),"--inputs",str(originals/"inputs"),"--output",str(result_dir)]
            began=time.monotonic()
            stdout_path=out/(label+"-supervisor.stdout.bin")
            stderr_path=out/(label+"-supervisor.stderr.bin")
            with stdout_path.open("xb") as stdout,stderr_path.open("xb") as stderr:
                child=subprocess.Popen(command,stdout=stdout,stderr=stderr);code=child.wait()
            terminal=dict(argv=command,pid=child.pid,exit_code=code,elapsed_seconds=time.monotonic()-began,
                stdout_eof=True,stderr_eof=True,stdout=pin(stdout_path),stderr=pin(stderr_path))
            save(out/(label+"-supervisor-terminal.json"),terminal)
            need(code==0 and terminal["stderr"]["bytes"]==0,"independent source replay terminal")
            terminal_check(control_dir)
            whole=[]
            for name in expected_files:
                original=(originals/old_folder/name).read_bytes();actual=(result_dir/name).read_bytes()
                need(actual==original,"whole replay output bytes agree: "+label+"/"+name)
                whole.append(dict(path=name,bytes=len(actual),sha256=sha(actual),whole_byte_equal=True))
            replay.append(dict(name=label,exit_code=code,outputs=whole,newly_measured_input_identities=True))
        recheck()
        report=dict(status="PASS_COMPLETE_RECOVERY_AND_INDEPENDENT_SOURCE_REPLAY",
            original_member_count=len(rows),original_logical_bytes=manifest["logical_bytes"],
            archive=transport["archive"],raw_tar=transport["raw_tar"],
            complete_bytes_modes_and_new_physical_identities_checked=True,replay=replay,
            source_sha256=scope["source_sha256"],source_functions=3752,selector_cells=16,
            main_negative_controls=26,prefix_negative_controls=1,readonly_unique_functions=15,
            old_api_and_old_lookup_rejections_preserved=2,old_api_or_preflight_callback_modified=False,
            source33_qualified=False,original35_qualified=False,population_provenance_complete=False,
            owner_geometry_complete=False,default_promoted=False,full_rewrite_qualified=False,
            native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-start)
        save(out/"report.json",report)
        print(json.dumps(report,sort_keys=True),flush=True)
    except Exception as error:
        save(out/"failure.json",dict(status="FAIL",exception=type(error).__name__,
            message=str(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start))
        raise
if __name__=="__main__":main()
