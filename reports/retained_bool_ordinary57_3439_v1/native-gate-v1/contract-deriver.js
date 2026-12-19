function deriveRetained3439Contract(originalRaw,currentRaw,identity){
 const old=JSON.parse(originalRaw),current=JSON.parse(currentRaw),beforeRaw=JSON.stringify(old,null,2)+"\n";
 if(beforeRaw!==originalRaw||JSON.stringify(current,null,2)+"\n"!==currentRaw)throw Error("complete canonical contract JSON required");
 const clone=x=>JSON.parse(JSON.stringify(x)),result=clone(old),edits=[];
 for(const key of [...new Set([...Object.keys(old),...Object.keys(current)])]){
  const hasBefore=Object.hasOwn(result,key),hasAfter=Object.hasOwn(current,key);
  if(hasBefore===hasAfter&&JSON.stringify(result[key])===JSON.stringify(current[key]))continue;
  const wholeBefore=JSON.stringify(result,null,2)+"\n",before=hasBefore?clone(result[key]):null;
  if(hasAfter)result[key]=clone(current[key]);else delete result[key];
  edits.push({key,has_before:hasBefore,has_after:hasAfter,before,after:hasAfter?clone(current[key]):null,whole_before:identity(wholeBefore),whole_after:identity(JSON.stringify(result,null,2)+"\n")});
 }
 if(JSON.stringify(result,null,2)+"\n"!==currentRaw)throw Error("full forward contract result");
 let back=clone(result);
 for(const row of edits.slice().reverse()){
  if(JSON.stringify(identity(JSON.stringify(back,null,2)+"\n"))!==JSON.stringify(row.whole_after))throw Error("whole reverse contract state");
  if(Object.hasOwn(back,row.key)!==row.has_after||row.has_after&&JSON.stringify(back[row.key])!==JSON.stringify(row.after))throw Error("whole reverse contract field");
  if(row.has_before)back[row.key]=clone(row.before);else delete back[row.key];
 }
 if(JSON.stringify(back,null,2)+"\n"!==originalRaw)throw Error("entire original contract inverse");
 return{complete_original:originalRaw,complete_current:currentRaw,original:identity(originalRaw),current:identity(currentRaw),edits,whole_forward_equal:true,whole_reverse_equal:true};
}
