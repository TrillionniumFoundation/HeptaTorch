function verifyWholeProducerInverse(B,record,expectedBefore,expectedAfter){
 const need=(v,s)=>{if(!v)throw Error(s);},pin=B.pin,ident=x=>({bytes:x.bytes,sha256:x.sha256}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 let text=record.before.whole_utf8;need(text===expectedBefore&&eq(pin(text),ident(record.before)),"complete original");const proofs=[];
 for(const e of record.edits){
  const old=e.old,after=e.new,offsets=[];for(let at=0;(at=text.indexOf(old,at))>=0;at+=old.length)offsets.push(at);
  need(old.length>0&&old!==after&&offsets.length===e.occurrences,"complete occurrence population");
  if(e.offsets)need(eq(offsets,e.offsets),"exact source offsets");
  if(e.before)need(eq(pin(text),e.before),"full intermediate input");
  text=text.split(old).join(after);if(e.after)need(eq(pin(text),e.after),"full intermediate output");
  proofs.push({name:e.name||"exact metadata unit",offsets,before:pin(old),after:pin(after)});
 }
 need(text===record.after.whole_utf8&&text===expectedAfter&&eq(pin(text),ident(record.after)),"whole new source");
 for(const e of [...record.edits].reverse()){
  if(e.after)need(eq(pin(text),e.after),"whole reverse input");need(text.split(e.new).length-1===e.occurrences,"reverse occurrence");
  text=text.split(e.new).join(e.old);if(e.before)need(eq(pin(text),e.before),"whole reverse output");
 }
 need(text===expectedBefore,"whole old source restored");
 return {before:pin(expectedBefore),after:pin(expectedAfter),edits:proofs,full_forward_reverse:true};
}