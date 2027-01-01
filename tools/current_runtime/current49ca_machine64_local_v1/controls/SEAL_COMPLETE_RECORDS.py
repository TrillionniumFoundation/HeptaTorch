#!/usr/bin/env python3
"""Seal the completed, uniquely executed 49ca MACHINE64 records without executing any model."""
import base64, hashlib, json, os, resource, signal, time, zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/machine49ca21e7-local-v1")
OUT=ROOT/"complete-delivery-v1"
def need(x,m):
    if not x: raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def stat(p):
    s=p.stat()
    return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b); need(p.read_bytes()==b,"write readback "+str(p))
def js(d): return (json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
def main():
    begin=time.monotonic(); cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(60)
    need(not OUT.exists(),"new delivery directory")
    OUT.mkdir()
    paths=sorted(p for p in ROOT.rglob("*") if p.is_file() and OUT not in p.parents)
    additions=[
      (Path("/workspace/library-files/heptatorch-execution-cp175/owner/DERIVE_MACHINE49CA_BINDINGS.py"),"controls/DERIVE_MACHINE49CA_BINDINGS.py"),
      (Path("/workspace/library-files/heptatorch-execution-cp175/owner/machine64-af72-v1/RUN_MACHINE64_LOCAL.py"),"controls/ORIGINAL_AF72_RUN_MACHINE64_LOCAL.py"),
      (Path(__file__),"controls/SEAL_COMPLETE_RECORDS.py")]
    members=[]; originals=[]
    for src,rel in [(p,str(p.relative_to(ROOT))) for p in paths]+additions:
        before=stat(src); body=src.read_bytes(); after=stat(src)
        need(before==after and len(body)==before["st_size"],"same exact source "+str(src))
        members.append(dict(path=rel,source=str(src),**pin(body),physical_before=before,physical_after=after))
        originals.append((src,before,body))
        if rel.endswith(".zlib"):
            need(rel=="result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib","only fixed compressed proof")
            need(pin(body)["sha256"]=="076616223666f70ab8b5cfa841cef7fcae5967835b7544480d3e0e7385b9906a","proof pin")
            d=zlib.decompressobj(); raw=d.decompress(body);raw+=d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail,"whole zlib EOF")
            need(pin(raw)["sha256"]=="ab3aa8cd4d377b83f9fca7b8ba1f1621eb5160243b921a7a7fbd0107f977bab0","whole decoded proof")
            proof=json.loads(raw);need(len(proof["units"])==64 and len(proof["original_processes"])==65,"fixed full population")
            parts=[]
            for i,offset in enumerate(range(0,len(body),196608)):
                chunk=body[offset:offset+196608]
                part=dict(schema="heptatorch.complete-zlib-transport.v1",index=i,offset=offset,whole_compressed=pin(body),decoded=pin(raw),chunk=pin(chunk),content_base64=base64.b64encode(chunk).decode())
                encoded=js(part);name="proof-transport/part-%04d.json"%i;write(OUT/name,encoded)
                parts.append(dict(path=name,**pin(encoded),chunk=pin(chunk),offset=offset,index=i))
            recovered=b"".join(base64.b64decode(json.loads((OUT/p["path"]).read_bytes())["content_base64"],validate=True) for p in parts)
            need(recovered==body,"every encoded byte inverse")
            transport=dict(schema="heptatorch.complete-zlib-transport-index.v1",original_path=rel,compressed=pin(body),decoded=pin(raw),parts=parts,complete_CRC_EOF_SHA256_Git_readback=True,all64_units_and65_original_processes=True,original_caps=proof["original_limits"],actual_stack=proof["complete_stack"],native=proof["native"],native_executed_by_this_sealer=False)
            write(OUT/"proof-transport/INDEX.json",js(transport))
        else:
            body.decode("utf-8");write(OUT/rel,body)
    for src,before,body in originals: need(stat(src)==before and src.read_bytes()==body,"final original unchanged "+str(src))
    index=dict(schema="heptatorch.current49ca-machine64.complete-custody.v1",members=members,member_count=len(members),decoded_file_bytes=sum(m["bytes"] for m in members),all_original_UTF8_members_exact=True,complete_proof_carrier_inverse=True,original_execution_session=82159,scope="complete machine-reader records; no native application or cgroup qualification",elapsed_seconds=time.monotonic()-begin,CPU_seconds=time.process_time()-cpu)
    write(OUT/"COMPLETE_RECORD_INDEX.json",js(index))
    rows=[dict(path=str(p.relative_to(OUT)),**pin(p.read_bytes())) for p in sorted(OUT.rglob("*")) if p.is_file()]
    manifest=dict(schema="heptatorch.installable-local-payloads.v1",files=rows,file_count=len(rows),file_bytes=sum(r["bytes"] for r in rows))
    write(ROOT/"COMPLETE_DELIVERY_PAYLOADS.json",js(manifest))
    print(json.dumps(dict(status="PASS",members=len(members),payloads=len(rows),payload_bytes=manifest["file_bytes"],proof_compressed=transport["compressed"],proof_decoded=transport["decoded"],index=pin((OUT/"COMPLETE_RECORD_INDEX.json").read_bytes()),wall_seconds=time.monotonic()-begin,CPU_seconds=time.process_time()-cpu)))
if __name__=="__main__":main()
