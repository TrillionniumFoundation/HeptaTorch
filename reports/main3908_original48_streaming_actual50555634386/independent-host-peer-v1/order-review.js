function reviewFixed1071ReplayOrderPatch(I,U){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),checks=[];
 function yes(v,label){checks.push({label,pass:!!v});if(!v)throw Error("order patch peer: "+label);}
 const D=I.delta,E=I.root_order_evidence,old=I.complete_old_replay,now=I.complete_stable_replay;
 yes(D.complete_before===old&&D.complete_after===now,"whole old and corrected wrapper");
 const e=D.complete_edit;
 yes(old.slice(e.offset,e.offset+e.before.length)===e.before&&old.slice(0,e.offset)+e.after+old.slice(e.offset+e.before.length)===now,"one exact forward edit");
 yes(now.slice(e.offset,e.offset+e.after.length)===e.after&&now.slice(0,e.offset)+e.before+now.slice(e.offset+e.after.length)===old,"whole reverse to original wrapper");
 yes(e.before==="complete_read_roster:reads,"&&e.after.startsWith("complete_read_roster:reads.slice().sort("),"only audit roster expression changes");
 for(const s of[
  'if(pendingRaw!==expectedPending)throw Error("complete source-only host result not reproduced byte for byte");',
  'if(JSON.stringify(review,null,2)+"\\n"!==expectedReview)throw Error("complete finite source review not reproduced byte for byte");',
  'if(JSON.stringify(controls,null,2)+"\\n"!==expectedControls)throw Error("complete nonnative IO controls not reproduced byte for byte");'
 ])yes(old.includes(s)&&now.includes(s),"original internal whole-output guard unchanged "+s);
 new Function(now+";return replayMain3908Fixed1071PreparedHost;");
 yes(true,"corrected host JavaScript syntax compiled only, not called");
 yes(I.complete_author_expected===E.complete_original_expected,"root evidence contains entire frozen author output");
 yes(eq(U.identity(E.complete_root_actual),{bytes:25200,sha256:"6da90cea155fc07355e5b4a10525db90b1a8c99496609748c508a3c6a1e6cd2a"}),"entire saved root fresh output identity");
 const compare=new Function(I.complete_comparator+";return compareFixed1071ReplayReadOrder;")();
 const positive=compare(E.complete_original_expected,E.complete_root_actual,U);
 yes(positive.rows===33&&positive.full_bytes_outside_roster_equal,"complete original/root comparison only permits roster permutation");
 yes(eq(positive.complete_canonical_identity,U.identity(I.complete_stable_expected)),"exact corrected expected output follows only stable row ordering");
 const stablePositive=compare(E.complete_original_expected,I.complete_stable_expected,U);
 yes(stablePositive.status==="PASS_ONLY_COMPLETE_READ_ROSTER_PERMUTATION","entire stable expected remains equivalent");
 const base=JSON.parse(E.complete_original_expected),print=o=>JSON.stringify(o,null,2)+"\n",clone=o=>JSON.parse(JSON.stringify(o));
 const reverse=clone(base);reverse.complete_read_roster.reverse();
 yes(compare(E.complete_original_expected,print(reverse),U).rows===33,"all33 arbitrarily reversed rows accepted");
 const duplicates=clone(base);duplicates.complete_read_roster[32]={...duplicates.complete_read_roster[0]};
 const duplicatePermutation=clone(duplicates);duplicatePermutation.complete_read_roster.reverse();
 yes(compare(print(duplicates),print(duplicatePermutation),U).duplicate_multiplicity_preserved,"positive synthetic duplicated rows preserved, never deduplicated");
 const refusals=[];
 function reject(name,mutate,rawMutation){
  const value=clone(base);if(mutate)mutate(value);
  const raw=rawMutation?rawMutation(print(value)):print(value);
  let error=null;try{compare(E.complete_original_expected,raw,U);}catch(e){error=String(e);}
  yes(error!==null,"refuse "+name);refusals.push({name,complete_rejected_input_identity:U.identity(raw),error,mutation_source:String(mutate||rawMutation)});
 }
 reject("drop one complete row",v=>v.complete_read_roster.pop());
 reject("append one duplicate row",v=>v.complete_read_roster.push({...v.complete_read_roster[0]}));
 reject("replace distinct row by duplicate",v=>v.complete_read_roster[32]={...v.complete_read_roster[0]});
 reject("change exact label",v=>v.complete_read_roster[0].label+="x");
 reject("change complete blob SHA",v=>v.complete_read_roster[0].blob_sha="0".repeat(40));
 reject("change byte count",v=>v.complete_read_roster[0].bytes++);
 reject("change complete SHA256",v=>v.complete_read_roster[0].sha256="0".repeat(64));
 reject("string byte count",v=>v.complete_read_roster[0].bytes=String(v.complete_read_roster[0].bytes));
 reject("fractional byte count",v=>v.complete_read_roster[0].bytes+=0.5);
 reject("unsafe byte count",v=>v.complete_read_roster[0].bytes=9007199254740992);
 reject("negative byte count",v=>v.complete_read_roster[0].bytes=-1);
 reject("uppercase Git SHA",v=>v.complete_read_roster[0].blob_sha=v.complete_read_roster[0].blob_sha.toUpperCase());
 reject("extra row field",v=>v.complete_read_roster[0].ignored=true);
 reject("missing row field",v=>delete v.complete_read_roster[0].label);
 reject("reorder fields inside a row",v=>{const x=v.complete_read_roster[0];v.complete_read_roster[0]={bytes:x.bytes,label:x.label,blob_sha:x.blob_sha,sha256:x.sha256};});
 reject("change non-roster execution status",v=>v.status="PASS");
 reject("change nested source result",v=>v.complete_source_review.status="WRONG");
 reject("change raw whitespace outside roster",null,r=>r.replace('  "schema":','   "schema":'));
 reject("duplicate row key",null,r=>{const at=r.indexOf('  "complete_read_roster": ['),tail=r.slice(at).replace(/("bytes": [0-9]+,)/,'$1\n      $1');return r.slice(0,at)+tail;});
 const author=JSON.parse(E.complete_original_expected),actual=JSON.parse(E.complete_root_actual);
 yes(eq(E.root_rows_from_original_indices.map(i=>author.complete_read_roster[i]),actual.complete_read_roster),"all33 root permutation coordinates reproduce entire rows");
 const nonRosterA={...author},nonRosterB={...actual};delete nonRosterA.complete_read_roster;delete nonRosterB.complete_read_roster;
 yes(eq(nonRosterA,nonRosterB),"all other complete source output values unchanged");
 yes(E.original_first_root_comparison.original_complete_output_not_retained===true,"initial comparison output loss remains explicitly recorded");
 yes(old.includes("const raw=await io.read(pin)")&&old.indexOf("reads.push")>old.indexOf("const raw=await io.read(pin)"),"confirmed completion-order audit mechanism");
 yes((I.complete_loader.match(/Promise\.allSettled/g)||[]).length===2,"both source and metadata batches remain concurrent production IO");
 return{schema:"heptatorch.main3908.fixed1071.independent-replay-order-peer.v1",status:"PASS_ROSTER_ONLY_ORDER_CORRECTION",checks:checks.length,complete_checks:checks,complete_actual_comparison:positive,complete_stable_comparison:stablePositive,complete_refusals:refusals,production12_host_files_changed:false,old_18443_or84_or18_replayed:false,actual_window_or_archive_decoded:false,native_or_Torch_executed:false};
}