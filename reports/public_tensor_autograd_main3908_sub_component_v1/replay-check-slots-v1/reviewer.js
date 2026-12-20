function reviewSubReplayCheckSlotRepair(input,U){
"use strict";
const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const json=v=>JSON.stringify(v),repair=JSON.parse(input.complete_repair),old=repair.complete_before,next=repair.complete_after;
need(repair.complete_edits.length===3,"exact three replay-only changes");
let value=old;for(const [i,e]of repair.complete_edits.entries()){need(value.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward edit "+i);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}
need(value===next,"entire corrected replay afterimage");
for(let i=repair.complete_edits.length-1;i>=0;i--){const e=repair.complete_edits[i];need(value.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse edit "+i);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
need(value===old,"entire original replay retained");
need(next.includes('const slots=[" raw text"," full bytes/SHA256"," original Git blob identity"].map')&&next.indexOf('const slots=[" raw text"')<next.indexOf('const raw=verify(await readBlobRawString'),"three source verification slots reserved before asynchronous read");
need(next.includes("verify(await readBlobRawString(p.blob_sha),p,label,slots)")&&!next.includes(".sort("),"same whole-source verification, no after-the-fact check sorting");
const author=JSON.parse(input.complete_author_output),root=JSON.parse(input.complete_root_output),stable=JSON.parse(input.complete_stable_output),rev=JSON.parse(input.complete_reverse),fwd=JSON.parse(input.complete_forward);
function counts(rows){const map=new Map();for(const r of rows){const key=json(r);map.set(key,(map.get(key)||0)+1);}return map;}
function permutation(from,to){const map=new Map();from.forEach((r,i)=>{const k=json(r),q=map.get(k)||[];q.push(i);map.set(k,q);});return to.map(r=>{const q=map.get(json(r));need(q&&q.length>0,"each original check retained including duplicates");return q.shift();});}
const permutations={};
for(const [label,result]of [["author",author],["root",root]]){
need(result.complete_replay_checks.length===223&&stable.complete_replay_checks.length===223,"all223 complete checks "+label);
const a={...result},b={...stable};delete a.complete_replay_checks;delete b.complete_replay_checks;need(json(a)===json(b),"all complete other fields unchanged "+label);
const oldCounts=counts(result.complete_replay_checks),newCounts=counts(stable.complete_replay_checks);need(oldCounts.size===newCounts.size&&[...oldCounts].every(([k,n])=>newCounts.get(k)===n),"full check multiset exact "+label);
permutations[label+"_to_reserved_request_order"]=permutation(result.complete_replay_checks,stable.complete_replay_checks);
}
need(json(rev.complete_replay_result)===json(stable)&&json(fwd.complete_replay_result)===json(stable),"whole42567 output exact across actual opposite schedules");
for(const [name,entry]of [["reverse",rev],["forward",fwd]]){
need(entry.order===name&&entry.complete_callback_batches.length===25,"all25 complete source callback batches "+name);
for(const [i,row]of entry.complete_callback_batches.entries()){
const expected=row.complete_requested_blobs.map((_,j)=>j);if(name==="reverse")expected.reverse();
need(row.ordinal===i&&row.all_original_raw_reads_complete===true&&json(row.complete_resolution_ordinals)===json(expected),"complete actual callback schedule "+name+":"+i);
need(json(row.complete_resolved_blobs)===json(expected.map(j=>row.complete_requested_blobs[j])),"whole source identities in actual completion order "+name+":"+i);
}
need(entry.complete_callback_batches.filter(x=>x.complete_requested_blobs.length>1).length===13,"thirteen actual concurrent source batches "+name);
need(entry.scope.loader_predicates_executed===true&&entry.scope.original_checks_sorted===false&&entry.scope.original_checks_deleted===false,"complete original predicates and no output transformation "+name);
}
need(stable.complete_source_read_roster.length===65&&stable.complete_replay_checks.every(x=>x.pass===true),"same complete65 source bindings and223 passed predicates");
need(json(author.complete_replayed_outputs)===json(root.complete_replayed_outputs)&&json(root.complete_replayed_outputs)===json(stable.complete_replayed_outputs),"all four complete generated source results byte identities unchanged");
return {schema:"heptatorch.sub.replay-reserved-check-slots-review.v1",status:"PASS_SOURCE_REPLAY_ORDER_REPAIR_ONLY",check_count:checks.length,complete_checks:checks,
complete_before:U.identity(old),complete_after:U.identity(next),complete_author_result:U.identity(input.complete_author_output),complete_root_result:U.identity(input.complete_root_output),complete_original_root_differences:U.identity(input.complete_root_differences),complete_stable_result:U.identity(input.complete_stable_output),
complete_permutations:permutations,original_check_count:223,original_reads:65,callback_batches_per_run:25,concurrent_batches_per_run:13,complete_reverse_and_forward_byte_equal:true,source_checks_sorted:false,source_checks_deleted:false,
unchanged_four_generated_source_outputs:stable.complete_replayed_outputs,production26_changed:false,Python_executed:false,native_executed:false,Torch_executed:false,original_failure_preserved:true,refs_written:false};
}