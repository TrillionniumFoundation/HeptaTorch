import gzip, hashlib, json, os, re, resource, stat, sys, time, traceback, types
from pathlib import Path

def need(ok, why):
    if not ok: raise ValueError(why)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def proof_pack(value):
    if isinstance(value,bytes): return {"__bytes_hex__":value.hex()}
    if isinstance(value,tuple): return {"__tuple__":[proof_pack(v) for v in value]}
    if isinstance(value,list): return [proof_pack(v) for v in value]
    if isinstance(value,dict):
        need(set(value) not in ({"__bytes_hex__"},{"__tuple__"}),"reserved lossless proof tag collision")
        return {k:proof_pack(v) for k,v in value.items()}
    need(value is None or type(value) in (str,int,float,bool),"supported proof leaf type")
    return value

def proof_unpack(value):
    if isinstance(value,list): return [proof_unpack(v) for v in value]
    if isinstance(value,dict):
        if set(value)=={"__bytes_hex__"}: return bytes.fromhex(value["__bytes_hex__"])
        if set(value)=={"__tuple__"}: return tuple(proof_unpack(v) for v in value["__tuple__"])
        return {k:proof_unpack(v) for k,v in value.items()}
    return value

def unique(pairs):
    value={}
    for k,v in pairs:
        need(k not in value,"duplicate JSON key: "+k); value[k]=v
    return value

def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def read(row):
    p=Path(row["path"]); before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input: "+str(p))
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:
        a=os.fstat(stream.fileno()); raw=stream.read(row["bytes"]+1); b=os.fstat(stream.fileno())
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(a)==fields(b),"stable complete input: "+str(p))
    need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"entire input pin: "+str(p))
    return raw

def put(p,raw):
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    row={"path":str(p),**pin(raw)}
    need(read(row)==raw,"entire output readback")
    return row

def tree(root, files):
    need(root.is_dir() and not root.is_symlink(),"actual candidate directory")
    found=set()
    for p in root.rglob("*"):
        need(not p.is_symlink(),"no source symlinks")
        if p.is_dir(): continue
        need(p.is_file(),"source member regular")
        found.add(p.relative_to(root).as_posix())
    need(found==set(files) and len(found)==110,"complete exact110 source directory")
    need([sum(n.startswith(g+"/") for n in found) for g in ("source82","client14","canonical-client14")]==[82,14,14],"82+14+14")

