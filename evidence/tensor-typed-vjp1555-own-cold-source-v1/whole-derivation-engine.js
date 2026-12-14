
const count=(text,part)=>text.split(part).length-1;
return {
 edit(state,label,before,after){
  if(before===after||count(state.raw,before)!==1)throw Error("one whole before: "+label);
  const raw=state.raw.replace(before,after);
  if(count(raw,after)!==1)throw Error("one whole after: "+label);
  return {raw,edits:[...state.edits,{label,before,after}]};
 },
 region(raw,from,to){
  const a=raw.indexOf(from),b=raw.indexOf(to,a+from.length);
  if(a<0||b<0)throw Error("missing exact region: "+from);
  return raw.slice(a,b);
 },
 inverse(state){
  let raw=state.raw;for(const e of state.edits.slice().reverse()){
   if(count(raw,e.after)!==1)throw Error("inverse unique: "+e.label);
   raw=raw.replace(e.after,e.before);
  }return raw;
 },
 definitions(raw){
  const re=/^def ([A-Za-z_]\w*)\([^\n]*\):/gm,matches=[...raw.matchAll(re)],out={};
  for(let i=0;i<matches.length;i++){let end=i+1<matches.length?matches[i+1].index:raw.indexOf('\nif __name__',matches[i].index);if(end<0)end=raw.length;out[matches[i][1]]=raw.slice(matches[i].index,end);}
  return out;
 }
};