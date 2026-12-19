async function loadMainSaved6CoreReproduction(fetchBlob,U,onProgress) {
"use strict";
const fixed={blob:"7016a89ef0746ab71f8338756fc2cae92f4d73ce",bytes:777775,sha256:"1b15e4e94b91eadba5226d7fce837e5ab0cc50539db454cc0a8abf2238ae2173"};
function need(ok,label){if(!ok)throw Error(label);}
function pin(raw,row,label){need(typeof raw==="string","complete UTF-8 string "+label);const got=U.identity(raw);need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole bytes/SHA "+label);return raw;}
const raw=pin(await fetchBlob(fixed.blob),fixed,"complete reproduction packet"),packet=JSON.parse(raw);
need(packet.schema==="heptatorch.main3727-saved6.complete-reproduction-packet.v1","packet schema");
const parents={};
for(const [label,target]of [["main","main_source"],["donor","donor_source"]]){
 const spec=packet.external_source_parents[label],chunks=[];
 need(spec.parts.length===4,"four complete original parts");
 for(let base=0;base<spec.parts.length;base+=2){
  const rows=spec.parts.slice(base,base+2);
  const received=await Promise.allSettled(rows.map(row=>fetchBlob(row.blob)));
  for(let i=0;i<rows.length;i++){
   need(received[i].status==="fulfilled","original source part retrieval "+label);
   need(rows[i].ordinal===base+i&&rows[i].bytes<=3000000,"original ordered bounded source parts");
   chunks.push(pin(received[i].value,rows[i],label+" part "+rows[i].ordinal));
  }
 }
 parents[target]=pin(chunks.join(""),spec.source,label+" complete source");
 if(onProgress)onProgress({stage:"complete-parent-read",parent:label,...U.identity(parents[target])});
}
return {packet,parents,packet_identity:fixed,instructions:"new Function(packet.complete_replay_code)()(packet,parents,onProgress). This executes only pure JS composition/source review; no HIA VM/Python/native/Torch."};
}
return loadMainSaved6CoreReproduction;