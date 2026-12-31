function(codec,sha256,inputs){
 const need=codec.need,start=Date.now(),pin=x=>sha256(codec.bytes(x)),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const expected={
 baseline:[15614669,"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"],
 current:[15668588,"e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4"],
 spec9:[402074,"ad4acccbd89b778cdcefd07ad19c1081ebdfb99dabe90599e941add0bb047c7f"],
 current19:[574748,"18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad"],
 root4:[765260,"2fb0a211502f92331c3a0057f49dde5a13721ac4391a26cfe67f2fe3953f6491"],
 getw25:[53831,"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"],
 getw7:[21468,"a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547"]};
 const reads=[];for(const[k,[bytes,sha256]]of Object.entries(expected)){need(typeof inputs[k]==="string"&&same(pin(inputs[k]),{bytes,sha256}),"whole exact original source input "+k);reads.push({id:k,bytes,sha256});}
 const s9=JSON.parse(inputs.spec9),s19=JSON.parse(inputs.current19),r4=JSON.parse(inputs.root4),g25=JSON.parse(inputs.getw25),g7=JSON.parse(inputs.getw7);
 need(Object.keys(s9.functions).length===9&&Object.keys(s9.new_helpers).length===3&&Object.keys(s19.functions).length===19&&Object.keys(s19.new_helpers).length===4&&r4.functions.length===4&&r4.new_functions===0&&Object.keys(g25.functions).length===25&&Object.keys(g7.functions).length===7,"all original exact component populations");
 function endpoint(row,key="text"){const text=row[key];need(typeof text==="string"&&same(pin(text),row),"whole declared original endpoint");return text;}
 function once(raw,left,right){const at=raw.indexOf(left);need(at>=0&&raw.indexOf(left,at+1)<0,"one complete original function preimage");const out=raw.slice(0,at)+right+raw.slice(at+left.length);need(out.slice(0,at)+left+out.slice(at+right.length)===raw,"entire immediate source inverse");return{out,at};}
 function apply(raw,edits){const positions=[],events=[];let body=raw;for(const e of edits){let at;if(e.append){need(e.before==="","declared original helper append");at=body.length;body+=e.after;}else{const x=once(body,e.before,e.after);body=x.out;at=x.at;}positions.push({at,...e});events.push({name:e.name,kind:e.append?"append supplied original helper":"replace supplied full function",UTF16_code_unit_offset:at,removed:pin(e.before),inserted:pin(e.after)});}
  let inverse=body;for(const e of positions.slice().reverse()){need(inverse.slice(e.at,e.at+e.after.length)===e.after,"complete positioned source inverse preimage");inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);}need(inverse===raw,"entire original source restored");return{body,events,whole_inverse:true};
 }
 const complexEdits=[];
 for(const[name,r]of Object.entries(s9.functions)){const left=endpoint(r.before),right=endpoint(r.after);need(left===endpoint(s19.functions[name].before),"all9 original before endpoints retained in original19");
  let value=left;for(const e of r.exact_edits)value=once(value,e.before,e.after).out;need(value===right,"every exact original function edit");for(const e of r.exact_edits.slice().reverse())value=once(value,e.after,e.before).out;need(value===left,"every exact original function inverse");complexEdits.push({name,before:left,after:right});
 }
 const helpers=Object.entries(s9.new_helpers).map(([name,row])=>{const text=endpoint(row);need(text===endpoint(s19.new_helpers[name]),"whole helper independently retained in original19");const at=inputs.current.indexOf(text);need(at>=0&&inputs.current.indexOf(text,at+1)<0,"one observed helper occurrence in complete original19");return{name,text,at};}).sort((a,b)=>a.at-b.at);
 for(const x of helpers)complexEdits.push({name:x.name,before:"",after:x.text,append:true});
 const complex=apply(inputs.baseline,complexEdits);need(same(pin(complex.body),{bytes:15647368,sha256:"bf6be1bf0acfd26708fc56c932653fb370f060433830b2c1747cdf60d8c639ff"})&&[...complex.body.matchAll(/^fn /gm)].length===4459,"entire independently fixed original complex196 source");
 const rootEdits=r4.functions.slice().reverse().map(r=>{need(same(pin(r.whole_before),r.before)&&same(pin(r.whole_after),r.after),"all4 complete root pairs");return{name:r.name,before:r.whole_after,after:r.whole_before};});
 const getter=apply(inputs.current,rootEdits);need(same(pin(getter.body),{bytes:15665535,sha256:"2cb17f94b7d899327aa673594ae72d193f84fa3ff23fea55adb7e51e0db39056"})&&[...getter.body.matchAll(/^fn /gm)].length===4460,"entire independently fixed original getter reference");
 const edits25=Object.entries(g25.functions).map(([name,r])=>{need(same(pin(r.before_utf8),r.before)&&same(pin(r.after_utf8),r.after),"all25 original endpoints");return{name,before:r.before_utf8,after:r.after_utf8};});
 const edits7=Object.entries(g7.functions).map(([name,r])=>({name,before:endpoint(r.before,"whole_utf8"),after:endpoint(r.after,"whole_utf8")}));
 need(new Set([...edits25,...edits7].map(x=>x.name)).size===32,"all32 original disjoint function names");
 for(const row of Object.values(g7.dependencies)){const body=row.whole_utf8;need(same(pin(body),row.pin)&&getter.body.indexOf(body)>=0&&getter.body.indexOf(body,getter.body.indexOf(body)+1)<0,"complete immutable original dependency");}
 const a25=apply(getter.body,edits25),a7=apply(a25.body,edits7),b7=apply(getter.body,edits7),b25=apply(b7.body,edits25);need(a7.body===b25.body,"both complete original forward orders");
 const rev25=apply(a7.body,edits25.map(e=>({name:e.name,before:e.after,after:e.before}))),rev7=apply(rev25.body,edits7.map(e=>({name:e.name,before:e.after,after:e.before})));need(rev7.body===getter.body,"alternate complete reverse order");
 need(same(pin(a7.body),{bytes:15645515,sha256:"aae65cc9dd64336425e2f126032688c4ae12db8072d5afe5b2e1215f92a0cef3"})&&[...a7.body.matchAll(/^fn /gm)].length===4460,"entire independently fixed original getw32 FP8 source");
 const sources=[{id:"complete-original-complex196",raw_utf8:complex.body,events:complex.events,source_basis:reads.find(x=>x.id==="baseline")},{id:"complete-original-getter7-reference",raw_utf8:getter.body,events:getter.events,source_basis:reads.find(x=>x.id==="current")},{id:"complete-original-getw32-fp8",raw_utf8:a7.body,events:[...a25.events,...a7.events],source_basis:pin(getter.body)}].map(x=>({...x,...pin(x.raw_utf8),whole_source_inverse_verified:true,historical_creation_event_observed:false}));
 return{schema:"heptatorch.source147.three-original-full-runtime-cloud-byte-reconstruction.v1",status:"PASS_THREE_COMPLETE_ORIGINAL_FIXED_SOURCE_BODIES",reads,sources,complex_spec_parent_retained:s9.parent_runtime,reconstruction_baseline:reads.find(x=>x.id==="baseline"),root_patch_physical_runtime_retained:r4.expected_runtime,prior19_semantic_runtime_retained:reads.find(x=>x.id==="current"),distinct_declared_parents_not_conflated:true,both_getw32_forward_and_reverse_orders_equal:true,observed_cloud_elapsed_ms:Date.now()-start,original_Python_transforms_reexecuted:false,models_executed:false,native_executed:false,SOURCE_executed:false,H_workload_started:false};
}
