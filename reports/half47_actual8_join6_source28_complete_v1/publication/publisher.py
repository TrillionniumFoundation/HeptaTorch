#!/usr/bin/env python3
"""Publish only immutable Git blobs from a fixed complete physical evidence map."""
import base64,hashlib,json,re,stat,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:f.write(raw)
    return pin(raw)
def stable(path,expected=None):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary exact local input")
    raw=path.read_bytes();b=path.lstat()
    fields=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns]
    need(fields(a)==fields(b) and len(raw)==b.st_size,"complete stable local input")
    actual=dict(**pin(raw),physical_mode=stat.S_IMODE(b.st_mode),identity=fields(b))
    if expected:
        need(all(actual[k]==expected[k] for k in ("bytes","sha256","blob")),"whole expected local input bytes")
        if "physical_mode" in expected:need(actual["physical_mode"]==expected["physical_mode"],"whole original local mode")
    return raw,actual
def main():
    args=json.load(sys.stdin)
    need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"actual isolated immutable publisher")
    need(sys.orig_argv[-2:]==["-c",args["controller_source"]],"actual complete publisher source")
    out=Path(args["output"]);out.mkdir(parents=True,exist_ok=False)
    (out/"publisher.py").write_text(args["controller_source"])
    save(out/"request.json",args)
    results=[];verified={};local={}
    report=dict(status="RUNNING",ref_updates_attempted=0,credential_values_read_or_printed_by_program=False,
        existing_gh_authentication_used=True,automatic_retry=False,new_numerical_execution=False)
    def request(command,directory):
        need(command[:2]==["/usr/bin/gh","api"],"only existing official gh api command")
        directory.mkdir()
        save(directory/"request.json",dict(argv=command,cwd=str(out),environment_policy="inherit current authorized gh environment; no credential readout",timeout_seconds=180))
        start=time.monotonic()
        child=subprocess.Popen(command,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        timed=False
        try:stdout,stderr=child.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            timed=True;child.kill();stdout,stderr=child.communicate(timeout=15)
        (directory/"stdout").write_bytes(stdout);(directory/"stderr").write_bytes(stderr)
        receipt=dict(argv=command,cwd=str(out),pid=child.pid,exit_code=child.returncode,
            elapsed_seconds=time.monotonic()-start,timed_out=timed,stdout_EOF=True,stderr_EOF=True,
            stdout=pin(stdout),stderr=pin(stderr))
        save(directory/"receipt.json",receipt)
        need(child.returncode==0 and not timed,"immutable Git command failed; original streams retained at "+str(directory))
        return stdout,receipt
    def roundtrip(raw,label):
        expected=pin(raw);blob=expected["blob"]
        if blob in verified:
            need(expected==verified[blob]["pin"],"cached full Git bytes match every duplicate input")
            return verified[blob]
        directory=out/"transactions"/blob;directory.mkdir(parents=True)
        payload=directory/"body.json"
        save(payload,dict(content=base64.b64encode(raw).decode("ascii"),encoding="base64"))
        command=["/usr/bin/gh","api","--method","POST","/repos/TrillionniumFoundation/HeptaTorch/git/blobs","--input",str(payload)]
        post,post_receipt=request(command,directory/"POST")
        need(json.loads(post)["sha"]==blob,"created immutable Git SHA equals complete local Git SHA")
        command=["/usr/bin/gh","api","/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+blob]
        get,get_receipt=request(command,directory/"GET")
        value=json.loads(get)
        need(value["sha"]==blob and value["encoding"]=="base64" and value["size"]==len(raw),"complete actual Git blob identity")
        returned=base64.b64decode("".join(value["content"].split()),validate=True)
        need(returned==raw and pin(returned)==expected,"every complete Git GET byte equals fixed local original")
        proof=dict(pin=expected,POST=post_receipt,GET=get_receipt,label=label)
        verified[blob]=proof
        save(directory/"verified.json",proof)
        print(json.dumps(dict(status="VERIFIED_COMPLETE_IMMUTABLE_BLOB",unique=len(verified),blob=blob,bytes=len(raw))),flush=True)
        return proof
    try:
        original=Path(args["prepared_map"])
        original_raw,original_identity=stable(original)
        need(original_identity["sha256"]==args["prepared_map_sha256"],"whole caller-fixed complete prepared map")
        (out/"original-prepared-map.json").write_bytes(original_raw)
        m=json.loads(original_raw)
        need(len(m["files"])==84 and len({r["path"] for r in m["files"]})==84,"fixed all84 prepared path census")
        need(len({r["blob"] for r in m["files"]})==74,"fixed complete unique74 Git byte identities")
        for row in m["files"]:
            need(row["path"].startswith("reports/half47_actual8_join6_source28_complete_v1/") and
                 row["mode"]=="100644" and re.fullmatch("[0-9a-f]{40}",row["blob"]),"exact evidence-only publication scope")
            raw,identity=stable(Path(row["local_path"]),row);raw.decode("utf-8")
            local[row["path"]]=identity
        for row in m["files"]:
            raw,current=stable(Path(row["local_path"]),row)
            need(current==local[row["path"]],"original identity unchanged before publication")
            roundtrip(raw,row["path"])
            results.append(dict(row,complete_POST_GET_verified_here=True))
        for row in m["files"]:
            _,current=stable(Path(row["local_path"]),row)
            need(current==local[row["path"]],"all complete physical original bytes/modes unchanged after full Git readback")
        report.update(status="PASS_ALL84_ORIGINAL_PATHS_74_UNIQUE_COMPLETE_IMMUTABLE_GIT_BLOBS",
            prepared_map=pin(original_raw),original_paths=84,unique_original_blobs=74,
            all_original_bytes_modes_and_identities_unchanged=True,verified_originals=verified,
            complete_original_packages=m["packages"])
        save(out/"report.json",report)
        for path,repo_path in ((out/"publisher.py",args["repo_prefix"]+"/publisher.py"),
            (out/"report.json",args["repo_prefix"]+"/report.json")):
            content,identity=stable(path);roundtrip(content,repo_path)
            results.append(dict(path=repo_path,local_path=str(path),mode="100644",
                physical_mode=identity["physical_mode"],**pin(content),complete_POST_GET_verified_here=True))
        publication=dict(schema="heptatorch.complete-half8-join-source-immutable-Git-publication.v1",
            files=results,all_complete_POST_GET_verified=True,ref_updates_attempted=0,
            prepared_map=pin(original_raw),packages=m["packages"],
            whole_original_qualifications_reexecuted=False,private17467_files_archived=False)
        path=out/"publication-map.json";save(path,publication);content,_=stable(path);roundtrip(content,"complete publication map")
        print(json.dumps(dict(status=report["status"],publication_map=pin(content),files=len(results),main_ref_updated=False)),flush=True)
        return 0
    except BaseException as e:
        failure=dict(status="FAIL_PRESERVED_IMMUTABLE_GIT_PUBLICATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),
            completed_paths=results,verified_blobs=verified,ref_updates_attempted=0,automatic_retry=False)
        save(out/"failure.json",failure)
        print(json.dumps(dict(status=failure["status"],completed_paths=len(results),verified_blobs=len(verified),
            error=failure["error"])),flush=True)
        return 1
if __name__=="__main__":raise SystemExit(main())
