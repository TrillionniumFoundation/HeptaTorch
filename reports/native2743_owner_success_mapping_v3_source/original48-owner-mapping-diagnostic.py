"""Read all original failed48 captures; no child and no numerical outcome rewriting."""
import gzip,hashlib,importlib.util,json,os,stat,struct,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-native2743-normal144-execution-v2/native48-fenced-successor-v1/native-phase/retained48-current2743-v1")
OUT=Path("/data/heptatorch-native2743-owner-mapping-diagnostic-v1")
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def file(path):
    st=path.lstat();need(stat.S_ISREG(st.st_mode) and not path.is_symlink(),"ordinary entire original")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(st,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
        and len(raw)==st.st_size,"whole original stable")
    return raw
def inventory(root):
    return {p.relative_to(root).as_posix():dict(pin(file(p)),mode=stat.S_IMODE(p.stat().st_mode))
        for p in sorted(root.rglob("*")) if p.is_file()}
before=inventory(ROOT)
producer=ROOT/"source/run.py"
spec=importlib.util.spec_from_file_location("original_failed48_readonly_mapping_inspection",producer)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
observer=module.observer;matrix=module.matrix
original=json.loads(file(ROOT/"native48-v1/report.json"))
need(original["status"]=="FAIL_TYPED_RETAIN2743_NORMAL48_NATIVE" and not original["rows"]
    and len(original["sessions"])==len(original["failures"])==48,"preserve all48 actual failed outcomes")
