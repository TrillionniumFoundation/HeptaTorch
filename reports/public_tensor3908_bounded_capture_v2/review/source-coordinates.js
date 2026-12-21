function deriveCompleteSourceCoordinates(before,after){
"use strict";
const lines=s=>s.match(/[^\n]*\n|[^\n]+$/g)||[],a=lines(before),b=lines(after),cols=b.length+1;
if((a.length+1)*cols>4000000)throw Error("bounded full source line-diff matrix");
const dp=new Uint32Array((a.length+1)*cols);
for(let i=a.length-1;i>=0;i--)for(let j=b.length-1;j>=0;j--)dp[i*cols+j]=a[i]===b[j]?1+dp[(i+1)*cols+j+1]:Math.max(dp[(i+1)*cols+j],dp[i*cols+j+1]);
const edits=[];let i=0,j=0,oldAt=0,newAt=0,current=null;
const flush=()=>{if(current){let p=0;while(p<current.before.length&&p<current.after.length&&current.before[p]===current.after[p])p++;let q=0;while(q<current.before.length-p&&q<current.after.length-p&&current.before[current.before.length-1-q]===current.after[current.after.length-1-q])q++;edits.push({before_start:current.before_start+p,after_start:current.after_start+p,before:current.before.slice(p,current.before.length-q),after:current.after.slice(p,current.after.length-q)});current=null;}};
while(i<a.length||j<b.length){
 if(i<a.length&&j<b.length&&a[i]===b[j]){flush();oldAt+=a[i].length;newAt+=b[j].length;i++;j++;continue;}
 if(!current)current={before_start:oldAt,after_start:newAt,before:"",after:""};
 if(j===b.length||(i<a.length&&dp[(i+1)*cols+j]>=dp[i*cols+j+1])){current.before+=a[i];oldAt+=a[i].length;i++;}
 else{current.after+=b[j];newAt+=b[j].length;j++;}
}
flush();
function apply(source,reverse){let out="",at=0;for(const e of edits){const start=reverse?e.after_start:e.before_start,old=reverse?e.after:e.before,next=reverse?e.before:e.after;if(start<at||source.slice(start,start+old.length)!==old)throw Error("full exact source edit coordinate");out+=source.slice(at,start)+next;at=start+old.length;}return out+source.slice(at);}
if(apply(before,false)!==after||apply(after,true)!==before)throw Error("complete forward/inverse source mismatch");
return{coordinate_unit:"UTF16_CODE_UNITS_OF_COMPLETE_SOURCE",edits,complete_forward_equal:true,complete_inverse_equal:true};
}
