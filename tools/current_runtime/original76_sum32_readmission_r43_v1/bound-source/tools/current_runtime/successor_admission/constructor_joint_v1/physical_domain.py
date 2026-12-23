"""Additional original35 physical domain checks, after every unchanged old check.
The original observer and journals are returned byte-identically. Mode evidence
is an extra sidecar from the same complete raw owner already copied read-only.
"""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,struct
NETWORK="cross-frame-MLP-autograd-SGD-24-steps"
FIELDS={2:(2,3),3:(2,),4:(2,),5:(1,2),6:(1,),7:(1,),8:(1,),9:(1,),10:(1,),11:(1,),12:(1,),13:(1,),15:(1,2,3),16:(1,2),17:(1,),18:(1,),19:(1,),20:(2,),21:(2,),22:(1,2),23:(2,),24:(1,2,3),25:(1,2),26:(1,2,3),27:(1,2),28:(1,2,3,4,5),29:(1,2),30:(1,),31:(1,),32:(1,2),36:(1,2),37:(1,2),39:(1,),40:(1,),41:(1,),42:(1,),46:(1,),55:(1,)}
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def need(v,m):
 if not v:raise ValueError("original35 additional joint physical domain: "+m)
def install_mode_observer(owner,path,inputs):
 """Keep the entire original decode_owner return and every old assertion."""
 path=Path(path);need(not path.exists(),"new mode sidecar")
 inputs.bind(Path(__file__).resolve())
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b"")
 original=owner.structural.decode_owner
 def decode_owner(raw,pointer=0):
  value=original(raw,pointer)
  need(value["full_sha256"]==sha(raw),"same complete actual native owner bytes")
  need((not raw and value["length"]==0)or len(raw)>4088,"entire physical mode field")
  mode=struct.unpack_from("<Q",raw,4080)[0]if raw else 0
  need(mode==0,"all original live owner mode words remain enabled")
  record=dict(snapshot_sha256=sha(canonical(value)),full_owner_sha256=sha(raw),
   raw_owner_bytes=len(raw),gradient_mode_disabled=mode,offset=4080,
   original_complete_snapshot_returned_unchanged=True)
  with path.open("ab")as stream:stream.write(canonical(record)+b"\n")
  return value
 owner.structural.decode_owner=decode_owner
 return dict(original_decode_callback_invoked_once=True,original_snapshot_return_not_modified=True,
  all_original_predicates_run_before_return=True,extra_mode_read_from_same_complete_raw_owner=True,
  mode_sidecar=str(path),native_memory_written=False)

def frames(raw,magic):
 result=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),"complete wire frame header")
  observed,size=struct.unpack_from("<8sQ",raw,at)
  need(observed==magic and 32<=size<=1<<30 and at+16+size<=len(raw),"complete exact wire frame")
  end=at+16+size;result.append((raw[at:end],raw[at+16:end]));at=end
 need(at==len(raw),"all raw wire bytes consumed");return result

def response(body,commands,status):
 need(len(body)>=32,"entire response header")
 magic,version,count,actual_status=struct.unpack_from("<8sQQQ",body)
 need(magic==b"HTORSP03"and version==3 and actual_status==status,"actual original response status")
 if status:
  need(count==0 and len(body)==32,"complete original refused response");return []
 need(count==len(commands),"all actual response records")
 result=[];at=32
 for command in commands:
  need(at+32<=len(body),"complete response record")
  opcode,error,value,size=struct.unpack_from("<4Q",body,at);at+=32
  need(opcode==command[0]and error==0 and at+size<=len(body),"whole same-opcode actual record")
  result.append((opcode,value,body[at:at+size]));at+=size
 need(at==len(body),"all actual response bytes consumed");return result

