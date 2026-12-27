#!/usr/bin/env python3
"""Verify cached source/record bytes only. This does not run HIA or native code."""
import argparse, hashlib, json
from pathlib import Path

EXPECTED = {"view":{"bytes":540301,"sha256":"941024a0a8b44298abd15c4f893ef5db845c419986553b4b2e42b7daf6969b49","git_blob_sha1":"26bd90be21f51f2b627f62d3e5d68d7dc273cbbe"},"shared":{"bytes":230219,"sha256":"37528a489a261faf0c0aeff87186f860332c7e46d4aa640fe1cf846c2f6bb37e","git_blob_sha1":"e257098f3ee359ca65474e9d5d639ea934bdf714"}}

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def exact(raw, expected):
    assert identity(raw)==expected,(identity(raw),expected)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--view",type=Path,required=True)
    p.add_argument("--shared",type=Path,required=True)
    a=p.parse_args()
    vr=a.view.read_bytes();sr=a.shared.read_bytes()
    exact(vr,EXPECTED["view"]);exact(sr,EXPECTED["shared"])
    v=json.loads(vr);s=json.loads(sr)
    exact(v["base_source_index"]["whole_utf8"].encode(),{k:v["base_source_index"][k]for k in EXPECTED["view"]})
    assert v["status"]=="DRAFT_ONLY_NO_PARSER_COLD_OR_NATIVE_EXECUTION"
    assert len(v["product_changes"]["functions"])==11
    for name,row in v["product_changes"]["functions"].items():
        b=row["before_utf8"];after=row["after_utf8"]
        exact(b.encode(),row["before"]);exact(after.encode(),row["after"])
        cur=b
        for edit in row["exact_edits"]:
            assert cur.count(edit["before"])==1,name
            cur=cur.replace(edit["before"],edit["after"],1)
        assert cur==after,name
        for edit in reversed(row["exact_edits"]):
            assert cur.count(edit["after"])==1,name
            cur=cur.replace(edit["after"],edit["before"],1)
        assert cur==b,name
    for key in ("new_source_helper","shared_type_helper_draft"):
        row=v["product_changes"][key]
        exact(row["whole_utf8"].encode(),{k:row[k]for k in EXPECTED["view"]})
    for key,body in (("controller","whole_utf8"),("request","whole_stdin_utf8"),("shared_helper","whole_utf8")):
        row=s[key];exact(row[body].encode(),{k:row[k]for k in EXPECTED["view"]})
    launch=s["exact_submitted_launch"]
    assert launch["args"]==["-I","-S","-B","-c",s["controller"]["whole_utf8"]]
    assert launch["stdin"]==s["request"]["whole_stdin_utf8"]
    assert launch["timeout_seconds"]==180 and launch["memory_max_bytes"]==2147483648
    for rows in s["original_API_response_texts"].values():
        for row in rows:exact(row["whole_response_text"].encode(),{k:row[k]for k in EXPECTED["view"]})
    status=json.loads(s["original_API_response_texts"]["status"][0]["whole_response_text"])
    assert status["job_id"]=="1a2b7bb91bd-d253-3e0db"
    assert status["launch_nonce"]=="fd5073d67d44aefce571fdade278ab5f"
    assert status["state"]=="succeeded" and status["exit_code"]==0
    assert status["output_complete"] and status["output_durable"] and not status["timed_out"]
    assert status["log_bytes"]=={"stdout":{"seen":1120,"stored":1120},"stderr":{"seen":0,"stored":0}}
    for row in s["cached_full_original_half18_bodies"].values():
        exact(row["whole_utf8"].encode(),{k:row[k]for k in EXPECTED["view"]})
    assert all(not row["whole_bytes_cached"]for row in s["unavailable_full_remote_documents"])
    assert s["limits_and_scope"]["cold_execution"]is None
    assert s["limits_and_scope"]["native_execution"]is None
    assert s["limits_and_scope"]["native_image_bytes"]is None
    assert not s["limits_and_scope"]["raw_six_original_files_collected"]
    print(json.dumps(dict(status="VERIFIED_CACHED_BYTES_AND_EXACT_FUNCTION_INVERSIONS_ONLY",functions=11,recorded_remote_static_exit=0,remote_full_proof_bytes_present=False,native_executed=False,source32_draft_qualified=False),sort_keys=True))

if __name__=="__main__":
    main()
