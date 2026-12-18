function deriveRetainText(original,edits,identity){
 const need=(v,m)=>{if(!v)throw Error("retained derivation: "+m)},rows=[];let raw=original;
 for(const e of edits){need(typeof e.before==="string"&&e.before.length>0&&e.before!==e.after,"nonempty edit");
 const points=[];let at=raw.indexOf(e.before);while(at>=0){points.push(at);at=raw.indexOf(e.before,at+e.before.length);}
 need(points.length===e.count,"exact before population "+e.label);const before=raw;
 raw=raw.split(e.before).join(e.after);rows.push({...e,positions:points,before_source:identity(before),after_source:identity(raw)});
 }
 let global=raw,position=raw;
 for(const e of [...rows].reverse()){need(global.split(e.after).length-1===e.count,"inverse population "+e.label);global=global.split(e.after).join(e.before);
 const delta=e.after.length-e.before.length;for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*delta;need(position.slice(at,at+e.after.length)===e.after,"position inverse context");position=position.slice(0,at)+e.before+position.slice(at+e.after.length);}
 }
 need(global===original&&position===original,"both complete inverses");
 return {source:raw,ledger:{original:identity(original),current:identity(raw),edits:rows,global_inverse_equal:true,coordinate_inverse_equal:true}};
}