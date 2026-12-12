#!/usr/bin/env python3
"""Offline recorded-Owner positive and mutation controls; never executes native."""
import argparse,copy,gzip,hashlib,importlib.util,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
OLD=B/"rankn-i64-dims1409-native-qualification-v1"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def main(a):
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original source-only flags")
    admit=load(HERE/"admit.py","arena_control_admit");c,ledger=admit.verify_local(a.expected_contract_sha256)
    arena=load(HERE/"arena.py","arena_control_code");observe=load(HERE/"observer.py","arena_control_observer")
    source=arena.verify_source(HERE)
    binding=c["descriptor_arena_correction"]
    failure=json.loads(admit.read(OLD/"failure.json",binding["failure_sha256"],ledger))
    authority=json.loads(admit.read(OLD/"actual-authority-raw-v1.json",binding["authority_sha256"],ledger))
    t=json.loads(authority["terminal_raw"]);pages=[json.loads(p)for p in authority["output_pages_raw"]]
    need(t["job_id"]==authority["job_id"]=="1a269337765-10ced-d2dd"and t["state"]=="failed"and t["exit_code"]==1
      and t["output_complete"]and t["output_durable"]and t["terminal_publication_confirmed"]
      and not t["timed_out"]and not t["cancelled"],"preserve actual original failure authority")
    for stream,size in(("stdout",0),("stderr",1601)):
        next_offset=0;joined=b""
        for page in pages:
            q=page[stream];raw=bytes.fromhex(q["bytes_hex"])
            need(page["job_id"]==t["job_id"]and q["offset"]==next_offset and q["next_offset"]==next_offset+len(raw)
               and q["text"].encode()==raw,"every original log page")
            joined+=raw;next_offset=q["next_offset"]
        need(next_offset==len(joined)==size and pages[-1][stream]["eof"]and pages[-1][stream]["size"]==size
             and t["log_bytes"][stream]==dict(seen=size,stored=size)and t["log_synced"][stream]
             and not t["log_truncated"][stream]and t["log_errors"][stream]is None,"complete old failure logs")
    child=OLD/"geometry-0000";observed=json.loads(admit.read(child/"observations.json",ledger=ledger))
    objects=json.loads(admit.read(child/"owner-objects.json",ledger=ledger))
    events=json.loads(admit.read(child/"events.json",ledger=ledger))
    cache={};positives=[]
    for item in observed["owners"]:
        key=item["sha256"]
        if key not in cache:
            identity=objects[key];packed=admit.read(child/identity["file"],identity["compressed_sha256"],ledger)
            need(len(packed)==identity["compressed_bytes"],"whole actual gzip")
            raw=gzip.decompress(packed)
            need(len(raw)==identity["bytes"]and sha(raw)==key,"complete actual raw Owner")
            cache[key]=raw
        raw=cache[key]
        need(len(raw)==item["length"]and item["live"]==1,"whole actual Owner metadata")
        result=arena.inspect(observe.Memory(raw))if raw else {"empty_initial_owner":True}
        positives.append(dict(label=item["label"],frame=item["frame"],owner_sha256=key,result=result))
    need(len(positives)==135 and len(cache)==5,"all first-failure Owner observations, not a selected suffix")
    need([e for e in events if e["kind"]=="owner"]==[dict(kind="owner",**x)for x in observed["owners"]],
         "full original event and observation order")
    final_raw=cache[observed["owners"][-1]["sha256"]];final_memory=observe.Memory(final_raw)
    final=arena.inspect(final_memory,reclaimed=True)
    need(final["persistent_arena_storage"]==final["persistent_arena_holds"]==1
         and all(x==0 for x in final["non_arena_live_tables"].values()),"actual complete reclamation except exact page owner")
    rejected=[]
    def refusal(name,data,reclaimed=True):
        try:arena.inspect(observe.Memory(data),reclaimed=reclaimed)
        except (AssertionError,ValueError,struct.error)as e:
            rejected.append(dict(name=name,bytes=len(data),sha256=sha(data),error=str(e)));return
        raise AssertionError("bad actual-Owner mutation accepted "+name)
    def changed(*edits):
        raw=bytearray(final_raw)
        for offset,value in edits:struct.pack_into("<Q",raw,offset,value)
        return bytes(raw)
    def row_offset(kind,slot):
        return 139264+128+((kind-1)*final_memory.slots+slot-1)*64
    page=final["descriptor_pages"][0];storage=page["storage_token"];hold=page["hold_token"]
    so=row_offset(2,storage&0xffffff);ho=row_offset(6,hold&0xffffff);pi=page["page"]
    for name,offset,value in(
      ("page-offset-mismatch",4096+8*pi,page["pointer"]+16),
      ("page-hold-kind",6144+8*pi,storage),
      ("page-hold-generation",6144+8*pi,hold+(1<<32)),
      ("page-missing-hold",6144+8*pi,0),
      ("page-missing-pointer",4096+8*pi,0),
      ("hold-not-live",ho+8,0),("hold-storage-kind",ho+16,hold),
      ("hold-storage-generation",ho+16,storage+(1<<32)),
      ("hold-reference-zero",ho+24,0),("hold-reference-extra",ho+24,2),
      ("hold-geometry-flag",ho+32,4),("hold-unknown-flag",ho+32,7),
      ("hold-extra-node",ho+40,1),("hold-extra-incarnation",ho+48,1),("hold-extra-length",ho+56,172032),
      ("storage-not-live",so+8,0),("storage-offset-mismatch",so+16,page["storage"][2]+16),
      ("storage-length-short",so+24,172016),("storage-length-long",so+24,172048),
      ("storage-capacity-short",so+32,172016),("storage-capacity-long",so+32,172048),
      ("storage-strong-zero",so+40,0),("storage-strong-extra",so+40,2),
      ("storage-weak-zero",so+48,0),("storage-weak-extra",so+48,2),("storage-expired",so+56,1),
      ("descriptor-next-zero",8,0),("descriptor-next-overflow",8,65537),
      ("extra-page-alias",4096+8*(pi+1),page["pointer"]),
      ("orphan-page-hold",6144+8*(pi+1),hold),
      ("wrong-pool-length",139264+24,final_memory.pool+16)):
        refusal(name,changed((offset,value)))
    for kind in range(1,9):
        rows=arena.live_tables(final_memory)[str(kind)]
        free=next(i for i in range(1,final_memory.slots+1)if all((t&0xffffff)!=i for t in rows))
        off=row_offset(kind,free);raw=bytearray(final_raw)
        if kind==2:row=list(page["storage"])
        elif kind==6:row=list(page["hold"])
        else:row=[1,1,0,0,0,0,0,0]
        struct.pack_into("<8Q",raw,off,*row);refusal("extra-live-table-"+str(kind),bytes(raw))
    raw=bytearray(final_raw);struct.pack_into("<Q",raw,4096+8*pi,0);struct.pack_into("<Q",raw,6144+8*pi,0)
    refusal("removed-page-pair-still-live",bytes(raw))
    for field in(25,30,38):
        offset=final_memory.start+(page["pointer"]&((1<<63)-1))+672+field*8
        refusal("live-descriptor-field-"+str(field),changed((offset,1)))
    for item in observed["owners"]:
        raw=cache[item["sha256"]]
        if raw and observe.Memory(raw).live_tensor_count():
            refusal("actual-live-input-must-not-be-reclaimed",raw);break
    # Extra matched Storage+flag0 hold without a page is rejected too.
    raw=bytearray(final_raw);ss=next(i for i in range(1,final_memory.slots+1)if i!=(storage&0xffffff))
    hs=next(i for i in range(1,final_memory.slots+1)if i!=(hold&0xffffff))
    extra_storage=(1<<32)|(2<<24)|ss
    struct.pack_into("<8Q",raw,row_offset(2,ss),*page["storage"])
    extra_hold=list(page["hold"]);extra_hold[2]=extra_storage
    struct.pack_into("<8Q",raw,row_offset(6,hs),*extra_hold)
    refusal("extra-matched-flag0-private-allocation",bytes(raw))
    need(len(rejected)==45,"exact complete arena refusal population")
    admit.finish_inputs(ledger)
    a.output.mkdir(exist_ok=False,parents=True)
    def dump(name,value):
        (a.output/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
    dump("positive-observations.json",positives);dump("negative-controls.json",rejected);dump("input-census.json",ledger)
    report=dict(schema="heptatorch.i64-dims1409.arena-audit-correction-source.v2",
      status="PASS_FULL_ACTUAL_OWNER_ARENA_AND_RECLAMATION_CONTROLS_ONLY",source=source,
      source_contract_sha256=a.expected_contract_sha256,all_original_135_owner_observations=len(positives),
      complete_unique_owner_bytes=len(cache),negative_controls=len(rejected),final_reclamation=final,
      original_failure_preserved=True,all_original_62_controls_still_required=True,
      all_bound_input_bytes_unchanged=True,native_executed=False,Torch_executed=False,HIA_interpreted=False)
    dump("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);main(p.parse_args())
