"use strict";
function createUnified3963StorageReconstructionPeer(U) {
  const normalized = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const same = (a,b) => a.blob_sha===b.blob_sha && a.bytes===b.bytes && a.sha256===b.sha256;
  function topFunction(raw,name) {
    const m=new RegExp("^def "+name+"\\(","m").exec(raw);
    if(!m)throw Error("missing complete Python function "+name);
    const from=m.index,tail=raw.slice(from+1),next=/^def |^class |^if __name__/m.exec(tail);
    return raw.slice(from,next?from+1+next.index:raw.length);
  }
  async function run(input,readSource) {
    const checks=[],reads=[],sources={};
    const need=(ok,label)=>{checks.push({ordinal:checks.length,label,passed:!!ok});if(!ok)throw Error(label);};
    need(input.schema==="heptatorch.unified3963.storage-peer.reconstruction-input.v1","exact finite review input");
    const read=async(pin,label)=>{
      need(!input.forbidden_logical_GET.includes(pin.blob_sha),"no logical aggregate/plan GET: "+label);
      const slot=reads.length;reads.push({ordinal:slot,label,expected:normalized(pin),complete:false});
      const raw=await readSource(pin);
      need(typeof raw==="string","complete raw source string: "+label);
      const actual=U.identity(raw);need(same(actual,pin),"complete UTF-8/Git/SHA identity: "+label);
      reads[slot]={ordinal:slot,label,expected:normalized(pin),actual,complete:true};return raw;
    };
    for(const item of input.sources) {
      need(!Object.prototype.hasOwnProperty.call(sources,item.role),"unique complete source role: "+item.role);
      sources[item.role]=await read(item,item.role);
    }
    const I=JSON.parse(sources.source_interface),D=JSON.parse(sources.reconstruction),
      M=JSON.parse(sources.plan_manifest),R=JSON.parse(sources.source_roster),A=JSON.parse(sources.manifest);
    const pins=Object.fromEntries(input.sources.map(p=>[p.role,p]));
    need(I.schema==="heptatorch.unified3963.complete-source-interface.v2","exact Root v2 interface");
    need(same(I.aggregate_reconstruction,pins.reconstruction)&&same(I.complete_plan_storage_manifest,pins.plan_manifest),"interface binds actual reconstruction and plan descriptor");
    need(!("aggregate_parts" in I)&&!("aggregate_storage_manifest" in I)&&I.duplicate_aggregate_parts_required===false,"no current20-part source fallback");
    need(I.logical_aggregate_GET===false&&I.logical_plan_GET===false&&I.logical_aggregate_CREATE===false,"logical source and plan remain non-objects in review");
    need(I.native_execution_enabled===false&&I.native_image===null&&I.actual_CPython===false&&I.actual_native===false&&I.actual_Torch===false,"SOURCE interface does not transfer execution qualification");
    need(D.schema==="heptatorch.unified3963.strict-unit-source-reconstruction.v1"&&D.storage==="exact-core-bodies-from-complete64-units","strict descriptor storage mode");
    need(D.fixed_header==="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n","complete fixed aggregate header");
    need(equal(D.excluded_support_units,["rng03","owners"])&&D.core_functions===3963&&D.native_definitions===3991&&D.objects===64,"explicit core/support populations");
    need(D.logical_GET===false&&D.logical_CREATE===false&&D.aggregate_parts_allowed===false&&D.optional_storage_fallback_allowed===false,"descriptor prohibits all logical/fallback storage paths");
    need(same(D.source,I.source)&&same(D.source,input.expected_source)&&same(D.plan,I.complete_plan_identity),"whole aggregate and plan identities match immutable interface");
    need(same(D.plan_manifest,pins.plan_manifest)&&same(D.source_roster,pins.source_roster),"complete physical descriptor identity joins");
    need(D.core_function_order_field==="whole_current_aggregate_definition_order","exact full-body order field");
    need(D.complete_units.length===64&&new Set(D.complete_units.map(p=>p.name)).size===64&&new Set(D.complete_units.map(p=>p.path)).size===64,"64 unique ordered physical unit names and paths");
    need(equal(D.complete_units.map(p=>({...p,before:null,mode:"100644"})),R.complete_units),"every whole unit pin and explicit new-file roster metadata is exact");
    need(equal(D.complete_units.map(p=>p.name),A.units.map(p=>p.name)),"manifest and descriptor preserve every unit order");
    need(D.complete_units[0].name==="rng03"&&D.complete_units[63].name==="owners","original support units retain first/last position");
    need(equal(D.limits,input.expected_limits),"all original compiler/runtime hard limits remain exact");
    for(const name of ["signature","parse_source","check_sources"])
      need(topFunction(sources.builder,name)===topFunction(sources.portable,name),"complete source/prepare parser API identical: "+name);
    const PM="tools/current_runtime/main3908_unified_f64_cumsum_v1/complete-plan.json";
    need(M.schema==="heptatorch.Root72.complete-evidence-parts.v1"&&M.logical_path===PM&&same(M.whole,D.plan),"full plan manifest schema/path/identity");
    need(M.encoding==="UTF-8"&&M.physical_part_max_bytes===675000&&M.logical_aggregate_blob_created===false&&M.logical_aggregate_GET_permitted===false&&M.complete_original_bytes_verified===true,"strict physical plan-piece envelope");
    need(M.complete_ordered_parts.length===7&&new Set(M.complete_ordered_parts.map(p=>p.path)).size===7,"all seven distinct physical plan pieces");
    let offset=0;const chunks=[];
    for(let ordinal=0;ordinal<7;ordinal++) {
      const p=M.complete_ordered_parts[ordinal],part=await read(p,"plan-part-"+ordinal);
      need(p.ordinal===ordinal&&p.start===offset&&p.end_exclusive===offset+p.bytes&&p.bytes>0&&p.bytes<=675000,"continuous entire physical plan piece "+ordinal);
      chunks.push(part);offset+=p.bytes;
    }
    const planRaw=chunks.join(""),planIdentity=U.identity(planRaw);
    need(offset===D.plan.bytes&&same(planIdentity,D.plan),"all7 complete plan bytes reconstruct the fixed logical plan");
    const P=JSON.parse(planRaw),order=P[D.core_function_order_field];
    need(Array.isArray(order)&&order.length===3963&&new Set(order).size===3963,"all3963 exact unique function order entries");
    need(equal(P.source,{bytes:D.source.bytes,sha256:D.source.sha256})&&P.complete_function_count===3963,"whole plan source and function population");
    need(P.total_call_sites===44529&&P.predicted_external_call_sites===31933&&P.global_exports===3974&&P.total_native_defined_functions===3991,"whole current plan graph census retained");
    const planBoundary=reads.length;
    const T=new Function(sources.source_tools+";return createStateCopySourceTools;")()(U);
    const unitRaw=[],core=new Map(),unitResults=[];let definitions=0,exports=0,allCalls=0,externalCalls=0;
    const supportHeaders={rng03:"tensor_rng_frozen03",owners:"tensor_generator_owners01"};
    for(let ordinal=0;ordinal<64;ordinal++) {
      const p=D.complete_units[ordinal],raw=await read(p,"unit-"+ordinal+"-"+p.name),parsed=T.parse(raw,true);
      unitRaw.push(raw);
      need(parsed.name===(supportHeaders[p.name]||p.name),"exact HIA program header for unit "+ordinal);
      need(parsed.identity.sha256===A.units[ordinal].sha256&&A.units[ordinal].name===p.name,"manifest binds whole unit "+ordinal);
      const rows=parsed.rows.filter(r=>!r.external),names=rows.map(r=>r.name);
      definitions+=rows.length;exports+=parsed.exports.length;allCalls+=parsed.calls;externalCalls+=parsed.external_calls;
      if(Object.prototype.hasOwnProperty.call(supportHeaders,p.name)) {
        need(sources.builder.includes('"'+p.name+'": "'+p.sha256+'"'),"unchanged complete support binding "+p.name);
      } else {
        need(parsed.exports.length===names.length&&parsed.exports.every(n=>names.includes(n)),"all actual core definitions remain exported with full original unit bytes "+ordinal);
        for(const row of rows) {
          if(core.has(row.name))throw Error("duplicate whole core provider "+row.name);
          core.set(row.name,{unit:ordinal,offset:row.offset,end:row.end,identity:row.identity});
        }
      }
      unitResults.push({ordinal,name:p.name,source:normalized(p),header:parsed.name,
        signatures:parsed.rows.length,definitions:rows.length,exports:parsed.exports.length,
        blocks:parsed.blocks,instructions:parsed.instructions,calls:parsed.calls,external_calls:parsed.external_calls,
        complete_definition_names:names});
    }
    need(reads.slice(planBoundary).length===64&&reads.slice(planBoundary).every(r=>r.label.startsWith("unit-")),"all seven plan pieces completed before the first of64 physical units");
    need(core.size===3963&&order.every(name=>core.has(name)),"all and only3963 complete non-external core bodies");
    need(definitions===3991&&exports===3974&&allCalls===44529&&externalCalls===31933&&externalCalls<32768,"actual complete unit census and unchanged strict call limit");
    const aggregate=D.fixed_header+order.map(name=>{const r=core.get(name);return unitRaw[r.unit].slice(r.offset,r.end);}).join("");
    const aggregateIdentity=U.identity(aggregate);
    need(same(aggregateIdentity,D.source),"complete reconstructed13100707 bytes bind fixed ee383 Git/length/SHA");
    need(reads.every(r=>r.complete),"every original source read completed and remained in the complete ordered roster");
    const result={
      schema:"heptatorch.unified3963.storage-peer.reconstruction-result.v1",
      status:"PASS_FINITE_SOURCE_RECONSTRUCTION",
      source_interface:normalized(pins.source_interface),reconstruction_descriptor:normalized(pins.reconstruction),
      complete_plan_identity:planIdentity,complete_source_identity:aggregateIdentity,
      complete_definition_order:order,complete_physical_unit_results:unitResults,
      population:{core_functions:core.size,native_definitions:definitions,exports,all_calls:allCalls,external_calls:externalCalls,objects:64},
      complete_read_roster:reads,complete_checks:checks,checks:checks.length,
      scope:{actual_CPython:false,actual_native:false,actual_Torch:false,logical_GET:false,logical_CREATE:false,stream_decoder:false,
        full_parent_graph_or_numerical_suite_rerun:false,original_Python_loader_execution:false,
        method:"Complete immutable Python loader interface review plus independent fixed JS body parser reconstruction from seven whole plan pieces and64 whole physical units.",
        full_raw_aggregate_retained_in_report:false,aggregate_whole_identity_computed_from_all_reconstructed_bytes:true,
        native_qualification_granted:false}
    };
    return result;
  }
  return {run};
}
