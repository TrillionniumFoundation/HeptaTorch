#!/usr/bin/env python3
"""Additional native protocol controls for explicit grad_fn observation.
The caller admits one actual cold-build pair and freezes this complete file.
Capture and the physical Replay must call the same execute function.
Original76 and metadata804 remain separate, unchanged numerical gates.
"""
import hashlib
import struct
ROOT_RAW=struct.pack("<6f",-2.0,-0.5,0.25,2.0,3.0,-4.0)
GEOMETRIES=(
 dict(name="dense",shape=[2,3],strides=[3,1],offset=0),
 dict(name="transpose",shape=[3,2],strides=[1,3],offset=0),
 dict(name="empty",shape=[0,3],strides=[3,1],offset=0),
)
SNAPSHOT_FIELDS=(0,1,2,5,6,7,9,10,*range(12,20),20,22,23,27,28,29,*range(32,38),41,43,44,73,74)
EXPECTED=dict(geometries=3,reads=33,refusals=81)
def need(value,message):
 if not value:raise AssertionError("Explicit grad_fn native control: "+message)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def owner_receipt(owner):
 need(type(owner) is dict and set(owner)=={"pointer","length","live","bytes"},"complete physical Owner fields")
 need(all(type(owner[k]) is int for k in ("pointer","length","live"))
      and owner["pointer"]>0 and owner["live"]==1 and type(owner["bytes"]) is bytes
      and owner["length"]==len(owner["bytes"]),"live bounded physical Owner")
 return dict(pointer=owner["pointer"],length=owner["length"],live=owner["live"],raw_owner_sha256=digest(owner["bytes"]))
def same_contents(before,after):
 owner_receipt(before);owner_receipt(after)
 return before["length"]==after["length"] and before["live"]==after["live"] and before["bytes"]==after["bytes"]
def physical(state,native,handle):
 owner=native.owner();owner_receipt(owner)
 m=state["history_memory"](owner["bytes"])
 row=m.row(1,handle);need(row!=0,"actual live public Tensor table entry")
 node_id=m.q(row+48);need(0<node_id<m[8],"actual bounded private node")
 node=m.node(node_id)
 need(node[24]==handle and node[30]==node[38]==1,"public Tensor points to its live owning descriptor")
 vr=m.row(3,node[28]);need(vr!=0,"actual live shared Version")
 return dict(node_id=node_id,node=node,version=m.q(vr+16),owner=owner_receipt(owner)),m
def reject(native,commands,status,label,rows):
 native.phase=label
 before=native.owner();owner_receipt(before)
 native.error(commands,status)
 after=native.owner();owner_receipt(after)
 need(before==after,"every Owner byte and transport identity restored on "+label)
 rows.append(dict(label=label,status=status,frame=native.frames,
  complete_owner_including_pointer_unchanged=True,before=owner_receipt(before),after=owner_receipt(after)))
def read_mode(state,native,handle,mode,label,rows,unchanged):
 native.phase=label;before=native.owner();owner_receipt(before)
 record=native.run([(13,handle,mode)])[0]
 after=native.owner();owner_receipt(after)
 metadata=state["ctx"]["wire"].meta(record)
 if unchanged:need(same_contents(before,after),"complete Owner bytes, length and live unchanged on "+label)
 rows.append(dict(label=label,mode=mode,handle=handle,frame=native.frames,
  before=owner_receipt(before),after=owner_receipt(after),
  complete_owner_contents_required_unchanged=unchanged,transport_pointer_identity_required=False,
  response_value=record["value"],response_payload_hex=record["payload"].hex(),metadata=metadata))
 return metadata,record
def snapshot_view(state,native,view,root):
 value,m=physical(state,native,view);base,_=physical(state,native,root)
 node=value["node"]
 need(node[80]==base["node_id"],"actual ultimate-base node identity")
 need(node[27]==base["node"][27] and node[28]==base["node"][28],"view shares actual base Storage and Version")
 return value,base,m

