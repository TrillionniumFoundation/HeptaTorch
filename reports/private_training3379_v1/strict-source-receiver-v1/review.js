async function reviewPrivateTraining3379SourceReceiver(packet) {
  "use strict";
  const identity=new Function(packet.identity_program)().identity;
  const e=new Function("identity",packet.whole_inverse_program+";return wholeEditHelpers(identity);")(identity);
  const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
  const N="tools/current_runtime/private_training3379_source_host_v1",sources=packet.current_sources;
  for(const [path,pin]of Object.entries(packet.current_source_pins))same(identity(sources[path]),pin,"entire current receiver source "+path);
  const config=JSON.parse(sources[N+"/source-contract.json"]);
  same(Object.keys(config.fixed_run_profiles),["original_source_v1","scoped_native_support_v1"],"exactly two already existing source producers");
  need(config.default_run_profile==="scoped_native_support_v1","corrected producer is the immutable default");
  const bindings={
    original_source_v1:[50220390013,154886254589,"272c60e3f8d97ae1e8acab33b4d5c57d5081fd0a"],
    scoped_native_support_v1:[50226525582,154906256639,"2d95c164c3070292f3732248f56f16e854eb93fa"]
  };
  for(const [name,[run,job,head]]of Object.entries(bindings)){const b=config.fixed_run_profiles[name];need(b.run===run&&b.job===job&&b.head===head&&b.attempt===1&&b.artifact_name==="private-training3379-source-"+run+"-1","full immutable existing run binding");}
  need(config.maximum_total_encoded_characters===16777216&&config.chunk_characters===16384&&config.stream_plan.length===11&&config.phase_plan.length===11&&config.official_step_names.length===11,"all original capacities and complete populations");
  same(sources[N+"/semantics.js"].slice(0,packet.complete_scoped_review_helper.length),packet.complete_scoped_review_helper,"complete original scoped support parser/resolver helper is unchanged");
  const inverses=[];
  for(const item of packet.complete_profile_edit_inverses)inverses.push({path:item.path,...e.whole(item.original_source,sources[item.path],item.transaction)});
  const result={};
  for(const name of Object.keys(bindings)){
    const reads=[],b=config.fixed_run_profiles[name],producer=packet.complete_producer_sources[name];
    const loadReceiver=new Function(sources[N+"/load.js"]+";return loadPrivateTraining3379SourceReceiver;")();
    const receiver=await loadReceiver(async path=>{reads.push({kind:"current",path});need(typeof sources[path]==="string","entire current source");return sources[path];},
      async(path,ref)=>{reads.push({kind:"pinned",path,ref});
        if(ref===config.host_loader.ref){if(path===config.host_loader.path)return packet.complete_original_host_loader;need(typeof packet.complete_original_host_sources[path]==="string","complete original host dependency");return packet.complete_original_host_sources[path];}
        if(ref===config.fixed_original_commit){need(typeof packet.complete_fixed_constructor_and_support_sources[path]==="string","complete fixed constructor/provider dependency");return packet.complete_fixed_constructor_and_support_sources[path];}
        if(ref===b.head){need(typeof producer[path]==="string","entire original producer source");return producer[path];}
        throw Error("unlisted source ref");
      },{sourceProfile:name,verifyControls:true,actualQueuedInput:packet.complete_actual_queued_inputs[name]});
    need(reads.length===110&&receiver.controls.positives.length===3&&receiver.controls.rejections.length===39,"complete55-source two-read gate and declared finite source controls");
    result[name]={source_admission:receiver.source_admission,controls:receiver.controls,complete_callback_read_sequence:reads};
    same(result[name],packet.expected_execution[name],"fresh complete source/control outputs match the frozen actual hosted execution");
  }
  const profileRejections=[];
  for(const sourceProfile of ["unlisted_run",{},null,0]){
    let error;try{await new Function(sources[N+"/load.js"]+";return loadPrivateTraining3379SourceReceiver;")()(async path=>sources[path],async()=>{throw Error("must reject before historical source read");},{sourceProfile});}catch(e){error=String(e);}
    need(error&&error.includes("one enumerated immutable source run profile"),"reject any unlisted producer override before reading historical sources");profileRejections.push({sourceProfile,error});
  }
  same(profileRejections,packet.expected_profile_rejections,"all four whole loader rejection outputs");
  return {schema:"heptatorch.private-training3379.receiver-independent-source-review.v1",status:"PASS_COMPLETE_RECEIVER_SOURCE_AND_FINITE_ENVELOPE_CONTROLS_ONLY",
    complete_profile_edit_inverses:inverses,complete_execution:result,complete_profile_rejections:profileRejections,
    fresh_network_download_performed_by_reviewer:false,callback_source_read_scope:"complete pinned strings supplied by the reviewer",
    actual_fixed_parent_payload_received:false,actual_complete11_stream_positive:false,
    original_Python_SSA_or_native_executed:false,numerical_qualification:false,public_qualification:"HOLD"};
}

