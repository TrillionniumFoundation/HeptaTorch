#!/usr/bin/env python3
"""Restore all retained fusion evidence and complete native bytes without executing them."""
import argparse,base64,hashlib,json,pathlib,zlib

def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def matches(data,row):
    assert pin(data)=={k:row[k] for k in ("bytes","sha256")}
    return data

def inflate(data,row):
    stream=zlib.decompressobj(31)
    raw=stream.decompress(data,row["bytes"]+1)
    assert stream.eof and not stream.unused_data and not stream.unconsumed_tail
    assert stream.flush()==b""
    return matches(raw,row)

def safe_path(root,name):
    path=pathlib.PurePosixPath(name)
    assert name and str(path)==name and not path.is_absolute() and ".." not in path.parts
    result=root.joinpath(*path.parts)
    assert not result.is_symlink()
    return result

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--evidence",type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent.parent)
    parser.add_argument("--output",type=pathlib.Path,required=True)
    args=parser.parse_args()
    evidence=args.evidence.resolve()
    destination=args.output.resolve()
    assert not destination.exists(),"Fresh restoration directory required"
    manifest=json.loads((evidence/"TRANSPORT.json").read_bytes())
    assert manifest["schema"]=="heptatorch.owner-fusion.complete-carrier-transport.v1"
    prefix=manifest["install_prefix"]+"/"
    carriers={}
    for row in manifest["carriers"]:
        content=bytearray()
        for index,entry in enumerate(row["fragments"]):
            assert entry["index"]==index and entry["offset"]==len(content)
            assert entry["path"].startswith(prefix)
            path=safe_path(evidence,entry["path"][len(prefix):])
            before=path.stat();body=path.read_bytes();after=path.stat()
            assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
            matches(body,entry)
            assert hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()==entry["git_blob_sha"]
            fragment=json.loads(body)
            assert fragment["carrier"]==row["name"]
            assert fragment["carrier_compressed"]==row["compressed"] and fragment["carrier_decoded"]==row["decoded"]
            assert fragment["index"]==index and fragment["offset"]==len(content)
            chunk=matches(base64.b64decode(fragment["data_base64"],validate=True),fragment)
            assert pin(chunk)==entry["raw"] and len(chunk)<=262144
            assert fragment["eof"]==(index==len(row["fragments"])-1)
            content.extend(chunk)
        carriers[row["name"]]=inflate(matches(bytes(content),row["compressed"]),row["decoded"])
    assert len(carriers)==3 and sum(map(len,carriers.values()))==44655993
    critical=json.loads(carriers["CRITICAL_REPORTS.json.gz"])
    assert len(critical["files"])==4241
    prepared={}
    for name,row in critical["files"].items():
        safe_path(destination,name)
        prepared[name]=matches(base64.b64decode(row["data_base64"],validate=True),row)
    for name,key in (("component/OBJECT.after.o","UNIT27_OBJECT.o.gz"),("linked/link.stdout","FUSED_HEPTATORCH.elf.gz")):
        if name in prepared:
            assert prepared[name]==carriers[key]
        prepared[name]=carriers[key]
    assert len(prepared)==4243
    destination.mkdir(parents=True,exist_ok=False)
    for name,body in prepared.items():
        path=safe_path(destination,name)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as stream:
            stream.write(body)
        assert path.read_bytes()==body
    result=dict(schema="heptatorch.owner-fusion.complete-carrier-restoration.v1",status="PASS",
        source_run_id=53062821900,artifact_id=18373106406,complete_files=len(prepared),
        total_file_bytes=sum(map(len,prepared.values())),complete_carrier_decoded_bytes=44655993,
        all_fragments_Git_SHA256_and_whole_carriers_verified=True,
        all_gzip_CRC_ISIZE_single_stream_EOF_verified=True,all_restored_file_bytes_read_back=True,
        complete_original_ZIP_carrier_in_Git=False,complete_4932_member_artifact_restored=False,
        native_image=pin(prepared["linked/link.stdout"]),native_object=pin(prepared["component/OBJECT.after.o"]),
        HIA_VM_executed=False,native_executed=False,fresh65_qualified=False,runtime_qualified=False)
    data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    (destination/"RESTORATION.json").write_bytes(data)
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
