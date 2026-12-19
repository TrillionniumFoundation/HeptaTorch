function review3924(input,pin,replay){
 const prefix="tools/current_runtime/floating_scan_autograd3924_v1/";
 function need(v,m){if(!v)throw Error(m);}
 function eq(a,b,m){need(JSON.stringify(a)===JSON.stringify(b),m);}
 function check(raw,w,m){const p=pin(raw);need(p.bytes===w.bytes&&p.sha256===w.sha256&&(!(w.git_blob||w.git_sha)||(w.git_blob||w.git_sha)===p.git_sha),m);return p;}
 check(input.manifest,{bytes:4187,sha256:"f79c6c02ea3222b02df0eece80029ecf95a78746eeeface2c5039305be8823c0"},"complete fixed source manifest");
 const manifest=JSON.parse(input.manifest);need(manifest.files.length===13,"all13 source inputs");
 for(const row of manifest.files){need(row.path.startsWith(prefix),"bound source prefix");check(input.files[row.path],row,"complete source "+row.path);}
 const read=n=>input.files[prefix+n],cur=JSON.parse(read("source-v1/functions.json")),previous=JSON.parse(read("source-v1/predecessor-functions.json")),derivation=JSON.parse(read("source-v1/derivation.json")),inverse=JSON.parse(read("source-v1/predecessor-inverse.json")),index=JSON.parse(read("source-v1/source-index.json"));
 need(Object.keys(index.files).length===6,"six indexed plus index");
 for(const [name,w]of Object.entries(index.files))check(read("source-v1/"+name),w,"whole source index "+name);
 need(Object.keys(cur).length===78&&Object.keys(previous).length===77&&derivation.hooks.length===17&&derivation.forks.length===40,"complete source census");
 const prior={...cur};
 for(const name of inverse.added_functions){need(name in prior&&!(name in previous),"new helper population");delete prior[name];}
 for(const e of [...inverse.edits].reverse()){need(prior[e.name].split(e.after).length===2,"unique full predecessor inverse");prior[e.name]=prior[e.name].replace(e.after,e.before);}
 eq(prior,previous,"whole77 function dictionary");need(JSON.stringify(prior,null,2)+"\n"===read("source-v1/predecessor-functions.json"),"whole215312 original bytes");
 const forks=[],originals={};
 for(const row of derivation.forks){
  const current=cur[row.name];need(pin(current).sha256===row.derived_sha256,"whole derived body");
  let before=current;for(const[a,b]of[...row.edits].reverse()){need(before.includes(b),"whole inverse context");before=before.split(b).join(a);}
  need(pin(before).sha256===row.original_sha256,"whole original body pin");
  let forward=before;for(const[a,b]of row.edits){need(forward.includes(a),"whole forward context");forward=forward.split(a).join(b);}
  need(forward===current,"whole fork both ways");originals[row.name]=before;
  forks.push({name:row.name,basis:row.basis,original:pin(before),current:pin(current),whole_forward_and_inverse:true});
 }
 need(read("source-v1/basis-publiccumsum3595-add.hepta")===read("diagnostic-v1/publiccumsum3595_add.hepta"),"complete preserving callee identity");
 const oldfill=originals.scanad3845_accumulate_fill,newfill=cur.scanad3845_accumulate_fill;
 const block=s=>s.slice(s.indexOf("block single("),s.indexOf("block write("));
 need(block(oldfill)===block(newfill),"entire original F32 branch");
 const changed=Object.keys(previous).filter(n=>cur[n]!==previous[n]);eq(changed,["scanad3845_accumulate_leaf","scanad3845_retain_value"],"only two callsite bodies change");
 eq(inverse.added_functions,["scanad3845_accumulate_fill"],"one complete new helper");
 const actualPin=check(input.actual_case,{bytes:8975,sha256:"71750cb182bc3d0f8dee120907ca5205443e00eba6a936bea8333a686db3ffa7",git_blob:"1cbea3a52054443a6dab53927659cd9041f462e7"},"entire actual case123");
 const comparePin=check(input.actual_compare,{bytes:399437,sha256:"236ebeac6ff2a1109afe992b71fabd1eb3f31c828c3ff2a1773fd08f9c82e50e",git_blob:"18d5897c63fdb0c047ca3b41876504148932acc1"},"entire actual fixed-reference comparison");
 const layoutPin=check(input.parent_layout,{bytes:829280,sha256:"71535705ff49f811746e20a5a61059c9d126cd4140c04f0389afb1ea0e8ba44b"},"entire actual immutable31 report");
 const actual=JSON.parse(input.actual_case),comparison=JSON.parse(input.actual_compare),diag=JSON.parse(read("diagnostic-v1/source-path-report.json"));
 const first=actual.observations.find(r=>r.stage==="gradient_metadata_1").tensor,second=actual.observations.find(r=>r.stage==="gradient_metadata_2").tensor;
 eq(first,diag.actual_case.first_gradient,"complete first actual gradient");
 eq(second,diag.actual_case.second_gradient,"complete second actual gradient");
 const difference=comparison.differences.find(x=>x.index===123&&JSON.stringify(x.path)===JSON.stringify(["observations",8,"tensor","logical_hex"]));eq(difference,diag.fixed_reference_difference,"complete actual comparison row");
 const functions=Object.fromEntries(["add64","publiccumsum3595_add"].map(n=>[n,read("diagnostic-v1/"+n+".hepta")]));
 const fromLE=s=>BigInt("0x"+s.match(/../g).reverse().join("")),toLE=n=>n.toString(16).padStart(16,"0").match(/../g).reverse().join("");
 const outcomes=first.logical_hex.match(/.{16}/g).map((word,i)=>{const x=fromLE(word),old=replay(functions,"add64",[x,x]),current=replay(functions,"publiccumsum3595_add",[x,x]);return{index:i,input_hex:word,old_hex:toLE(old.value),fixed_hex:toLE(current.value),old_trace:old.trace,fixed_trace:current.trace};});
 eq(outcomes,diag.outcomes,"all exact original and repaired branch traces");
 need(outcomes.map(x=>x.old_hex).join("")===second.logical_hex&&outcomes.map(x=>x.fixed_hex).join("")===difference.reference,"exact actual counterexample only");
 const layout=JSON.parse(input.parent_layout),groups=layout.whole_original_unit_inverse.input.map(r=>new Set(r.original_order));
 for(const m of layout.moves){need(groups[m.source].delete(m.function)&&!groups[m.destination].has(m.function),"exact actual111 movement");groups[m.destination].add(m.function);}
 const live=groups.filter(g=>g.size),location={};need(live.length===29,"complete29 core groups");live.forEach((g,i)=>{for(const n of g)location[n]=i;});
 const hints=[];
 for(const name of Object.keys(cur).filter(n=>!(n in location))){
  const callees=[...new Set([...cur[name].matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))],callers=Object.keys(cur).filter(n=>cur[n].includes('{"function":"'+name+'"}'));
  hints.push({name,body:pin(cur[name]),callees:callees.map(n=>({name:n,old_unit:location[n]??null})),common_callers:callers.map(n=>({name:n,old_unit:location[n]??null})),known_lower_bound:Math.max(0,...callees.filter(n=>n in location).map(n=>location[n])),known_upper_bound:Math.min(28,...callers.filter(n=>n in location).map(n=>location[n])),complete_new_source_capacity_qualification:false});
 }
 return {schema:"heptatorch.scan3924-independent-complete-source-review.v1",status:"PASS_COMPLETE_SOURCE_INVERSES_AND_ACTUAL_NAN_COUNTEREXAMPLE_ONLY",source_manifest:pin(input.manifest),source_index:pin(read("source-v1/source-index.json")),source_files:7,complete_review_inputs:13,common_bodies:78,hooks:17,declared_whole_forks:40,full_runtime_expected_functions:3924,complete_original77_bytes_recovered:true,changed_common_bodies:changed,new_helper:inverse.added_functions,complete_original_F32_branch_unchanged:true,original_F32_branch:pin(block(oldfill)),forks,actual_case:actualPin,actual_fixed_comparer:comparePin,parent31_report:layoutPin,actual_counterexample:outcomes,source_layout_hints:hints,Python_source_gate_executed:false,new_projected_source_available:false,native_executed:false,Torch_executed:false,full480_qualification_granted:false,whole_parent3845_source_read_performed:false,declared_parent_body_pins_verified_against_whole_inverses:true};
}
