"""Check the complete successful Owner commit, including every non-Owner mapping."""
import re
import binding

PAGE=4096
HEADER=16

def mappings(raw):
    binding.need(isinstance(raw,bytes) and raw.endswith(b"\n"),"complete proc mapping bytes")
    rows=[]
    for line in raw.decode("utf-8",errors="strict").splitlines():
        parts=line.split(maxsplit=5)
        binding.need(len(parts) in (5,6),"complete mapping row")
        address,permissions,offset,device,inode=parts[:5]
        binding.need(re.fullmatch(r"[0-9a-f]+-[0-9a-f]+",address) is not None
                     and re.fullmatch(r"[r-][w-][x-][ps]",permissions) is not None
                     and re.fullmatch(r"[0-9a-f]+",offset) is not None
                     and re.fullmatch(r"[0-9a-f]+:[0-9a-f]+",device) is not None
                     and re.fullmatch(r"[0-9]+",inode) is not None,"entire native mapping fields")
        start,end=(int(value,16) for value in address.split("-"))
        binding.need(start<end and start%PAGE==end%PAGE==0
                     and (not rows or rows[-1][1]<=start),"sorted disjoint whole mapping extents")
        rows.append((start,end,permissions,int(offset,16),device,int(inode),parts[5] if len(parts)==6 else ""))
    binding.need(bool(rows),"nonempty complete process mappings")
    return rows

def allocation(owner):
    binding.need(set(owner)=={"pointer","length","bytes","live"}
                 and type(owner["pointer"]) is int and owner["pointer"]>0
                 and owner["pointer"]%PAGE==HEADER and owner["live"]==1
                 and type(owner["length"]) is int and owner["length"]==len(owner["bytes"])>0,
                 "whole native Owner identity and original allocation header")
    return owner["pointer"]-HEADER,(owner["pointer"]+owner["length"]+PAGE-1)//PAGE*PAGE

def without_owner(raw,owner):
    start,end=allocation(owner);result=[];covered=0
    for row in mappings(raw):
        lo,hi,*attributes=row
        left,right=max(lo,start),min(hi,end)
        if left<right:
            binding.need(tuple(attributes)==("rw-p",0,"00:00",0,""),"Owner is fully private anonymous read/write memory")
            covered+=right-left
            if lo<left:result.append((lo,left,*attributes))
            if right<hi:result.append((right,hi,*attributes))
        else:result.append(row)
    binding.need(covered==end-start,"entire Owner allocation is mapped")
    merged=[]
    for row in result:
        if merged and merged[-1][1]==row[0] and merged[-1][2:]==row[2:] and row[3:]==(0,"00:00",0,""):
            merged[-1]=(merged[-1][0],row[1],*row[2:])
        else:merged.append(row)
    return merged

def check(n,before,after,maps_before,maps_after):
    n.check("every complete Owner payload byte survives successful empty SGD",after["bytes"],before["bytes"])
    n.check("complete live Owner extent survives successful empty SGD",(after["length"],after["live"]),(before["length"],before["live"]))
    old_start,old_end=allocation(before);new_start,new_end=allocation(after)
    n.check("successful transaction owns a fresh disjoint complete allocation",old_end<=new_start or new_end<=old_start,True)
    old_other=without_owner(maps_before,before);new_other=without_owner(maps_after,after)
    n.check("every non-Owner mapping is identical after the exact committed allocation replacement",new_other,old_other)
    n.check("old Owner allocation is entirely unmapped after commit",all(hi<=old_start or lo>=old_end for lo,hi,*_ in mappings(maps_after)),True)
    return dict(complete_Owner_bytes=binding.pin(before["bytes"]),owner_length=before["length"],owner_live=1,
                original_Owner_pointer=before["pointer"],committed_Owner_pointer=after["pointer"],
                original_allocation=[old_start,old_end],committed_allocation=[new_start,new_end],
                old_allocation_fully_unmapped=True,all_non_Owner_mappings_unchanged=True,
                complete_before_mapping_bytes=binding.pin(maps_before),complete_after_mapping_bytes=binding.pin(maps_after))
