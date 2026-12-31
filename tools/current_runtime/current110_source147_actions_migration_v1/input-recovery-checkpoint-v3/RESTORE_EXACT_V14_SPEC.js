function(original,derivation,inventory,bundleMembers){
 const need=(v,m)=>{if(!v)throw Error(m);};const clone=x=>JSON.parse(JSON.stringify(x));
 const spec=clone(original),H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1";
 const roots={stage:H+"/r56-current110-source147-controls-v14",input_root:H+"/r56-current110-source147-inputs-v14",audit:H+"/r56-current110-source147-materialization-v14",proposal:H+"/r56-current110-source147-proposal-v14",actual:H+"/r56-current110-source147-actual-v14"};
 for(const [k,v]of Object.entries(roots))spec[k]=v;const pins=new Map(inventory.map(x=>[x.name,{bytes:x.bytes,sha256:x.sha256}]));
 for(const name of Object.keys(spec.outputs)){need(pins.has(name),"whole declared output "+name);spec.outputs[name]={path:(name.startsWith("inputs/")?roots.input_root:roots.stage)+"/"+name.split("/").slice(1).join("/"),...pins.get(name)};}
 const relocate=x=>Array.isArray(x)?x.map(relocate):x&&typeof x==="object"?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,relocate(v)])):typeof x==="string"?["stage","input_root","proposal","actual"].reduce((v,k)=>v===original[k]||v.startsWith(original[k]+"/")?roots[k]+v.slice(original[k].length):v,x):x;
 for(const row of spec.copies)row.output=relocate(row.output);
 spec.source_execution_args=JSON.parse(derivation.original_SOURCE_launch_inverse.after.whole_utf8);
 const names=Object.keys(bundleMembers).filter(x=>x.startsWith("stage/")).map(x=>x.slice(6)).sort();need(names.length===27,"original27");
 const extra=names.map(name=>({path:original.stage+"/"+name,...bundleMembers["stage/"+name]}));
 extra.push(...Object.values(derivation.previous_source147_failure));
 for(let v=2;v<=13;v++){const prior=derivation["previous_source147_v"+v];need(prior,"complete previous record "+v);extra.push(...prior.controls,...prior.failure);if(v===7)extra.push(prior.complete_static_verification,prior.complete_physical_gate.compressed);if(v===8)extra.push(...prior.memory,...prior.completed_query,...prior.core_preparation_logs);if(v>=9)extra.push(...prior.memory,...prior.partial_children);spec["previous_source147_v"+v+"_failure"]=clone(prior);spec.closed_directories[H+"/r56-current110-source147-controls-v"+v]=names.slice();spec.closed_directories[prior.actual_directory]=clone(prior.actual_members);}
 extra.push(...Object.values(derivation.current_entity_observation.documents));
 const fixed=new Map(spec.fixed_inputs.map(x=>[x.path,x]));for(const row of extra){const old=fixed.get(row.path);need(!old||(old.bytes===row.bytes&&old.sha256===row.sha256&&Object.keys(old).sort().join(",")===Object.keys(row).sort().join(",")),"exact original duplicate "+row.path);fixed.set(row.path,clone(row));}
 spec.fixed_inputs=[...fixed.keys()].sort().map(k=>fixed.get(k));spec.closed_directories[original.stage]=names;spec.previous_source147_failure=clone(derivation.previous_source147_failure);spec.current_entity_observation=clone(derivation.current_entity_observation);spec.closed_directories[spec.current_entity_observation.output]=clone(spec.current_entity_observation.members);
 need(spec.fixed_inputs.length===2564&&Object.keys(spec.closed_directories).length===54,"complete fixed population");
 const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
 return JSON.stringify(ordered(spec),null,2)+"\n";
}
