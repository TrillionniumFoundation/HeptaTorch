import base64,gzip,hashlib,json,pathlib
root=pathlib.Path("/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151")
specs=[
("native-gzip",1009374,"beafaef060c67b419a93889b1e8faa66e6399c499c0e8b74a2f8034c0ca8a200",43166933,"cba79b389417c9cab6a4c9e3dab50626e581f8c253027ebb56352e3a6013cbc8","native"),
("replay-gzip",1009395,"9ffdeacc7bf8dfe53f17a6a127d8c0e813c0a801c09445632e69ee9ff301e694",43166950,"cf83818bd7bd28b135853bda5c37b566e30731bed7f17e4cfa3b461d9af195dc","replay")]
out=root/"complete-numeric-reports"
out.mkdir(exist_ok=True)
verified=[]
for key,size,sha,rawsize,rawsha,mode in specs:
    paths=[root/"transport"/(key+"-chunk-"+str(offset)+".json") for offset in range(0,size,65536)]
    if not all(p.exists() for p in paths):continue
    chunks=[]
    receipts=[]
    version=None
    for p in paths:
        d=json.loads(p.read_text())
        raw=base64.b64decode(d["data_base64"],validate=True)
        if version is None:version=d["version"]
        assert d["version"]==version and d["size"]==size
        assert d["offset"]==sum(map(len,chunks))
        assert len(raw)==d["next_offset"]-d["offset"]
        assert hashlib.sha256(raw).hexdigest()==d["chunk_sha256"]
        assert d["eof"]==(d["next_offset"]==size)
        chunks.append(raw)
        receipts.append({k:d[k] for k in ("offset","next_offset","chunk_sha256","eof","version")})
    compressed=b"".join(chunks)
    assert len(compressed)==size and hashlib.sha256(compressed).hexdigest()==sha
    raw=gzip.decompress(compressed)
    assert len(raw)==rawsize and hashlib.sha256(raw).hexdigest()==rawsha
    (out/(mode+".json.gz")).write_bytes(compressed)
    (out/(mode+".json")).write_bytes(raw)
    encoded=base64.b64encode(compressed)+b"\n"
    (out/(mode+".json.gz.b64")).write_bytes(encoded)
    report=json.loads(raw)
    assert report["mode"]==mode and report["cases"]==report["sessions"]==96 and report["failed_cases"]==0
    assert report["frames"]==15320 and report["owner_reads"]==42208
    check={"mode":mode,"original":{"bytes":rawsize,"sha256":rawsha},"gzip":{"bytes":size,"sha256":sha},
           "base64":{"bytes":len(encoded),"sha256":hashlib.sha256(encoded).hexdigest()},
           "complete_chunk_receipts":receipts,"full_direct_gzip_readback":True,
           "full_independent_decompression_and_sha256_verified":True}
    (out/(mode+"-readback.json")).write_text(json.dumps(check,sort_keys=True,indent=2)+"\n")
    verified.append({"mode":mode,"raw_bytes":len(raw),"gzip_bytes":len(compressed),"case_count":len(report["results"]),
                     "first_case_keys":list(report["results"][0]),"first_result_keys":list(report["results"][0]["result"])})
print(json.dumps({"verified_complete_reports":verified}))
