#!/usr/bin/env python3
"""Strict empty-owner cleanup with explicitly owned descriptor-page growth."""
import hashlib
import struct

BASE=139264
PAGE_BYTES=172032
SLOT_BYTES=672

def need(value,message):
    if not value:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def inventory(owner,life,Memory):
    raw=owner["bytes"]
    need(owner["live"]==1 and owner["length"]==len(raw)<=64*(1<<20),
         "unchanged bounded complete owner extent")
    need((owner["pointer"]==0)==(len(raw)==0),"original owner descriptor")
    memory=Memory(raw)
    counts=life.counts(owner,Memory)
    highwater=memory.q(8)
    need(counts["valid_descriptors"]==0 and counts["valid_descriptors_by_dtype"]=={},
         "no valid descriptor remains")
    pages=counts["descriptor_pages"]
    need(len(pages)==(highwater+255)//256,"complete high-water page inventory")
    support={2:{str(p["storage_handle"]) for p in pages},
             6:{str(p["legacy_handle"]) for p in pages}}
    need(len(support[2])==len(support[6])==len(pages),
         "each page owns a distinct Storage and Legacy")
    spans=sorted((p["relative_offset"],p["relative_offset"]+PAGE_BYTES) for p in pages)
    need(all(a%16==0 and b<=memory.pool for a,b in spans)
         and all(left[1]<=right[0] for left,right in zip(spans,spans[1:])),
         "descriptor page storage is aligned, in bounds, and nonoverlapping")
    tables={}
    for kind in range(1,9):
        at=BASE+128+(kind-1)*memory.slots*64
        rows={}
        for slot,row in enumerate(struct.iter_unpack("<8Q",raw[at:at+64*memory.slots]),1):
            need(row[1] in (0,1),"actual owner table live flag")
            if row[1]:
                token=(row[0]<<32)|(kind<<24)|slot
                need(row[0]>0 and memory.row(kind,token)==row,"complete actual live row")
                rows[str(token)]=tuple(row)
        need(len(rows)==counts["live_objects"][kind-1],"every actual live row counted")
        need(set(rows)==support.get(kind,set()),"no nonpage Storage, Tensor, Version, AD, Saved, or other live object")
        tables[kind]=rows
    return memory,counts,tables

def check(before_owner,after_owner,life,Memory):
    before,bc,bt=inventory(before_owner,life,Memory)
    after,ac,at=inventory(after_owner,life,Memory)
    need((before.slots,before.pool,before.start)==(after.slots,after.pool,after.start),
         "same original fixed owner geometry")
    old_high,new_high=before.q(8),after.q(8)
    need(old_high<=new_high,"public allocation high-water mark never moves backwards")
    # This is the original lifecycle predicate, including all eight live
    # counts and exact page prefix bindings. It is not a field projection.
    life.assert_results(bc,ac,0)
    for kind in range(1,9):
        need(all(token in at[kind] and at[kind][token]==row
                 for token,row in bt[kind].items()),"all prior live page rows remain byte identical")
    prefix=0
    for page in bc["descriptor_pages"]:
        first=256*page["page"]
        count=max(0,min(256,old_high-first))
        position=before.start+page["relative_offset"]
        need(before.raw[position:position+count*SLOT_BYTES]
             ==after.raw[position:position+count*SLOT_BYTES],
             "every previously allocated descriptor byte is unchanged")
        prefix+=count
        tail=max(0,min(256,new_high-first))
        need(before.raw[position+tail*SLOT_BYTES:position+PAGE_BYTES]
             ==after.raw[position+tail*SLOT_BYTES:position+PAGE_BYTES],
             "old-page slots beyond this allocation interval are unchanged")
    need(prefix==old_high,"complete original allocated descriptor prefix checked")
    for page in ac["descriptor_pages"][len(bc["descriptor_pages"]):]:
        first=256*page["page"]
        used=max(0,min(256,new_high-first))
        position=after.start+page["relative_offset"]
        need(after.raw[position+used*SLOT_BYTES:position+PAGE_BYTES]
             ==bytes(PAGE_BYTES-used*SLOT_BYTES),"new page unused descriptor suffix remains zero")
    # Every newly allocated descriptor is included in the original zero-valid
    # check above; no live row may be concealed by an allocation counter.
    return dict(schema="heptatorch.descriptor-page-empty-cleanup.v1",
        status="PASS_EXACT_EMPTY_OWNER_WITH_BOUND_PAGE_GROWTH",
        baseline_highwater=old_high,terminal_highwater=new_high,
        newly_allocated_descriptors=new_high-old_high,
        baseline_pages=len(bc["descriptor_pages"]),terminal_pages=len(ac["descriptor_pages"]),
        added_pages=len(ac["descriptor_pages"])-len(bc["descriptor_pages"]),
        old_page_bindings_exact=True,old_live_rows_exact=True,
        original_descriptor_prefix=prefix,original_descriptor_prefix_bytes=prefix*SLOT_BYTES,
        new_allocation_interval=[old_high,new_high],
        baseline_live_objects=bc["live_objects"],terminal_live_objects=ac["live_objects"],
        nonpage_live_objects=0,valid_descriptors=0,
        all_eight_owner_tables_verified=True,original_lifecycle_assert_results_zero=True,
        baseline_owner_sha256=sha(before.raw),terminal_owner_sha256=sha(after.raw))
