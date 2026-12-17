"""Tiny offline checks of new provenance predicates; never admits a real wheel."""
import copy,json
from pathlib import Path
def check(p,out):
    records=[];W=p.OUTPUT
    def reject(name,fn):
        try:fn()
        except ValueError as error:records.append(dict(name=name,status="EXPECTED_REJECTION",error=str(error)))
        else:raise AssertionError("invalid W3 provenance accepted "+name)
    old=dict(index=0,provenance=dict(kind="REUSED_COMPLETE_V3_SUCCESS",
        origin_directory="/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3/parts/0000",new_attempts=[]))
    assert p.attempt_shape(old,W)==[]
    def step(number,status):
        return dict(attempt=number,status=status,directory=str(W/"attempts/0068"/f"{number:02d}"/"parts/0068"))
    row=dict(index=68,provenance=dict(kind="NEW_ACTUAL_ORIGINAL_URL_GET",
        origin_directory=str(W/"attempts/0068/00/parts/0068"),new_attempts=[step(0,"PASS_EXACT_OFFICIAL_RANGE_BYTES")]))
    assert len(p.attempt_shape(row,W))==1
    retry=copy.deepcopy(row);retry["provenance"]["origin_directory"]=str(W/"attempts/0068/01/parts/0068")
    retry["provenance"]["new_attempts"]=[step(0,"FAIL_NEW_ATTEMPT_RETAINED"),step(1,"PASS_EXACT_OFFICIAL_RANGE_BYTES")]
    assert len(p.attempt_shape(retry,W))==2
    records.append(dict(name="exact-old195-and-bounded-new-attempt-shapes",status="PASS_EXPLICIT_TINY_ROWS"))
    bad=copy.deepcopy(old);bad["index"]=68
    reject("failed-old68-cannot-be-reused",lambda:p.attempt_shape(bad,W))
    bad=copy.deepcopy(row);bad["provenance"]["origin_directory"]+="-other"
    reject("different-origin-than-final-attempt",lambda:p.attempt_shape(bad,W))
    bad=copy.deepcopy(row);bad["provenance"]["new_attempts"]=[step(0,"FAIL_NEW_ATTEMPT_RETAINED"),step(1,"FAIL_NEW_ATTEMPT_RETAINED"),step(2,"PASS_EXACT_OFFICIAL_RANGE_BYTES")]
    reject("third-attempt",lambda:p.attempt_shape(bad,W))
    bad=copy.deepcopy(row);bad["provenance"]["new_attempts"][0]["directory"]=str(W/"attempts/0009/00/parts/0009")
    reject("wrong-actual-request-directory",lambda:p.attempt_shape(bad,W))
    bad=copy.deepcopy(retry);bad["provenance"]["new_attempts"][0]["status"]="PASS_EXACT_OFFICIAL_RANGE_BYTES"
    reject("unexplained-earlier-success",lambda:p.attempt_shape(bad,W))
    good=dict(attempt=0,status="FAIL_NEW_ATTEMPT_RETAINED",exception_type="ValueError",
        error="range reached EOF at exact requested length",retry_reason="SHORT_BODY_EOF",finite_next_attempt_allowed=True)
    assert p.allowed_failure(good)
    invalid=[
      dict(good,error="same previously observed strong official ETag"),
      dict(good,exception_type="HTTPError",retry_reason="CONNECTION_FAILURE"),
      dict(good,exception_type="OSError",error="[Errno 28] No space left on device",retry_reason="CONNECTION_FAILURE"),
      dict(good,exception_type="SSLCertVerificationError",retry_reason="CONNECTION_FAILURE")]
    assert all(not p.allowed_failure(v) for v in invalid)
    records.append(dict(name="identity-HTTP-disk-certificate-never-retryable",status="PASS_ALL_FOUR_REFUSALS"))
    b,r,unused=p.load_range();directory=out/"actual-tiny-failed-attempt";directory.mkdir()
    (directory/"part.bin").write_bytes(b"ab")
    failure=dict(status="FAIL_RANGE_PRESERVED",index=68,start=0,end=3,
        traceback="Traceback (most recent call last):\n  explicit offline fixture\nValueError: range reached EOF at exact requested length\n",
        partial_identity=b.identity(directory/"part.bin"))
    r.save(directory/"failure.json",failure);r.save(directory/"request.json",r.expected_request(b,68,0,3))
    r.save(directory/"response.json",dict(status=206,final_url=b.URL,
        exact_required_headers={"Content-Range":f"bytes 0-3/{b.EXPECTED_BYTES}","Content-Length":"4","ETag":b.ETAG}))
    good["directory"]=str(directory)
    proof=p.validate_failure(directory,good,68,0,3,b,r)
    assert proof["complete_failure"]==failure
    records.append(dict(name="all-original-failed-files-and-partial-bytes",status="PASS_ACTUAL_TINY_FILE_READS"))
    (directory/"part.bin").write_bytes(b"ac")
    reject("changed-retained-failed-body",lambda:p.validate_failure(directory,good,68,0,3,b,r))
    records.append(dict(name="scope",status="NO_HTTP_NO_PIP_NO_TORCH_NO_WHOLE_WHEEL_ADMISSION"))
    return records
