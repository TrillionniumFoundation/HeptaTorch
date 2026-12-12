#!/usr/bin/env python3
"""Create-only complete80 pure source and actual-results handoff."""
import base64,difflib,hashlib,json,os,stat,sys,zlib
from pathlib import Path
PLAN=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-argextrema153-pure-code-results-v2-plan.json")
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(p,n=None,h=None):
    p=Path(p).absolute();need(p.resolve(strict=True)==p,"no linked input component")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary complete input")
        chunks=[]
        while True:
            x=os.read(fd,1<<20)
            if not x:break
            chunks.append(x)
        z=os.fstat(fd)
    finally:os.close(fd)
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
    b=b"".join(chunks);need(identity(a)==identity(z) and len(b)==a.st_size,"stable whole bytes")
    need((n is None or len(b)==n) and(h is None or sha(b)==h),"full original pin "+str(p))
    return b,stat.S_IMODE(a.st_mode)
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(mode);need(read(p)==(b,mode),"output complete byte/mode readback")
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,j):put(p,enc(j))
def pin(p):
    b,m=read(p);return dict(path=str(p),bytes=len(b),sha256=sha(b),mode=m,git_blob_sha1=git(b))
def transport(p,o):
    raw,m=read(p);raw.decode("utf-8");packed=zlib.compress(raw,9)
    need(zlib.decompress(packed)==raw,"full transport byte inverse")
    o.mkdir();put(o/"complete-original.zlib",packed);chunks=[]
    for i,start in enumerate(range(0,len(packed),45000)):
        b=packed[start:start+45000];t=base64.b64encode(b);name="chunk-%04d.txt"%i
        put(o/name,t);chunks.append(dict(name=name,bytes=len(b),sha256=sha(b),base64_bytes=len(t),base64_sha256=sha(t)))
    row=dict(name=o.name,original_path=str(p),original_bytes=len(raw),original_sha256=sha(raw),
      codec="zlib-deflate",compressed_path=str(o/"complete-original.zlib"),bytes=len(packed),
      sha256=sha(packed),chunk_directory=str(o),chunks=chunks)
    save(o/"index.json",row);return pin(o/"index.json")

