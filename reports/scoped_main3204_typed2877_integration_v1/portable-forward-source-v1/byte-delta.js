function portableByteDelta(before,after,identity) {
 const need=(x,m)=>{if(!x)throw Error(m);},hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 need(before instanceof Uint8Array&&after instanceof Uint8Array,"whole byte arrays");
 const rows=[];for(let i=0;i<after.length;){if((i<before.length?before[i]:0)===after[i]){i++;continue;}const start=i;while(i<after.length&&(i>=before.length?0:before[i])!==after[i])i++;const prior=new Uint8Array(i-start);for(let j=start;j<i;j++)prior[j-start]=j<before.length?before[j]:0;rows.push({offset:start,before_hex:hex(prior),after_hex:hex(after.slice(start,i))});}
 const result=after.length<=before.length?before.slice(0,after.length):new Uint8Array(after.length);if(after.length>before.length)result.set(before);
 for(const r of rows)result.set(Uint8Array.from(r.after_hex.match(/../g),x=>parseInt(x,16)),r.offset);
 need(result.every((x,i)=>x===after[i]),"complete delta reconstruction");
 return{base:identity(before),result:identity(after),result_length:after.length,full_bytes_compared:after.length,base_normalization:"truncate or extend with zero bytes to result_length before applying every recorded difference",truncated_base_tail_hex:after.length<before.length?hex(before.slice(after.length)):"",complete_byte_differences:rows};
}