rows=[];all_witnesses=0;logical_bytes=0
for index,session in enumerate(original["sessions"]):
    case=ROOT/"native48-v1"/session["directory"]
    failure=json.loads(file(case/"failure.json"))
    need(failure["index"]==index and failure["error_type"]=="ValueError"
        and failure["error"]=="public acquire keeps complete Owner extent and pointer"
        and not failure["differences"],"exact old actual comparator failure")
    need(session["exit_code"]==0 and session["stdout_EOF"] and session["stderr_EOF"]
        and session["rollback_frames"]==0,"original real native stream succeeded and was read")
    witnesses=[json.loads(s) for s in file(case/"owner-witnesses.jsonl").splitlines()]
    frames=[json.loads(s) for s in file(case/"frames.jsonl").splitlines()]
    need(len(frames)==session["frames"] and [r["frame"] for r in frames]==list(range(1,len(frames)+1))
        and all(r["actual_status"]==r["expected_status"]==0 for r in frames),"all original normal frame statuses")
    transport=json.loads(file(case/"transport/transport.json"))
    need(transport["frames"]==len(frames) and transport["exit_code"]==0
        and transport["executable_sha256"]==original["native"]
        and all(r["stdin_open"] for r in transport["rows"]),"complete original transport terminal")
    owners={};blocks={};used_owners=set();used_blocks=set()
    def owner_raw(witness):
        sha=witness["sha256"];used_owners.add(sha)
        if sha not in owners:
            metadata=json.loads(file(case/"owner-cas/owners"/(sha+".json")))
            need(metadata["schema"]=="heptatorch.whole-owner-cas.v1"
                and metadata["sha256"]==sha and metadata["block_bytes"]==65536,"exact whole Owner CAS")
            pieces=[]
            for key in metadata["blocks"]:
                used_blocks.add(key)
                if key not in blocks:
                    raw=gzip.decompress(file(case/"owner-cas/blocks"/(key+".gz")))
                    need(0<len(raw)<=65536 and hashlib.sha256(raw).hexdigest()==key,"entire raw CAS block")
                    blocks[key]=raw
                pieces.append(blocks[key])
            value=b"".join(pieces)
            need(pin(value)==dict(bytes=metadata["bytes"],sha256=sha),"entire original Owner reconstruction")
            owners[sha]=value
        need(len(owners[sha])==witness["length"],"whole witness Owner length")
        return owners[sha]
    for witness in witnesses:
        owner_raw(witness);all_witnesses+=1;logical_bytes+=witness["length"]
    need(used_owners=={p.stem for p in (case/"owner-cas/owners").glob("*.json")}
        and used_blocks=={p.stem for p in (case/"owner-cas/blocks").glob("*.gz")},"all actual original CAS content consumed")
    oldw,neww=witnesses[-2:]
    need(oldw["label"]=="backward-0-hold-0:before" and neww["label"]=="backward-0-hold-0:after"
        and oldw["frame"]+1==neww["frame"]==len(frames) and oldw["pid"]==neww["pid"]==transport["pid"],
        "actual one getter in the same original process")
    need(frames[-1]["label"]=="backward-0-hold-0" and frames[-1]["actual_status"]==0,"actual successful getter")
    a_raw,b_raw=owner_raw(oldw),owner_raw(neww)
    length=oldw["length"];before_pointer=oldw["pointer"];after_pointer=neww["pointer"]
    need(type(length) is int and length>0 and length==neww["length"]==len(a_raw)==len(b_raw)
        and type(before_pointer) is int and type(after_pointer) is int
        and 0<before_pointer<=2**64-length and 0<after_pointer<=2**64-length,
        "two entire nonempty representable actual Owner intervals")
    need(before_pointer+length<=after_pointer or after_pointer+length<=before_pointer,
        "successful transaction publishes a disjoint trial Owner allocated before old Owner drop")
    memory=observer.Memory(a_raw);current=observer.Memory(b_raw)
    snapshot=failure["observed"][-1]
    need(snapshot["label"]=="backward-0-after" and snapshot["owner"]==pin(a_raw),
        "complete actual pre-getter numerical snapshot and Owner")
    state=snapshot["state"];target=state["leaf"]["native_identity"]["token"]
    node=memory.node(memory.row(1,target)[6]);need(node[48]>0,"actual bound gradient")
    descriptor=memory.node(node[48]);old_token=descriptor[24];old=memory.tensor(old_token,require_public=False)
    token=current.node(node[48])[24];fresh=current.tensor(token)
    ignored={"token","public_count","tensor_row_words","descriptor_words"}
    need({k:v for k,v in old.items() if k not in ignored}=={k:v for k,v in fresh.items() if k not in ignored},
        "unchanged original full gradient identity, data, geometry, Storage, Version and bindings")
    need(old["public_count"]==0 and fresh["public_count"]==1 and token!=old_token,
        "the observed first getter publishes exactly one actual public reference")
    base=observer.scope["base"];dpage=memory.q(4096+(old["node"]>>8)*8)
    at=memory.start+(dpage&(base.TAG-1))+(old["node"]&255)*672
    intervals=[(at+192,at+208)]
    for value in {old_token,token}:
        offset=base.BASE+128+((value&0xffffff)-1)*64
        intervals.append((offset,offset+64))
    a,b=bytearray(a_raw),bytearray(b_raw)
    for lo,hi in intervals:
        need(0<=lo<=hi<=length,"exact original publication mask is bounded")
        a[lo:hi]=bytes(hi-lo);b[lo:hi]=bytes(hi-lo)
        need(len(a)==len(b)==length,"entire raw Owner comparison preserves extent")
    need(a==b,"every original raw Owner byte outside exact publication deltas is unchanged")
    owned=[state["leaf"]["native_identity"]["token"]]
    owned += [s["native_identity"]["token"] for s in state["seeds"]+state["clones"]]
    need(not state["held_gradients"],"first getter has no preceding held public gradient")
    public={handle:1 for handle in owned};owned.append(token);public[token]=1
    matrix.population(b_raw,owned,public)
    rows.append(dict(index=index,id=failure["id"],pid=oldw["pid"],frame=neww["frame"],
        before_owner=oldw,after_owner=neww,whole_owner_bytes=length,
        native_original_failure_preserved=True,complete_original_gradient_predicates=True,
        entire_original_masked_bytes_equal=True,complete_original_population_predicate=True,
        success_committed_disjoint_trial=True,munmap_observed=False,
        changed_offsets=[i for i,(a,b) in enumerate(zip(a_raw,b_raw)) if a!=b],
        exact_original_delta_intervals=intervals))
need(inventory(ROOT)==before,"all original failure/capture/source files unchanged")
report=dict(schema="heptatorch.failed48.complete-original-Owner-success-mapping-diagnostic.v1",
    status="PASS_ORIGINAL48_RAW_OWNER_TRANSACTION_MAPPING_DIAGNOSTIC_ONLY",cases=48,rows=rows,
    original_source=original["source"],original_native=original["native"],
    original_files=before,original_files_modified=False,original_native_outcomes_reclassified=False,
    complete_owner_witnesses=all_witnesses,logical_owner_bytes=logical_bytes,
    all_original_CAS_blocks_consumed=True,native_executed=False,Torch_executed=False,children_started=0,
    munmap_observed=False,numerical_qualification=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (OUT/"diagnostic-report.json").open("xb") as f:f.write(raw)
print(json.dumps(dict(status=report["status"],cases=48,owner_witnesses=all_witnesses,
    logical_owner_bytes=logical_bytes,report=str(OUT/"diagnostic-report.json"),pin=pin(raw))),flush=True)
