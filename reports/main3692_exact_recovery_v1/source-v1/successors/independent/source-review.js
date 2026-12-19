"use strict";
function reviewMain34daToAf299(input, identity) {
  const checks=[];
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label,detail=null){checks.push({label,pass:!!ok,detail});if(!ok)throw new Error("main successor metadata audit: "+label);}
  function equal(a,b,label){need(eq(a,b),label,{actual:a,expected:b});}
  equal(identity.identity(JSON.stringify(input,null,2)+"\n"),{"bytes":2207066,"sha256":"0f55d8148836259c1a71533202d352364b2c96cd9073e6029047f73eba239d46"},"complete fixed input bytes");
  equal(input.schema,"heptatorch.main34da-to-af299.complete-metadata-source-input.v1","input schema");
  equal(input.repository,"TrillionniumFoundation/HeptaTorch","repository");
  const base=JSON.parse(input.base_commit_raw);
  equal(base.sha,"34da88afacfc5680dc3274f8082edca87be4206a","fixed base");
  const cs=input.ancestor_commit_raws.map(x=>JSON.parse(x));
  equal(cs.length,13,"complete thirteen single-parent descendants");
  equal(cs[0].sha,"af2991b1aa0327c449cfdc1f0abdf65a6ae5d3d8","fixed successor");
  cs.forEach((c,i)=>{
    equal(c.parents.length,1,"one parent "+c.sha);
    equal(c.parents[0].sha,i+1<cs.length?cs[i+1].sha:base.sha,"exact parent link "+c.sha);
  });
  const t={};
  for(const [name,x] of Object.entries(input.trees)){
    const p=JSON.parse(x.raw);t[name]=p;
    need(p.truncated===false&&Array.isArray(p.tree),"complete tree "+name);
    need(new Set(p.tree.map(r=>r.path)).size===p.tree.length,"unique tree entries "+name);
  }
  equal(t.base_root.sha,base.tree.sha,"base root exact commit tree");
  equal(t.new_root.sha,cs[0].tree.sha,"successor root exact commit tree");
  function row(name,path){const r=t[name].tree.find(x=>x.path===path);need(!!r,"tree member "+name+"/"+path);return r;}
  for(const [name,x] of Object.entries(input.trees))if(x.parent!==null){
    const p=row(x.parent,x.path);equal(p.type,"tree","tree type "+name);equal(p.sha,t[name].sha,"complete linked child tree "+name);
  }
  for(const [path,x] of Object.entries(input.files)){
    equal(identity.identity(x.content),{bytes:x.bytes,sha256:x.sha256},"complete source identity "+path);
    const r=row(x.parent,x.name);equal(r.sha,x.blob,"Git tree blob "+path);
    equal(r.mode,"100644","regular source mode "+path);equal(r.type,"blob","source type "+path);equal(r.size,x.bytes,"Git tree source size "+path);
  }
  function delta(a,b){
    const x=new Map(t[a].tree.map(r=>[r.path,r])),y=new Map(t[b].tree.map(r=>[r.path,r]));
    return {before:x.size,after:y.size,added:[...y.keys()].filter(k=>!x.has(k)),removed:[...x.keys()].filter(k=>!y.has(k)),changed:[...x.keys()].filter(k=>y.has(k)&&(x.get(k).sha!==y.get(k).sha||x.get(k).type!==y.get(k).type||x.get(k).mode!==y.get(k).mode)),unchanged:[...x.keys()].filter(k=>y.has(k)&&x.get(k).sha===y.get(k).sha&&x.get(k).type===y.get(k).type&&x.get(k).mode===y.get(k).mode)};
  }
  const deltas={root:delta("base_root","new_root"),tools:delta("base_tools","new_tools"),current_runtime:delta("base_current","new_current"),docs:delta("base_docs","new_docs"),tests:delta("base_tests","new_tests"),common3692:delta("combined_core3692_v6_before","combined_core3692_v6_after"),mse3619:delta("mse_native_node3619_v5_before","mse_native_node3619_v5_after")};
  equal(deltas.root.changed,["README.md","docs","reports","tests","tools"],"root changes bounded to documentation tools tests reports");
  equal(deltas.root.added,[],"no added root entries");equal(deltas.root.removed,[],"no removed root entries");
  equal(deltas.tools.changed,["current_runtime"],"only current runtime tool subtree changed");
  equal(deltas.current_runtime.added,["adam_default_step3695_v1","mse_sum_order3697_v1"],"exact two new component directories");
  equal(deltas.current_runtime.changed,["combined_core3692_v6","mse_native_node3619_v5"],"exact two changed existing components");
  equal(deltas.current_runtime.removed,[],"no removed current component");
  equal(deltas.current_runtime.before,1171,"base current directory population");
  equal(deltas.current_runtime.after,1173,"successor current directory population");
  equal(deltas.docs.changed,["building-common3692.md"],"one changed existing build guide");
  equal(deltas.docs.added,[],"no added guide");equal(deltas.docs.removed,[],"no removed guide");
  equal(deltas.tests.added,["adam_default_step3695_public16_v1","class_index_common3692_public192_v1","mse_common3692_public192_v1","mse_same_parent3619_rank_v1","owned_adagrad_core3675_public48_v2"],"exact added test directories");
  equal(deltas.tests.changed,["mse_native_node3619_public192_v2","owned_adagrad_core3675_public48_v1","public_float_cumsum_core3675_v2"],"exact changed old test directories");
  equal(deltas.tests.removed,[],"no removed test directory");
  equal(deltas.common3692.added,["native-package"],"common3692 native package added");
  equal(deltas.common3692.changed,["evidence"],"common3692 existing source and manifest unchanged");
  for(const path of ["source-package","publication-manifest.json"]){
    equal(row("combined_core3692_v6_before",path).sha,row("combined_core3692_v6_after",path).sha,"common3692 unchanged whole "+path);
  }
  equal(deltas.mse3619.changed,["evidence"],"standalone MSE existing source native and manifests unchanged");
  equal(deltas.mse3619.added,[],"no new standalone MSE production member");
  equal(deltas.mse3619.removed,[],"no removed standalone MSE production member");
  for(const path of [".github","Makefile","compatibility","hia","third_party","validation"]){
    equal(row("base_root",path).sha,row("new_root",path).sha,"unchanged original default or acceptance subtree "+path);
  }
  for(const path of ["rankn_current","source"]){
    equal(row("base_current",path).sha,row("new_current",path).sha,"unchanged default current source tree "+path);
  }
  const file=p=>input.files[p].content;
  const registry=file("tools/current_runtime/rankn_current/build.py");
  need(/^CURRENT_PROFILE = "integrated1409"$/m.test(registry),"original registry default integrated1409");
  need(/^RANKN_PROFILE \?= integrated1409$/m.test(file("Makefile")),"original make rank profile integrated1409");
  const start=registry.indexOf("PROFILES = {"),end=registry.indexOf("\n}\n",start);
  need(start>=0&&end>start,"complete literal profile dictionary bounds");
  const profileNames=[...registry.slice(start,end).matchAll(/^    ["']([^"']+)["']:/gm)].map(x=>x[1]);
  equal(profileNames.length,32,"thirty-two unchanged registered profile literal entries");
  need(!profileNames.some(x=>/369[257]/.test(x)),"new source components not registered as default profile");
  const manifest=JSON.parse(file("tools/current_runtime/source/manifest.json"));
  equal(manifest.runtime.functions,800,"canonical manifest remains current800");
  equal(manifest.runtime.sha256,"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","canonical source identity unchanged");
  const acceptance=JSON.parse(file("compatibility/full-acceptance.json"));
  equal(acceptance.status,"HOLD","whole target acceptance HOLD");
  equal(acceptance.whole_pytorch_rewrite_complete,false,"no whole rewrite completion");
  equal(acceptance.gates.length,17,"seventeen full target gates");
  need(acceptance.gates.every(x=>x.status!=="PASS"&&x.status!=="COMPLETE"),"no full target gate accepted");
  const adam=JSON.parse(file("tools/current_runtime/adam_default_step3695_v1/source-package/composition.json"));
  equal(adam.parent,{bytes:11877133,functions:3692,sha256:"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"},"Adam exact common3692 parent declared");
  equal(adam.changed_functions,["owned_adam_new_step","owned_adam_step_exponent","owned_adam_apply"],"Adam three declared changed bodies");
  equal(adam.added_functions,["adam_default_previous_step_exponent","adam_default_f64_step_exponent","adam_default_increment_step"],"Adam three declared helpers");
  equal(adam.parameter_math_changed,false,"Adam parameter math unchanged declared");
  equal(adam.full_PyTorch_rewrite_complete,false,"Adam no full acceptance declaration");
  const mse=JSON.parse(file("tools/current_runtime/mse_sum_order3697_v1/source/contract.json"));
  equal(mse.parent.bytes,adam.parent.bytes,"MSE same parent bytes");equal(mse.parent.sha256,adam.parent.sha256,"MSE same parent SHA");
  equal(mse.changed_functions,["mse3602_tensor"],"MSE one declared caller change");
  equal(mse.added_functions,["mse_reduce_order_element","mse_reduce_order_cascade","mse_reduce_order_lane","mse_reduce_order_sum","mse_reduce_order_tensor"],"MSE five declared helpers");
  equal(mse.fixed_runtime,{torch:"2.15.0+cpu",git:"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",capability:"AVX2",threads:1},"MSE fixed reduction runtime declared");
  equal(mse.numerical_qualification,false,"MSE no numerical qualification declared");
  equal(mse.sameparent_expected_changed,false,"MSE original expected values unchanged declared");
  const n=JSON.parse(file("tools/current_runtime/adam_default_step3695_v1/native-package/native-source-manifest.json"));
  equal(n.actual_parent_source,{bytes:adam.parent.bytes,sha256:adam.parent.sha256},"Adam native source manifest same exact parent");
  equal(n.source,{bytes:11881356,sha256:"7049c2cea429ba39588158e8423b5e8bd133df9a0cec43a87874e6c7bc180fc2"},"Adam new source declared identity");
  equal(n.native_qualification_transferred,false,"native qualification not inherited in manifest");
  const lockGroups=[["tools/current_runtime/adam_default_step3695_v1/source-package/","source-lock.json"],["tools/current_runtime/mse_sum_order3697_v1/source/","source-lock.json"],["tools/current_runtime/adam_default_step3695_v1/native-package/","native-source-manifest.json"]];
  for(const [prefix,name] of lockGroups){const lock=JSON.parse(file(prefix+name));for(const [path,x] of Object.entries(input.files)){if(path.startsWith(prefix)&&path!==prefix+name&&lock.files[path.slice(prefix.length)])equal(identity.identity(x.content),lock.files[path.slice(prefix.length)],"selected complete manifest-bound source "+path);}}
  const diffs=[];
  for(const path of ["README.md","docs/building-common3692.md"]){
    const a=file("base/"+path),b=file(path);let p=0;while(p<a.length&&p<b.length&&a[p]===b[p])p++;let s=0;while(s<a.length-p&&s<b.length-p&&a[a.length-1-s]===b[b.length-1-s])s++;
    const oldBody=a.slice(p,a.length-s),newBody=b.slice(p,b.length-s);
    need(a.slice(0,p)+newBody+a.slice(a.length-s)===b,"complete documentation forward "+path,{before:identity.identity(a),after:identity.identity(b)});
    need(b.slice(0,p)+oldBody+b.slice(b.length-s)===a,"complete documentation coordinate inverse "+path,{before:identity.identity(b),after:identity.identity(a)});
    diffs.push({path,offset_utf16:p,old_complete_span:oldBody,new_complete_span:newBody,old:identity.identity(a),current:identity.identity(b)});
  }
  const summary={fixed_base:base.sha,fixed_successor:cs[0].sha,descendant_count:cs.length,common3692_source_tree:row("combined_core3692_v6_after","source-package").sha,common3692_publication_manifest:row("combined_core3692_v6_after","publication-manifest.json").sha,reconstruction_target_unchanged:true,makefile_unchanged:true,registered_default:"integrated1409",registered_profiles:profileNames,canonical_functions:800,new_components:[{name:"adam_default_step3695_v1",scope:"default scalar dtype for Adam/AdamW/AMSGrad step state; existing positive integral exponent domain retained",source:adam,parent:n.actual_parent_source,native_source_manifest:n.source},{name:"mse_sum_order3697_v1",scope:"fixed AVX2 F32 MSE reduction order; original NaN-word mismatch retained",contract:mse}],evidence_reported_in_documentation_only:true,whole_aggregate_loaded:false,vm_executed:false,native_executed:false,torch_executed:false,source_composer_executed:false,qualification_transferred:false,full_target_status:"HOLD",integration_implication:"The fixed common3692 reconstruction remains valid. New Adam/MSE components are separately named sibling changes with the same parent; this audit does not compose them or transfer reported numerical results."};
  return {schema:"heptatorch.main34da-to-af299.complete-metadata-source-review.v1",status:"PASS_FIXED_COMMIT_ANCESTRY_TREES_DOCUMENTS_AND_MANIFESTS_ONLY",checks:checks.length,complete_checks:checks,summary,complete_ancestry:cs.map(c=>({sha:c.sha,parent:c.parents[0].sha,tree:c.tree.sha,message:c.message})),complete_tree_deltas:deltas,complete_documentation_deltas:diffs,complete_received_file_identities:Object.fromEntries(Object.entries(input.files).map(([p,x])=>[p,{blob:x.blob,...identity.identity(x.content)}]))};
}
