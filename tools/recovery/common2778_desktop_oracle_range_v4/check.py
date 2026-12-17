"""Offline complete-source, short-body, immutable-reuse and finite-attempt controls."""
import argparse,errno,hashlib,http.client,importlib.util,json,os,ssl,sys,threading,types,urllib.error
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,default=HERE/"source-check");a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    def deny(event,args):
        if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn","socket.connect"):
            raise RuntimeError("offline recovery fixture forbids process and network execution")
    sys.addaudithook(deny)
    driver=load(HERE/"run.py","whole_recovery_driver_fixture");b,r,inverse=driver.load_base()
    pins={str(HERE/n):b.identity(HERE/n) for n in ("run.py","recovery.py","original-range.py","check.py")}
    pins.update({str(p):b.identity(p) for p in driver.source_paths()})
    old_failure_controls=driver.prior_controls(b._PRIOR)
    b.check()
    records=[]
    def reject(name,fn,needle=None):
        try:fn()
        except ValueError as error:
            if needle is not None:assert needle in str(error),(name,str(error))
            records.append(dict(name=name,status="EXPECTED_REJECTION",error=str(error)))
        else:raise AssertionError("invalid recovery input admitted: "+name)
    cases=[
        ("short-body",ValueError("range reached EOF at exact requested length"),"SHORT_BODY_EOF"),
        ("incomplete-read",http.client.IncompleteRead(b"x",3),"SHORT_BODY_INCOMPLETE_READ"),
        ("timeout",TimeoutError("fixture"),"CONNECTION_FAILURE"),
        ("wrapped-reset",urllib.error.URLError(ConnectionResetError("fixture")),"CONNECTION_FAILURE"),
        ("wrong-etag",ValueError("same previously observed strong official ETag"),None),
        ("wrong-range",ValueError("exact requested Content-Range and whole length"),None),
        ("wrong-url",ValueError("response remains the exact fixed official URL"),None),
        ("HTTP403",urllib.error.HTTPError(b.URL,403,"fixture",{},None),None),
        ("no-disk",OSError(errno.ENOSPC,"fixture"),None),
        ("certificate",ssl.SSLCertVerificationError("fixture"),None),
        ("unknown-url-error",urllib.error.URLError("not a typed connection error"),None),
        ("cancel",KeyboardInterrupt(),None)]
    for name,error,wanted in cases:
        actual=r.retry_reason(error);assert actual==wanted,(name,actual,wanted)
        records.append(dict(name=name,status="EXACT_CLASSIFICATION",retry_reason=actual))
    def fixture(directory):
        directory.mkdir(parents=True)
        (directory/"part.bin").write_bytes(b"abcd")
        row=dict(status="PASS_EXACT_OFFICIAL_RANGE_BYTES",index=0,start=0,end=3,
            path=str(directory/"part.bin"),identity=b.identity(directory/"part.bin"),started_ns=1,ended_ns=2)
        r.save(directory/"report.json",row);r.save(directory/"request.json",r.expected_request(b,0,0,3))
        r.save(directory/"response.json",dict(status=206,final_url=b.URL,
            exact_required_headers={"Content-Range":f"bytes 0-3/{b.EXPECTED_BYTES}","Content-Length":"4","ETag":b.ETAG}))
        return row
    good=out/"good";fixture(good);old=r.origin(good,b,0,0,3)
    for name in ("wrong-hash","short-bytes","wrong-etag","wrong-range","wrong-url","stale-physical"):
        directory=out/name;fixture(directory)
        if name=="wrong-hash":
            p=directory/"report.json";v=json.loads(p.read_bytes());v["identity"]["sha256"]="0"*64;p.write_text(json.dumps(v))
        elif name=="short-bytes":(directory/"part.bin").write_bytes(b"abc")
        elif name in ("wrong-etag","wrong-range"):
            p=directory/"response.json";v=json.loads(p.read_bytes())
            v["exact_required_headers"]["ETag" if name=="wrong-etag" else "Content-Range"]='"changed"' if name=="wrong-etag" else f"bytes 1-4/{b.EXPECTED_BYTES}"
            p.write_text(json.dumps(v))
        elif name=="wrong-url":
            p=directory/"request.json";v=json.loads(p.read_bytes());v["url"]+="?changed";p.write_text(json.dumps(v))
        else:
            p=directory/"part.bin";s=p.stat();os.utime(p,ns=(s.st_atime_ns,s.st_mtime_ns+1000000))
        reject("origin-"+name,lambda d=directory:r.origin(d,b,0,0,3))
    selected=out/"selected";(selected/"parts").mkdir(parents=True)
    row=r.select(selected,b,0,0,3,good,"REUSED_COMPLETE_V2_SUCCESS",[])
    assert r.origin(good,b,0,0,3)==old
    assert (selected/"parts/0000/part.bin").read_bytes()==b"abcd"
    assert row["provenance"]["original_files"]==old["files"]
    records.append(dict(name="complete-origin-copy-and-preservation",status="PASS_ACTUAL_TINY_FILE_COPIES"))
    def trial(name,errors):
        base=types.SimpleNamespace(**{k:getattr(b,k) for k in ("URL","ETAG","EXPECTED_BYTES","identity","validate_response")})
        calls=[]
        def actual_stub(output,index,start,end,stop):
            calls.append((str(output),index,start,end))
            error=errors[len(calls)-1] if len(calls)<=len(errors) else None
            if error is not None:raise error
            return fixture(output/"parts"/f"{index:04d}")
        base.download_part=actual_stub
        directory=out/name;(directory/"parts").mkdir(parents=True);(directory/"attempts").mkdir()
        fatal=threading.Event();result=None;error=None
        try:result=r.fetch_missing(directory,base,0,0,3,fatal)
        except BaseException as caught:error=caught
        return directory,calls,result,error,fatal
    directory,calls,result,error,fatal=trial("finite-second-success",[ValueError("range reached EOF at exact requested length")])
    assert error is None and len(calls)==2 and len(result["provenance"]["new_attempts"])==2 and not fatal.is_set()
    assert (directory/"attempts/0000/00/classification.json").is_file()
    records.append(dict(name="one-short-body-one-new-success",status="PASS_TWO_REQUEST_ROUTES",requests=2))
    directory,calls,result,error,fatal=trial("finite-exhaustion",[TimeoutError("one"),TimeoutError("two")])
    assert isinstance(error,TimeoutError) and result is None and len(calls)==2 and not fatal.is_set()
    records.append(dict(name="two-failures-no-third-request",status="EXPECTED_FINITE_EXHAUSTION",requests=2))
    directory,calls,result,error,fatal=trial("identity-no-retry",[ValueError("same previously observed strong official ETag")])
    assert isinstance(error,ValueError) and result is None and len(calls)==1 and fatal.is_set()
    records.append(dict(name="identity-mismatch-never-retried",status="EXPECTED_IMMEDIATE_REFUSAL",requests=1))
    assert all(b.identity(Path(path))==pin for path,pin in pins.items())
    result=dict(schema="heptatorch.common2778.range-recovery.source-fixtures.v4",
        status="PASS_COMPLETE_V3_RECOVERY_INVERSE_AND_FIXED_FIVE_RANGE_CONTROLS",
        full_original_inverse=inverse,original_header_corruption_controls=6,additional_controls=records,
        prior_failure_controls=old_failure_controls,source_inputs=pins,HTTP_requests=0,pip_installations=0,native_or_Torch=False,
        download_stubs_explicit=True,whole_wheel_not_admitted_by_tiny_fixtures=True)
    r.save(out/"report.json",result)
    print(json.dumps(dict(status=result["status"],original_header_controls=6,additional_controls=len(records),HTTP_requests=0)),flush=True)
if __name__=="__main__":main()
