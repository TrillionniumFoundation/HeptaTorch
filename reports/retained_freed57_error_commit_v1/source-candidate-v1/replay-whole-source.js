async function replayRetainedFreed57WholeSourceAppend(packet,readBlobRawString) {
 const id=new Function(packet.complete_identity_utility)().identity,sha=new Function("return ("+packet.complete_streaming_SHA256+");")()(),original=sha.create(),derived=sha.create();
 const need=(x,m)=>{if(!x)throw Error("retained whole-source append replay: "+m);};
 const bytes=raw=>{need(!/[^\x00-\x7f]/.test(raw),"complete exact ASCII");return Uint8Array.from(raw,c=>c.charCodeAt(0));};
 const old=packet.complete_original_source_index,next=packet.complete_source_index,checks=[];let tail="",count=0;
 for(const part of old.parts){const raw=await readBlobRawString(part.blob),got=id(raw);need(got.bytes===part.bytes&&got.sha256===part.sha256,"whole original source part");const chunk=bytes(raw);original.update(chunk);derived.update(chunk);const combined=tail+raw,end=combined.lastIndexOf("\n");count+=[...combined.slice(0,end+1).matchAll(/^fn \w+\(/gm)].length;tail=combined.slice(end+1);
  if(part.part===3){const n=next.parts[3],fresh=await readBlobRawString(n.blob),actual=id(fresh);need(actual.bytes===n.bytes&&actual.sha256===n.sha256,"whole candidate last part");need(fresh===raw+packet.complete_candidate.complete_candidate_helpers,"literal final-part forward append and inverse");}
  else need(JSON.stringify(next.parts[part.part])===JSON.stringify(part),"unchanged complete earlier source part");
  checks.push({part:part.part,original:got,complete_read:true});
 }
 const before=original.finish();derived.update(bytes(packet.complete_candidate.complete_candidate_helpers));const after=derived.finish();
 need(tail===""&&count===3434&&JSON.stringify(before)===JSON.stringify(old.source),"complete original source SHA/count/EOF");
 need(JSON.stringify(after)===JSON.stringify(next.source),"complete candidate source SHA");
 return{schema:"HEPTATORCH_RETAINED_FREED57_WHOLE_SOURCE_APPEND_REPLAY_V1",status:"PASS_COMPLETE_SOURCE_BYTES_ONLY",original:before,candidate:after,original_functions:3434,candidate_functions:3438,complete_part_checks:checks,whole_inverse_equal:true,new_HIA_VM:false,native:false,Torch:false};
}