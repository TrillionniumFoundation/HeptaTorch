async function reviewNllComponent(IO,H,inputPin) {
  "use strict";
  let checks=0;const readSet=[];
  const need=(ok,label)=>{checks++;if(!ok)throw Error("NLL component review: "+label);};
  const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const equal=(a,b,label)=>need(JSON.stringify(a)===JSON.stringify(b),label);
  async function whole(p){
    need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"fixed complete source locator");
    const raw=await IO.read(p);need(typeof raw==="string","whole UTF8 body");
    equal(H.identity(raw),id3(p),"complete three identities "+p.path);
    readSet.push({path:p.path,...id3(p)});return raw;
  }
  const I=JSON.parse(await whole(inputPin));
  need(I.schema==="heptatorch.nll-public-api-component.review-input.v1","new review input schema");
  const program=await whole(I.program),L=JSON.parse(await whole(I.locators)),raws={};
  need(L.fixed_main_donor==="e0665e245d971ba0679c5ddbdf6fe70c8f0c3801","explicit immutable donor main");
  for(const [key,pin]of Object.entries(L.source_pins))raws[key]=await whole(pin);
  const namespace=JSON.parse(raws["SUA:NLL:main:NAMESPACE.json"]);
  const donorAliases=Object.entries(L.original_donor_locations);
  need(donorAliases.length===14,"fourteen exact original donor aliases");
  for(const [key,entry]of donorAliases){
    equal(id3(entry.original),id3(entry.component_alias),"complete original to alias identity "+key);
    equal(entry.component_alias,L.source_pins[key],"alias is actual input "+key);
    need(entry.fixed_main_commit===L.fixed_main_donor,"explicit donor snapshot "+key);
    const rel=entry.original.path.split("tools/current_runtime/ordinary_f32_nllloss_r46_v1/")[1];
    need(!!rel,"exact original donor path");
    if(rel!=="NAMESPACE.json"){const n=namespace.files[rel];need(n&&n.bytes===entry.original.bytes&&n.sha256===entry.original.sha256,"original NAMESPACE metadata "+rel);}
  }
  const compose=Function("return ("+program+"\n)")();
  need(typeof compose==="function","actual new pure SOURCE composer");
  const actual=compose(H,L,raws);
  equal(Object.keys(actual.artifacts).sort(),Object.keys(I.expected_artifacts).sort(),"complete new output path set");
  for(const [path,pin]of Object.entries(I.expected_artifacts)){
    need(pin.path===path,"exact output path binding");
    const raw=await whole(pin);
    need(raw===actual.artifacts[path],"complete recomputed output bytes "+path);
  }
  const d=actual.derivation;
  need(d.clients.length===3&&d.native_functions.length===6,"exact native/client component population");
  need(d.unchanged_client_paths.length===11&&d.unchanged_unit_paths.length===61,"all other client/unit identities retained");
  need(d.publicinspect.whole_donor_after_used===false&&d.publicinspect.inverse_equals_current_whole===true,"regional publicinspect composition");
  equal(d.publicinspect.preserved_current_divergent_blocks.map(x=>x.name),["gradfn_metadata_read","gradfn_classify"],"retain current root-seed and Conv/Squeeze metadata branches");
  need(d.counts.projected_after.functions===4403&&d.counts.projected_after.units===64,"source-only projected count");
  need(d.qualification.executed_python===false&&d.qualification.executed_hia===false&&d.qualification.old_252_of_252_transferred===false,"no execution/old qualification transfer");
  const unique=new Map();for(const p of readSet)unique.set(p.blob_sha+":"+p.sha256,p);
  return {
    schema:"heptatorch.nll-public-api-component.author-source-finding.v1",
    status:"PASS_NEW_STATIC_COMPONENT_COMPOSITION_AND_COMPLETE_INVERSES",
    fixed_review_input:inputPin,
    composer:I.program,
    source_locators:I.locators,
    derivation:I.expected_artifacts[L.namespace+"complete-component-derivation.json"],
    graph:I.expected_artifacts[L.namespace+"candidate-call-graph-overlay.json"],
    checks:{review:checks,composer:actual.checks,python_definition_records:d.clients.reduce((s,c)=>s+c.whole_method_coverage.original_definitions.length,0),python_class_headers:d.clients.reduce((s,c)=>s+c.whole_method_coverage.original_class_headers.length,0)},
    complete_reads:{logical_paths:readSet.length,logical_bytes:readSet.reduce((s,p)=>s+p.bytes,0),unique_identities:unique.size,unique_bytes:[...unique.values()].reduce((s,p)=>s+p.bytes,0),records:readSet},
    native_functions:d.native_functions,
    unit_census:actual.unit_census,
    projected_source_counts:d.counts,
    graph_census:{before_nodes:d.graph.before_nodes,before_edges:d.graph.before_edges,after_nodes:d.graph.after_nodes,after_edges:d.graph.after_edges,acyclic:d.graph.acyclic,mode_pruning_used:false},
    clients:d.clients.map(c=>({path:c.path,before:c.before,after:c.after,unchanged_original_definitions:c.whole_method_coverage.unchanged_original_definition_count,changed_original_definitions:c.whole_method_coverage.changed_original_definition_names,old_class_headers_retained:c.whole_method_coverage.original_class_headers.length,added_definitions:c.whole_method_coverage.added_definitions})),
    limits:d.original_fourteen_limits,
    unresolved:d.unresolved,
    boundaries:{current_4400_ci_modified:false,compiler_or_linker_modified:false,whole_64_bodies_or_aggregate_reloaded:false,new_cases_or_population_added:false,actual_execution:false,old_closed_entry_called:false,original_252_qualification_transferred:false,reviewer_is_component_author:true,requires_independent_review:true}
  };
}
