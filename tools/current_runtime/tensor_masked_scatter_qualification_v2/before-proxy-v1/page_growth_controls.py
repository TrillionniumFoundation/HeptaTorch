#!/usr/bin/env python3
"""Synthetic observer controls based on complete recorded Owners; no native."""
import argparse,copy,gzip,hashlib,importlib.util,json,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
OLD=B/"rankn-i64-dims1409-native-qualification-v1/geometry-0000"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def main(a):
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original pure source flags")
    admit=load(HERE/"admit.py","growth_admit");contract,ledger=admit.verify_local(a.expected_contract_sha256)
    gate=admit.module(HERE/"gate.py","growth_gate",contract["local_inputs"]["gate.py"]["sha256"],ledger)
    arena=gate.arena;observe=load(HERE/"observer.py","growth_observer")
    binding=contract["descriptor_page_growth"]
    original=admit.read(Path(binding["reference_census"]["path"]),binding["reference_census"]["sha256"],ledger)
    census=json.loads(original)
    need(census["cases"]==38472 and census["groups"]==1603
         and census["reference_sha256"]==contract["reference_observations_sha256"],
         "complete fixed three-input reference request census")
    need(sum(x["success"]for x in census["rows"])==30464 and sum(x["rejected"]for x in census["rows"])==8008
         and sum(x["input_public_references"]for x in census["rows"])==112022
         and [x["index"]for x in census["rows"]]==list(range(1603)),
         "all fixed independent24-case group populations")
    for row in census["rows"]:
        need(row["case_start"]==row["index"]*24 and row["case_stop"]==row["case_start"]+24
             and row["success"]+row["rejected"]==24 and 24<=row["input_public_references"]<=72
             and row["committed_descriptor_requests"]==row["input_public_references"]+5*row["success"],
             "actual public input creations plus output/output-alias/three Version aliases per success")
    need(census["maximum_success"]==max(x["success"]for x in census["rows"])
         and census["maximum_committed_descriptor_requests"]==max(x["committed_descriptor_requests"]for x in census["rows"])
         and census["groups_requiring_second_page"]==sum(x["committed_descriptor_requests"]>=256 for x in census["rows"])
         and census["conditional_max_pages"]==max(x["committed_descriptor_requests"]//256+1 for x in census["rows"])
         and census["maximum_committed_descriptor_requests"]<=192
         and census["conditional_max_pages"]==1 and census["groups_requiring_second_page"]==0,
         "complete committed request bound; synthetic second-page controls remain mandatory")
    observations=json.loads(admit.read(OLD/"observations.json",ledger=ledger))
    objects=json.loads(admit.read(OLD/"owner-objects.json",ledger=ledger))
    cache={}
    def actual(item):
        key=item["sha256"]
        if key not in cache:
            r=objects[key];packed=admit.read(OLD/r["file"],r["compressed_sha256"],ledger)
            need(len(packed)==r["compressed_bytes"],"complete gzip bytes")
            data=gzip.decompress(packed)
            need(len(data)==r["bytes"] and sha(data)==key,"complete actual Owner")
            cache[key]=data
        return cache[key]
    final=actual(observations["owners"][-1]);live=None
    for item in observations["owners"]:
        data=actual(item)
        if data and observe.Memory(data).live_tensor_count()==1:
            live=data;break
    need(live is not None,"actual live input baseline")
    class FakeRun:
        def __init__(self,data):self.data=data;self.observe=observe
        def owner(self,label,force):
            need(force is True,"full physical Owner");return dict(bytes=self.data,length=len(self.data),live=1,pointer=1)
    def at(memory,kind,slot):return arena.BASE+128+((kind-1)*memory.slots+slot-1)*64
    def free(memory,kind):
        rows=arena.live_tables(memory)[str(kind)]
        return next(i for i in range(1,memory.slots+1)if all((t&0xffffff)!=i for t in rows))
    def two_pages(data,next_index=257):
        # This is an explicit synthetic observer fixture, not an actual runtime
        # state or allocator execution. Existing input-owned bytes are retained.
        m=observe.Memory(data);need(len(arena.inspect(m)["descriptor_pages"])==1,"one actual page origin")
        raw=bytearray(data);offset=(m.pool+15)&~15
        raw.extend(bytes(offset+arena.PAGE_BYTES-m.pool))
        struct.pack_into("<Q",raw,arena.BASE+24,offset+arena.PAGE_BYTES)
        ss=free(m,2);hs=free(m,6)
        st=(1<<32)|(2<<24)|ss;ht=(1<<32)|(6<<24)|hs
        struct.pack_into("<8Q",raw,at(m,2,ss),1,1,offset,arena.PAGE_BYTES,arena.PAGE_BYTES,1,1,0)
        struct.pack_into("<8Q",raw,at(m,6,hs),1,1,st,1,0,0,0,0)
        struct.pack_into("<Q",raw,4096+8,arena.TAG|offset);struct.pack_into("<Q",raw,6144+8,ht)
        struct.pack_into("<Q",raw,8,next_index)
        return bytes(raw)
    live_memory=observe.Memory(live);old=arena.inspect(live_memory)
    baseline=old["non_arena_live_tables"];grown=two_pages(live)
    old_counts=gate.table_counts(live_memory);new_counts=gate.table_counts(observe.Memory(grown))
    need(old_counts!=new_counts and new_counts["2"]==old_counts["2"]+1 and new_counts["6"]==old_counts["6"]+1,
         "original raw baseline equality rejects a precise extra allocator page")
    accepted=gate.audit(FakeRun(grown),"synthetic-two-page-after-release",baseline)
    need(accepted["descriptor_arena"]["non_arena_live_tables"]==baseline
         and accepted["descriptor_arena"]["persistent_arena_storage"]==2
         and accepted["descriptor_arena"]["persistent_arena_holds"]==2,"only exact allocator owners excluded")
    token=next(iter(arena.live_tables(live_memory)["1"]))
    need(gate.native.input_witness(live_memory,token)==gate.native.input_witness(observe.Memory(grown),token),
         "complete original input witness unchanged in growth control")
    final_grown=two_pages(final,290)
    finished=gate.audit(FakeRun(final_grown),"synthetic-two-page-final")
    need(all(n==0 for n in finished["descriptor_arena"]["non_arena_live_tables"].values()),
         "all non-arena objects still reclaimed")
    # Boundary next_index256 means allocated descriptors1..255 still use only page0.
    boundary=bytearray(live);struct.pack_into("<Q",boundary,8,256)
    one=gate.audit(FakeRun(bytes(boundary)),"synthetic-last-slot-first-page",baseline)
    need(len(one["descriptor_arena"]["descriptor_pages"])==1,"exact page-index boundary")
    rejected=[]
    def reject(name,data,counts=baseline):
        try:gate.audit(FakeRun(data),name,counts)
        except (AssertionError,ValueError,struct.error,KeyError)as e:
            rejected.append(dict(name=name,bytes=len(data),sha256=sha(data),error=str(e)));return
        raise AssertionError("bad growth control accepted "+name)
    def change(data,*edits):
        raw=bytearray(data)
        for offset,value in edits:struct.pack_into("<Q",raw,offset,value)
        return bytes(raw)
    gm=observe.Memory(grown);pages=accepted["descriptor_arena"]["descriptor_pages"];p0,p1=pages
    so=at(gm,2,p1["storage_token"]&0xffffff);ho=at(gm,6,p1["hold_token"]&0xffffff)
    for name,offset,value in(
      ("second-missing-pointer",4104,0),("second-missing-hold",6152,0),
      ("second-shares-hold",6152,p0["hold_token"]),
      ("second-shares-storage",ho+16,p0["storage_token"]),
      ("second-shares-page-offset",4104,p0["pointer"]),
      ("second-offset-mismatch",so+16,p1["storage"][2]+16),
      ("second-hold-not-live",ho+8,0),("second-hold-reference-zero",ho+24,0),
      ("second-hold-extra-reference",ho+24,2),("second-hold-wrong-flag",ho+32,4),
      ("second-hold-wrong-generation",6152,p1["hold_token"]+(1<<32)),
      ("second-storage-not-live",so+8,0),("second-storage-length",so+24,arena.PAGE_BYTES-16),
      ("second-storage-capacity",so+32,arena.PAGE_BYTES+16),("second-storage-strong",so+40,2),
      ("second-storage-weak",so+48,2),("second-storage-expired",so+56,1),
      ("next-index-before-second-page",8,256),("next-index-needs-missing-third-page",8,513),
      ("third-unallocated-pointer",4112,p0["pointer"]),("third-orphan-hold",6160,p0["hold_token"]),
      ("first-page-disappears",4096,0),("first-hold-disappears",6144,0)):
        reject(name,change(grown,(offset,value)))
    for kind in range(1,9):
        raw=bytearray(grown);slot=free(gm,kind)
        row=list(p1["storage"])if kind==2 else list(p1["hold"])if kind==6 else[1,1,0,0,0,0,0,0]
        struct.pack_into("<8Q",raw,at(gm,kind,slot),*row)
        reject("extra-non-arena-table-"+str(kind),bytes(raw))
    # A fabricated matched allocation is not an arena without a real page slot.
    raw=bytearray(grown);ss=free(gm,2);hs=free(gm,6);st=(1<<32)|(2<<24)|ss
    struct.pack_into("<8Q",raw,at(gm,2,ss),*p1["storage"])
    h=list(p1["hold"]);h[2]=st;struct.pack_into("<8Q",raw,at(gm,6,hs),*h)
    reject("fake-arena-matched-Storage-hold",bytes(raw))
    # Distinct tokens cannot disguise aliased page bytes.
    reject("two-pages-overlap",change(grown,(4104,p0["pointer"]),(so+16,p0["storage"][2])))
    # A count-only baseline must not excuse missing input ownership.
    for kind in(1,2,3):
        t=next(t for t in arena.live_tables(gm)[str(kind)]if t not in(p0["storage_token"],p1["storage_token"]))
        reject("missing-input-owner-table-"+str(kind),change(grown,(at(gm,kind,t&0xffffff)+8,0)))
    for field in(25,30,38):
        offset=observe.Memory(final_grown).start+(p1["pointer"]&(arena.TAG-1))+field*8
        reject("second-page-live-descriptor-"+str(field),change(final_grown,(offset,1)),None)
    need(len(rejected)==39,"fixed growth boundary refusal population")
    admit.finish_inputs(ledger);a.output.mkdir(exist_ok=False,parents=True)
    def dump(name,value):(a.output/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
    dump("negative-controls.json",rejected);dump("input-census.json",ledger)
    dump("synthetic-positive-controls.json",dict(live_growth=accepted,final_growth=finished,page_boundary=one))
    report=dict(schema="heptatorch.masked-scatter1475.descriptor-page-growth-controls.v1",
      status="PASS_COMPLETE_REFERENCE_GROWTH_AND_SYNTHETIC_OBSERVER_CONTROLS_ONLY",
      source_contract_sha256=a.expected_contract_sha256,reference_sha256=census["reference_sha256"],
      cases=38472,groups=1603,maximum_successful_outputs_per_group=census["maximum_success"],
      groups_needing_second_page=census["groups_requiring_second_page"],descriptor_slots_per_success=5,
      input_public_references=112022,maximum_committed_descriptor_requests=census["maximum_committed_descriptor_requests"],
      request_count_bound_is_not_observed_native_highwater=True,
      synthetic_positive_controls=3,synthetic_negative_controls=len(rejected),original_input_witness_unchanged=True,
      exact_non_arena_baseline=True,all_original_arena45_still_required=True,
      separate_complete_masked161_source_controls_still_required=True,
      synthetic_controls_are_not_native_Owner_evidence=True,native_executed=False,Torch_executed=False,
      HIA_interpreted=False,all_bound_input_bytes_unchanged=True)
    dump("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);main(p.parse_args())
