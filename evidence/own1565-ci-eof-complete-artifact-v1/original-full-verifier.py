#!/usr/bin/env python3
"""Verify all original public Git JSON bodies, reconstruct their exact wire bytes, and stream full XZ/ZIP."""
import base64, hashlib, json, lzma
from pathlib import Path
ROOT=Path("/var/tmp/heptatorch_runtime_v278/ci-eof-production49388401217-v1/binary-git-parts-v1")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                git_blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def encoded_content(binary):
    s=base64.b64encode(binary).decode("ascii")
    return "\n".join(s[i:i+60] for i in range(0,len(s),60))+"\n"
m=json.loads((ROOT/"local-parts-manifest.json").read_bytes())
rows=[];position=0;xz_hash=hashlib.sha256();zip_hash=hashlib.sha256();zip_count=0
decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256*1024*1024)
with Path(m["original_xz"]["path"]).open("rb") as xz_original,Path(m["original_zip"]["path"]).open("rb") as zip_original:
    for p in m["parts"]:
        label="part-%02d"%p["index"]
        assert p["offset"]==position and p["bytes"]<=4194304
        raw=(ROOT/"readbacks"/(label+".response.json")).read_bytes()
        receipt=json.loads((ROOT/"readbacks"/(label+".receipt.json")).read_bytes())
        assert pin(raw)==receipt["raw_response"] and receipt["full_EOF"] and receipt["response_status"]==200
        obj=json.loads(raw)
        b=base64.b64decode("".join(obj["content"].splitlines()),validate=True)
        assert pin(b)==receipt["binary"]=={k:p[k] for k in ("bytes","sha256","git_blob")}
        assert b==Path(p["local_path"]).read_bytes()==xz_original.read(len(b))
        content=encoded_content(b)
        assert content==obj["content"],"exact GitHub60-column base64 representation"
        token=json.dumps(content,ensure_ascii=True).encode()
        assert raw.count(token)==1
        start=raw.index(token);prefix=raw[:start];suffix=raw[start+len(token):]
        assert prefix+json.dumps(encoded_content(b),ensure_ascii=True).encode()+suffix==raw
        rows.append(dict(index=p["index"],offset=p["offset"],bytes=p["bytes"],sha256=p["sha256"],
                         git_blob=p["git_blob"],path="artifact.zip.xz.parts/"+label+".bin",
                         raw_response=pin(raw),raw_response_prefix_base64=base64.b64encode(prefix).decode(),
                         raw_response_suffix_base64=base64.b64encode(suffix).decode(),
                         raw_response_content_encoding="base64;60columns;LFafterEveryLine;JSONStringEscapes",
                         full_readback_receipt=receipt))
        xz_hash.update(b);position+=len(b)
        pending=b
        while True:
            out=decoder.decompress(pending,max_length=1024*1024);pending=b""
            assert out==zip_original.read(len(out))
            zip_hash.update(out);zip_count+=len(out)
            assert zip_count<=m["original_zip"]["bytes"]
            if decoder.eof or decoder.needs_input:break
        assert not decoder.unused_data
    assert not xz_original.read(1) and not zip_original.read(1)
assert decoder.eof and position==m["original_xz"]["bytes"] and xz_hash.hexdigest()==m["original_xz"]["sha256"]
assert zip_count==m["original_zip"]["bytes"] and zip_hash.hexdigest()==m["original_zip"]["sha256"]
report=dict(schema="heptatorch.actual-ci-binary-git-parts-complete.v1",
    status="PASS_ALL_SEVEN_REMOTE_BINARY_BODIES_AND_COMPLETE_XZ_ZIP_IDENTITY",
    repository="TrillionniumFoundation/HeptaTorch",
    original_run=49388401217,original_run_attempt=1,original_artifact=16808416202,
    source_head="39c659fee2008851eb4bda1057c3ca0be7809249",
    xz=dict(bytes=position,sha256=xz_hash.hexdigest()),
    zip=dict(bytes=zip_count,sha256=zip_hash.hexdigest()),
    maximum_part_bytes=4194304,parts=rows,
    raw_api_responses_reconstructible_exactly=True,
    xz_decoder_eof=True,xz_unused_data_bytes=0,xz_dictionary_memory_limit=268435456,
    zip_verified_against_original_file_byte_for_byte=True,
    original_zip_or_xz_deleted=False,new_workflow=False,new_H=False,ref_modified=False)
out=ROOT/"complete-binary-git-manifest.json"
with out.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":report["status"],"manifest":pin(out.read_bytes()),"parts":len(rows),
                  "xz":report["xz"],"zip":report["zip"]},sort_keys=True))
