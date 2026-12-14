#!/usr/bin/env python3
"""Restore exactly69 existing evidence files; no subprocess or tensor execution."""
from pathlib import Path
import base64, hashlib, json, zlib
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"restored"
def need(ok,msg):
    if not ok: raise AssertionError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def git(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def pinned(path,pin):
    b=path.read_bytes()
    need(len(b)==pin["bytes"] and sha(b)==pin["sha256"] and git(b)==pin["git_blob_sha1"],"whole immutable input "+str(path))
    return b
def one_text(sdk):
    need(sdk.get("isError") is not True,"successful original read SDK")
    a=[c["text"] for c in sdk["content"] if c["type"]=="text"]
    need(len(a)==1,"one complete original SDK text")
    return a[0]
manifest_raw=pinned(ROOT/"manifest.json",dict(bytes=3669,sha256="d254e41c3bdb6939acae713c3a908bfbbbe8729ebcf622883eed4d70ccad4a17",git_blob_sha1="11c475b04d14967c54b3dde0b9b20d00c4004569"))
manifest=json.loads(manifest_raw)
index_raw=pinned(ROOT/"index.json",manifest["index"])
index=json.loads(index_raw)
need(index["original_files"]==69 and index["original_bytes"]==6847666 and len(index["files"])==69,"complete original union")
need(index["original_files_unchanged"] is True and index["product_or_reference_reexecuted"] is False,"read-only scope")
parts={}
original_groups=[]
for spec in manifest["groups"]:
    raw=pinned(ROOT/("group-"+str(spec["group"])+".json"),spec)
    group=json.loads(raw)
    need(group["group"]==spec["group"],"original group identity")
    text=one_text(group["original_SDK"])
    need(text==group["original_SDK_text"],"unaltered original SDK text")
    packet=json.loads(text)
    need(packet["truncated"] is False and len(packet["files"])==spec["parts"],"complete group")
    need([x["path"] for x in packet["files"]]==group["request"]["paths"],"original requested file order")
    for f in packet["files"]:
        b=f["text"].encode()
        need(f["eof"] is True and len(b)==f["size"] and sha(b)==f["sha256"],"full original part")
        need(f["path"] not in parts,"unique read part")
        v=[int(x) for x in f["version"].split(":")]
        need(len(v)==5 and v[2]==len(b),"part original version size")
        parts[f["path"]]=(b,f)
    original_groups.append(dict(group=spec["group"],files=len(packet["files"]),original_tool=group["tool"]))
need(len(parts)==88,"all88 original parts")
need(not OUT.exists(),"fresh reconstruction destination")
OUT.mkdir()
prefix="/home/qq/heptatorch-work/20261210-96be4b2d/tensor-data-alias1493-fixed3-qualification-v1/native-v1/"
used=set()
rows=[]
compressed_total=0
historical=0
for item in index["files"]:
    original=item["original"]
    need(item["codec"]=="zlib-base64" and item["full_stream_roundtrip"] is True,"original codec")
    version=[int(x) for x in original["version"].split(":")]
    identity=item["original_identity"]
    need(version==[identity["device"],identity["inode"],identity["bytes"],identity["mtime_ns"],identity["ctime_ns"]],"lossless original identity")
    need(identity["type"]==32768 and identity["links"]==1 and identity["mode"]==original["mode"]==384,"original regular single-link0600")
    chunks=[]
    offset=0
    for number,p in enumerate(item["parts"]):
        need(p["index"]==number and p["offset"]==offset and p["mode"]==384,"contiguous original part")
        b,physical=parts[p["path"]]
        need(p["path"] not in used,"unique original part use")
        used.add(p["path"])
        need(len(b)==p["bytes"] and sha(b)==p["sha256"],"original part index binding")
        decoded=base64.b64decode(b,validate=True)
        need(base64.b64encode(decoded)==b and len(decoded)==p["raw_bytes"] and sha(decoded)==p["raw_sha256"],"complete canonical part decode")
        need(len(decoded)<=index["raw_part_max_bytes"] and len(b)<=index["base64_part_max_bytes"],"part limits unchanged")
        offset+=len(decoded);chunks.append(decoded)
    compressed=b"".join(chunks)
    need(len(compressed)==item["compressed_bytes"] and sha(compressed)==item["compressed_sha256"],"whole compressed stream")
    decoder=zlib.decompressobj()
    body=decoder.decompress(compressed,original["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one complete zlib stream with EOF")
    need(len(body)==original["bytes"]==identity["bytes"] and sha(body)==original["sha256"],"entire original physical body")
    need(original["path"].startswith(prefix),"fixed original source root")
    rel=original["path"][len(prefix):]
    rp=Path(rel)
    need(not rp.is_absolute() and ".." not in rp.parts and rel not in [x["relative_path"] for x in rows],"safe unique evidence path")
    dest=OUT/rp;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb") as f:f.write(body)
    need(dest.read_bytes()==body,"complete local reconstruction readback")
    current=item["version_origin"]=="new-current-identity-bound-to-entire-original-manifest-row"
    old=item["version_origin"]=="predeclared-original-physical-version"
    need(current or old,"explicit original identity provenance")
    historical+=old
    compressed_total+=len(compressed)
    rows.append(dict(relative_path=rel,original_path=original["path"],bytes=len(body),sha256=sha(body),original_version=original["version"],version_origin=item["version_origin"]))
need(used==set(parts) and len(rows)==69 and sum(x["bytes"] for x in rows)==6847666,"complete no-extra union")
need(historical==6 and compressed_total==989134,"six predeclared identities and full compressed bytes")
main=(OUT/"report.json").read_bytes()
need(len(main)==215477 and sha(main)=="bca651a0b1d6ef6ff85fcfdf1de3b093c9d1f818b44a8d46d6129dbcd0656b5c","original main report")
report=dict(schema="heptatorch.root.fixed3-native156c4.complete69-restoration.v1",status="PASS_ALL88_ORIGINAL_PARTS_AND69_COMPLETE_PHYSICAL_BODIES",original_native_job=index["original_native_job"],readonly_transport_job=manifest["transport_job"],original_groups=original_groups,parts=88,files=69,original_bytes=6847666,compressed_bytes=compressed_total,predeclared_original_physical_versions=6,new_current_versions_bound_to_entire_frozen_manifest=63,lossless_nanosecond_identity_comparisons=True,complete_zlib_EOF_and_no_tail=True,product_or_reference_executed=False,original_files=rows)
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (ROOT/"root-restoration-report.json").open("xb") as f:f.write(data)
print(json.dumps(dict(status=report["status"],files=69,parts=88,bytes=len(data),sha256=sha(data),report=str(ROOT/"root-restoration-report.json")),sort_keys=True))
