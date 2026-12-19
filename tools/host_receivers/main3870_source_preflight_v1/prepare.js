function prepareMain3870SourceReceipt(sources, locations, U, parseJSON) {
  "use strict";
  let checks=0;
  function need(ok,msg){checks++;if(!ok)throw Error("main3870 receipt preparation: "+msg);}
  function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
  function equal(a,b,msg){need(canon(a)===canon(b),msg);}
  const required=["verifier","workflow","input-pins","source-lock","plan","facts","component","compose","prepare","partition","builder"];
  equal(Object.keys(sources).sort(),required.slice().sort(),"all eleven complete source dependencies");
  for(const k of required){need(typeof sources[k]==="string" && /^[0-9a-f]{40}$/.test(locations[k].blob_sha),"whole immutable source "+k);equal(U.identity(sources[k]),{bytes:locations[k].bytes,sha256:locations[k].sha256},"full source identity "+k);}
  const get=k=>parseJSON(sources[k]).value;
  const m=get("input-pins"),lock=get("source-lock"),p=get("plan"),f=get("facts"),c=get("component"),wf=get("workflow");
  const NS="tools/current_runtime/main3870_wide_adam_source_v1",PN="tools/current_runtime/main3870_wide_adam_preflight_v1";
  equal(U.identity(sources.verifier),{bytes:18045,sha256:"810ec17407d24d7186dddb9b21a73ec6777ba0c88b106a39a449dd237319c67f"},"fixed original complete verifier");
  equal(U.identity(sources["input-pins"]),{bytes:23153,sha256:"c29f8525aad83f48a731b36c3d20b56657400f344cc461d953060c3d5d3c4261"},"fixed original full107-input contract");
  equal(U.identity(sources.workflow),{bytes:14779,sha256:"e6962cf41809343cdcaa85c5202e4d1c4a67e2e84ed7079434fce15ec1de9d80"},"fixed original seven-step workflow");
  need(m.repository==="TrillionniumFoundation/HeptaTorch" && m.branch==="hia/continuation-20261215" && m.source_namespace===NS && m.source_publication===null,"exact source pending metadata and repository");
  equal(m.source,{bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"},"fixed actual3870 source");
  equal(m.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"fixed complete21-import Owner");
  equal(m.RNG_source,{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"fixed original RNG");
  equal(m.limits,{single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216},"all original report transport caps");
  need(m.complete_inputs===107 && Object.keys(m.inputs).length===107 && m.input_bytes===51207501 && Object.values(m.inputs).reduce((a,x)=>a+x.bytes,0)===51207501 && m.Python_source_count===12,"all107 input identities and total extent");
  equal(U.identity(sources["source-lock"]),m.inputs[NS+"/source-lock.json"],"source-lock pinned by complete input contract");
  for(const name of ["compose","prepare","partition"]){equal(U.identity(sources[name]),m.inputs[NS+"/"+name+".py"],"original executable source pin "+name);}
  equal(U.identity(sources.builder),m.inputs[NS+"/build_portable.py"],"original native builder body pin");
  for(const name of ["plan","facts","component"]){const path={plan:"complete-plan.json",facts:"facts.json",component:"composition.json"}[name];equal(U.identity(sources[name]),m.inputs[NS+"/"+path],"whole fixed "+path);}
  need(lock.schema==="heptatorch.current-c55d-wide-adam.source-lock.v1" && Object.keys(lock.files).length===101,"complete immutable source package");
  equal(lock.source,m.source,"source lock whole source");equal(lock.Owner_source,m.Owner_source,"source lock Owner");equal(lock.RNG_source,m.RNG_source,"source lock RNG");
  const packagePins={...lock.files,"source-lock.json":U.identity(sources["source-lock"])};
  for(const [path,id] of Object.entries(packagePins))equal(m.inputs[NS+"/"+path],id,"all complete package pins "+path);
  const match=sources.prepare.match(/PARENT_PARTS = (\[[\s\S]*?\])\nPHYSICAL/);
  need(match!==null,"complete original five-parent-part literal");
  const parentParts=parseJSON(match[1]).value;
  need(parentParts.length===5,"all five parent source parts");
  let parentBytes=0;
  for(let i=0;i<parentParts.length;i++){const r=parentParts[i];need(r.ordinal===i&&r.offset===parentBytes,"contiguous original parent source parts");equal(m.inputs[r.path],{bytes:r.bytes,sha256:r.sha256},"parent input pin "+i);parentBytes+=r.bytes;}
  equal(c.parent,{bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"},"fixed c55d parent");
  need(parentBytes===c.parent.bytes&&c.functions===3870&&c.parent_functions===3777&&c.unchanged_parent_functions===3757&&c.changed_parent_functions.length===20&&c.added_functions.length===93&&c.stages.length===6,"complete source component extent");
  equal(f.source,m.source,"fixed complete normalized source facts");equal(p.source,m.source,"whole frozen plan source");
  need(f.core.length===3870&&f.support.length===2&&p.unit_roster.length===63&&p.complete_function_count===3870&&p.total_native_defined_functions===3898&&p.global_exports===3881,"source and native-unit populations");
  equal(f.aggregate,{functions:3870,blocks:42163,instructions:177871},"whole core counters");
  equal(p.source_call_prediction,{all_calls:43366,external_calls:39504,original_strict_threshold:32768,original_global_prediction_accepted:false,actual_ELF_relocation_rows_received:false},"unchanged failed global source prediction");
  equal(p.unchanged_original_builder_limits,c.original_native_limits,"all original native limits");equal(p.unchanged_original_packing_limits,c.original_packing_limits,"all original packing limits");
  need(p.native_linker_requirement.qualification==="HOLD"&&p.native_linker_requirement.actual_binary_identity===null&&p.native_linker_requirement.actual_full_native_receipt_required===true,"no unreceived native qualification");
  const scopeRows={aggregate:f.core},providers=Object.create(null),scoped=Object.create(null),order=[];
  for(const row of f.core){need(!(row.name in providers),"unique aggregate definition");providers[row.name]="aggregate";}
  for(const support of f.support){need(["rng03","owners"].includes(support.name)&&!scopeRows[support.name],"unique original support");scopeRows[support.name]=support.definitions;for(const name of support.exports){need(!(name in providers),"unique full global provider");providers[name]=support.name;}}
  equal(f.support.map(x=>x.name),["rng03","owners"],"original support parse order");
  equal(f.support.map(x=>x.source),[m.RNG_source,m.Owner_source],"whole original support facts");
  const local=Object.fromEntries(Object.entries(scopeRows).map(([scope,rows])=>[scope,new Set(rows.map(r=>r.name))]));
  let allCalls=0;
  for(const [scope,rows] of Object.entries(scopeRows))for(let i=0;i<rows.length;i++){
    const r=rows[i],key=scope+"::"+r.name;need(r.ordinal===i&&!scoped[key],"entire scoped original function order");
    need(r.calls.reduce((n,x)=>n+x[1],0)===r.call_sites&&r.calls.every(x=>typeof x[0]==="string"&&Number.isSafeInteger(x[1])&&x[1]>0),"complete call multiplicities "+key);
    const targets=r.calls.map(([target])=>{const targetScope=local[scope].has(target)?scope:providers[target];need(targetScope!==undefined,"complete provider "+key+" -> "+target);return targetScope+"::"+target;}).sort();
    need(new Set(targets).size===targets.length,"unique complete scoped callees");
    const v={scope,function:r.name,whole_body:r.body,calls:r.call_sites,callees:targets};
    scoped[key]={...v,ABI:r.ABI,blocks:r.blocks,instructions:r.instructions};order.push(v);allCalls+=r.call_sites;
  }
  need(order.length===3898&&allCalls===43366,"all3898 original scoped bodies and43366 calls");
  equal(f.core.slice(3777).map(r=>r.name),c.added_functions,"all93 final added functions in exact source order");
  const changed=f.core.slice(0,3777).filter(r=>c.changed_parent_functions.includes(r.name)).map(r=>r.name);
  need(changed.length===20,"twenty original changed functions");
  for(const k of ["complete_final_replacements","complete_final_additions"])for(const [name,body] of Object.entries(c[k]))equal(U.identity(body),scoped["aggregate::"+name].whole_body,"complete final frozen function pin "+name);
  const providerUnit=Object.create(null),unitByScoped=Object.create(null);
  let nativeDefs=0,exports=0;
  for(const row of p.unit_roster){need(row.functions===row.complete_defined_function_order.length,"all defined function names "+row.name);nativeDefs+=row.functions;exports+=row.exports.length;
    const scope=["rng03","owners"].includes(row.name)?row.name:"aggregate";
    for(const name of row.complete_defined_function_order){const key=scope+"::"+name;need(scoped[key]&&!unitByScoped[key],"one emitted complete function "+key);unitByScoped[key]=row.name;}
    for(const name of row.exports){need(!providerUnit[name],"unique original exported ABI name");providerUnit[name]=row.name;}
  }
  need(nativeDefs===3898&&exports===3881&&Object.keys(unitByScoped).length===3898,"all63-unit definitions and global exports");
  const deps={},units=[];
  let external=0,importCount=0;
  for(const row of p.unit_roster){
    const scope=["rng03","owners"].includes(row.name)?row.name:"aggregate",names=row.complete_defined_function_order,rows=names.map(n=>scoped[scope+"::"+n]),own=new Set(names);
    need(rows.reduce((n,r)=>n+r.blocks,0)===row.blocks&&rows.reduce((n,r)=>n+r.instructions,0)===row.instructions,"complete unit costs "+row.name);
    need(row.source.bytes<=c.original_native_limits.source_bytes&&row.signatures<=c.original_native_limits.functions&&row.blocks<=c.original_native_limits.blocks&&row.instructions<=c.original_native_limits.instructions,"all original unit source limits "+row.name);
    if(scope==="aggregate")need(row.functions<=65&&row.blocks<=1000&&row.instructions<=3600,"unchanged core packing "+row.name);
    deps[row.name]=[];
    for(const [name,abi] of Object.entries(row.imports)){const provider=providerUnit[name];need(provider&&provider!==row.name,"resolved original unit import "+name);const ps=["rng03","owners"].includes(provider)?provider:"aggregate";equal(abi,scoped[ps+"::"+name].ABI,"all complete import ABI "+row.name+" "+name);deps[row.name].push(provider);importCount++;}
    deps[row.name]=[...new Set(deps[row.name])].sort();
    for(const r of scopeRows[scope].filter(x=>own.has(x.name)))for(const [target,count] of r.calls)if(!own.has(target))external+=count;
    units.push({name:row.name,source:row.source,complete_three_way_equal:true});
  }
  need(external===39504,"all fixed per-unit external calls");
  equal(deps,p.module_dependencies,"all original module dependencies");
  const done=new Set();while(done.size<p.unit_roster.length){const ready=p.unit_roster.filter(x=>!done.has(x.name)&&deps[x.name].every(n=>done.has(n)));need(ready.length>0,"whole fixed module dependency DAG");for(const row of ready)done.add(row.name);}
  equal(parseJSON(p.manifest_raw).value,p.manifest,"complete fixed manifest original text");
  const steps=wf.jobs.source_preflight.steps;need(steps.length===7&&!Object.prototype.hasOwnProperty.call(wf.jobs.source_preflight,"env"),"exact seven steps and no job-level runner context");
  need(steps[4].if==="$"+"{{ always() }}"&&steps[5].if==="$"+"{{ always() }}","always complete report export and artifact preservation");
  const symbols={};for(const name of ["COMPILER","LINKER","INSPECTOR"]){const x=sources.builder.match(new RegExp("^"+name+" = [\"']([0-9a-f]{64})[\"']","m"));need(x!==null,"original complete builder tool pin "+name);symbols[name]=x[1];}
  return {schema:"heptatorch.main3870.source-preflight.receipt-preparation.v1",status:"PASS_SOURCE_ONLY_RECEIPT_PREPARATION",checks,
    fixed:{repository:m.repository,branch:m.branch,run:50479339413,job:155757776477,workflow_id:460283661,attempt:1,head:"9dcf7638f34aed44f97ab37365f894eec74dbba0",workflow_path:".github/workflows/hia-main3870-wide-adam-source-preflight.yml",job_key:"source_preflight"},
    complete_dependency_identities:Object.fromEntries(required.map(k=>[k,{blob_sha:locations[k].blob_sha,...U.identity(sources[k])}])),
    manifest:m,source_lock:lock,package_pins:packagePins,plan:p,component:c,parent_parts:parentParts,expected_scoped_rows:order,changed_parent_functions:changed,unit_rows:units,module_dependencies:deps,builder_tool_pins:symbols,workflow_steps:steps.map(x=>x.name),
    preparation_summary:{source:m.source,parent:c.parent,Owner_source:m.Owner_source,RNG_source:m.RNG_source,functions:3870,native_definitions:3898,exports:3881,units:63,all_calls:allCalls,external_calls:external,imports:importCount,complete_input_count:107,complete_input_bytes:m.input_bytes,case_objects_unchanged:true},
    actual_received:false,actual_CPython_source_execution_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}