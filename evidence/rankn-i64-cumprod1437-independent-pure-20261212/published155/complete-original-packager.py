#!/usr/bin/env python3
"""Package complete pure20, actual SOURCE188 and unique actual21422 replay; no gate rerun."""
import base64,hashlib,json,os,stat,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";C=B/"continuation-inputs"
P=B/"publication-cumsum1431-pure-code-actual-increment-v1"
Q=T/"rankn_i64_cumsum_pure_v1"
SRC=B/"rankn-i64-cumsum1431-pure-source-controls-v1"
PRE=B/"rankn-i64-cumsum1431-pure-preparation-v1"
O=B/"rankn-i64-cumsum1431-independent-pure-v1"
A=B/"rankn-i64-cumsum1431-independent-pure-authority-v1"
N=B/"rankn-i64-cumsum1431-native-qualification-v1"
NA=B/"rankn-i64-cumsum1431-native-authority-v1"
EP="evidence/rankn-i64-cumsum1431-pure-20261212"
def need(x,m):
    if not x:raise AssertionError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def git(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def read(p):
    p=Path(p);need(p.resolve(strict=True)==p,"ordinary source input")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link original")
        chunks=[]
        while True:
            raw=os.read(fd,1<<20)
            if not raw:break
            chunks.append(raw)
        z=os.fstat(fd)
    finally:os.close(fd)
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    raw=b"".join(chunks);need(key(a)==key(z)and len(raw)==a.st_size,"stable whole original")
    return raw,stat.S_IMODE(a.st_mode)
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,raw,mode=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(raw)
    p.chmod(mode);need(read(p)==(raw,mode),"whole payload byte/mode readback")
def dump(p,x):write(p,encode(x))
def info(p):
    raw,mode=read(p);return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode)
def transport(root,p,label):
    raw,_=read(p);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"whole zlib inverse")
    d=root/"metadata-transport"/label;d.mkdir(parents=True,exist_ok=False);rows=[]
    for i,start in enumerate(range(0,len(packed),45000)):
        part=packed[start:start+45000];text=base64.b64encode(part);name="chunk-%04d.txt"%i;write(d/name,text)
        rows.append(dict(name=name,bytes=len(part),sha256=sha(part),base64_bytes=len(text),base64_sha256=sha(text)))
    v=dict(schema="heptatorch.text-zlib-transport.v1",path=str(p),bytes=len(raw),sha256=sha(raw),
       encoding="utf-8",compression="zlib",compressed_bytes=len(packed),compressed_sha256=sha(packed),
       chunk_directory=str(d),decoded_chunk_bytes=45000,chunks=rows)
    dump(d/"index.json",v)
    need(zlib.decompress(b"".join(base64.b64decode(read(d/x["name"])[0],validate=True)for x in rows))==raw,"entire transmitted text roundtrip")
    return info(d/"index.json")
def source_files(q,pin,count):
    raw,_=read(q/"source-contract.json");need(sha(raw)==pin,"frozen exact source contract")
    c=json.loads(raw);names=set(c["local_inputs"])|{"source-contract.json"}
    need(len(names)==count and names=={p.relative_to(q).as_posix()for p in q.rglob("*")if p.is_file()},"whole source directory")
    result={}
    for name in sorted(names):
        raw,mode=read(q/name);result[name]=(raw,mode)
        if name!="source-contract.json":
            row=dict(bytes=len(raw),sha256=sha(raw),mode=mode);need(c["local_inputs"][name]=={k:row[k]for k in c["local_inputs"][name]},"every source input byte and mode")
    return result
