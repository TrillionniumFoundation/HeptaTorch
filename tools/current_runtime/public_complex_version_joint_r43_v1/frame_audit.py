"""Audit every old/new fill16 frame and preserve all metadata-query differences."""
import struct
def audit(c,transport,oldroot,newroot,expected_rows,out):
 def pin(b):return {"bytes":len(b),"sha256":c.sha(b)}
 def decode(root):
  for p in sorted(root.iterdir()):
   if p.is_file():c.read(p)
  protocol=transport.protocol(root);q=(root/"requests.frames.bin").read_bytes();r=(root/"responses.frames.bin").read_bytes();qa=ra=0;commands=[];frames=[]
  while qa<len(q):
   qn=16+struct.unpack_from("<Q",q,qa+8)[0];rn=16+struct.unpack_from("<Q",r,ra+8)[0];qb=q[qa+16:qa+qn];rb=r[ra+16:ra+rn]
   count,total,flags=struct.unpack_from("<3Q",qb,8);magic,version,rc,status=struct.unpack_from("<8s3Q",rb);at=32
   words=[list(struct.unpack_from("<8Q",qb,32+64*i))for i in range(count)];payload=qb[32+64*count:];rows=[]
   if status:
    c.need(count==1 and rc==0 and len(rb)==32,"atomic single-command refusal");rows=[{"status":status}]
   else:
    for _ in range(count):
     op,err,value,n=struct.unpack_from("<4Q",rb,at);at+=32;rows.append({"opcode":op,"status":err,"value":value,"payload_hex":rb[at:at+n].hex()});at+=n
    c.need(at==len(rb),"all response bytes consumed")
   c.need(count==1 or(count==2 and not payload and [x[0]for x in words]==[13,96]and words[1][2]==0 and words[0][1]==words[1][1]),"only current metadata pair may batch")
   start=len(commands)
   for w,row in zip(words,rows):commands.append({"words":w,"payload_hex":payload.hex()if count==1 else"","response":row})
   frames.append({"frame":len(frames)+1,"first_command":start,"commands":count,"request_header_hex":qb[:32].hex(),"request":pin(q[qa:qa+qn]),"response":pin(r[ra:ra+rn])})
   qa+=qn;ra+=rn
  c.need(qa==len(q)and ra==len(r)and protocol["commands"]==len(commands)and protocol["frames"]==len(frames),"all physical frames and commands consumed")
  return commands,frames,protocol
 totals={"old_frames":0,"new_frames":0,"commands":0,"identical_commands_and_responses":0,"metadata_query6_to0":0,"metadata_query6_to2":0,"two_command_metadata_frames":0};records=[]
 names=sorted(x.name for x in(oldroot/"traces").iterdir())
 c.need(len(names)==16 and set(names)=={x.name for x in(newroot/"traces").iterdir()},"all same original16 IDs")
 for name in names:
  old,of,op=decode(oldroot/"traces"/name);new,nf,np=decode(newroot/"traces"/name)
  c.need(len(old)==len(new)and all(x["commands"]==1 for x in of),"same command population and historical single-command frames")
  changes=[]
  for i,(left,right)in enumerate(zip(old,new)):
   if left==right:totals["identical_commands_and_responses"]+=1;continue
   lw,rw=left["words"],right["words"];lr,rr=left["response"],right["response"]
   c.need(lw[0]==rw[0]==96 and lw[2]==6 and rw[2]in(0,2)and lw[:2]+lw[3:]==rw[:2]+rw[3:]and left["payload_hex"]==right["payload_hex"]=="","only existing metadata query enum changes")
   c.need(set(lr)==set(rr)=={"opcode","status","value","payload_hex"}and {k:v for k,v in lr.items()if k!="payload_hex"}=={k:v for k,v in rr.items()if k!="payload_hex"},"metadata opcode/status/value unchanged")
   a=bytes.fromhex(lr["payload_hex"]);b=bytes.fromhex(rr["payload_hex"])
   c.need(len(a)==40 and((rw[2]==2 and a==b)or(rw[2]==0 and len(b)==32 and b==a[:32])),"exact query-specific metadata payload difference")
   totals["metadata_query6_to"+str(rw[2])]+=1;changes.append({"command":i,"historical":left,"current":right})
  totals["old_frames"]+=len(of);totals["new_frames"]+=len(nf);totals["commands"]+=len(old);totals["two_command_metadata_frames"]+=sum(x["commands"]==2 for x in nf)
  records.append({"case_id":name,"historical_protocol":op,"current_protocol":np,"historical_frames":of,"current_frames":nf,"all_command_differences":changes,"historical_command_stream":pin(c.encoded(old)),"current_command_stream":pin(c.encoded(new)),"all_non_metadata_commands_and_responses_exactly_equal":True})
 c.need(totals["old_frames"]==totals["commands"]==712 and totals["new_frames"]==608 and totals["two_command_metadata_frames"]==104,"complete observed protocol populations")
 c.need(totals["identical_commands_and_responses"]+totals["metadata_query6_to0"]+totals["metadata_query6_to2"]==712,"all712 pairs classified")
 old=c.read(oldroot/"case-results.jsonl",expected_rows)[0];new=c.read(newroot/"case-results.jsonl",expected_rows)[0];replay=c.read(newroot.parent/"replay/case-results.jsonl",expected_rows)[0]
 c.need(old==new==replay,"entire original observations including offset/geometry fields unchanged")
 result={"status":"PASS_EXPLICIT_METADATA_PROTOCOL_TRANSITION","totals":totals,"cases":records,"old_fixed712_frame_gate_passed":False,"old_fixed_frame_predicate_modified":False,"all_raw_frames_retained":True,"cross_client_wire_bytes_identical":False,"query0_omits_query6_offset_word":True,"omitted_wire_word_not_dropped_from_semantic_comparison":True,"entire_original_qualified_observation_bytes_equal":True}
 c.put(out/"metadata-protocol-transition.json",c.encoded(result));return result
