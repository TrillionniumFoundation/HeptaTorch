"""Reconstruct only the complete historical custody bytes from archived parts."""
import base64
import hashlib
import json
from pathlib import Path
import zlib

ROOT = Path("/dev/shm/heptatorch-owner-div48-readback-r154-v1/custody")
MANIFEST_SHA = "d4ab4c3440c80db06dfdc26b9891aa7ee2fc31dcf15dc155d2952e138833a7eb"
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def git_blob(raw):
    return hashlib.sha1(("blob " + str(len(raw)) + "\0").encode() + raw).hexdigest()
def main():
    mraw=(ROOT/"portable-manifest.json").read_bytes()
    assert pin(mraw)["sha256"]==MANIFEST_SHA
    manifest=json.loads(mraw);parts=[];inputs={}
    assert len(manifest["parts"])==43
    for row in manifest["parts"]:
        path=ROOT/row["path"];raw=path.read_bytes()
        assert pin(raw)=={k:row[k] for k in ("bytes","sha256")} and git_blob(raw)==row["blob"]
        assert raw.endswith(b"\n") and raw.count(b"\n")==1
        decoded=base64.b64decode(raw[:-1],validate=True)
        assert pin(decoded)=={k:row["raw"][k] for k in ("bytes","sha256")} and git_blob(decoded)==row["raw"]["blob"]
        parts.append(decoded);inputs[str(path)]=pin(raw)
    compressed=b"".join(parts)
    assert pin(compressed)=={k:manifest["gzip"][k] for k in ("bytes","sha256")} and git_blob(compressed)==manifest["gzip"]["blob"]
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
    raw=decoder.decompress(compressed,12636110)+decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert pin(raw)=={k:manifest["original_custody"][k] for k in ("bytes","sha256")}
    assert git_blob(raw)==manifest["original_custody"]["blob"]
    value=json.loads(raw)
    assert value["files"]==17467 and value["official_members"]==12567
    assert value["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"
    assert value["all_complete_inputs_unchanged"] is True
    out=ROOT/"complete-private-custody.json";out.write_bytes(raw);assert out.read_bytes()==raw
    for path,expected in inputs.items():assert pin(Path(path).read_bytes())==expected
    assert (ROOT/"portable-manifest.json").read_bytes()==mraw
    report=dict(status="PASS_COMPLETE_HISTORICAL_CUSTODY_BYTES_FROM43_PARTS",
                manifest=pin(mraw),parts=inputs,complete_gzip=pin(compressed),complete_custody=pin(raw),
                calculated_original_git_blob=git_blob(raw),all_inputs_reread_unchanged=True,
                current_installation_rescanned=False,reference_executed=False,native_executed=False,
                every_custody_entry_semantically_verified_here=False)
    (ROOT/"readback.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","complete_custody","calculated_original_git_blob")}))
if __name__=="__main__":
    main()