def execute(state,native):
 ctx=state["ctx"];wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
 rows=[];total_reads=[];total_refusals=[]
 for geometry in GEOMETRIES:
  name=geometry["name"];native.phase="gradfn-"+name+"-setup"
  baseline=life.counts(native.owner(),memory)
  root=prod.create(wire,native,0,[2,3],ROOT_RAW,1)
  view=native.run([ctx["old"].view_packet(wire,root,geometry["shape"],geometry["strides"],geometry["offset"])])[0]["value"]
  copy=native.run([(109,view,0,0)])[0]["value"]
  mul=native.run([(2,3,view,view)])[0]["value"]
  start,base,_=snapshot_view(state,native,view,root)
  need(start["node"][82]==start["version"]==0,"fresh view starts at the actual zero Version epoch")
  stale=prod.create(wire,native,0,[1],struct.pack("<f",1.0),0)
  native.run([(41,stale)])
  reads=[];refusals=[]
  for index in range(2):
   read_mode(state,native,view,0,"gradfn-"+name+"-fresh-metadata-"+str(index),reads,True)
  native.phase="gradfn-"+name+"-public-mutation"
  native.run([(95,root,0x3f800000)])
  before,base,m=snapshot_view(state,native,view,root)
  need(before["version"]==base["version"]==1 and before["node"][82]!=before["version"],"actual shared Version changes while old view history stays stale")
  old_copy,_=physical(state,native,copy);old_mul,_=physical(state,native,mul)
  need(old_copy["node"][5]==43 and old_copy["node"][6]==before["node_id"],"real ToCopy edge retains the old view history")
  need(old_mul["node"][5]==3 and old_mul["node"][6]==old_mul["node"][7]==before["node_id"],"both actual Mul edges retain one old view history")
  need(old_mul["node"][73]!=0 and old_mul["node"][74]!=0,"real typed Saved table is present before refresh")
  for index in range(3):
   read_mode(state,native,view,0,"gradfn-"+name+"-stale-metadata-"+str(index),reads,True)
  for mode in (2,3,1<<63,(1<<64)-1):
   reject(native,[(13,view,mode)],4,"gradfn-"+name+"-invalid-mode-"+str(mode),refusals)
  for handle_name,handle in (("zero",0),("released",stale),("wrong-incarnation",view+(1<<32))):
   for mode in (0,1,2,(1<<64)-1):
    reject(native,[(13,handle,mode)],1,"gradfn-"+name+"-"+handle_name+"-mode-"+str(mode),refusals)
  for prefix in (0xfe000000,0xfe000002,0xfe003fff):
   reject(native,[(13,prefix,2)],1,"gradfn-"+name+"-invalid-prefix-"+str(prefix),refusals)
  reject(native,[(95,root,0x3f800000),(13,view,2)],4,"gradfn-"+name+"-mutation-then-invalid-mode",refusals)
  reject(native,[(109,view,0,0),(13,wire.reference(1),2)],4,"gradfn-"+name+"-valid-copy-prefix-then-invalid-mode",refusals)
  reject(native,[(95,root,0x3f800000),(13,0xfe000002,2)],1,"gradfn-"+name+"-mutation-then-invalid-prefix",refusals)
  for slot in (0,1):
   reject(native,[(107,mul,slot)],6,"gradfn-"+name+"-Saved-version-before-refresh-"+str(slot),refusals)
  still,_,_=snapshot_view(state,native,view,root)
  need(still["node"]==before["node"] and still["version"]==1,"ordinary reads and refused packets leave the exact stale descriptor unchanged")

  meta,record=read_mode(state,native,view,1,"gradfn-"+name+"-explicit-refresh",reads,False)
  after,after_base,after_memory=snapshot_view(state,native,view,root)
  need(after["node_id"]==before["node_id"] and after["node"][24]==view,"refresh preserves the public Tensor incarnation")
  need(after["node"][5]==44 and after["node"][6]==after["node"][80]==after_base["node_id"] and after["node"][9]==1,
       "real AsStrided history uses the differentiable ultimate-base edge")
  need(after["version"]==after_base["version"]==1 and after["node"][82]==1,"getter refreshes epoch without changing Version")
  need(after["node"][27:30]==before["node"][27:30],"public Storage, Version and offset identities unchanged")
  new_copy,_=physical(state,native,copy);new_mul,_=physical(state,native,mul)
  captured=new_copy["node"][6]
  need(captured!=before["node_id"] and new_mul["node"][6]==new_mul["node"][7]==captured,"all old edges rebind to one real captured history")
  saved=after_memory.node(captured)
  need(all(saved[k]==before["node"][k] for k in SNAPSHOT_FIELDS),"all old geometry, graph and Saved roles survive in real history")
  need(new_mul["node"][73:75]==old_mul["node"][73:75],"old typed Saved holder and table identities preserved")
  need(meta["version"]==1 and meta["version_id"]==before["node"][28] and meta["storage_id"]==before["node"][27],
       "unchanged original encoder reports actual shared identities")
  for index in range(3):
   same,again=read_mode(state,native,view,1,"gradfn-"+name+"-same-epoch-"+str(index),reads,True)
   need(same==meta and again==record,"same-epoch explicit getter returns the exact metadata record")
  read_mode(state,native,view,0,"gradfn-"+name+"-ordinary-after-explicit",reads,True)
  for slot in (0,1):
   reject(native,[(107,mul,slot)],6,"gradfn-"+name+"-Saved-version-after-refresh-"+str(slot),refusals)
  # Execute the identical valid prefix separately: the rollback test includes
  # real creation, mutation, FE resolution and refresh, not a bad creation fixture.
  prefix=[
   ctx["old"].view_packet(wire,root,geometry["shape"],geometry["strides"],geometry["offset"]),
   (95,root,0x3f800000),
   (13,wire.reference(1),1),
  ]
  reject(native,prefix+[(13,wire.reference(1),2)],4,"gradfn-"+name+"-FE-create-mutate-refresh-invalid-mode",refusals)
  unchanged,_,_=snapshot_view(state,native,view,root)
  need(unchanged["version"]==1,"failed FE packet restores the real shared Version")
  native.phase="gradfn-"+name+"-same-valid-FE-prefix-success"
  success=native.run(prefix);new_view=success[0]["value"]
  current,current_base,_=snapshot_view(state,native,new_view,root)
  need(current["version"]==current_base["version"]==2 and current["node"][82]==2
       and current["node"][5]==44 and current["node"][6]==current_base["node_id"],
       "otherwise identical FE prefix performs actual mutation and history refresh")
  prefix_meta=wire.meta(success[2])
  need(prefix_meta["version"]==2 and prefix_meta["version_id"]==current["node"][28],"FE response encodes actual refreshed view")
  read_mode(state,native,new_view,1,"gradfn-"+name+"-FE-same-epoch",reads,True)
  native.phase="gradfn-"+name+"-release"
  for handle in (new_view,mul,copy,view,root):native.run([(41,handle)])
  need(native.run([(53,)])[0]["value"]==1,"final physical Owner audit")
  terminal=life.counts(native.owner(),memory)
  need(terminal==baseline,"private histories, Saved objects and public handles return to baseline")
  rows.append(dict(geometry=geometry,ordinary_and_explicit_reads=reads,refusals=refusals,
    stale_private_node=before["node_id"],captured_old_private_node=captured,
    actual_old_view_fields={str(k*8):before["node"][k] for k in SNAPSHOT_FIELDS},
    captured_history_fields={str(k*8):saved[k] for k in SNAPSHOT_FIELDS},
    old_Saved_holder_and_table=old_mul["node"][73:75],
    refreshed_view_fields=after["node"],valid_FE_prefix_metadata=prefix_meta,
    terminal_counts=terminal,original_baseline=baseline,
    same_epoch_complete_Owner_contents_unchanged=True,
    every_invalid_packet_complete_Owner_including_pointer_unchanged=True))
  total_reads.extend(reads);total_refusals.extend(refusals)
 need(dict(geometries=len(rows),reads=len(total_reads),refusals=len(total_refusals))==EXPECTED,
      "every declared geometry, observation and refusal executed")
 return dict(schema="heptatorch.explicit-gradfn.native-controls.v1",geometries=len(rows),
  reads=len(total_reads),refusals=len(total_refusals),rows=rows,
  physical_native_or_replay_execution_required=True,complete_raw_Owner_bytes_compared=True,
  descriptor_memory_is_read_only=True,original76_gate_replaced=False,
  original_metadata804_gate_replaced=False,numerical_or_reference_qualification_claimed=False)
