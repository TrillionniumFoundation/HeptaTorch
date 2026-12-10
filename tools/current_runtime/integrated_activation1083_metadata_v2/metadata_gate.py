#!/usr/bin/env python3
"""Original case804 plus metadata reads, requires toggles, and atomic invalid reads."""
import hashlib
import struct
FROZEN_INDEX=804
def need(state,value,message):state["project"].need(value,message)
def observe(torch,state,spec):
 need(state,spec==state["cases"][FROZEN_INDEX],"the exact frozen original case804")
 original=state["gate"].observe(torch,state,spec)
 controls=[]
 geom=spec["geometry"];strict=state["strict"]
 for initial in (False,True):
  root=strict.tensor(torch,bytes.fromhex(geom["root_hex"])).clone()
  root.requires_grad_(initial)
  view=torch.as_strided(root,geom["shape"],geom["input_strides"],geom["input_offset"])
  rows=[dict(root=strict.snapshot(root),view=strict.snapshot(view))]
  for flag in (True,False,True,False):
   root.requires_grad_(flag)
   rows.append(dict(root=strict.snapshot(root),view=strict.snapshot(view)))
  controls.append(dict(initial_requires=initial,flags=[True,False,True,False],rows=rows))
 return dict(original=original,metadata_controls=controls)
def _error(state,native,commands,status):
 before=native.owner()
 native.error(commands,status)
 need(state,native.owner()==before,"every invalid metadata packet preserves all physical Owner bytes")
def same_owner_contents(before,after):
 keys={"pointer","length","live","bytes"}
 return (type(before) is dict and type(after) is dict and set(before)==set(after)==keys
  and all(type(row[key]) is int for row in (before,after) for key in ("pointer","length","live"))
  and all(row["pointer"]>0 and row["live"]==1 and type(row["bytes"]) is bytes
          and row["length"]==len(row["bytes"]) for row in (before,after))
  and before["length"]==after["length"] and before["live"]==after["live"] and before["bytes"]==after["bytes"])
def execute(state,native,spec,expected,counters):
 need(state,spec==state["cases"][FROZEN_INDEX],"unchanged original case804 fixture")
 old_run=native.run;metadata_reads=[]
 def checked_run(commands,*args,**kwargs):
  is_metadata=isinstance(commands,list) and len(commands)==1 and isinstance(commands[0],(tuple,list)) and commands[0][0]==13
  before=native.owner() if is_metadata else None
  result=old_run(commands,*args,**kwargs)
  if is_metadata:
   after=native.owner()
   need(state,same_owner_contents(before,after),"successful opcode13 preserves every Owner byte, length and live state")
   metadata_reads.append(dict(frame=native.frames,handle=commands[0][1],phase=native.phase,complete_Owner_unchanged=True,
    owner_before_pointer=before["pointer"],owner_after_pointer=after["pointer"],
    owner_bytes=len(before["bytes"]),owner_sha256=hashlib.sha256(before["bytes"]).hexdigest(),
    owner_length_and_live_unchanged=True,transport_pointer_identity_required=False))
  return result
 native.run=checked_run
 try:
  original=state["gate"].execute(state,native,spec,expected["original"],counters)
  ctx=state["ctx"];wire,prod,life,memory=tuple(ctx[k] for k in ("wire","prod","life","Memory"))
  geom=spec["geometry"];results=[]
  for ordinal,control in enumerate(expected["metadata_controls"]):
   native.phase="metadata-requires-control-%d-create"%ordinal
   baseline=life.counts(native.owner(),memory)
   root=prod.create(wire,native,0,geom["root_shape"],bytes.fromhex(geom["root_hex"]),int(control["initial_requires"]))
   view=native.run([ctx["old"].view_packet(wire,root,geom["shape"],geom["input_strides"],geom["input_offset"])])[0]["value"]
   observed=[]
   for index,row in enumerate(control["rows"]):
    if index:
     native.phase="metadata-requires-control-%d-toggle-%d"%(ordinal,index)
     flag=int(control["flags"][index-1])
     native.run([(90,root,flag)])
    native.phase="metadata-requires-control-%d-read-%d"%(ordinal,index)
    observed.append({name:state["check_result"](state,native,handle,row[name],"metadata-control-"+name,counters)
      for name,handle in (("root",root),("view",view))})
   native.phase="metadata-invalid-read-control-%d"%ordinal
   stale=prod.create(wire,native,0,(1,),struct.pack("<f",1.0),0)
   state["strict"].release(native,stale)
   _error(state,native,[(13,0)],1)
   _error(state,native,[(13,stale)],1)
   _error(state,native,[(95,root,0x3f800000),(13,stale)],1)
   for name,handle in (("root",root),("view",view)):
    state["check_result"](state,native,handle,control["rows"][-1][name],"unchanged-after-invalid-metadata-"+name,counters)
   native.phase="metadata-control-release-%d"%ordinal
   state["strict"].release(native,view,root)
   terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
   results.append(dict(initial_requires=control["initial_requires"],rows=observed,invalid_reads=3,
    complete_packet_rollback=True,terminal_counts=terminal))
  need(state,len(metadata_reads)>=24,"all original and dedicated metadata reads physically checked")
  return dict(original_case804=original,metadata_controls=results,metadata_reads=metadata_reads,
   all_successful_metadata_reads_preserve_complete_Owner=True,requires_grad_toggles_match_actual_reference=True,
   invalid_metadata_packets=6,all_invalid_metadata_packets_preserve_complete_Owner=True)
 finally:native.run=old_run
