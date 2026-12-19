function deriveCompleteMain3777ControllerFile(original, changes, identity) {
"use strict";
const need=(ok,why)=>{if(!ok)throw Error(why);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(typeof original==="string","complete original source");
let current=original;const edits=[];
for(const change of changes){
 const {before,after,label}=change;
 need(typeof before==="string"&&before.length>0&&typeof after==="string"&&after.length>0&&before!==after,"nonempty exact source replacement "+label);
 const pieces=current.split(before),count=pieces.length-1;
 need(count===(change.count??1)&&current.split(after).length===1,"exact population and independently invertible new text "+label);
 const at=[],nextAt=[];let offset=0;
 for(let i=0;i<count;i++){offset+=pieces[i].length;at.push(offset);nextAt.push(offset+i*(after.length-before.length));offset+=before.length;}
 const next=pieces.join(after);
 edits.push({label,before,after,count,old_offsets:at,new_offsets:nextAt,before_source:identity(current),after_source:identity(next)});
 current=next;
}
let global=current,coordinate=current;
for(const e of [...edits].reverse()){
 need(same(identity(global),e.after_source)&&same(identity(coordinate),e.after_source),"entire inverse intermediate source");
 need(global.split(e.after).length-1===e.count,"complete global inverse population");
 global=global.split(e.after).join(e.before);
 for(const at of [...e.new_offsets].reverse()){
  need(coordinate.slice(at,at+e.after.length)===e.after,"complete coordinate inverse range");
  coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);
 }
 need(global===coordinate&&same(identity(global),e.before_source),"whole global and coordinate inverse intermediate");
}
need(global===original&&coordinate===original,"both complete source inverses");
return{original:identity(original),current:identity(current),complete_original:original,complete_current:current,edits,
 whole_forward_and_global_inverse:true,whole_coordinate_inverse:true};
}