def package(root,objects,scope,extras):
    need(not root.exists(),"new independent packet");root.mkdir()
    rows=[];tree=[];originals={}
    for path,value in sorted(objects.items()):
        if isinstance(value,Path):
            raw,mode=read(value);originals[str(value)]=(raw,mode);origin=str(value)
        else:raw,mode=value;origin=None
        need(type(raw)is bytes and path.startswith(("tools/","evidence/"))and ".."not in Path(path).parts,"exact safe Git leaf")
        text=raw.decode("utf-8");gm="100755"if mode&0o111 else"100644"
        write(root/"payload"/path,raw,mode)
        rows.append(dict(path=path,mode=gm,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),posix_mode=mode,original_path=origin))
        tree.append(dict(path=path,mode=gm,type="blob",content=text))
    manifest=dict(schema="heptatorch.cumsum1431.complete-source-actual-results-increment.v1",scope=scope,files=rows,
      complete_payload_files=len(rows),complete_payload_bytes=sum(r["bytes"]for r in rows),
      all_payload_bytes_and_modes_roundtrip_verified=True,full_native_raw_included=False,
      no_source_native_reference_or_pure_execution=True,**extras)
    dump(root/"manifest.json",manifest);dump(root/"tree-entries.json",tree)
    for path,value in originals.items():need(read(path)==value,"all frozen inputs unchanged")
    for row in rows:
        raw,mode=read(root/"payload"/row["path"])
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]and mode==row["posix_mode"],"complete payload independent readback")
    indices={name:transport(root,root/(name+".json"),name)for name in("manifest","tree-entries")}
    report=dict(status="PASS_COMPLETE_UTF8_PAYLOAD_AND_METADATA_ROUNDTRIP_ONLY",files=len(rows),
      bytes=sum(r["bytes"]for r in rows),manifest=info(root/"manifest.json"),tree=info(root/"tree-entries.json"),
      indices=indices,scope=scope,all_originals_unchanged=True,source_or_numeric_gates_rerun=False)
    dump(root/"report.json",report);return report

def fixed(p,pin):
    raw,mode=read(p);need(sha(raw)==pin,"exact bound original "+str(p));return raw
def actual_authority(path,pin,job,expected_request,expected_report):
    a=json.loads(fixed(path,pin));need(set(a)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},"complete original H schema")
    need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]==job and a["request"]==expected_request,"whole reviewed actual request")
    launch=json.loads(a["launch_raw"]);terminal=json.loads(a["terminal_raw"])
    need(launch["job"]["id"]==job and launch["job"]["launch_state"]=="launched"and not launch["reused"],"one original launch")
    need(terminal["job_id"]==job and terminal["state"]=="succeeded"and terminal["exit_code"]==0
         and terminal["output_complete"]is True and terminal["output_durable"]is True
         and terminal["timed_out"]is False and terminal["automatic_retry"]is False,"actual terminal success only")
    assembled={name:bytearray()for name in("stdout","stderr")}
    need(type(a["output_pages_raw"])is list and a["output_pages_raw"],"full original H pages")
    for i,raw_page in enumerate(a["output_pages_raw"]):
        page=json.loads(raw_page);need(page["job_id"]==job,"original page job")
        for name,buf in assembled.items():
            row=page[name];chunk=bytes.fromhex(row["bytes_hex"])
            need(chunk==row["text"].encode()and row["offset"]==len(buf)
                 and row["next_offset"]==len(buf)+len(chunk),"complete contiguous original raw/text page")
            need(row["size"]==terminal["log_bytes"][name]["stored"]
                 and row["size"]==terminal["log_bytes"][name]["seen"],"whole original stream total")
            buf.extend(chunk)
            need(row["eof"]==(len(buf)==row["size"]),"exact page EOF")
    for name,buf in assembled.items():
        need(len(buf)==terminal["log_bytes"][name]["stored"]and terminal["log_synced"][name]is True
             and terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None,"whole durable stream")
    need(not assembled["stderr"],"actual zero stderr")
    emitted=json.loads(bytes(assembled["stdout"]).decode().rstrip().splitlines()[-1])
    need(emitted==expected_report,"entire original emitted report equals physical report")
    return dict(job_id=job,stdout_bytes=len(assembled["stdout"]),stderr_bytes=0,pages=len(a["output_pages_raw"]),
                actual_request_exact=True,whole_original_H_verified=True)