def authority(raw,job,code,outn,errn):
    a=json.loads(raw);t=json.loads(a["terminal_raw"])
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]==job,"saved original authority")
    need(t["state"]==("succeeded"if code==0 else"failed")and t["exit_code"]==code
      and t["output_complete"]is t["output_durable"]is True
      and t["timed_out"]is t["cancelled"]is False,"actual full outcome")
    offsets=dict(stdout=0,stderr=0);parts=dict(stdout=[],stderr=[]);done=dict(stdout=False,stderr=False)
    for rawpage in a["output_pages_raw"]:
        page=json.loads(rawpage);need(page["job_id"]==job,"every original page identity")
        for name in offsets:
            v=page[name];b=bytes.fromhex(v["bytes_hex"])
            need(b==v["text"].encode()and v["offset"]==offsets[name]and v["next_offset"]==offsets[name]+len(b)
              and v["size"]==(outn if name=="stdout"else errn),"whole lossless stream range")
            need(not done[name]or not b,"nothing after EOF")
            offsets[name]+=len(b);parts[name].append(b);done[name]=v["eof"]
    need(offsets==dict(stdout=outn,stderr=errn)and all(done.values()),"complete all pages/EOF")
    for name,total in offsets.items():
        need(t["log_bytes"][name]==dict(seen=total,stored=total)and t["log_errors"][name]is None
          and t["log_truncated"][name]is False and t["log_synced"][name]is True,"full durable counters")
    return b"".join(parts["stdout"])
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated read-only packaging")
    need(len(sys.argv)==2 and sha(read(PLAN)[0])==sys.argv[1],"exact plan SHA")
    plan=json.loads(read(PLAN)[0]);Q=Path(plan["production_root"]);O=Path(plan["output"])
    need(not O.exists(),"new independent publication directory")
    cb,cm=read(Q/"source-contract.json",plan["source_contract"]["bytes"],plan["source_contract"]["sha256"])
    contract=json.loads(cb);names=set(contract["local_inputs"])|{"source-contract.json"}
    need(len(names)==80 and names=={p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()},"all80 complete source census")
    O.mkdir();P=O/"payload";P.mkdir();tree=[];rows=[];originals={};selected={}
    prefix=plan["evidence_prefix"]+"/"
    def add(path,target,row=None,kind="evidence"):
        need(target not in originals,"unique publication path")
        b,m=read(path,None if row is None else row["bytes"],None if row is None else row["sha256"])
        if row is not None and "mode"in row:need(m==row["mode"],"complete original POSIX mode")
        text=b.decode();need(text.encode()==b,"whole UTF8 bytes");put(P/target,b,m)
        gm="100755"if m&0o111 else"100644"
        tree.append(dict(path=target,mode=gm,type="blob",content=text))
        rows.append(dict(path=target,mode=gm,original_mode=m,bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),
          physical_path=str(P/target),original_path=str(path),category=kind))
        originals[target]=(Path(path),b,m);return b
    for name in sorted(names):
        row=plan["source_contract"]if name=="source-contract.json"else contract["local_inputs"][name]
        add(Q/name,"tools/current_runtime/rankn_i64_argextrema_pure_v2/"+name,row,"complete-production")
    d=json.loads(read(Q/"schema-source-derivation.json")[0]);parent=json.loads(read(Q/"parent-v1/source-contract.json")[0])
    pnames=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(pnames)==37 and set(d["changed"])=={"README.md","evidence.py","read_record.py","source_controls.py"},"exact full37/four change")
    need(sha(read(Q/"parent-v1/source-contract.json")[0])==contract["parent153_pure_contract_sha256"],"whole parent contract")
    for name in pnames-{"source-contract.json"}:
        a,am=read(Q/"parent-v1"/name);b,bm=read(Q/name);need(am==bm,"original mode inverse")
        if name in d["changed"]:
            need("".join(difflib.restore(d["changed"][name]["ndiff"],1)).encode()==a
              and"".join(difflib.restore(d["changed"][name]["ndiff"],2)).encode()==b,"whole bidirectional parent file")
        else:need(a==b,"all other parent files unchanged")
    for r in plan["evidence"]:
        selected[r["role"]]=add(r["path"],prefix+r["target"],r,"actual-source-or-result")
    for r in plan["controllers"]:add(r["path"],prefix+"controllers/"+Path(r["path"]).name,r,"complete-controller")
    add(PLAN,prefix+"packaging-plan.json",None,"packaging-plan")
    add(Path(__file__),prefix+"prepare-code-results.py",plan["packager"],"packaging-controller")
    out=authority(selected["pure-v2-authority"],"1a269a34292-10ced-de19",0,11042,0)
    report=json.loads(selected["pure-v2-report"])
    need(json.loads(out.splitlines()[-1])==report and report["status"]=="PASS_COMPLETE85072_REPLAY_AND_ALL_PHYSICAL_EVIDENCE"
      and report["counts"]["cases"]==85072 and report["native_processes"]==1463 and report["frames"]==37711
      and report["owner_observations"]==149041 and report["owner_objects"]==10026,"entire actual pure report")
    authority(selected["pure-v1-authority"],"1a269939e17-10ced-dc50",1,0,1152)
    out=authority(selected["controls-v2-authority"],"1a2699f471e-10ced-dd8d",0,46284,0)
    ctl=json.loads(selected["controls-v2-report"])
    need(json.loads(out.splitlines()[-1])==ctl and ctl["total_negative_controls"]==302
      and ctl["inherited_negative_controls"]==250 and ctl["new_authority_negative_controls"]==34
      and ctl["new_source_negative_controls"]==18,"all302 actual source controls")
    deferred=[]
    for r in plan["external_files"]:
        b,m=read(r["path"],r["bytes"],r["sha256"])
        need(m==r["mode"],"exact external original mode")
        deferred.append(dict(r,git_blob_sha1=git(b),included=False))
    external=dict(schema="heptatorch.argextrema153.pure-code-results.external-evidence.v1",
      exact_deferred_files=deferred,native_record_directory=plan["native_record_root"],native_record_files=18812,
      reference_observations_sha256=report["reference_observations_sha256"],
      source_control_fixture_directories=plan["source_control_roots"],native_raw_included=False,
      reference_observations_included=False,synthetic_control_fixtures_included=False,
      complete_offline_replay_available=False)
    note=("# Independent CPU I64 argextrema153 pure replay v2\n\n"
      "All 80 complete sources are included, with every original 37 file, its complete original 25 ancestry, all four whole-file inverses and the actual native-envelope fixtures. Every source byte and original POSIX mode is unchanged.\n\n"
      "Unique job 1a269a34292-10ced-de19 succeeded with 11,042 stdout bytes, zero stderr and complete durable EOF. It independently consumed all 85,072 cases (56,076 successes / 28,996 expected rejections), 1,463 children, 37,711 frames, 149,041 complete Owner observations and 10,026 Owner objects; all 89,344 snapshots, 150 protocol refusals and 8 late transaction rollbacks were checked. No product, Torch, HIA interpreter or subprocess was executed by the reader.\n\n"
      "The original dc50 failure is preserved: its strict envelope-schema predicate rejected the actual native envelope before numerical replay. The new evidence function changes only that one predicate to two explicit schemas; all other authority predicates remain exact. Source-only dd8d retained all 250 original controls plus 34 actual-envelope and 18 whole-source controls. These source reports do not claim numerical execution.\n\n"
      "The complete 5,413,851-byte physical-file census is externally pinned without truncation; the 18,812 original native record files, large fixed-reference observations and synthetic negative-control fixture directories remain external. This code/results increment is not an offline archive of all raw evidence. The already published 101 producer files are not duplicated here.\n\n"
      "Manifest original_mode is the exact POSIX source mode, preserved in payload files; Git mode is its regular executable/non-executable projection. Original source-contract modes remain unchanged. Relocation/mode restoration is a separate integration step. No gates were rerun during packaging; no Git tree/commit/ref was created. OOM and full-upstream contracts remain unqualified.\n")
    generated={"README.md":note.encode(),"external-evidence.json":enc(external),
      "source-and-result-manifest.json":enc(dict(schema="heptatorch.argextrema153.pure-code-results.original-members.v1",
        files=list(rows),production_files=80,whole37_inverse_recomputed=True,all_original25_files_preserved=True))}
    for name,b in generated.items():
        target=prefix+name;put(P/target,b);rows.append(dict(path=target,mode="100644",original_mode=0o644,
          bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),physical_path=str(P/target),category="scope-or-original-manifest"))
        tree.append(dict(path=target,mode="100644",type="blob",content=b.decode()))
    rows.sort(key=lambda r:r["path"]);tree.sort(key=lambda r:r["path"])
    need(len(rows)==len({r["path"]for r in rows}),"complete unique tree")
    for row,e in zip(rows,tree):
        b,m=read(P/row["path"])
        need(row["path"]==e["path"]and e["content"].encode()==b and row["bytes"]==len(b)and row["sha256"]==sha(b)
          and row["git_blob_sha1"]==git(b)and row["original_mode"]==m,"whole payload byte/mode/SHA/Git readback")
    for path,b,m in originals.values():need(read(path)==(b,m),"all selected originals unchanged")
    need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==names,"source census unchanged")
    save(O/"manifest.json",dict(schema="heptatorch.argextrema153.pure-code-results.manifest.v2",files=rows,
      production_files=80,complete_offline_native_raw=False,all_original_bytes_modes_unchanged=True))
    save(O/"tree-entries.json",tree)
    transports={name:transport(O/name,O/("transport-"+name[:-5]))for name in("manifest.json","tree-entries.json")}
    result=dict(schema="heptatorch.argextrema153.pure-code-results.publication-report.v2",
      status="PASS_COMPLETE80_SOURCE_ACTUAL302_CONTROLS_AND85072_PURE_CODE_RESULTS",
      production_files=80,payload_files=len(rows),payload_bytes=sum(r["bytes"]for r in rows),
      all_utf8=True,all_original_bytes_modes_unchanged=True,whole37_inverse_recomputed=True,
      all_original25_files_preserved=True,actual_pure_job="1a269a34292-10ced-de19",
      actual_source_controls_job="1a2699f471e-10ced-dd8d",old_failed_job_preserved="1a269939e17-10ced-dc50",
      numerical_or_gate_rerun=False,complete_native_raw_included=False,no_git_mutation=True,
      manifest=pin(O/"manifest.json"),tree=pin(O/"tree-entries.json"),transports=transports)
    save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
