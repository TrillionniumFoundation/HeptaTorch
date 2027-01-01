function checkV2Inverse(inv){
 const B=eval("("+load("r67:bytes")+")")();let checks=0;const rows=[];
 function need(v,m){checks++;if(!v)throw Error(m);}
 function bind(raw,p){const q=B.pin(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256,"complete endpoint bytes");need(B.gitsha(raw)===p.git_blob_sha,"complete endpoint Git");}
 for(const [name,j]of [...Object.entries(inv.source_controls),["workflow",inv.workflow]]){
 const before=j.complete_before_utf8,after=j.complete_after_utf8;bind(before,j.original||j.before);bind(after,j.candidate||j.after);let work=before;
 for(const e of j.edits){need(work.split(e.before).length-1===e.count,"all forward counts");work=work.split(e.before).join(e.after);}
 need(work===after,"entire forward control");for(const e of [...j.edits].reverse()){need(work.split(e.after).length-1===e.count,"all inverse counts");work=work.split(e.after).join(e.before);}need(work===before,"entire reverse control");rows.push({component:name,edit_groups:j.edits.length,whole_forward_reverse_equal:true});}
 const b=inv.bundle;bind(b.complete_before_utf8,b.before);bind(b.complete_after_utf8,b.after);
 return {schema:"heptatorch.root.v2-complete-controller-replay.v1",status:"PASS_NINE_COMPLETE_CONTROL_INVERSES_AND_BUNDLE_IDENTITIES",components:rows,complete_control_count:rows.length,edit_groups:rows.reduce((n,r)=>n+r.edit_groups,0),assertions:checks,native_executed:false,new_CI_result:"NOT_OBSERVED"};
}
