return function derive(original, specs, identity) {
 function positions(s,x){const r=[];let i=0;for(;;){i=s.indexOf(x,i);if(i<0)return r;r.push(i);i+=x.length;}}
 let text=original;const edits=[];
 for(const [before,after,count,label] of specs){
  if(!before||!after||before===after)throw Error("nonempty distinct transaction "+label);
  const a=positions(text,before);if(a.length!==count)throw Error(label+" count "+a.length+" expected "+count);
  const input=identity(text),next=text.split(before).join(after),b=positions(next,after);
  if(b.length!==count)throw Error(label+" inverse "+b.length+" expected "+count);
  edits.push({label,before,after,count,positions_before:a,positions_after:b,input,output:identity(next)});text=next;
 }
 let global=text,coordinate=text;
 for(const e of edits.toReversed()){
  if(JSON.stringify(positions(global,e.after))!==JSON.stringify(e.positions_after))throw Error("inverse positions "+e.label);
  global=global.split(e.after).join(e.before);
  for(const p of e.positions_after.toReversed()){if(coordinate.slice(p,p+e.after.length)!==e.after)throw Error("coordinate "+e.label);coordinate=coordinate.slice(0,p)+e.before+coordinate.slice(p+e.after.length);}
  if(identity(global).sha256!==e.input.sha256||identity(coordinate).sha256!==e.input.sha256)throw Error("whole inverse "+e.label);
 }
 if(global!==original||coordinate!==original)throw Error("whole original restoration");
 return {original_text:original,current_text:text,original:identity(original),current:identity(text),edits,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
}
