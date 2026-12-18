function qualifyOriginal64On3397(raw,indexRaw,extras,inputIndex,original) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const sorted=x=>Array.isArray(x)?x.map(sorted):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x;
 const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
 const pin=s=>{const b=original.asciiBytes(s);return{bytes:b.length,sha256:original.sha256Bytes(b)};};
 need(same(pin(indexRaw),inputIndex.evidence_index),"entire68-file input index");
 const index=JSON.parse(indexRaw);
 need(index.files.length===68&&Object.keys(raw).length===68&&same(Object.keys(extras).sort(),Object.keys(inputIndex.extras).sort()),"entire declared raw evidence population");
 for(const f of index.files)need(same(pin(raw[f.path]),{bytes:f.bytes,sha256:f.sha256}),"complete immutable input "+f.path);
 for(const [name,text]of Object.entries(extras))need(same(pin(text),inputIndex.extras[name]),"complete extra "+name);
 const pre="reports/combined_training_owner3397_original64_r148_v1/";
 const config=JSON.parse(raw[pre+"comparison/config.json"]),outer=JSON.parse(raw[pre+"observation/report.json"]);
 const identity={source:{bytes:11126583,sha256:"dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a"},native:{bytes:12533760,sha256:"e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98"}};
 need(same(config.identity,identity)&&same(outer.identity,identity),"all frozen original64 observations use the exact3397 source and image");
 const populations={},references={},readbacks=[];
 for(const label of ["native","sigmoid","tanh","double"]){
  const keys=Object.keys(raw).filter(k=>k.startsWith(pre+label+"/transport/chunk-")).sort((a,b)=>Number(a.match(/chunk-(\d+)/)[1])-Number(b.match(/chunk-(\d+)/)[1]));
  const chunks=keys.map(k=>JSON.parse(raw[k]));
  const decoded=original.decodeOriginal64Population(chunks,config.populations[label],label,config.root);
  for(const [name,text]of Object.entries(decoded.files))need(text===raw[pre+label+"/"+name],"every decoded raw file equals the separately published original bytes");
  populations[label]=decoded;
  references[label]={reference:raw[pre+label+"/fixed-reference.json"],custody:raw[pre+label+"/fixed-custody.json"],cases:raw[pre+label+"/fixed-cases.json"]};
  readbacks.push(decoded.report);
 }
 const compared=original.compareOriginal64Populations(populations,references,outer,config);
 const published=JSON.parse(raw[pre+"comparison/report.json"]);
 need(same(compared,published),"independent replay of all frozen14-field/lifecycle readers yields the entire same result");
 need(compared.status==="PASS_ALL_ORIGINAL64_FIELDS_AND_LIFECYCLE"&&compared.cases===64&&compared.snapshots===676&&compared.compared_fields===9464&&compared.frames===3492&&compared.complete_Owner_endpoints===6984&&!compared.failures.length,"complete current-image original64 denominators");
 const lossless=JSON.parse(extras.lossless),block=JSON.parse(extras.lossless_block),rows=JSON.parse(extras.individual_rows);
 need(lossless.status==="PASS_ORIGINAL14_LOSSLESS_FIELDS_AND_LIFECYCLE"&&same(lossless.identity,identity)&&lossless.cases===16&&lossless.tensor_snapshots===260&&lossless.field_comparisons===3640&&!lossless.differences.length,"original integer-lossless double comparison");
 need(lossless.rows.length===16&&lossless.rows.every(r=>r.forward_and_backward_completed&&r.differing_fields===0)&&lossless.comparisons.length===260&&lossless.comparisons.every(r=>r.tensor&&r.fields===14&&r.equal),"all actual original Python rows and comparisons");
 need(lossless.original_AST_and_all_helper_definitions_unchanged&&lossless.original_after_free_and_transactional_Owner_predicates_preserved&&lossless.actual_original_individual_rows_independently_read===16&&lossless.all_inputs_unchanged&&lossless.original_fixed_reference_not_reexecuted,"all original Python graph and Owner assertions and independent row files");
 need(block.all_original_ast_nodes_unmodified&&block.integer_lossless_Python_json&&same(block.whole_original,{bytes:12445,sha256:"97c578fd6dbc41e3017735a897d898b3ca091cd7372b24721ddb3559bafdb7e0"}),"entire frozen original Python comparator and unchanged AST");
 need(same(lossless.inputs["native/native-f32-double16/actual/report.json"],pin(populations.double.files["actual/report.json"]))&&same(lossless.inputs["reference.json"],pin(references.double.reference))&&same(lossless.inputs["cases.json"],pin(references.double.cases)),"lossless comparison binds the actual current native and exact original reference");
 need(rows.status==="PASS_ALL_ORIGINAL16_FILES_COMPLETE_READBACK"&&rows.complete_files.length===16&&rows.full_gzip_crc_length_sha256_checked&&rows.all16_original_individual_reports_equal_aggregate_in_integer_lossless_Python&&rows.all_inputs_unchanged&&rows.terminal.state==="succeeded"&&rows.terminal.exit_code===0&&rows.terminal.output_complete&&rows.terminal.output_durable,"complete actual16 independent original row readback");
 for(const row of rows.complete_files)need(same(lossless.inputs["native/native-f32-double16/actual/"+row.name],row.pin),"each independently read row reaches the unchanged Python comparison");
 const cold=JSON.parse(extras.cold),source=JSON.parse(extras.source);
 need(source.status==="PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY"&&source.functions===3397&&same(source.source,identity.source)&&source.all3397_function_SSA_checked&&source.all_complete_inputs_unchanged&&source.original_complete_call_ABI_DAG_routes_readonly_gates_executed&&!source.original_semantic_checks_removed&&!source.numerical_qualification_transferred&&!source.default_runtime_promoted,"all complete current3397 source gates and inverses");
 need(source.actual_source_highest_SSA_slot<=source.original_native_highest_SSA_slot_limit&&source.original_native_highest_SSA_slot_limit===2047,"original native register limit preserved");
 need(cold.status==="PASS_COMPLETE_PAIRED_COLD_BUILD"&&cold.functions===3397&&same(cold.source,identity.source)&&same(cold.native,identity.native)&&same(cold.source_report,pin(extras.source))&&cold.partition_units===29&&cold.product_count===94&&cold.all_inputs_unchanged&&cold.complete_products_identical&&cold.complete_products_and_reports_reread_after_both_builds,"complete current3397 paired cold");
 const builds=Object.values(cold.builds);
 const products=JSON.parse(extras.products),expanded=JSON.parse(extras.expanded_cold_readback);
 need(builds.length===2&&builds.every(b=>b.units===29&&b.product_count===94&&same(b.products,pin(extras.products))&&same(b.native,identity.native))&&Object.keys(products).length===94,"entire94-product inventory matches both cold inventory pins");
 need(expanded.status==="PASS_COMPLETE_ACTUAL_PAIR_READBACK"&&expanded.all_original_source_products_modes_and_processes_read&&expanded.actual.comparison.builds.length===2&&expanded.actual.comparison.builds.every(b=>same(b.artifacts,products))&&same({bytes:products.heptatorch.bytes,sha256:products.heptatorch.sha256},identity.native),"both independently read complete94-product maps match the frozen entire inventory and native image");
 need(cold.processes.length===3&&cold.processes.every(p=>p.terminal.exit_code===0&&p.terminal.stdout_EOF&&p.terminal.stderr_EOF&&p.terminal.stderr_bytes===0&&!p.terminal.running_descendants_after_cleanup.length),"all original partition/build terminal records complete");
 const custodyPin={bytes:12636109,sha256:"0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"};
 need(same(pin(extras.custody),custodyPin),"entire original private custody bytes");
 const custody=JSON.parse(extras.custody),readback=JSON.parse(extras.custody_readback);
 need(custody.status==="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"&&custody.files===17467&&custody.official_members===12567&&readback.status==="PASS_ALL43_PARTS_FULL_GZIP_AND_ORIGINAL_CUSTODY"&&readback.parts===43&&readback.custody_bytes===custodyPin.bytes&&readback.custody_sha256===custodyPin.sha256,"complete recovered private environment and official members");
 const counts={objects:0,arrays:0,mapping_entries:0,array_entries:0,scalar_values:0},pending=[custody];
 while(pending.length){const v=pending.pop();if(v!==null&&typeof v==="object"){if(Array.isArray(v)){counts.arrays++;counts.array_entries+=v.length;for(const x of v)pending.push(x);}else{counts.objects++;const keys=Object.keys(v);counts.mapping_entries+=keys.length;for(const key of keys)pending.push(v[key]);}}else counts.scalar_values++;}
 need(same(counts,readback.complete_parsed_counts),"complete raw custody shape and every member count");
 const fixed=JSON.parse(extras.fixed_reference_predicates);
 need(same(fixed.full_private_custody,custodyPin)&&Object.keys(fixed.all11_original_reference_predicates).length===11&&Object.values(fixed.all11_original_reference_predicates).every(v=>v===true),"all original fixed-reference predicates remain intact");
 const beforeAfter=[];
 for(const [label,r]of Object.entries(references)){
  const c=JSON.parse(r.custody),t=JSON.parse(r.reference);
  need(c.status==="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY"&&c.all_inputs_unchanged&&c.entire_before_after_custody_equal&&c.Torch_executed&&!c.native_executed&&!c.native_qualified&&c.private_files===17467&&c.official_members===12567&&same(c.actual_native_reference,pin(r.reference))&&same(c.source_manifest,t.source_manifest),"entire unchanged fixed reference "+label);
  for(const phase of ["before","after"]){need(same({bytes:c[phase].bytes,sha256:c[phase].sha256},custodyPin),"whole original reference custody "+label+" "+phase);beforeAfter.push({population:label,phase,whole_manifest:custodyPin});}
 }
 need(same(fixed.full_fixed_reference,pin(references.double.reference)),"the reused original eleven-predicate proof is bound to the exact actual fixed reference");
 return {schema:"heptatorch.combined3397.original64.scoped-qualification.r149.v1",status:"PASS_SAME_IMAGE_ORIGINAL64_SOURCE_COLD_VALUES_LIFECYCLE_AND_COMPLETE_CUSTODY",identity,functions:3397,cases:64,tensor_snapshots:676,field_comparisons:9464,frames:3492,complete_Owner_endpoints:6984,differences:0,missing_snapshots:0,paired_cold_units:29,paired_cold_products:94,complete_raw_evidence_files:68,complete_raw_evidence_bytes:index.files.reduce((s,f)=>s+f.bytes,0),complete_population_readbacks:readbacks,full_private_custody:custodyPin,complete_private_custody_counts:counts,private_files:17467,official_members:12567,exact_actual_reference_before_after_matches:beforeAfter,original14_and_lifecycle_readers_replayed_unchanged:true,original_integer_lossless_Python_double_AST_unchanged:true,independent_original_double_rows_read:16,large_integer_tokens_preserved:lossless.complete_json_integer_tokens_above_Javascript_safe_range,new_native_execution:false,new_reference_execution:false,previous_image_numeric_qualification_transferred:false,default_runtime_promoted:false,global_registry_counts_changed:false,full_pytorch_rewrite_complete:false,complete_inputs:inputIndex};
}