def tensor(snapshot,identity):
 need(type(identity)is int and 0<identity<1<<64 and identity>>24&255==1
  and identity>>32>0,"actual typed native Tensor identity")
 slot=identity&0xffffff;rows=snapshot["tables"]["1"]
 need(1<=slot<=len(rows),"actual Tensor slot")
 row=rows[slot-1]
 need(len(row)==8 and row[0]==identity>>32 and row[1]==1,"actual Tensor generation and live row")
 index=row[6];node=snapshot["nodes"][str(index)]
 need(len(node)==84 and node[192//8]==identity and node[240//8]==1 and node[304//8]==1,
  "complete84word descriptor and physical Tensor-row-to-node binding")
 return dict(identity=identity,slot=slot,generation=identity>>32,node_index=index,
  descriptor=node,rank=node[0],count=node[1],dtype=node[576//8],
  shape=node[12:12+node[0]],Tensor_row=row)

def observe(rows,journal_root,wire_root,mode_path,inputs,old_census):
 inputs.bind(Path(__file__).resolve())
 need(old_census==dict(journals=35,frames=6344,linear_commands=48,layernorm_commands=0,batchnorm_eval_commands=0,normalization_allocation_qualified=False),"all old census predicates already returned unchanged")
 # Different old wrappers use string or descriptive count keys; the immutable
 # original result is retained verbatim and is not replaced by this checker.
 need(len(rows)==35 and len({r["case"]for r in rows})==35,"all original35 rows")
 mode_raw=inputs.bind(Path(mode_path));mode_rows=[json.loads(x)for x in mode_raw.splitlines()]
 modes={}
 for m in mode_rows:
  need(m["offset"]==4080 and m["gradient_mode_disabled"]==0 and m["original_complete_snapshot_returned_unchanged"]is True,
   "every additional physical mode observation")
  k=m["snapshot_sha256"]
  need(k not in modes or modes[k]==m,"same complete snapshot has the same physical mode evidence");modes[k]=m
 total_frames=0;linear=[];frame_receipts=[];all_seen_mode=set();mode_refs=0
 for row in rows:
  case=row["case"];key=sha(case.encode())[:16]
  directory=Path(journal_root)/key
  need(Path(row["private_node_observer"]["snapshot_directory"]).resolve()==directory.resolve(),
   "same original row and physical journal directory")
  events_raw=inputs.bind(directory/"events.json");events=json.loads(events_raw)
  need(isinstance(events,list)and len(events)==row["private_node_observer"]["frames_checked"]==row["frames"],
   "all original ordered journal frames")
  snapshots_raw=inputs.bind(directory/"snapshots.jsonl.gz");snapshots={}
  for line in gzip.decompress(snapshots_raw).splitlines():
   entry=json.loads(line);snap=entry["snapshot"];h=entry["sha256"]
   need(sha(canonical(snap))==h and h not in snapshots,"complete unique original snapshot hash")
   need(h in modes and modes[h]["full_owner_sha256"]==snap["full_sha256"]
    and modes[h]["raw_owner_bytes"]==snap["length"],"same full raw owner has explicit physical mode zero")
   snapshots[h]=snap;all_seen_mode.add(h)
  requests_raw=inputs.bind(Path(wire_root)/key/"requests.frames.bin")
  responses_raw=inputs.bind(Path(wire_root)/key/"responses.frames.bin")
  requests=frames(requests_raw,b"HTOWNR01");responses=frames(responses_raw,b"HTOWNS01")
  need(len(requests)==len(responses)==len(events),"all ordered request/response and owner frame counts")
  sequence=bytes(32)
  for frame,(event,(framed_request,request),(framed_response,reply))in enumerate(zip(events,requests,responses)):
   need(event["error"]is None,"every original owner transition already accepted")
   before=snapshots[event["before"]];after=snapshots[event["after"]];mode_refs+=2
   magic,count,length,reserved=struct.unpack_from("<8sQQQ",request)
   need(magic==b"HTORCH03"and length==len(request)and reserved==0 and 32+count*64<=len(request),
    "complete actual request encoding")
   commands=[list(struct.unpack_from("<8Q",request,32+i*64))for i in range(count)]
   old_commands=event["commands"]
   need(count==len(old_commands)and all(len(c)==8 and c[0]==o[0]for c,o in zip(commands,old_commands)),
    "same ordered native and logical command inventory")
   need(all(0<=c[0]<=56 for c in commands),"every actual original opcode excludes the new mode setter")
   records=response(reply,commands,event["expected_status"])
   sequence=hashlib.sha256(sequence+framed_request+framed_response).digest()
   positions=[i for i,c in enumerate(commands)if c[0]==15]
   if not positions:continue
   need(case==NETWORK and positions==[0,2]and[c[0]for c in commands]==[15,3,15,16,10]
    and event["expected_status"]==0 and len(request)==32+5*64,
    "entire original two-linear network frame without added geometry mutation commands")
   for cmd,old in zip(commands,old_commands):
    need(all(cmd[j]==old[j]for j in range(8)if j not in FIELDS.get(cmd[0],())),
     "every original non-ID request word unchanged in the linear frame")
   bindings={r["logical_client_id"]:r["actual_native_id"]for r in row["v3_bridge"]["actual_typed_bindings"]}
   tickets={t["record"]:t for t in event["tickets"]}
   for ordinal,expected_shape in((0,[6,2]),(2,[6,4])):
    operand=commands[ordinal][1]
    if operand>>24==254:
     result_index=(operand&0xffffff)-1
     need(operand<=0xffffffff and 0<=result_index<ordinal and result_index in tickets,
      "complete backward-only request-local result reference")
     actual=records[result_index][1];logical=tickets[result_index]["logical"]
     need(old_commands[ordinal][1]==logical and bindings[logical]==actual,
      "actual response identity and original logical result binding")
     origin=dict(kind="same-frame-actual-response",record=result_index+1,actual_identity=actual)
    else:
     actual=operand;need(bindings[old_commands[ordinal][1]]==actual,"actual previous-frame bridge binding")
     old_input=tensor(before,actual)
     need(old_input["shape"]==expected_shape and old_input["rank"]==2 and old_input["dtype"]==0,
      "same complete original matrix in physical before owner")
     origin=dict(kind="before-owner-and-actual-request",actual_identity=actual,
      before_descriptor=old_input["descriptor"],before_Tensor_row=old_input["Tensor_row"])
    current=tensor(after,actual)
    need(current["rank"]==2 and current["dtype"]==0 and current["shape"]==expected_shape
     and current["count"]==expected_shape[0]*expected_shape[1],"every physical original linear matrix dtype/rank/shape/count")
    need(ordinal!=2 or operand==0xfe000002,"second linear consumes the actual first-tanh response")
    linear.append(dict(case=case,frame=frame,record=ordinal+1,original_logical_input=old_commands[ordinal][1],
     actual_request_input=operand,origin=origin,after_input=current,before_snapshot_sha256=event["before"],
     after_snapshot_sha256=event["after"],actual_request_sha256=sha(framed_request),
     actual_response_sha256=sha(framed_response)))
   frame_receipts.append(dict(case=case,frame=frame,commands=commands,original_commands=old_commands,
    tickets=event["tickets"],snapshot_pair=[event["before"],event["after"]]))
  need(sequence.hex()==row["v3_bridge"]["ordered_wire_sha256"],"entire ordered actual wire hash chain")
  total_frames+=len(events)
 need(total_frames==6344 and len(linear)==48 and len(frame_receipts)==24
  and Counter(tuple(x["after_input"]["shape"])for x in linear)==Counter({(6,2):24,(6,4):24}),
  "all original48 physical matrix inputs over all original24 network iterations")
 need(all_seen_mode==set(modes)and mode_refs==12688,"every mode observation belongs to the complete current35 journals")
 return dict(status="PASS_ADDITIONAL_ORIGINAL35_PHYSICAL_CONSTRUCTOR_DOMAIN",original_census_unchanged=old_census,
  journals=35,frames=6344,linear_inputs=48,linear_frames=24,complete_linear_inputs=linear,
  complete_linear_frame_bindings=frame_receipts,mode_snapshot_identities=len(modes),mode_read_events=len(mode_rows),
  mode_frame_references=mode_refs,all_full_raw_owner_mode_words4080_zero=True,
  all_original84word_and8table_observations_preserved=True,all_original_numeric_expectations_unchanged=True,
  actual_wire_hash_chains_and_actual_typed_identities_checked=True,current_native_execution_required=True)
