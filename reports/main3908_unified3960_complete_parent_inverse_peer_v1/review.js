"use strict";
function createUnified3960CompleteParentInversePeer(U,Git) {
  function encode(v){return JSON.stringify(v,null,2)+"\n";}
  function canonical(v){
    if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";
    if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
    return JSON.stringify(v);
  }
  function identity(raw){const p=U.identity(raw);return {blob_sha:Git(raw,U),bytes:p.bytes,sha256:p.sha256};}
  function matches(raw,p){const q=identity(raw);return q.bytes===p.bytes&&q.sha256===p.sha256&&(!p.blob_sha||q.blob_sha===p.blob_sha);}
  function parseUnit(raw,pin,side,check){
    check(raw.length===pin.bytes&&!/[^\x00-\x7f]/.test(raw),side+" unit ASCII complete byte range "+pin.name);
    const first=raw.indexOf("\n"),head=raw.slice(0,first+1);
    const module=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z0-9_]*)\n$/.exec(head);
    check(!!module,side+" exact module header "+pin.name);
    const expected=pin.name==="rng03"?"tensor_rng_frozen03":pin.name==="owners"?"tensor_generator_owners01":pin.name;
    check(module[1]===expected,side+" named module "+pin.name);
    const second=raw.indexOf("\n",first+1),exportsLine=raw.slice(first+1,second+1);
    const exported=/^exports\(([A-Za-z0-9_,]*)\)\n$/.exec(exportsLine);
    check(!!exported,side+" exact export line "+pin.name);
    const exports=exported[1]?exported[1].split(","):[];
    check(new Set(exports).size===exports.length,side+" unique exports "+pin.name);
    const definitions=[],externals=[],names=new Set();let cursor=second+1,definitionsStarted=false;
    while(cursor<raw.length){
      const eol=raw.indexOf("\n",cursor);
      check(eol>=cursor,side+" complete function header EOF "+pin.name+":"+cursor);
      const header=raw.slice(cursor,eol+1);
      const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^()\n]*)\) -> \(([^()\n]*)\) effects\(([^()\n]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z0-9_]*)\))\n$/.exec(header);
      check(!!m&&!names.has(m[1]),side+" exact unique function header "+pin.name+":"+cursor);
      names.add(m[1]);
      const params=m[2]?m[2].split(","):[];
      const parameters=params.map(v=>{const t=/^[A-Za-z_][A-Za-z0-9_]*:([A-Za-z_][A-Za-z0-9_]*)$/.exec(v);if(!t)throw Error("exact typed parameter "+m[1]);return t[1];});
      const results=m[3]?m[3].split(","):[];
      const effects=m[4]?m[4].split(","):[];
      check([...results,...effects].every(v=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(v))&&new Set(effects).size===effects.length,side+" exact ABI tokens "+pin.name+":"+m[1]);
      const ABI={parameters,results,effects:effects.slice().sort()};
      if(m[5]==="external()"){
        check(!definitionsStarted,side+" original imports precede definitions "+pin.name+":"+m[1]);
        externals.push({name:m[1],header,ABI,offset:cursor,end:eol+1});
        cursor=eol+1;
      } else {
        definitionsStarted=true;
        const endStart=raw.indexOf("\nend\n",eol);
        check(endStart>=eol,side+" complete function terminator "+pin.name+":"+m[1]);
        const end=endStart+5,body=raw.slice(cursor,end);
        check((body.match(/^fn /gm)||[]).length===1&&body.endsWith("end\n"),side+" one complete function body "+pin.name+":"+m[1]);
        definitions.push({name:m[1],header,ABI,offset:cursor,end,body,identity:U.identity(body)});
        cursor=end;
      }
    }
    check(cursor===raw.length&&definitions.length>0,side+" entire unit consumed without hidden tail "+pin.name);
    const defined=new Set(definitions.map(x=>x.name));
    check(exports.every(x=>defined.has(x)),side+" exports backed by complete definitions "+pin.name);
    return {module:module[1],definitions,externals,exports};
  }
  async function review(input,readRaw,capture){
    if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("complete SOURCE reader and capture required");
    const checks=[],check=(v,m)=>{if(!v)throw Error(m);checks.push(m);};
    const readRows=[],memo=new Map(),forbidden=new Set(input.forbidden_GET_logical_blobs);
    async function read(pin,role){
      check(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"exact SOURCE pin "+role);
      check(!forbidden.has(pin.blob_sha),"no logical aggregate GET "+role);
      if(memo.has(pin.blob_sha)){
        const found=memo.get(pin.blob_sha);
        check(found.pin.bytes===pin.bytes&&found.pin.sha256===pin.sha256,"same immutable read identity "+role);
        return found.raw;
      }
      const raw=await readRaw(pin);
      if(typeof raw!=="string")throw Error("whole raw SOURCE string "+role);
      check(matches(raw,pin),"whole Git/bytes/SHA identity "+role);
      memo.set(pin.blob_sha,{raw,pin});
      readRows.push({ordinal:readRows.length,role,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},path:pin.path||null});
      return raw;
    }
    const c=JSON.parse(await read(input.pins.contract,"source contract"));
    const model=JSON.parse(await read(input.pins.semantic_model,"semantic model"));
    const storage=JSON.parse(await read(input.pins.complete_plan_storage,"complete plan storage manifest"));
    const composer=await read(input.pins.original_composer,"original aggregate composer SOURCE");
    const E=input.expected;
    check(c.schema===E.final_contract_schema&&model.schema===E.final_model_schema,"exact final contract and model schemas");
    check(c.parent_publication===input.parent_publication&&model.parent_publication===input.parent_publication,"exact published parent identity");
    check(c.native_execution_enabled===false&&c.native_image===null&&model.actual_native===false,"SOURCE-only flags remain false");
    check(canonical(c.source)===canonical(model.source)&&canonical(c.parent_source)===canonical(model.parent_source),"complete contract/model parent/current identities");
    check(canonical(c.source)===canonical(E.current_logical_aggregate)&&c.parent_source.bytes===E.parent_logical_aggregate.bytes&&c.parent_source.sha256===E.parent_logical_aggregate.sha256,"fixed expected aggregate identities");
    check(canonical(c.source_composition.complete_aggregate_inverse)===canonical(E.parent_logical_aggregate),"fixed complete parent logical Git identity");
    check(c.complete_changed_function_model.blob_sha===input.pins.semantic_model.blob_sha&&c.complete_changed_function_model.bytes===input.pins.semantic_model.bytes&&c.complete_changed_function_model.sha256===input.pins.semantic_model.sha256,"semantic model pin joined to contract");
    check(c.complete_plan_manifest.blob_sha===input.pins.complete_plan_storage.blob_sha&&c.complete_plan_manifest.bytes===input.pins.complete_plan_storage.bytes&&c.complete_plan_manifest.sha256===input.pins.complete_plan_storage.sha256,"plan storage pin joined to contract");
    check(c.source_composition.generator.blob_sha===input.pins.original_composer.blob_sha&&c.source_composition.generator.bytes===input.pins.original_composer.bytes&&c.source_composition.generator.sha256===input.pins.original_composer.sha256,"original composer whole identity joined to contract");
    check(E.aggregate_prefix==="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"&&composer.includes('need(/^hia-asm\\.v1 hepta\\.hia\\.program\\.v8 heptatorch_runtime\\n$/.test(parentPrefix)'),'complete aggregate prefix established in original composer');
    check(storage.schema==="heptatorch.unified-training.complete-plan-parts.v1"&&storage.logical_aggregate_created===false&&storage.ordered_parts.length===6,"complete six-part plan storage");
    check(forbidden.has(storage.logical_output.blob_sha)&&storage.logical_output.bytes===4082905,"logical plan is verified only after physical reconstruction");
    let offset=0;const planParts=[];
    for(let i=0;i<storage.ordered_parts.length;i++){
      const p=storage.ordered_parts[i];check(p.ordinal===i&&p.offset===offset&&p.bytes<=750000,"contiguous bounded plan part "+i);
      const raw=await read(p,"plan part "+i);check(raw.length===p.bytes&&!/[^\x00-\x7f]/.test(raw),"plan part byte/character equivalence "+i);
      offset+=p.bytes;planParts.push(raw);
    }
    const planRaw=planParts.join("");
    check(matches(planRaw,storage.logical_output),"complete reconstructed plan Git/bytes/SHA/EOF");
    const plan=JSON.parse(planRaw);
    check(plan.schema===E.final_plan_schema&&plan.actual_native===false&&plan.actual_objects_ELF_stack_pending===true,"exact plan source-only schema");
    check(canonical(plan.source)===canonical(c.source)&&canonical(plan.parent_source)===canonical(c.parent_source)&&plan.parent_publication===input.parent_publication,"complete plan identities joined");
    const changed=model.changed_original,added=model.new_functions;
    check(changed.length===E.exact_replacements&&added.length===E.exact_additions&&new Set([...changed,...added]).size===45,"exact 25 replacements and20 distinct additions");
    check(canonical(Object.keys(model.functions).sort())===canonical([...changed,...added].sort()),"all and only45 complete semantic model rows");
    const originalOrder=plan.whole_original_aggregate_definition_order,currentOrder=plan.whole_current_aggregate_definition_order,coreOrder=plan.fixed_core_unit_order;
    check(originalOrder.length===E.parent_core_functions&&new Set(originalOrder).size===E.parent_core_functions,"complete ordered3940 original definitions");
    check(currentOrder.length===E.current_core_functions&&new Set(currentOrder).size===E.current_core_functions,"complete ordered3960 current definitions");
    check(canonical(currentOrder)===canonical([...originalOrder,...added]),"current aggregate preserves entire original order and exactly20 additions");
    check(coreOrder.length===E.core_units&&new Set(coreOrder).size===E.core_units,"exact62 core unit names");
    check(c.parent_units.length===E.parent_units&&c.complete_units.length===E.current_units&&plan.unit_roster.length===E.current_units,"complete64 parent and64 current physical units");
    check(canonical(c.parent_units.map(x=>x.name))===canonical(c.complete_units.map(x=>x.name))&&canonical(c.complete_units.map(x=>x.name))===canonical(plan.unit_roster.map(x=>x.name)),"original/current/plan unit order exact");
    check(canonical(c.parent_units.map(x=>x.name).filter(x=>x!=="rng03"&&x!=="owners"))===canonical(coreOrder),"only fixed RNG andOwner support units excluded from aggregate core");
    const before=new Map(),after=new Map(),supportBefore=new Map(),supportAfter=new Map(),unitEvidence={parent:[],current:[]};
    async function units(rows,side,map,support){
      for(let ordinal=0;ordinal<rows.length;ordinal++){
        const pin=rows[ordinal],raw=await read(pin,side+" unit "+ordinal+" "+pin.name);
        const parsed=parseUnit(raw,pin,side,check);
        if(side==="current"){
          const q=plan.unit_roster[ordinal];
          check(q.name===pin.name&&q.source.bytes===pin.bytes&&q.source.sha256===pin.sha256,"current actual unit identity equals plan "+pin.name);
          check(canonical(q.complete_defined_function_order)===canonical(parsed.definitions.map(x=>x.name))&&canonical(q.exports)===canonical(parsed.exports),"current complete definition/export order "+pin.name);
          check(q.functions===parsed.definitions.length&&q.signatures===parsed.definitions.length+parsed.externals.length,"current whole declared signature counts "+pin.name);
        }
        const core=coreOrder.includes(pin.name),dst=core?map:support;
        for(const row of parsed.definitions){
          const name=core?row.name:pin.name+"/"+row.name;
          check(!dst.has(name),side+" globally unique scoped definition "+name);
          dst.set(name,{...row,unit_ordinal:ordinal,unit_name:pin.name,unit_pin:pin});
        }
        unitEvidence[side].push({ordinal,name:pin.name,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},core,definitions:parsed.definitions.length,externals:parsed.externals.length,exports:parsed.exports,complete_definition_order:parsed.definitions.map(x=>x.name),complete_unit_EOF_consumed:true});
      }
    }
    await units(c.parent_units,"parent",before,supportBefore);
    await units(c.complete_units,"current",after,supportAfter);
    check(before.size===E.parent_core_functions&&after.size===E.current_core_functions,"actual complete3940/3960 core definition counts");
    check(canonical([...before.keys()].sort())===canonical(originalOrder.slice().sort())&&canonical([...after.keys()].sort())===canonical(currentOrder.slice().sort()),"actual physical definitions equal complete aggregate name populations");
    check(supportBefore.size===E.support_functions&&supportAfter.size===E.support_functions&&canonical([...supportBefore.keys()].sort())===canonical([...supportAfter.keys()].sort()),"all28 original scoped RNG/Owner support definitions");
    const supportRows=[];
    for(const [name,b]of supportBefore){
      const a=supportAfter.get(name);
      check(a.body===b.body&&canonical(a.ABI)===canonical(b.ABI),"complete support body/ABI unchanged "+name);
      supportRows.push({name,identity:b.identity,ABI:b.ABI,parent_unit_ordinal:b.unit_ordinal,current_unit_ordinal:a.unit_ordinal,parent_range:[b.offset,b.end],current_range:[a.offset,a.end],whole_body_equal:true});
    }
    for(const name of ["rng03","owners"]){
      const b=c.parent_units.find(x=>x.name===name),a=c.complete_units.find(x=>x.name===name);
      check(b.blob_sha===a.blob_sha&&b.bytes===a.bytes&&b.sha256===a.sha256,"entire support unit unchanged "+name);
    }
    const replaced=new Set(changed),newSet=new Set(added),unchanged=[],changedRows=[],addedRows=[],inverse=new Map(),forward=new Map();
    for(const name of originalOrder){
      const b=before.get(name),a=after.get(name);
      check(!!b&&!!a&&!newSet.has(name),"old definition present once on both sides "+name);
      check(canonical(b.ABI)===canonical(a.ABI),"existing complete typed ABI preserved "+name);
      const location=x=>({unit_ordinal:x.unit_ordinal,unit_name:x.unit_name,offset:x.offset,end:x.end});
      if(!replaced.has(name)){
        check(b.body===a.body,"complete unchanged literal body "+name);
        unchanged.push({name,identity:b.identity,ABI:b.ABI,parent:location(b),current:location(a),complete_body_equal:true});
        inverse.set(name,a.body);forward.set(name,b.body);
        continue;
      }
      const r=model.functions[name],e=r.complete_literal_edit;
      check(r.complete_before===b.body&&matches(b.body,r.before_identity),"declared complete before equals actual parent body "+name);
      check(r.body===a.body&&matches(a.body,r.identity),"declared complete after equals actual current body "+name);
      check(canonical(r.ABI)===canonical(a.ABI),"declared complete semantic ABI equals actual "+name);
      check(e&&Object.keys(e).sort().join(",")==="after,before,offset,prefix,suffix"&&Number.isSafeInteger(e.offset)&&e.offset>=0,"exact complete literal edit schema "+name);
      check(typeof e.prefix==="string"&&typeof e.before==="string"&&typeof e.after==="string"&&typeof e.suffix==="string"&&e.offset===e.prefix.length,"exact literal edit offset "+name);
      check(e.prefix+e.before+e.suffix===b.body&&e.prefix+e.after+e.suffix===a.body,"complete literal prefix/body/suffix join "+name);
      check(b.body.slice(e.offset,e.offset+e.before.length)===e.before&&a.body.slice(e.offset,e.offset+e.after.length)===e.after,"exact positional old/new slice "+name);
      const f=b.body.slice(0,e.offset)+e.after+b.body.slice(e.offset+e.before.length);
      const v=a.body.slice(0,e.offset)+e.before+a.body.slice(e.offset+e.after.length);
      check(f===a.body&&v===b.body,"whole literal forward and reverse equality "+name);
      forward.set(name,f);inverse.set(name,v);
      changedRows.push({name,parent:location(b),current:location(a),ABI:a.ABI,complete_parent_body:b.body,complete_current_body:a.body,parent_identity:b.identity,current_identity:a.identity,complete_literal_edit:e,whole_forward_equal:true,whole_inverse_equal:true});
    }
    for(const name of added){
      const a=after.get(name),r=model.functions[name];
      check(!before.has(name)&&!!a&&!!r,"new name absent from actual parent and present current "+name);
      check(a.body===r.body&&matches(a.body,r.identity),"complete new body equals actual current "+name);
      check(canonical(a.ABI)===canonical(r.ABI),"complete new ABI equals semantic model "+name);
      forward.set(name,r.body);
      addedRows.push({name,current:{unit_ordinal:a.unit_ordinal,unit_name:a.unit_name,offset:a.offset,end:a.end},ABI:a.ABI,identity:a.identity,complete_current_body:a.body,absent_from_parent:true});
    }
    check(unchanged.length===E.unchanged_core_functions&&changedRows.length===E.exact_replacements&&addedRows.length===E.exact_additions,"exact3915/25/20 complete semantic partition");
    for(const name of [...changed,...added]){
      const a=after.get(name),provider=plan.complete_provider_ABIs[name];
      check(provider&&provider.unit===a.unit_name&&provider.ordinal===a.unit_ordinal&&canonical(provider.ABI)===canonical(a.ABI),"actual45 provider unit andcomplete ABI "+name);
      check(plan.placements[name]===a.unit_name,"actual45 placement agrees with complete plan "+name);
    }
    const parentAggregate=E.aggregate_prefix+originalOrder.map(n=>before.get(n).body).join("");
    check(matches(parentAggregate,E.parent_logical_aggregate),"whole12949240 parent aggregate reconstructed from actual64 units");
    const currentAggregate=E.aggregate_prefix+currentOrder.map(n=>after.get(n).body).join("");
    check(matches(currentAggregate,E.current_logical_aggregate),"whole13070319 current aggregate reconstructed from actual64 units");
    const forwardAggregate=E.aggregate_prefix+currentOrder.map(n=>forward.get(n)).join("");
    check(forwardAggregate===currentAggregate,"complete actual parent forward plus20 additions equals actual current aggregate byte-for-byte");
    const inverseAggregate=E.aggregate_prefix+currentOrder.filter(n=>!newSet.has(n)).map(n=>inverse.get(n)).join("");
    check(inverseAggregate===parentAggregate,"complete current inverse and20 removals equals original parent aggregate byte-for-byte");
    check(matches(inverseAggregate,E.parent_logical_aggregate),"inverse parent independently matches complete Git/bytes/SHA identity");
    check(canonical(c.complete_counts)===canonical({core_functions:3960,native_definitions:3988,global_exports:3971,all_calls:44405,external_calls:31812,objects:64,changed_units:58,whole_unchanged_units:6}),"fixed final descriptive contract counts; graph not reexecuted");
    const result={
      schema:"heptatorch.unified3960.complete-parent-inverse-peer.result.v1",
      status:"PASS_COMPLETE_3940_TO_3960_SOURCE_SEMANTIC_INVERSE_ONLY",
      parent_publication:input.parent_publication,current_publication:input.current_publication,
      complete_inputs:input.pins,complete_source_reads:readRows,
      complete_read_count:readRows.length,complete_read_bytes:readRows.reduce((s,r)=>s+r.pin.bytes,0),
      reconstructed_plan:identity(planRaw),
      complete_units:unitEvidence,
      complete_unchanged_functions:unchanged,complete_replacements:changedRows,complete_additions:addedRows,complete_support_functions:supportRows,
      counts:{parent_core:before.size,current_core:after.size,unchanged:unchanged.length,replacements:changedRows.length,additions:addedRows.length,support:supportRows.length,parent_units:c.parent_units.length,current_units:c.complete_units.length},
      complete_aggregate_verification:{prefix:E.aggregate_prefix,parent:identity(parentAggregate),current:identity(currentAggregate),forward:identity(forwardAggregate),inverse:identity(inverseAggregate),forward_equals_complete_actual_current:true,inverse_equals_complete_actual_parent:true,parent_and_plan_logical_aggregate_GET:false},
      check_count:checks.length,complete_checks:checks,
      whole64_call_graph_reexecuted:false,previous_graph_qualification_transferred:false,
      actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,old_UNKNOWN_reexecuted:false,
      scope:"Full literal semantic correspondence, typed function ABI and complete-source inverse. This does not execute mathematical code or claim native/ELF/stack/CPython qualification."
    };
    const raw=encode(result);await capture("complete_SOURCE_result_before_expected_comparison",raw);
    return raw;
  }
  return {review,parseUnit};
}
