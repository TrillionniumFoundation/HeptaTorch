#!/usr/bin/env python3
"""Restore every byte of the frozen complete source relation and independently replay it."""
import argparse,base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(p):
    with Path(p).open("rb") as f:
        a=os.fstat(f.fileno());b=f.read();need(f.read()==b"","real EOF");z=os.fstat(f.fileno())
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(fields(a)==fields(z)==fields(Path(p).stat()),"whole read identity")
    return b
def same(b,p,label):need(pin(b)=={"bytes":p["bytes"],"sha256":p["sha256"]},label)
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    need(read(p)==b,"whole written readback")
def main():
    a=argparse.ArgumentParser();a.add_argument("--frozen",required=True);a.add_argument("--delta",required=True);a.add_argument("--parent",required=True);a.add_argument("--candidate",required=True);a.add_argument("--output",required=True);a=a.parse_args()
    start=time.monotonic();cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("pure-read 30-second bound")));signal.alarm(30)
    frozen=Path(a.frozen);out=Path(a.output);need(not out.exists(),"new independent readback");out.mkdir(parents=True)
    iraw=read(frozen/"INDEX.json")
    same(iraw,{"bytes":8317,"sha256":"8083fc41d7e530cee68ff2dfbed015abe32a03935b507a97d6d878c86701f133"},"fixed transport index")
    index=json.loads(iraw);need(len(index["parts"])==16,"all sixteen parts")
    chunks=[];part_rows=[];offset=0
    for i,row in enumerate(index["parts"]):
        raw=read(frozen/Path(row["path"]).name);same(raw,row,"complete part JSON");need(git(raw)==row["git_blob_sha"],"exact Git part")
        p=json.loads(raw);need(p["index"]==i and p["offset"]==offset,"ordered continuous part")
        b=base64.b64decode(p["base64"],validate=True);same(b,p,"full decoded part")
        need(row["decoded"]=={k:p[k] for k in ("index","offset","bytes","sha256")},"independent per-part binding")
        chunks.append(b);offset+=len(b);part_rows.append({"index":i,**pin(b),"git_blob_sha":row["git_blob_sha"]})
    encoded=b"".join(chunks);same(encoded,index["compressed"],"whole zlib")
    d=zlib.decompressobj();decoded=d.decompress(encoded,index["decoded"]["bytes"]+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"zlib checksum and complete stream EOF")
    need(d.flush()==b"","no omitted decoded tail");same(decoded,index["decoded"],"whole decoded proof")
    write(out/"COMPLETE_SOURCE_RELATION.json.zlib",encoded);write(out/"COMPLETE_SOURCE_RELATION.json",decoded)
    j=json.loads(decoded);rawdelta=read(a.delta)
    same(rawdelta,{"bytes":861581,"sha256":"2259cdcda423d666db50f4ecf1003de005146d95326fbddbefa1c291057be3ca"},"fixed complete delta")
    delta=json.loads(rawdelta);need(j["body_relations"]==delta["relations"] and j["new_bodies"]==delta["additions"],"all complete bodies match")
    need(len(j["body_relations"])==54 and len(j["new_bodies"])==38 and len(delta["changed"])==26,"exact body population")
    body_inverse_checks=0
    for row in j["body_relations"]:
        v=row["before"]
        for e in row["edits"]:
            need(v.count(e["before"])==1,"exact edit occurrence");v=v.replace(e["before"],e["after"])
        need(v==row["after"],"full body forward")
        for e in reversed(row["edits"]):
            need(v.count(e["after"])==1,"exact inverse occurrence");v=v.replace(e["after"],e["before"])
        need(v==row["before"],"full body inverse");body_inverse_checks+=1
    roots={"before":Path(a.parent),"after":Path(a.candidate)}
    for side in ("before","after"):
        rows=j["all113_"+side];need(len(rows)==113 and len({r["path"] for r in rows})==113,"whole 113 population")
        for r in rows:
            p=Path(r["path"]);need(not p.is_absolute() and ".." not in p.parts,"relative member")
            same(read(roots[side]/p),r,"all 113 "+side+" "+r["path"])
    runtime_path="source82/tools/current_runtime/source/runtime.hepta"
    before=read(roots["before"]/runtime_path);after=read(roots["after"]/runtime_path)
    same(before,j["runtime_before"],"parent runtime");same(after,j["runtime_after"],"candidate runtime")
    old_bodies={r["source"]:r["before"].encode() for r in j["body_relations"]}
    v=before
    for name,body in delta["changed"].items():
        old=old_bodies[name];need(v.count(old)==1,"unique original full runtime body");v=v.replace(old,body.encode())
    tail=b"".join(s.encode() for s in delta["additions"].values());v+=tail
    need(v==after,"whole 16 MB candidate exact derivation")
    v=v[:-len(tail)]
    for name,body in reversed(list(delta["changed"].items())):
        b=body.encode();need(v.count(b)==1,"unique reverse runtime body");v=v.replace(b,old_bodies[name])
    need(v==before,"whole 16 MB exact inverse")
    need(len(j["units_before_after"])==9,"nine complete unit changes")
    for r in j["units_before_after"]:
        for side in ("before","after"):
            b=r[side].encode();same(b,r[side+"_pin"],"complete unit body")
            need(b==read(roots[side]/"source82/tools/current_runtime/source/units"/r["unit"]),"complete unit bound")
    for side in ("before","after"):
        for label,rel in (("PROFILE","PROFILE.json"),("MANIFEST","source82/tools/current_runtime/source/manifest.json")):
            need(j[label+"_"+side].encode()==read(roots[side]/rel),"whole "+label+" "+side)
    report={"schema":"heptatorch.adam-lowp-rankn.complete-relation-readback.v1","status":"PASS_COMPLETE_BYTES_AND_INVERSES","transport_parts":part_rows,"compressed":pin(encoded),"decoded":pin(decoded),"full_body_inverses":body_inverse_checks,"whole_runtime_forward_and_inverse_equal":True,"complete_source_files_each_side":113,"complete_changed_units":9,"all_original_integer_text_preserved_in_raw_json":True,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"execution":"pure byte restoration and source relation replay; no HIA/source VM/native/Torch execution","limits":{"CPU":20,"wall":30,"AS":536870912},"application_qualification":False,"Owner_qualification":False,"hard_cgroup_qualification":False}
    write(out/"REPORT.json",(json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
    print(json.dumps({"status":report["status"],"parts":16,"source_files":226,"body_inverses":54,"decoded":pin(decoded),"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True))
if __name__=="__main__":main()
