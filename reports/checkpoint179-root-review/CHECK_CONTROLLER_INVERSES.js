function checkControllerInverses(rows){
 const B=eval("("+load("r67:bytes")+")")(),out=[];let checks=0;
 function need(v,s){checks++;if(!v)throw Error(s);}
 function pin(raw,p,label){need(typeof raw==="string"&&p&&typeof p==="object",label+" input");const q=B.pin(raw);need(q.bytes===p.bytes,label+" bytes");need(q.sha256===p.sha256,label+" SHA256");if(p.git_blob_sha)need(B.gitsha(raw)===p.git_blob_sha,label+" Git");if(p.sha1)need(B.sha1(B.utf8(raw))===p.sha1,label+" SHA1");}
 for(const r of rows){const start=checks,j=JSON.parse(load("r67:inverse:"+r.sha)),before=j.complete_before_utf8??j.complete_before??j.before,after=j.complete_after_utf8??j.complete_after??j.after;
 const pbefore=typeof j.before==="object"?j.before:j.whole_before,pafter=typeof j.after==="object"?j.after:j.whole_after;
 pin(before,pbefore,r.path+" before");pin(after,pafter,r.path+" after");let work=before;
 for(const e of j.edits){if(typeof e.full_before==="string"){need(work.slice(e.offset,e.offset+e.full_before.length)===e.full_before,"complete offset before");work=work.slice(0,e.offset)+e.full_after+work.slice(e.offset+e.full_before.length);}
 else{const a=e.old_literal??e.before,b=e.new_literal??e.after,n=e.replaced_occurrences??e.occurrences??1;need(typeof a==="string"&&a.length>0&&typeof b==="string","literal edit type");need(work.split(a).length-1===n,"exact forward occurrence");if(e.old_literal)pin(work,e.before,"step before");work=work.split(a).join(b);if(e.old_literal)pin(work,e.after,"step after");}}
 need(work===after,"whole forward equality");
 for(const e of [...j.edits].reverse()){if(typeof e.full_before==="string"){need(work.slice(e.offset,e.offset+e.full_after.length)===e.full_after,"complete offset after");work=work.slice(0,e.offset)+e.full_before+work.slice(e.offset+e.full_after.length);}
 else{const a=e.old_literal??e.before,b=e.new_literal??e.after,n=e.replaced_occurrences??e.occurrences??1;need(b.length>0&&work.split(b).length-1===n,"exact reverse occurrence");work=work.split(b).join(a);}}
 need(work===before,"whole reverse equality");out.push({path:r.path,git_blob_sha:r.sha,bytes:r.bytes,sha256:r.sha256,edits:j.edits.length,assertions:checks-start,whole_forward_equal:true,whole_reverse_equal:true});}
 return {schema:"heptatorch.root.complete-controller-inverse-review.v1",status:"PASS_ALL_COMPLETE_CONTROLLER_INVERSES",files:out,complete_inverse_count:out.length,edit_count:out.reduce((n,r)=>n+r.edits,0),assertions:checks,new_HIA_execution:false,new_Torch_execution:false,full_SOURCE_admission:false,runtime_qualified:false};
}
