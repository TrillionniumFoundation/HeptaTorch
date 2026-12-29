import base64, hashlib, json, os, resource, stat, sys, time
from pathlib import Path

def need(ok, why):
    if not ok: raise ValueError(why)

def enc(x):
    return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def read(row):
    p=Path(row["path"]); before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input")
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:
        a=os.fstat(stream.fileno()); raw=stream.read(row["bytes"]+1); b=os.fstat(stream.fileno())
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns),"stable complete input")
    need(pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]},"exact input pin")
    return raw

def put(p,raw):
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    row={"path":str(p),**pin(raw)}
    need(read(row)==raw,"complete page readback")
    return row

def main():
    started=time.monotonic(); cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    request_raw=sys.stdin.buffer.read(1048576); q=json.loads(request_raw)
    need(set(q)=={"schema","transport_report","output","page_bytes","resource"},"request keys")
    need(q["schema"]=="r53.canonical15.exact-base64-read-pages.request.v1" and q["page_bytes"]==46080,"fixed page contract")
    need(q["resource"]=={"cpu_seconds":10,"timeout_seconds":60,"memory_max_bytes":134217728},"page resource")
    report=json.loads(read(q["transport_report"]))
    need(report["status"]=="PASS_ALL_EIGHT_EXACT_COMPRESSED_PROOFS_AND_COMPLETE_DECODED_IDENTITIES","actual transport")
    out=Path(q["output"]); need(not out.exists(),"create-only page directory"); out.mkdir(mode=0o700)
    request=put(out/"REQUEST.actual.json",request_raw)
    proofs={}
    for name,entry in sorted(report["proofs"].items()):
        raw=read(entry["actual_copy"])
        need(pin(raw)=={"bytes":entry["source_compressed"]["bytes"],"sha256":entry["source_compressed"]["sha256"]},"whole original compressed identity")
        pages=[]
        for index,offset in enumerate(range(0,len(raw),q["page_bytes"])):
            data=raw[offset:offset+q["page_bytes"]]
            text=base64.b64encode(data)
            row=put(out/(name+".page%05d.b64"%index),text)
            need(base64.b64decode(read(row),validate=True)==data,"lossless full byte page")
            pages.append({"index":index,"offset":offset,"raw":pin(data),"text":row})
        need(sum(p["raw"]["bytes"] for p in pages)==len(raw),"complete page coverage")
        proofs[name]={"original":entry["source_compressed"],"actual_copy":entry["actual_copy"],
                      "decoded":entry["source_decoded"],"pages":pages}
    result={"schema":"r53.canonical15.exact-base64-read-pages.result.v1","status":"PASS_ALL_EXACT_COMPRESSED_BYTE_PAGES",
            "transport_report":q["transport_report"],"request":request,"proofs":proofs,"page_bytes":q["page_bytes"],
            "complete_original_compressed_bytes":sum(p["original"]["bytes"] for p in proofs.values()),
            "page_count":sum(len(p["pages"]) for p in proofs.values()),"resource":q["resource"],
            "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
            "maximum_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "source_or_models_or_native_executed":False,"qualification_transferred":False}
    row=put(out/"REPORT.json",enc(result))
    print(json.dumps({"status":result["status"],"report":row,"page_count":result["page_count"]},sort_keys=True),flush=True)
if __name__=="__main__": main()
