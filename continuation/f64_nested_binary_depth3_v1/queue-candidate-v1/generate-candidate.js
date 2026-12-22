function buildDepth3BinaryCandidate(I,B,H,capture) {
  const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const need=(ok,label,details={})=>{if(!ok)throw Error(label);checks.push({label,passed:true,...details});};
  const readPins=[];const whole=p=>{readPins.push(p);const raw=B[p.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),id(p)),"complete fixed input",{pin:p});return raw;};
  need(I.schema==="heptatorch.f64.nested-binary-depth3.candidate-input.v1","fixed input schema");
  need(I.prefix==="continuation/f64_nested_binary_depth3_v1/queue-candidate-v1/"&&typeof capture==="function","fixed continuation output scope and complete capture callback");
  const S=JSON.parse(whole(I.base_source)),C=JSON.parse(whole(I.parent_component)),R=JSON.parse(whole(I.parent_source_construction));
  need(R.base_SOURCE.blob_sha===I.base_source.blob_sha&&R.component.blob_sha===I.parent_component.blob_sha&&R.base_SOURCE_snapshot===I.base_SOURCE_snapshot,"parent construction joins exact corrected SOURCE and parent component");
  need(R.main.core_functions===4007&&R.main.all_calls===45405&&R.main.external_calls===31775&&R.main.objects===64&&R.probe.all_calls===45413&&R.probe.external_calls===31782,"exact parent complete graph budgets");
  need(C.scope.binary_depth_max===2&&C.scope.dtype===4&&C.scope.rank_max===4&&C.scope.max_numel===256&&C.scope.root_node_id_max===65535&&same(C.scope.new_root_operations,[1,2,3]),"frozen depth2 parent semantic boundary");
  need(I.parent_units.length===3&&same(I.parent_units.map(x=>x.name),["main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_52"]),"exact three parent candidate units");
  function parse(raw) {
    const h=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(!!h,"complete HIA header");
    const e=/^exports\(([^\n]*)\)\n/.exec(raw.slice(h[0].length));need(!!e,"complete exports");
    const p={header:h[0],exports:e[1]?e[1].split(","):[],definitions:{},order:[],imports:[],external:{},signatures:{},headers:{}};
    let at=h[0].length+e[0].length;
    while(at<raw.length) {
      const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(raw.slice(at));
      need(!!m,"complete HIA function envelope");const n=m[1];need(!(n in p.signatures),"unique HIA function declaration",{name:n});
      p.signatures[n]=[m[2]?m[2].split(",").map(x=>x.slice(x.indexOf(":")+1)):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];p.headers[n]=m[0];
      need(p.signatures[n][0].length<=16&&p.signatures[n][1].length<=3,"original function ABI limits");
      if(m[5]==="external()"){p.imports.push(n);p.external[n]=m[0];at+=m[0].length;}
      else{const end=raw.indexOf("\nend\n",at+m[0].length);need(end>=0,"complete HIA body");p.definitions[n]=raw.slice(at,end+5);p.order.push(n);at=end+5;}
    }
    p.blocks=(raw.match(/^block /gm)||[]).length;p.instructions=(raw.match(/ = /g)||[]).length;
    need(H.utf8(raw).length<=1048576&&Object.keys(p.signatures).length<=256&&p.blocks<=2560&&p.instructions<=8192,"original complete module limits");
    for(const n of p.order){const count=(p.definitions[n].match(/^block /gm)||[]).length;need(count>0&&count<=256,"original function block limit",{name:n});}
    need(new Set(p.exports).size===p.exports.length&&p.exports.every(n=>n in p.definitions),"all exports unique complete definitions");
    return p;
  }
  function calls(raw){const a=[...raw.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);need(a.length===raw.split(" = call(").length-1,"every full call instruction parsed");return a;}
  const before={},parsed={},metrics=R.complete_unit_metrics;
  for(const row of I.parent_units){before[row.name]=whole(row.pin);parsed[row.name]=parse(before[row.name]);const m=metrics.find(m=>m.name===row.name);need(!!m&&same(id(m.pin),id(row.pin)),"actual parent unit matches complete prior construction",{name:row.name});}
  const u48=I.parent_units[0].name,u49=I.parent_units[1].name,u52=I.parent_units[2].name;
  const locations={};for(const [unit,p]of Object.entries(parsed))for(const n of p.order){need(!(n in locations),"unique parent candidate definition");locations[n]=unit;}
  for(const e of C.changed_functions)need(parsed[locations[e.name]].definitions[e.name]===e.after.source,"complete existing parent function",{name:e.name});
  for(const e of C.added_functions)need(parsed[e.unit].definitions[e.name]===e.raw,"complete existing parent addition",{name:e.name});
  for(const e of C.whole_original_queue_bodies)need(parsed[locations[e.name]].definitions[e.name]===e.source,"whole original queue body matches immutable parent component",{name:e.name});
  const oldOperand="f64nestedsub_operand_v1",frozen="f64binaryad_depth2_node_valid_v1",newOperand="f64binaryad_depth2_operand_v1",validator="f64binaryad_node_valid";
  const planManifest=JSON.parse(whole(S.complete_plan_manifest)),planRaw=planManifest.complete_ordered_parts.map(p=>whole(p)).join("");
  need(same(H.identity(planRaw),id(S.complete_plan_identity)),"complete original plan reconstructed from fixed physical parts");
  const coreNames=JSON.parse(planRaw).whole_current_aggregate_definition_order.concat(C.added_functions.map(x=>x.name));
  need(coreNames.length===4007&&new Set(coreNames).size===4007&&!coreNames.includes(frozen)&&!coreNames.includes(newOperand),"two helper names absent from complete original core inventory");
  let supportDefinitions=0;for(const pin of S.complete_units.filter(p=>["rng03","owners"].includes(p.name))){const q=parse(whole(pin));supportDefinitions+=q.order.length;need(!q.order.includes(frozen)&&!q.order.includes(newOperand),"two helper names absent from complete original support modules",{unit:pin.name});}
  need(supportDefinitions+coreNames.length===R.main.native_definitions,"complete original core plus support definition population");
  need(!(frozen in locations)&&!(newOperand in locations),"two fresh names absent from parent units");
  const changes=[],additions=[];
  function edits(source, items,label) {
    let out=source;const exact=[];
    for(const item of items){const at=out.indexOf(item.before);need(at>=0&&out.indexOf(item.before,at+1)<0,"unique exact literal "+label+"/"+item.label);
      exact.push({...item,offset_in_previous:at});out=out.slice(0,at)+item.after+out.slice(at+item.before.length);}
    let restored=out;for(const e of [...exact].reverse()){need(restored.slice(e.offset_in_previous,e.offset_in_previous+e.after.length)===e.after,"exact literal reverse "+label+"/"+e.label);restored=restored.slice(0,e.offset_in_previous)+e.before+restored.slice(e.offset_in_previous+e.after.length);}
    need(restored===source,"complete function inverse "+label);return{source:out,edits:exact,inverse_source:restored};
  }
  const oldV=parsed[u48].definitions[validator],oldO=parsed[u48].definitions[oldOperand];
  const fv=edits(oldV,[{label:"freeze entire prior depth2 validator under a new function name",before:"fn "+validator+"(",after:"fn "+frozen+"("}],frozen);
  additions.push({name:frozen,unit:u48,before_name:validator,before_identity:H.identity(oldV),raw:fv.source,identity:H.identity(fv.source),edits:fv.edits,inverse_source:fv.inverse_source});
  const no=edits(oldO,[{label:"new operand name",before:"fn "+oldOperand+"(",after:"fn "+newOperand+"("},{label:"call frozen depth2 validator only",before:'{"function":"f64binaryad_flat_node_valid_v1"}',after:'{"function":"'+frozen+'"}'}],newOperand);
  additions.push({name:newOperand,unit:u48,before_name:oldOperand,before_identity:H.identity(oldO),raw:no.source,identity:H.identity(no.source),edits:no.edits,inverse_source:no.inverse_source});
  for(const [name,unit,sites]of [
    [validator,u48,["call(lt_s,lt_left)","call(rt_s,rt_right)"]],
    ["binary",u52,["call(ps,pl)","call(ps,pr)"]]
  ]) {
    const old=parsed[unit].definitions[name],work=edits(old,sites.map((s,j)=>({label:"bounded parent "+(j===0?"left":"right"),before:s+' {"function":"'+oldOperand+'"}',after:s+' {"function":"'+newOperand+'"}'})),name);
    changes.push({name,unit,before:{identity:H.identity(old),source:old},after:{identity:H.identity(work.source),source:work.source},edits:work.edits,inverse_source:work.inverse_source});
  }
  const newDefs={};for(const [unit,p]of Object.entries(parsed))newDefs[unit]={...p.definitions};
  for(const e of changes)newDefs[e.unit][e.name]=e.after.source;
  for(const e of additions)newDefs[e.unit][e.name]=e.raw;
  const addedNames=additions.map(x=>x.name),newHeaders=Object.fromEntries(additions.map(x=>[x.name,x.raw.slice(0,x.raw.indexOf("\n")+1).replace(/entry\([^\n]+\)/,"external()")]));
  const outputs=[],newParsed={},unitInverse=[],completeModulePreservation=[];
  let deltaCalls=0,deltaExternal=0;
  function metricsOf(p){let all=0,external=0;for(const n of p.order){const cs=calls(p.definitions[n]);for(const t of cs)need(t in p.signatures,"every complete module call declared",{function:n,callee:t});all+=cs.length;external+=cs.filter(t=>p.imports.includes(t)).length;}return{definitions:p.order.length,signatures:Object.keys(p.signatures).length,imports:p.imports.length,exports:p.exports.length,blocks:p.blocks,instructions:p.instructions,all_calls:all,external_calls:external};}
  for(const row of I.parent_units) {
    const unit=row.name,p=parsed[unit],extra=additions.filter(x=>x.unit===unit).map(x=>x.name),roots=p.order.concat(extra),local=new Set(roots),order=[],active=new Set(),done=new Set();
    function visit(n){if(done.has(n))return;need(!active.has(n),"strict local DFS is acyclic",{unit,function:n});active.add(n);for(const t of calls(newDefs[unit][n]))if(local.has(t))visit(t);active.delete(n);done.add(n);order.push(n);}
    for(const n of roots)visit(n);
    const imports=[...new Set(roots.flatMap(n=>calls(newDefs[unit][n])).filter(n=>!local.has(n)))].sort(),exports=p.exports.concat(extra),external={};
    for(const n of imports){external[n]=p.external[n]||newHeaders[n];need(typeof external[n]==="string","all existing or new complete external declarations",{unit,callee:n});}
    const after=p.header+"exports("+exports.join(",")+")\n"+imports.map(n=>external[n]).join("")+order.map(n=>newDefs[unit][n]).join("");
    const q=parse(after);newParsed[unit]=q;
    need(same(q.order,order)&&same(q.imports,imports)&&same(q.exports,exports),"whole reconstructed DFS/import/export order",{unit});
    const restoredDefs={...q.definitions};for(const e of changes)if(e.unit===unit)restoredDefs[e.name]=e.before.source;for(const e of additions)if(e.unit===unit)delete restoredDefs[e.name];
    const inverse=p.header+"exports("+p.exports.join(",")+")\n"+p.imports.map(n=>p.external[n]).join("")+p.order.map(n=>restoredDefs[n]).join("");
    need(inverse===before[unit],"complete module inverse equals fixed depth2 unit",{unit});
    for(const n of p.order)if(!changes.some(e=>e.name===n))need(p.definitions[n]===q.definitions[n],"whole untouched parent candidate body",{unit,name:n});
    const oldM=metricsOf(p),newM=metricsOf(q);deltaCalls+=newM.all_calls-oldM.all_calls;deltaExternal+=newM.external_calls-oldM.external_calls;
    const pin={path:I.prefix+"candidate-units/"+unit+".hepta",...H.identity(after)};
    if(unit===u49){need(after===before[unit],"entire existing queue/backward unit49 unchanged");pin.path=row.pin.path;}
    else outputs.push({role:"candidate_unit",name:unit,pin,raw:after});
    unitInverse.push({name:unit,before:row.pin,after:pin,whole_inverse:H.identity(inverse),whole_inverse_equal:true,before_metrics:oldM,after_metrics:newM,complete_before_definition_order:p.order,complete_after_definition_order:order,complete_before_imports:p.imports,complete_after_imports:imports,complete_before_exports:p.exports,complete_after_exports:exports});
    completeModulePreservation.push({name:unit,before:row.pin,after:pin,changed:after!==before[unit]});
  }
  need(same(newParsed[u48].imports,parsed[u48].imports),"unit48 new helpers introduce no external imports");
  need(newParsed[u52].imports.filter(n=>!parsed[u52].imports.includes(n)).length===1&&newParsed[u52].imports.includes(newOperand),"unit52 has only new earlier-provider operand import");
  for(const n of newParsed[u52].imports)if(n!==newOperand)need(newParsed[u52].external[n]===parsed[u52].external[n],"every other unit52 external declaration unchanged",{name:n});
  need(same(newParsed[u48].signatures[newOperand],newParsed[u52].signatures[newOperand])&&same(newParsed[u48].signatures[newOperand],parsed[u48].signatures[oldOperand]),"new imported helper and earlier provider preserve exact ABI");
  need(same(newParsed[u48].signatures[frozen],parsed[u48].signatures[validator]),"frozen validator preserves exact function ABI");
  need(calls(newDefs[u48][frozen]).filter(n=>n===oldOperand).length===2&&!calls(newDefs[u48][frozen]).includes(newOperand)&&!calls(newDefs[u48][frozen]).includes(validator),"frozen depth2 validator cannot recurse into enlarged domain");
  need(same(calls(newDefs[u48][newOperand]),["f64permview_operand_v1",frozen]),"new operand only original leaf/view then frozen depth2 validator");
  need(newDefs[u48][oldOperand]===oldO&&newDefs[u48].f64binaryad_flat_node_valid_v1===parsed[u48].definitions.f64binaryad_flat_node_valid_v1,"complete depth0/1 validation layers preserved");
  const afterCalls=45405+deltaCalls,afterExternal=31775+deltaExternal,probeCalls=45413+deltaCalls,probeExternal=31782+deltaExternal;
  need(afterExternal<32768&&probeExternal<32768,"original strict main and probe external-call limits");
  const component={schema:"heptatorch.f64.nested-binary-depth3.complete-function-component.v1",parent_component:I.parent_component,base_source:I.base_source,base_SOURCE_snapshot:I.base_SOURCE_snapshot,
    scope:{...C.scope,binary_depth_max:3,arbitrary_nested_DAG:false,parent_kinds:"unchanged leaf/view/clone domain, frozen flat Add/Sub/Mul, or exact frozen both-tracked depth2 Add/Sub/Mul",depth4_binary_parents_admitted:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false},
    changed_functions:changes,added_functions:additions,moves:[],whole_unchanged_parent_queue_bodies:C.whole_original_queue_bodies,
    whole_unchanged_parent_queue_unit:I.parent_units.find(r=>r.name===u49),
    budget:{parent:R.main,delta:{core_functions:2,all_calls:deltaCalls,external_calls:deltaExternal},candidate:{core_functions:4009,native_definitions:R.main.native_definitions+2,global_exports:R.main.global_exports+2,all_calls:afterCalls,external_calls:afterExternal,objects:64},qualification_probe:{all_calls:probeCalls,external_calls:probeExternal},actual_ELF_and_stack_qualification:false},
    derivation:{replaced_parent_call_sites:4,new_helpers:2,renamed_complete_parent_validator:true,all_other_function_instructions_unchanged:true,all_new_ABIs_match_original:true,whole_module_forward_and_inverse:true,whole64_rereplay_performed:false,global_acyclicity_by_complete_local_DFS_and_unchanged_earlier_providers:true}};
  const compRaw=JSON.stringify(component,null,2)+"\n",compPin={path:I.prefix+"complete-function-component.json",...H.identity(compRaw)};
  outputs.push({role:"component",pin:compPin,raw:compRaw});
  const composed=JSON.parse(JSON.stringify(C));
  composed.schema="heptatorch.f64.nested-binary-depth3.composed-source-component.v1";
  composed.parent_full_depth2_component=I.parent_component;
  composed.increment_component=compPin;
  composed.scope=component.scope;
  for(const change of changes){
    const row=composed.changed_functions.find(r=>r.name===change.name);
    need(row.after.source===change.before.source,"composition joins exact full intermediate function",{name:change.name});
    row.after=change.after;
    row.edits=row.edits.concat(change.edits.map(e=>({...e,function:change.name})));
    need(row.inverse_source===row.before.source,"composed original function inverse remains complete",{name:change.name});
  }
  composed.added_functions=composed.added_functions.concat(additions.map(e=>({...e,derivation:{frozen_parent_component:I.parent_component,from:e.before_name,full_before_identity:e.before_identity,complete_named_layer_inverse:true}})));
  composed.budget={baseline:C.budget.baseline,delta:{definitions:4,all_calls:205,external_calls:56},candidate:{core_functions:4009,all_calls:afterCalls,external_calls:afterExternal},qualification_probe:{all_calls:probeCalls,external_calls:probeExternal},actual_ELF_and_stack_qualification:false};
  need(composed.changed_functions.length===8&&composed.added_functions.length===4&&composed.moves.length===1,"canonical SOURCE composition keeps eight original replacements plus four additions and one original move");
  for(const row of composed.changed_functions)need(newDefs[locations[row.name]][row.name]===row.after.source,"composed complete current function matches generated unit",{name:row.name});
  for(const row of composed.added_functions)need(newDefs[row.unit][row.name]===row.raw,"composed complete added function matches generated unit",{name:row.name});
  const composedRaw=JSON.stringify(composed,null,2)+"\n",composedPin={path:I.prefix+"complete-composed-source-component.json",...H.identity(composedRaw)};
  outputs.push({role:"composed_source_component",pin:composedPin,raw:composedRaw});

  for(const x of outputs)need(x.pin.bytes<=1048576,"every physical output <=1MiB",{path:x.pin.path,bytes:x.pin.bytes});
  const key=p=>p.path+"|"+p.blob_sha+"|"+p.bytes+"|"+p.sha256;
  need(same(readPins.map(key).sort(),I.complete_read_dependencies.map(key).sort()),"all and only complete fixed physical inputs read");
  for(const x of outputs)capture(x.role,x.pin,x.raw,x.name||null);
  return{schema:"heptatorch.f64.nested-binary-depth3.complete-generation-return.v1",input_schema:I.schema,parent_source_construction:I.parent_source_construction,parent_component:I.parent_component,
    complete_input_reads:readPins,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_checks:checks,checked:checks.length,
    complete_outputs:outputs.map(({raw,...row})=>row),component:compPin,composed_source_component:composedPin,complete_unit_inverses:unitInverse,complete_candidate_units:completeModulePreservation,budget:component.budget,
    whole64_rereplay_performed:false,complete_changed_modules_forward_and_inverse:true,original_all_other64_units_identical_by_fixed_pin:true};
}
