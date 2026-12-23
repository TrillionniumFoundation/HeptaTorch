function reviewDescriptors(H,admissionRaw,sourceBodies,census,actual) {
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v, eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const checks=[],ck=(name,c)=>{checks.push({name,pass:!!c});if(!c)throw Error(name);};
 const literal=admissionRaw.match(/^ANCESTOR_DESCRIPTOR_SOURCES = json\.loads\(("(?:[^"\\]|\\.)*")\)$/m);ck("exact source-container declaration exists",!!literal);
 const pins=JSON.parse(JSON.parse(literal[1])),fields=["path","blob_sha","bytes","sha256"],values={},sourceRows=[];
 for(const [role,pin]of Object.entries(pins)){const body=sourceBodies[pin.blob_sha];ck("source whole identity "+role,eq(H.identity(body.raw),Object.fromEntries(fields.filter(k=>k!=="path").map(k=>[k,pin[k]]))));values[role]=JSON.parse(body.raw);sourceRows.push({role,pin,whole_original_bytes_verified:true});}
 const names=[...admissionRaw.match(/ANCESTOR_DESCRIPTOR_CONTROL_NAMES = \(([\s\S]*?)\n\)/)[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]);
 const requests=[];let selectedCount=0;
 const selected=(role,pointer,d,extra)=>{selectedCount++;ck("selected fields "+role+pointer,eq(Object.keys(d).sort(),[...fields,...extra].sort())&&typeof d.path==="string"&&typeof d.blob_sha==="string"&&typeof d.sha256==="string"&&Number.isInteger(d.bytes));if(extra.length)requests.push({source_role:role,json_pointer:pointer,descriptor:d});};
 const n=values.numerical_bundle;
 ck("two exact original roles",n.original_function_provider_unit58.role==="union58"&&n.proposed_new_provider_unit57.name==="main_callforward_3908_v1_57");
 selected("numerical_bundle","/original_function_provider_unit58",n.original_function_provider_unit58,["role"]);
 selected("numerical_bundle","/proposed_new_provider_unit57",n.proposed_new_provider_unit57,["name"]);
 const units=values.export_units.complete_units, prior=values.portable_parent_units.complete_units;
 ck("two full64 ordered unit populations",units.length===64&&prior.length===64&&new Set(units.map(x=>x.name)).size===64&&eq(units.map(x=>x.name),prior.map(x=>x.name)));
 for(const [i,row]of units.entries())for(const pop of ["base","typed_parent","mean_parent","parent_union","candidate"]){const d=row[pop],extra=eq(Object.keys(d).sort(),fields.slice().sort())?[]:["name"];if(extra.length)ck("unit metadata agrees "+i+"/"+pop,d.name===row.name);selected("export_units","/complete_units/"+i+"/"+pop,d,extra);}
 for(const [i,row]of prior.entries()){const d=row.candidate,extra=eq(Object.keys(d).sort(),fields.slice().sort())?[]:["name"];if(extra.length)ck("portable metadata agrees "+i,d.name===row.name);selected("portable_parent_units","/complete_units/"+i+"/candidate",d,extra);}
 ck("original probe before absent",values.base_contract.probe.before===null);selected("base_contract","/probe",values.base_contract.probe,["before"]);
 const m=values.aggregate_parts;ck("whole original aggregate unchanged",eq(m.whole,values.base_contract.complete_plan_identity)&&m.complete_original_bytes_verified===true&&m.logical_aggregate_GET_permitted===false&&m.complete_ordered_parts.length===7);
 let off=0;for(const [i,d]of m.complete_ordered_parts.entries()){ck("part exact original interval "+i,[d.ordinal,d.start,d.end_exclusive].every(Number.isInteger)&&d.ordinal===i&&d.start===off&&d.end_exclusive-d.start===d.bytes);selected("aggregate_parts","/complete_ordered_parts/"+i,d,["ordinal","start","end_exclusive"]);off=d.end_exclusive;}
 ck("394 positions and aggregate extent",selectedCount===394&&off===4555762&&off===m.whole.bytes);
 const map=new Map();for(const r of requests){const path=r.descriptor.path;if(!map.has(path))map.set(path,{descriptor:r.descriptor,canonical_pin:Object.fromEntries(fields.map(k=>[k,r.descriptor[k]])),provenance:[]});const b=map.get(path);ck("alias full descriptor equality "+r.source_role+r.json_pointer,eq(b.descriptor,r.descriptor));b.provenance.push({source_role:r.source_role,json_pointer:r.json_pointer});}
 const bindings=[...map.keys()].sort().map(p=>map.get(p)),occ=Object.fromEntries(Object.keys(pins).map(k=>[k,requests.filter(x=>x.source_role===k).length]));
 ck("358 decorated 73 unique and exact role counts",requests.length===358&&bindings.length===73&&eq(occ,{numerical_bundle:2,export_units:293,portable_parent_units:55,base_contract:1,aggregate_parts:7}));
 ck("independent bindings and container pins equal authored census",eq(bindings,census.bindings)&&eq(sourceRows.map(x=>({role:x.role,pin:x.pin})),census.source_containers));
 const inv={schema:"heptatorch.logical-tracked.exact-ancestor-descriptor-inventory.v1",source_containers:sourceRows,selected_consumer_positions:394,decorated_descriptor_occurrences:358,canonical_descriptor_occurrences:36,unique_full_descriptors:73,distinct_physical_paths:73,duplicate_aliases:285,occurrences_by_container:occ,bindings,source_descriptor_bytes_changed:false,unknown_metadata_accepted:false,original_four_field_reader_changed:false};
 for(const [k,v]of Object.entries(inv))ck("actual inventory field "+k,eq(actual.complete_inventory[k],v));
 ck("actual full decorated traversal exactly73",actual.complete_inventory.actual_decorated_request_count===73&&actual.complete_inventory.actual_distinct_decorated_paths===73&&actual.complete_inventory.all_fixed_decorated_paths_read===true&&eq(actual.complete_inventory.actual_decorated_requests,bindings.map(x=>({path:x.canonical_pin.path,requests:1}))));
 const rejected=(path,field)=>({path,changed_field:field,complete_error:"complete fixed ancestor descriptor before four-field delegation",delegated_reader_calls:0});
 const expected=[];
 expected.push(bindings.map(b=>({path:b.descriptor.path,complete_error:"exact bound source input"})));
 expected.push(bindings.map(b=>({pin:b.canonical_pin,whole_identity:Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,b.canonical_pin[k]])),original_reader_calls:2,same_complete_bytes:true})));
 const metadata=[];const ints=[];
 for(const b of bindings)for(const k of Object.keys(b.descriptor).filter(k=>!fields.includes(k)).sort()){metadata.push(rejected(b.descriptor.path,k));if(typeof b.descriptor[k]==="number"&&Number.isInteger(b.descriptor[k]))for(const t of ["bool","float"])ints.push(rejected(b.descriptor.path,k+":"+t));}
 expected.push(metadata);
 for(const field of ["unexpected_metadata","path","blob_sha","bytes","sha256","missing_sha256"])expected.push(bindings.map(b=>rejected(b.descriptor.path+(field==="path"?".unbound":""),field)));
 expected.push(ints);
 expected.push(fields.map(field=>({changed_field:field,complete_error:"exact bound source input",original_registry_delegations:1})));
 expected.push(["NoneType","list"].map(type=>({type,complete_error:"ancestor source request is a plain dictionary",delegated_reader_calls:0})));
 ck("independent controls source names and exact populations",names.length===12&&actual.controls.length===12&&eq(actual.controls.map(x=>x.name),names)&&metadata.length===87&&ints.length===42);
 for(let i=0;i<12;i++){const c=actual.controls[i];ck("control status "+names[i],c.status==="PASS"&&c.details.length===expected[i].length);for(let j=0;j<expected[i].length;j++)ck("exact case "+i+"/"+j,eq(c.details[j],expected[i][j]));}
 const refusals=expected.reduce((n,rows,i)=>n+(i===1?0:rows.length),0),before=expected.slice(2,10).reduce((n,x)=>n+x.length,0)+expected[11].length,delegations=expected[1].length*2+expected[10].length;
 ck("independent73 positives646 refusals569 pre-delegation150 delegations",expected[1].length===73&&refusals===646&&before===569&&delegations===150);
 const scalar={schema:"heptatorch.logical-tracked.exact-ancestor-descriptor-controls.v1",status:"PASS_ACTUAL_FIXED_DESCRIPTOR_BOUNDARY_SOURCE_ONLY",control_count:12,positive_full_descriptor_cases:73,original_four_field_refusals:73,changed_descriptor_refusals_before_delegation:569,canonical_unknown_identity_refusals:4,total_refusal_cases:646,exact_canonical_delegations:150,actual_CPython:true,actual_file_IO:true,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,numerical_qualification:false};
 for(const [k,v]of Object.entries(scalar))ck("descriptor report field "+k,eq(actual[k],v));
 return {checks,check_count:checks.length,bindings,inventory:inv,expected_groups:names.map((name,i)=>({name,cases:expected[i].length,kind:i===1?"positive":"refusal"})),positive_cases:73,refusal_cases:refusals,predelegation_refusals:before,original_canonical_delegations:delegations,all_individual_cases_exact:true,source_container_pins:pins};
}
