function check(B,relations,oldIndex,newIndex,trigger,rows,prefix,workflow){
 const need=(v,m)=>{if(!v)throw Error(m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),proof=[];
 for(const r of relations){
  let s=r.before;
  for(const e of r.steps){need(same(B.pin(s),e.before),'whole predecessor');need(s.slice(e.offset,e.offset+e.before_utf8.length)===e.before_utf8,'exact interval');s=s.slice(0,e.offset)+e.after_utf8+s.slice(e.offset+e.before_utf8.length);need(same(B.pin(s),e.after),'whole successor');}
  need(s===r.after,'whole forward');
  for(const e of [...r.steps].reverse()){need(s.slice(e.offset,e.offset+e.after_utf8.length)===e.after_utf8,'inverse interval');s=s.slice(0,e.offset)+e.before_utf8+s.slice(e.offset+e.after_utf8.length);}
  need(s===r.before,'whole inverse');proof.push({before:B.pin(r.before),after:B.pin(r.after),edits:r.steps.length});
 }
 const a=JSON.parse(oldIndex),b=JSON.parse(newIndex),t=JSON.parse(trigger),m=new Map(rows.map(r=>[r.path,r]));
 need(a.files.length===33&&b.files.length===34,'33 plus one');
 need(same(a.original14_limits,b.original14_limits),'original14');
 for(const r of a.files){const q=b.files.find(x=>x.name===r.name);need(q&&(r.name==='RUN_ONCE.py'||same(r,q)),'original input role');}
 for(const q of b.files){const p=m.get(prefix+q.name);need(p&&p.sha===q.git_blob_sha&&p.bytes===q.bytes&&p.sha256===q.sha256,'exact staged file '+q.name);}
 need(same(t.checkout_inputs,B.pin(newIndex)),'exact trigger');
 let w=workflow.complete_before_utf8;
 for(const e of workflow.changes){need(w.split(e.before).length===2,'workflow interval');w=w.replace(e.before,e.after);}
 need(w===workflow.complete_after_utf8,'whole workflow');
 for(const e of [...workflow.changes].reverse()){need(w.split(e.after).length===2,'workflow inverse interval');w=w.replace(e.after,e.before);}
 need(w===workflow.complete_before_utf8,'whole workflow inverse');
 need(workflow.complete_after_utf8.includes('fusion_test="$fusion_root/executor-protocol"'),'actual tests kept with uploaded output');
 return{schema:'heptatorch.owner-fusion.root-final34-binding-review.v1',status:'PASS_COMPLETE_ROOT_INVERSES_AND_FINAL34_STAGED_BINDINGS',source_relations:proof,checked_roles:b.files,original14_limits:b.original14_limits,trigger_bound:true,workflow_forward_inverse:true,new_Python_pipe_tests_executed:false,new_HIA_or_native_executed:false};
}