need(not P.exists(),"create-only independent publication")
sources=source_files(Q,"b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1",20)
contract=json.loads(sources["source-contract.json"][0])
source_report=json.loads(fixed(SRC/"report.json","8df7bfd588f627a2936f4ee8b85d12a3aec364cf81f854bc42f45062bae33e37"))
pure_report=json.loads(fixed(O/"report.json","95a1be912da5796ef5b728a199130e82f3f2c2c99fc2cb53ea615e1a66b5b1fd"))
native_report=json.loads(fixed(N/"report.json","f36a9d9cbc7d224ef796e4db2336134fb4a80dd283a2dec9235301c72ab4e05f"))
need(source_report["new_negative_controls"]==188 and source_report["historical_parent_negative_controls"]==302
     and source_report["historical_controls_reexecuted"]==0 and source_report["numerical_records_replayed"]is False,"188 source-only controls and no inherited qualification transfer")
need(pure_report["status"]=="PASS_COMPLETE21422_REPLAY_AND_ALL_PHYSICAL_EVIDENCE"
     and pure_report["counts"]==native_report["counts"]and pure_report["counts"]["cases"]==21422,"actual complete own replay")
need(pure_report["all_complete_requests_responses_owners_consumed"]is True
     and pure_report["all_source_and_record_bytes_modes_unchanged"]is True
     and all(pure_report[k]is False for k in("native_executed_here","subprocess_executed_here","Torch_executed_here","HIA_interpreter_used")),"independent complete read-only replay")
intent=json.loads(fixed(C/"scope-cumsum1431-full21422-pure-intent-v1.json","593ad32958acfbc1120a025161656aada64ec60e56e0de7c4b8c215ef4936531"))
review=json.loads(fixed(C/"root-reviewed-cumsum155-independent-pure-v1.json","19bb66c4cf6448e9a1463603ed028c92cc6fdd53a8b21f695c10f678870e88eb"))
need(intent["request"]==review["authorized_unique_request"],"same approved pure request")
pure_h=actual_authority(A/"actual-authority-raw-v1.json","c003564803c4294d961f0ddf6005999133012e1bdd432e868897ddca18109624",
 "1a26a020c55-10ced-e6e5",intent["request"],pure_report)
source_request=json.loads(read(SRC/"actual-authority-raw-v1.json")[0])["request"]
source_h=actual_authority(SRC/"actual-authority-raw-v1.json","8a8219bf852be88ade32cb875e8c511460f7bf6f3f62dd17844ffcd8abca8035",
 "1a269f5e55f-10ced-e5dc",source_request,source_report)
need(source_request["args"]==["-I","-S","-B",str(Q/"source_controls.py"),"--expected-contract-sha256",
 contract["candidate"]["source_contract_sha256"] if False else "b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1","--output",str(SRC)]
 and source_request["timeout_seconds"]==7200 and source_request["memory_max_bytes"]==8589934592
 and source_request["cpu_quota_percent"]==100,"exact own source control invocation")
objects={"tools/current_runtime/rankn_i64_cumsum_pure_v1/"+name:Q/name for name in sources}
for name in("report.json","actual-authority-raw-v1.json"):
    objects[EP+"/source/"+name]=SRC/name
for name in("report.json","actual-authority-raw-v1.json","source-manifest.json","native-authority-verification.json"):
    objects[EP+"/preparation/"+name]=PRE/name
for name in("prepare-scope-cumsum155-pure-v1.py","scope-cumsum155-pure-fixed-inputs-v1.json",
 "scope-cumsum155-pure-factory-draft-v4.js","scope-cumsum1431-full21422-pure-intent-v1.json","root-reviewed-cumsum155-independent-pure-v1.json"):
    objects[EP+"/controllers/"+name]=C/name
objects[EP+"/controllers/"+Path(__file__).name]=Path(__file__)
for name in("report.json","native-authority-verification.json","exact-reviewed-native-request.json","bound-H-authority-location.json","timing.json"):
    objects[EP+"/pure/"+name]=O/name
for name in("launch-receipt.json","actual-authority-raw-v1.json"):
    objects[EP+"/pure-authority/"+name]=A/name
external={}
for label,root,names in(
 ("native",N,["report.json","records.json","actual.jsonl","native-processes.json","owner-manifest.json","source-proof.json","reference-binding.json","inputs-before.json","inputs-after.json","timing.json"]),
 ("pure",O,["source-proof.json","reference-binding.json","complete-evidence-files.json","fresh-input-census.json"]),
 ("preparation",PRE,["fixed-reference-binding.json","fresh-input-census.json"]),
 ("native-authority",NA,["actual-authority-raw-v1.json"])):
    external[label]={name:info(root/name)for name in names}
