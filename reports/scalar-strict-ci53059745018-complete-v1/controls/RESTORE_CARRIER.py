#!/usr/bin/env python3
"""Restore every critical Scalar strict body. No restored code is executed."""
import argparse, base64, hashlib, io, json, lzma, os, stat, tarfile, time
from pathlib import Path, PurePosixPath

T = {"bytes":24172,"sha256":"6f09ae5b01c87c7e688456e64e04605b5825b3a458b2ba79b3979a55b64343b9"}
M = {"bytes":590561,"sha256":"6276b01fb75e48f0a94961409d712e7b7dd28f98831e12edba6dbfc177cc9efd"}
C = {"bytes":16497492,"sha256":"b9f2fd75ebcc8273c17eeb5980e93b172706b9591c3fb2386c12fe7651c4b646"}
A = {"bytes":105758720,"sha256":"5f118d07cf882e8af4c9d376a224087fe7fe2bc312e33c512d382366a04015c3"}

def require(ok, why):
    if not ok:
        raise ValueError(why)

def pin(body):
    return {"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()}

def git(body):
    return hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()

def parse(body):
    def unique(items):
        result = {}
        for k,v in items:
            require(k not in result,"duplicate JSON key")
            result[k] = v
        return result
    return json.loads(body,object_pairs_hook=unique)

def safe(name):
    require(isinstance(name,str) and name and "\0" not in name and "\\" not in name,"invalid path")
    p=PurePosixPath(name)
    require(not p.is_absolute() and str(p)==name and all(x not in ("",".","..") for x in p.parts),"unsafe path")
    return name

def stable(path, expected):
    def version(s):
        return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns
    before=path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"not single-link regular input")
    with path.open("rb") as f:
        require(version(os.fstat(f.fileno()))==version(before),"input open race")
        body=f.read(expected["bytes"]+1)
        require(f.read(1)==b"","input EOF")
        require(version(os.fstat(f.fileno()))==version(before),"input read race")
    require(version(path.lstat())==version(before),"input final race")
    require(pin(body)=={"bytes":expected["bytes"],"sha256":expected["sha256"]},"whole input pin: "+str(path))
    return body,":".join(map(str,version(before)))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True,type=Path)
    p.add_argument("--git-bindings",required=True,type=Path)
    p.add_argument("--git-bindings-bytes",required=True,type=int)
    p.add_argument("--git-bindings-sha256",required=True)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args(); start=time.monotonic()
    require(not a.output.exists(),"refuse existing output")
    tb,tv=stable(a.input/"TRANSPORT.json",T)
    mb,mv=stable(a.input/"BODY_MANIFEST.json",M)
    bp={"bytes":a.git_bindings_bytes,"sha256":a.git_bindings_sha256}
    bb,bv=stable(a.git_bindings,bp)
    tr,m,b=map(parse,(tb,mb,bb))
    require(tr["schema"]=="heptatorch.scalar-strict.complete-body-carrier.v1","transport schema")
    require(tr["carrier"]==C and tr["tar"]==A and tr["manifest"]==M,"transport complete pins")
    require(tr["part_count"]==len(tr["parts"])==63,"all 63 parts")
    require(tr["entity_count"]==693 and tr["object_count"]==278,"fixed population")
    require(tr["logical_bytes"]==142968294 and tr["unique_body_bytes"]==104937467,"fixed population bytes")
    require(b["schema"]=="heptatorch.scalar-strict.complete-git-part-bindings.v1","binding schema")
    require(b["part_count"]==len(b["parts"])==63 and b["transport"]==T and b["manifest"]==M,"binding population/pins")
    require(b["all_complete_git_readback"] is True and b["materialized_from_returned_git_bodies"] is True,"Git origin declaration")
    chunks=[]; actual_parts=[]; offset=0
    for i,(r,g) in enumerate(zip(tr["parts"],b["parts"])):
        require(r["index"]==i and r["offset"]==offset and r["path"]=="parts/part-%03d.json"%i,"part order")
        require(g["index"]==i and g["offset"]==offset and g["raw"]==r["raw"],"Git coordinates")
        require(g["path"].endswith("/carrier/"+r["path"]),"Git repository path")
        require(g["whole_git_readback_equal"] is True and g["materialized_from_complete_git_readback"] is True,"Git whole readback")
        require({"bytes":g["bytes"],"sha256":g["sha256"]}==r["serialized"],"Git serialized pin")
        raw,version=stable(a.input/safe(r["path"]),r["serialized"])
        require(git(raw)==g["git_blob_sha"],"serialized Git blob identity")
        item=parse(raw)
        require(set(item)=={"schema","carrier","index","offset","raw","base64"},"part fields")
        require(item["schema"]=="heptatorch.scalar-strict.complete-body-carrier-part.v1","part schema")
        require(item["carrier"]==C and item["index"]==i and item["offset"]==offset and item["raw"]==r["raw"],"part metadata")
        body=base64.b64decode(item["base64"],validate=True)
        require(pin(body)==r["raw"],"complete decoded part")
        require(len(body)==(262144 if i<62 else C["bytes"]-offset),"part exact length")
        chunks.append(body); offset+=len(body)
        actual_parts.append({"index":i,"path":r["path"],"git_blob_sha":g["git_blob_sha"],"version":version,"serialized":pin(raw),"raw":pin(body),"whole_EOF":True})
    carrier=b"".join(chunks)
    require(offset==C["bytes"] and pin(carrier)==C,"whole carrier")
    d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256*1024*1024)
    tb=d.decompress(carrier,max_length=A["bytes"]+1)
    require(d.eof and d.unused_data==b"" and d.check==lzma.CHECK_CRC64,"one XZ stream complete CRC64/EOF")
    require(pin(tb)==A,"complete decoded TAR")
    require(m["schema"]=="heptatorch.scalar-strict.complete-critical-body-manifest.v1","manifest schema")
    require(m["original_run"]==53059745018 and m["attempt"]==1 and m["original_head"]=="997b01f442ffc7dcd10a81d1599821747114a9c0","fixed run")
    require(m["entity_count"]==len(m["entities"])==693 and m["object_count"]==len(m["objects"])==278,"manifest population")
    objects={safe(r["path"]):r for r in m["objects"]}
    require(len(objects)==278,"unique object paths")
    bodies={}
    with tarfile.open(fileobj=io.BytesIO(tb),mode="r:") as tf:
        members=tf.getmembers()
        require(len(members)==279 and len({x.name for x in members})==279,"TAR exact unique population")
        require({x.name for x in members}==set(objects)|{"MANIFEST.json"},"TAR complete members")
        for item in members:
            safe(item.name)
            require(item.isfile() and not item.linkname and not item.pax_headers,"regular TAR body")
            f=tf.extractfile(item);require(f is not None,"TAR body stream")
            body=f.read(item.size+1)
            require(f.read(1)==b"" and len(body)==item.size,"TAR body EOF")
            if item.name=="MANIFEST.json":
                require(body==mb,"complete internal/external manifest equality")
            else:
                r=objects[item.name]
                require(item.name=="objects/"+r["sha256"]+".bin","content addressed object")
                require(pin(body)=={"bytes":r["bytes"],"sha256":r["sha256"]} and git(body)==r["git_blob_sha"],"whole object body")
                bodies[item.name]=body
    require(sum(map(len,bodies.values()))==m["unique_body_bytes"]==104937467,"all unique object bytes")
    for k in ("all_seven_original_proofs","all_six_complete_mutant_capsules","complete_positive_capsule","complete_independent_git53"):
        require(m[k] is True,"required evidence population: "+k)
    for k in ("native_executed","model_executed","new_combined_image_admitted","runtime_qualified","whole_frontend_qualified","original_whole_290MB_ZIP_carried","original_whole_144MB_readback_ZIP_carried","original_whole_45MB_runtime_ZIP_carried"):
        require(m[k] is False,"scope boundary: "+k)
    paths=[safe(r["path"]) for r in m["entities"]]
    require(len(set(paths))==693 and {r["object"] for r in m["entities"]}==set(objects),"all logical entities and all objects")
    a.output.mkdir(parents=True,exist_ok=False)
    root=a.output/"files";root.mkdir()
    actual=[]
    for r in m["entities"]:
        body=bodies[r["object"]]
        require(pin(body)=={"bytes":r["bytes"],"sha256":r["sha256"]} and git(body)==r["git_blob_sha"],"logical entity pin")
        path=root/r["path"];path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:
            require(f.write(body)==len(body),"complete output write")
        recovered,version=stable(path,r)
        require(recovered==body,"complete restored byte equality")
        actual.append({"path":r["path"],"bytes":len(body),"sha256":r["sha256"],"git_blob_sha":r["git_blob_sha"],"version":version,"whole_EOF":True,"complete_body_equal":True})
    require(sum(r["bytes"] for r in actual)==142968294,"all logical bytes")
    report={"schema":"heptatorch.scalar-strict.complete-git-roundtrip.actual.v1","status":"PASS_ALL_63_GIT_PARTS_ALL_693_COMPLETE_ENTITIES",
      "elapsed_seconds":time.monotonic()-start,"original_run":53059745018,"attempt":1,
      "transport":{**T,"version":tv},"manifest":{**M,"version":mv},"git_bindings":{**bp,"version":bv},
      "carrier":C,"tar":A,"part_count":63,"parts":actual_parts,
      "complete_XZ_CRC64_EOF_no_trailing_stream":True,"unique_object_count":278,"unique_object_bytes":104937467,
      "logical_entity_count":693,"logical_bytes":142968294,"all_logical_entities":actual,"all_complete_git_bodies_restored":True,
      "whole_original_290MB_artifact_carried":False,"whole_original_144MB_readback_archive_carried":False,
      "whole_original_45MB_runtime_archive_carried":False,"native_executed":False,"model_executed":False,
      "local_cgroup_admission_claimed":False,"new_runtime_or_combined_image_qualification":False,"Core_or_full_SOURCE_qualification":False}
    encoded=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    (a.output/"REPORT.json").write_bytes(encoded)
    print(json.dumps({"status":report["status"],"report":pin(encoded),"elapsed_seconds":report["elapsed_seconds"],"entities":693,"parts":63,"logical_bytes":142968294},sort_keys=True))

if __name__=="__main__":
    main()
