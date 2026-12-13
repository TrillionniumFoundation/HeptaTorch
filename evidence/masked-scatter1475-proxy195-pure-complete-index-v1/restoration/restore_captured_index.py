#!/usr/bin/env python3
"""Local restoration of captured metadata; never executes H, product, Torch or replay."""
import argparse,base64,hashlib,json,os,re,stat,zlib
from pathlib import Path,PurePosixPath

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def git(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def pin(b): return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=git(b))
def pairs(xs):
    d={}
    for k,v in xs:
        need(k not in d,"duplicate JSON key "+repr(k)); d[k]=v
    return d
def bad(s): raise ValueError("nonfinite JSON "+s)
def parse(b): return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def encode(d): return (json.dumps(d,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def ident(s): return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read_pin(s):
    p=Path(s["path"]); a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"local input type/links")
    b=p.read_bytes(); need(ident(a)==ident(p.lstat()),"local input changed")
    need(pin(b)=={k:s[k] for k in ("bytes","sha256","git_blob_sha1")},"local input pin "+str(p))
    return b
def uint(x): return type(x) is int and x>=0

def sdk_files(req,sdk,paths):
    need(req==dict(host="ai395",paths=paths,max_file_bytes=65536,max_response_bytes=262144),"original read request")
    need(sdk.get("isError") is False,"original SDK error")
    c=sdk["content"]; need(len(c)==1 and c[0]["type"]=="text","original one-text SDK")
    d=parse(c[0]["text"])
    need(set(d)=={"atomic_snapshot","encoding","files","snapshot_scope","truncated"},"SDK response schema")
    need(d["atomic_snapshot"] is False and d["encoding"]=="utf-8" and
         d["snapshot_scope"]=="independent_file" and d["truncated"] is False,"SDK completeness")
    need([f["path"] for f in d["files"]]==paths,"SDK path order")
    for f in d["files"]:
        need(set(f)=={"eof","path","sha256","size","text","version"} and f["eof"] is True,"SDK file schema/EOF")
    return d["files"]

def part(plan,meta,f):
    need(set(meta)=={"index","path","version","bytes","sha256","git_blob_sha1","raw_bytes",
                    "raw_sha256","offset","independent_mode","mode_verified_by_exact_transport_controller"},"part metadata shape")
    for k in ("index","path","bytes","sha256","raw_bytes","raw_sha256","offset"):
        need(meta[k]==plan[k],"part plan "+k)
    need(meta["independent_mode"] is None and meta["mode_verified_by_exact_transport_controller"]==plan["mode"]==384,
         "part mode claim")
    need(f["path"]==plan["path"] and f["size"]==plan["bytes"] and f["sha256"]==plan["sha256"] and
         f["version"]==meta["version"],"original file metadata")
    vs=f["version"].split(":")
    need(len(vs)==5 and all(re.fullmatch(r"[0-9]+",v) for v in vs) and int(vs[2])==plan["bytes"],"part version")
    b=f["text"].encode("utf-8")
    need(pin(b)=={k:meta[k] for k in ("bytes","sha256","git_blob_sha1")},"base64 whole pins")
    raw=base64.b64decode(b,validate=True)
    need(base64.b64encode(raw)==b and len(raw)==plan["raw_bytes"] and sha(raw)==plan["raw_sha256"],"canonical base64/raw pins")
    return raw

def collect(cfg,plan):
    payloads={}; reads=0
    for spec in cfg["capsules"]:
        c=parse(read_pin(spec)); ids=list(range(spec["first"],spec["last"]+1)); seen=[]
        if spec["kind"]=="prefix":
            need(c["job_id"]==cfg["original_job"],"prefix original job")
            need([p["index"] for p in c["collected_parts"]]==ids,"prefix ordinal range")
            bypath={p["path"]:p for p in c["collected_parts"]}
            need(len(bypath)==len(ids) and len(c["original_read_SDKs"])==4,"prefix duplicate/read count")
            for group,r in enumerate(c["original_read_SDKs"]):
                ii=ids[group*4:(group+1)*4]
                ff=sdk_files(r["request"],r["SDK"],[plan[i]["path"] for i in ii])
                for i,f in zip(ii,ff):
                    m=bypath[f["path"]]; need(m["text"]==f["text"],"prefix original/copied text")
                    need(i not in payloads,"duplicate part")
                    payloads[i]=part(plan[i],{k:v for k,v in m.items() if k!="text"},f); seen.append(i)
                reads+=1
        else:
            need(spec["kind"]=="recovery" and c["schema"]=="runtime-validation.original13eac-part-read-after-V8-reset.v1",
                 "recovery schema")
            need(c["status"]=="COMPLETE_REQUESTED_ORIGINAL_PARTS" and c["original_job_id"]==cfg["original_job"] and
                 c["business_job_reexecuted"] is False and c["exception"] is None and c["failures"]==[],"recovery scope")
            need(c["first_part"]==ids[0] and c["last_part"]==ids[-1] and
                 c["planned_parts"]==[plan[i] for i in ids] and
                 [m["index"] for m in c["received_metadata"]]==ids,"recovery plan/order")
            ff=sdk_files(c["request"],c["original_SDK"],[plan[i]["path"] for i in ids])
            for i,m,f in zip(ids,c["received_metadata"],ff):
                need(i not in payloads,"duplicate recovery part")
                payloads[i]=part(plan[i],m,f);seen.append(i)
            reads+=1
        need(seen==ids,"capsule omitted/reordered part")
    need(sorted(payloads)==list(range(62)) and reads==16,"full62/16capturedSDK denominator")
    return payloads,reads

def restore(cfg,idx,out):
    need(idx["original_files"]==1 and len(idx["files"])==1 and idx["original_bytes"]==cfg["source_bytes"] and
         idx["original_pure_job"]==cfg["original_pure_job"] and idx["original_files_unchanged"] is True and
         idx["product_or_reference_reexecuted"] is False and idx["pure_reexecuted"] is False and
         idx["restoration_executed"] is False,"original transport scope")
    f=idx["files"][0]; orig=f["original"]; identity=f["original_identity"]
    need(f["codec"]=="zlib-base64" and f["full_stream_roundtrip"] is True and
         f["compressed_bytes"]==cfg["compressed_bytes"] and f["compressed_sha256"]==cfg["compressed_sha256"],"compression pin")
    need(orig["bytes"]==cfg["source_bytes"] and orig["sha256"]==cfg["source_sha256"] and
         orig["mode"]==384 and orig["version"]==cfg["original_version"],"original complete pin")
    need(set(identity)=={"bytes","ctime_ns","device","inode","links","mode","mtime_ns","type"} and
         all(uint(v) for v in identity.values()) and identity["bytes"]==orig["bytes"] and
         identity["links"]==1 and identity["mode"]==384 and identity["type"]==stat.S_IFREG,"original physical identity")
    need(":".join(str(identity[k]) for k in ("device","inode","bytes","mtime_ns","ctime_ns"))==cfg["original_version"],
         "lossless ns/version")
    plan=f["parts"];off=0
    need(len(plan)==62 and idx["raw_part_max_bytes"]==45000 and idx["base64_part_max_bytes"]==60000,"part denominator")
    for i,p in enumerate(plan):
        need(set(p)=={"bytes","index","mode","offset","path","raw_bytes","raw_sha256","sha256"},"part plan schema")
        need(p["index"]==i and p["offset"]==off and p["raw_bytes"]==(45000 if i<61 else 41000) and
             p["bytes"]==4*((p["raw_bytes"]+2)//3) and
             p["path"]==str(PurePosixPath(f["compressed_path"]).parent/("part-%04d.b64"%i)),"part extent/path")
        off+=p["raw_bytes"]
    need(off==cfg["compressed_bytes"],"compressed extent")
    raw_parts,reads=collect(cfg,plan)
    dec=zlib.decompressobj(); comp=hashlib.sha256(); body=hashlib.sha256()
    gh=hashlib.sha1(b"blob "+str(cfg["source_bytes"]).encode()+b"\0");written=0
    with out.open("xb") as stream:
        os.fchmod(stream.fileno(),0o600)
        for i in range(62):
            raw=raw_parts.pop(i); comp.update(raw)
            chunk=dec.decompress(raw,cfg["source_bytes"]+1-written)
            need(not dec.unconsumed_tail,"decompress output limit")
            written+=len(chunk);need(written<=cfg["source_bytes"],"decompress exceeds original")
            stream.write(chunk);body.update(chunk);gh.update(chunk)
        chunk=dec.flush(); written+=len(chunk)
        need(written<=cfg["source_bytes"],"flush exceeds original")
        stream.write(chunk);body.update(chunk);gh.update(chunk);stream.flush();os.fsync(stream.fileno())
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"one complete zlib stream")
    need(comp.hexdigest()==cfg["compressed_sha256"] and written==cfg["source_bytes"] and body.hexdigest()==cfg["source_sha256"],
         "whole stream/body pins")
    return dict(path=str(out),bytes=written,sha256=body.hexdigest(),git_blob_sha1=gh.hexdigest(),mode=384),reads,orig,identity

def semantics(cfg,path):
    b=path.read_bytes();need(len(b)==cfg["source_bytes"] and sha(b)==cfg["source_sha256"],"local restored re-read")
    d=parse(b);n=cfg["native"];root=n["native_record_root"];a=n["native_authority"]
    need(type(d) is dict and len(d)==n["native_record_files"]+3==38580,"full index mapping denominator")
    nin=0;external=[];modes={};total=0
    for p,r in d.items():
        need(type(p) is str and p.startswith("/") and "\\" not in p and "\0" not in p and
             str(PurePosixPath(p))==p and ".." not in PurePosixPath(p).parts and "." not in PurePosixPath(p).parts,"canonical path")
        need(type(r) is dict and set(r)=={"bytes","mode","sha256"} and uint(r["bytes"]) and
             uint(r["mode"]) and r["mode"]<=0o7777 and type(r["sha256"]) is str and
             re.fullmatch(r"[0-9a-f]{64}",r["sha256"]),"full row schema/pins")
        total+=r["bytes"];modes[str(r["mode"])]=modes.get(str(r["mode"]),0)+1
        if p.startswith(root+"/"):nin+=1
        else:external.append(p)
    need(nin==n["native_record_files"]+2 and external==[a["path"]],"sealed native/external authority boundary")
    r=n["native_report"]
    need(d[r["path"]]=={k:r[k] for k in ("bytes","mode","sha256")},"native report binding")
    need(d[root+"/records.json"]["sha256"]==n["native_records_sha256"],"native records binding")
    need(d[a["path"]]=={k:a[k] for k in ("bytes","mode","sha256")},"external authority binding")
    need(encode(d)==b,"whole original canonical JSON bytes")
    return dict(index_entries=len(d),native_pre_report_files=n["native_record_files"],native_boundary_files=2,
                native_root_entries=nin,external_authority_entries=len(external),indexed_bytes=total,
                indexed_bytes_decimal=str(total),row_modes=modes,entry_schema=["bytes","mode","sha256"],
                canonical_bytes_equal=True,native_report=d[r["path"]],native_records=d[root+"/records.json"],
                external_authority=d[a["path"]],underlying_record_bodies_retransmitted_or_rechecked_here=False)

def main():
    p=argparse.ArgumentParser();p.add_argument("--config",required=True);p.add_argument("--expected-config-sha256",required=True)
    args=p.parse_args();cr=Path(args.config).read_bytes();need(sha(cr)==args.expected_config_sha256,"frozen config SHA")
    cfg=parse(cr);need(cfg["schema"]=="runtime-validation.index13eac-local-streaming-restoration-inputs.v1","config schema")
    idx=parse(read_pin(cfg["index"]));outdir=Path(cfg["output_directory"]);outdir.mkdir(mode=0o700,exist_ok=False)
    target=outdir/"complete-evidence-files.json"
    restored,reads,original,identity=restore(cfg,idx,target)
    sem=semantics(cfg,target)
    report=dict(schema="runtime-validation.index13eac-local-streaming-restoration-result.v1",
                status="PASS_COMPLETE_CAPTURED_INDEX_TRANSPORT_AND_SCHEMA",
                original_transport_job=cfg["original_job"],original_pure_job=cfg["original_pure_job"],
                config={"path":args.config,**pin(cr)},checker={"path":str(Path(__file__)),**pin(Path(__file__).read_bytes())},
                original_transport_index=cfg["index"],capsules=cfg["capsules"],captured_part_count=62,
                successful_original_read_SDK_receipts=reads,first48_receipts_original=True,
                last14_first_read_SDKs_lost_at_tool_runtime_replacement=True,
                last14_receipts_from_explicit_existing_file_recovery_reads=True,
                prior_V8_complete_body_attempt_outcome="UNKNOWN_UNCREDITED_NO_RESULT",
                replacement_cause="NOT_PROVIDED",original_remote_file=original,
                original_remote_identity_lossless=identity,
                part_mode_source="original_exact_transport_controller_and_index; not independent file_info",
                compressed={"bytes":cfg["compressed_bytes"],"sha256":cfg["compressed_sha256"]},
                zlib_complete_single_stream=True,restored_local_file=restored,semantic_index=sem,
                H_calls=0,product_or_reference_reexecuted=False,native_or_pure_reexecuted=False,
                upstream_OOM_or_default_qualification_added=False)
    raw=encode(report);rp=outdir/"report.json"
    with rp.open("xb") as f:os.fchmod(f.fileno(),0o600);f.write(raw)
    print(json.dumps(dict(status=report["status"],body=restored,report={"path":str(rp),**pin(raw)},
                         index_entries=sem["index_entries"],captured_parts=62),sort_keys=True))
if __name__=="__main__":main()