need(external["native"]["records.json"]["sha256"]==native_report["records_sha256"]
 and external["native"]["actual.jsonl"]["sha256"]==native_report["actual_sha256"],"immutable raw capture catalog")
failures=[]
for label,root in(("pure",O),("source",SRC),("preparation",PRE)):
    for path in sorted(root.rglob("*")):
        if path.is_file()and("failure"in path.name.lower()or path.suffix==".stderr"):
            failures.append(dict(scope=label,**info(path)));objects[EP+"/retained-current-attempts/"+label+"/"+path.relative_to(root).as_posix()]=path
boundary=dict(schema="heptatorch.cumsum1431.pure-code-results-external-boundary.v1",
 native_records=18360,all_native_records_consumed_by_actual_pure=True,complete_raw_catalog=external,
 full_physical_capture_copied_here=False,standalone_offline_replay_claimed=False,
 parent16_root=contract["parent_source_root"],parent16_contract=contract["parent_pure_contract_sha256"],
 parent_original80_full_source_remains_required=True,historical_source_controls=contract["historical_source_controls"],
 historical302_controls_reexecuted=False,current_attempt_failure_files=failures,
 frozen_prior_failures_preserved_at_original_locations=True,no_source_native_Torch_or_pure_gate_rerun_for_packaging=True)
objects[EP+"/external-evidence-and-parent-boundary.json"]=(encode(boundary),0o644)
objects[EP+"/actual-H-readback-verification.json"]=(encode(dict(source=source_h,pure=pure_h)),0o644)
readme="""# Cumsum155 independent full21422 pure replay

All 20 frozen reader source files are present, including complete before/after and literal inverse derivations. The complete published 16-file prod154 reader predecessor and its recursively verified original80 remain exact external source dependencies; their numerical qualification is not transferred.

The e5dc source-only run executed 188 new format, lineage, request, authority and execution-boundary controls. Its full report and both original H output pages are included. The original 302 controls remain explicitly historical and were not reexecuted. The four decoder/replay/boundary/transport modules retain their complete parent bytes.

The unique e6e5 pure run succeeded on the recorded e59a cumsum1431 execution. It consumed every one of 18,360 native record members and reconstructed the complete report: 21,422 cases (14,758 successes and 6,664 IndexError refusals), 1,667 processes, 13,489 frames, 51,969 Owner observations, 8,350 Owner objects, 140 protocol refusals and 8 late-failure transactions. All 17 snapshot fields, complete request/response/Owner bytes, release ordering, reference order, full counters, exact reviewed native request, and byte/mode input stability remained enforced. No native product, Torch, subprocess or HIA interpreter executed during pure replay.

This packet includes complete reader code, SOURCE188 and preparation records, exact approved pure intent/review, the full actual result and original H launch/terminal/output text. No current failed artifact is omitted: any failure/stderr file in the three current attempt roots is copied under retained-current-attempts and indexed. Earlier-layer failures remain unchanged in their original published/external ancestry.

The large native Owner/frame capture and four large pure proof/census files remain external, with whole size, mode and SHA entries in external-evidence-and-parent-boundary.json. This is a code/results increment, not a claim of standalone offline reconstruction. It does not add OOM, AD, dtype/out overload or full upstream schema qualification. Packaging only reads frozen inputs and verifies complete payload/metadata roundtrips; no numerical or source gate is rerun. Root alone publishes Git trees and refs.
"""
objects[EP+"/README.md"]=(readme.encode(),0o644)
result=package(P,objects,"COMPLETE_PURE20_SOURCE188_AND_ACTUAL21422_REPLAY_CODE_RESULTS",
 dict(complete_pure_sources=20,producer133_repackaged=False,source_controls_actual=188,historical302_reexecuted=False,
 pure_actual_job_id="1a26a020c55-10ced-e6e5",native_actual_job_id="1a269f1ce2e-10ced-e59a",
 source_authority=source_h,pure_authority=pure_h,complete_native_raw_external=18360,
 complete_current_failure_files=len(failures),standalone_offline_raw_restore=False))
print(json.dumps(result,sort_keys=True),flush=True)