def main():
    started=time.monotonic(); cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(15,15))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "original isolated unoptimized Python")
    request_raw=sys.stdin.buffer.read(1048577); need(len(request_raw)<=1048576,"bounded request")
    q=parse(request_raw)
    need(set(q)=={"schema","source_index","candidate","old32","extra_names","extra_pattern","output","resource"},"request closed fields")
    need(q["schema"]=="r54.module80.current32-whole110-readonly.request.v1","request schema")
    need(q["resource"]=={"cpu_seconds":15,"timeout_seconds":30,"memory_max_bytes":536870912},"fixed resource")
    out=Path(q["output"]); need(not out.exists(),"create-only output")
    out.mkdir(mode=0o700)
    request_row=put(out/"REQUEST.actual.json",request_raw)
    report={"schema":"r54.module80.current32-whole110-readonly.result.v1","status":"READING",
            "native_executed":False,"compiler_executed":False,"semantic_models_executed":False,
            "original_SOURCE_gate_qualified":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    try:
        index_raw=read(q["source_index"]); index=parse(index_raw)
        need(q["source_index"]["bytes"]==22935 and q["source_index"]["sha256"]=="2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e","fixed actual current2c09")
        files=index["files"]; candidate=Path(q["candidate"])
        tree(candidate,files)
        rows={n:{"path":str(candidate/n),**v} for n,v in files.items()}
        complete={n:read(row) for n,row in rows.items()}
        prefix="source82/tools/current_runtime/source/"
        builder_name="source82/tools/current_runtime/build.py"
        need(pin(complete[builder_name])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"original entire builder")
        B=types.ModuleType("r54_module80_original_builder"); B.__file__=rows[builder_name]["path"]
        exec(compile(complete[builder_name],B.__file__,"exec"),B.__dict__)
        need(B.LIMITS==index["limits"] and len(B.LIMITS)==14 and index["unit_count"]==64,"unchanged original64/fourteen limits")
        manifest=parse(complete[prefix+"manifest.json"])
        def bind(path,expected=None):
            n=path.relative_to(candidate).as_posix()
            need(n in complete and (expected is None or files[n]["sha256"]==expected),"original builder exact member")
            return complete[n]
        runtime,units,summary=B.check_sources(manifest,candidate/prefix,bind)
        need(runtime==complete[prefix+"runtime.hepta"] and len(units)==64,"all64 complete physical bodies")
        P=B.parse_source(runtime)
        need({k:P[k] for k in ("functions","blocks","instructions")}=={"functions":4466,"blocks":44268,"instructions":211833},"actual current counts")
        owner={}; physical={}
        for entry,raw,U in units:
            physical[entry["name"]]={"source":rows[prefix+entry["path"]],"definitions":list(U["definitions"]),
                "imports":U["imports"],"signatures":U["signatures"],"exports":U["exports"],
                "functions":U["functions"],"blocks":U["blocks"],"instructions":U["instructions"]}
            if entry["name"] not in B.SUPPORT:
                for n,body in U["definitions"].items():
                    need(n not in owner and body==P["definitions"][n],"unique whole owner definition")
                    owner[n]=entry["name"]
        need(set(owner)==set(P["definitions"]),"complete owner population")
        old=q["old32"]; need(set(old)=={"runtime","functions"} and len(old["functions"])==32,"entire original32 packet")
        relation={}
        for n,v in old["functions"].items():
            raw=v["text"].encode()
            need(pin(raw)=={k:v[k] for k in ("bytes","sha256")} and n in P["definitions"],"old full function bytes and current membership")
            relation[n]={"original":pin(raw),"current":pin(P["definitions"][n]),"complete_bytes_equal":raw==P["definitions"][n],"owner":owner[n]}
        selected=set(old["functions"])|set(q["extra_names"])
        need(selected<=set(P["definitions"]),"all explicit selected names")
        selected|={n for n in P["definitions"] if re.search(q["extra_pattern"],n)}
        selected|=set().union(*(P["calls"][n] for n in sorted(selected)))&set(P["definitions"])
        complete_index={}; offset=runtime.index(b"fn ")
        for n,body in P["definitions"].items():
            at=runtime.find(body,offset); need(at>=offset and runtime[at:at+len(body)]==body,"exact definition source span")
            complete_index[n]={**pin(body),"offset":at,"owner":owner[n],"signature":P["signatures"][n],"calls":sorted(P["calls"][n])}
            offset=at+len(body)
        packet={"schema":"r54.module80.actual-current-function-readback.v1","source_index":q["source_index"],
                "runtime":rows[prefix+"runtime.hepta"],"original32_relation":relation,
                "selected":{n:{**complete_index[n],"text":P["definitions"][n].decode()} for n in sorted(selected)}}
        graph={"schema":"r54.module80.complete-current-function-abi-callgraph.v1","source_index":q["source_index"],
               "runtime":rows[prefix+"runtime.hepta"],"functions":complete_index,"physical_units":physical,"summary":summary,
               "original_fourteen_limits":B.LIMITS}
        proofs={}
        for name,value in (("CURRENT_FUNCTIONS",packet),("COMPLETE_FUNCTION_ABI_CALLGRAPH",graph)):
            raw=enc(proof_pack(value))
            need(proof_unpack(parse(raw))==value,"complete bytes-and-tuples proof transport inverse")
            packed=gzip.compress(raw,mtime=0)
            proof=put(out/(name+".json.gz"),packed)
            need(gzip.decompress(read(proof))==raw,"whole lossless proof")
            proofs[name]={"compressed":proof,"decoded":pin(raw)}
        for n,row in rows.items(): need(read(row)==complete[n],"all110 final byte equality: "+n)
        need(read(q["source_index"])==index_raw,"whole current source index stable")
        tree(candidate,files)
        report.update(status="PASS_CURRENT110_ORIGINAL64_COMPLETE_SOURCE_READBACK_ONLY",request=request_row,
                      source_index=q["source_index"],all110=rows,complete_source_bytes=sum(len(v) for v in complete.values()),
                      whole_input_readbacks=2,original_fourteen_limits=B.LIMITS,source=summary,
                      original32_relation=relation,selected_function_count=len(selected),proofs=proofs,
                      elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
                      maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=q["resource"])
        row=put(out/"REPORT.json",enc(report))
        print(json.dumps({"status":report["status"],"report":row,"proofs":proofs,"selected_function_count":len(selected)},sort_keys=True),flush=True)
    except BaseException as e:
        report.update(status="FAIL_CURRENT110_ORIGINAL64_COMPLETE_SOURCE_READBACK_ONLY",error={"type":type(e).__name__,"text":str(e)},
                      elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
        put(out/"FAILURE_REPORT.json",enc(report)); put(out/"FAILURE.txt",traceback.format_exc().encode()); raise
if __name__=="__main__": main()
