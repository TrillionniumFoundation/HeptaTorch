function capacityExactEdits(label,before,changes) {
 const edits=[];let raw=before;
 for(const change of changes){
  const token=change.before,replacement=change.after,expected=change.count??1;
  const positions=[];let at=0;while((at=raw.indexOf(token,at))>=0){positions.push(at);at+=token.length||1;}
  if(positions.length!==expected)throw Error("exact production edit population "+label+"/"+change.label+" "+positions.length+" != "+expected);
  const prior=raw;
  for(let i=positions.length-1;i>=0;i--)raw=raw.slice(0,positions[i])+replacement+raw.slice(positions[i]+token.length);
  let reverse=raw,shift=(replacement.length-token.length);
  for(let i=positions.length-1;i>=0;i--){const pos=positions[i]+i*shift;if(reverse.slice(pos,pos+replacement.length)!==replacement)throw Error("exact inverse anchor");reverse=reverse.slice(0,pos)+token+reverse.slice(pos+replacement.length);}
  if(reverse!==prior)throw Error("complete sequential inverse "+label+"/"+change.label);
  edits.push({...change,positions,complete_forward:true,complete_reverse:true});
 }
 return{label,before,after:raw,complete_edits:edits,whole_inverse:true};
}
