async function loadOriginal35IndependentPeer(io,U,G) {
  const P={"schema":"heptatorch.original35.independent-peer-replay-profile.v1","input":{"path":"reports/main3908_original35_coordinator_peer_v1/complete-inputs.json","blob_sha":"2ed3a588738dfeb5bc7da6458332f149a0894914","bytes":2702441,"sha256":"2d4c991571521a904a1228fc604a703ff5ad7287daf24dba6b8539538534c805"},"stages":[{"key":"core","entry":"reviewOriginal35CoordinatorSources","program":{"path":"reports/main3908_original35_coordinator_peer_v1/core-review.js","blob_sha":"fc03aad91fd85afebd8a841c4231510439f59cf3","bytes":12813,"sha256":"4f1e833b127179b0813241e31b5ad9ec586b31249a41568fcecc8f014ecbbe66"},"expected":{"path":"reports/main3908_original35_coordinator_peer_v1/core-result.json","blob_sha":"1155e0b81d47fa3192d518942b7d0ad71f527b88","bytes":127016,"sha256":"c1b64d5afa377417be92fadf32d0e8e3740b6b20aded1b8eb2ecf26bd29aa381"},"checks":902,"status":"HOLD_CONFIRMED_GENERATOR_INTERPRETER_BRIDGE_REQUIRED"},{"key":"private_run","entry":"reviewOriginal35CoordinatorFinalDelta","program":{"path":"reports/main3908_original35_coordinator_peer_v1/private-run-delta-review.js","blob_sha":"af535cff606454184fbc49ce9a271bd440f08a4c","bytes":9206,"sha256":"625b1ede22406e066a2cd391bfba01be66141ec904897b9e3f3a5f062ee5d05d"},"expected":{"path":"reports/main3908_original35_coordinator_peer_v1/private-run-delta-result.json","blob_sha":"2c9737abd7676bf3e32031dca592b50a1497b128","bytes":29155,"sha256":"6f1efff98a03bb1b824928226e1a26ed0501d5381f6f145b14309ea997abd2e5"},"checks":162,"status":"PASS_FINITE_SOURCE_INTERFACE_REPAIR_ONLY"},{"key":"final","entry":"reviewOriginal35CompleteFinalPackage","program":{"path":"reports/main3908_original35_coordinator_peer_v1/final-review.js","blob_sha":"13ee8c745cd56009d0dc955c71c66947d1c47b98","bytes":27885,"sha256":"fa0a0c8f5bb4f7133e680adaf9b19f7668a85705642c0ab3e0282324a2075b4b"},"expected":{"path":"reports/main3908_original35_coordinator_peer_v1/final-result.json","blob_sha":"3dae554badf373da72fa134caefb810bf93530a5","bytes":287378,"sha256":"6f739db62e87c16e7203cbbbf5c16374a6e6380a7e4a5b9475fb5d7f9dc95769"},"checks":1665,"status":"PASS_FINITE_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY"}],"production_roster":{"blob_sha":"f02ebd350857f91f02252f35e7c31c38df8ee754","bytes":4355,"sha256":"b0769c5a6de2c489d99b361f29cdc3a756e45d21890be7928d736948664dfc04"},"actual_CPython_executed":false,"actual_native_executed":false,"Torch_executed":false};
  const read_roster=[];
  function need(ok,label){if(ok!==true)throw Error("original35 independent replay: "+label);}
  async function read(pin){
    const raw=await io.readBlob(pin);
    need(typeof raw==="string","complete source body "+pin.path);
    const id=U.identity(raw);
    need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole source identity "+pin.path);
    read_roster.push({path:pin.path,blob_sha:pin.blob_sha,...id});
    return raw;
  }
  const data=JSON.parse(await read(P.input));
  need(data.schema==="heptatorch.original35.independent-peer-deduplicated-input.v1"&&data.complete_sources.length===39,
    "complete deduplicated source input");
  const originals=[];
  for(let i=0;i<data.complete_sources.length;i++){
    const row=data.complete_sources[i];
    need(row.ordinal===i&&typeof row.raw==="string","whole unique source order "+i);
    const id=U.identity(row.raw);
    need(id.bytes===row.identity.bytes&&id.sha256===row.identity.sha256&&G(row.raw,U)===row.origin.blob_sha,
      "complete original source bytes and Git identity "+i);
    originals.push({ordinal:i,origin:row.origin,identity:row.identity});
  }
  const stages=[];
  for(const stage of P.stages){
    const source=await read(stage.program),expected=await read(stage.expected);
    const saved=data.stage_inputs[stage.key],input={...saved,complete_sources:saved.source_rows.map(row=>{
      const item=data.complete_sources[row.source_ordinal];
      need(item&&JSON.stringify(item.identity)===JSON.stringify(row.identity),"full alias source "+row.name);
      return {name:row.name,origin:row.origin,identity:row.identity,raw:item.raw};
    })};
    delete input.source_rows;
    const execute=new Function(source+"\nreturn "+stage.entry+";")();
    const result=execute(input,U),raw=JSON.stringify(result,null,2)+"\n";
    if(raw!==expected){
      const error=Error("complete independent source result differs "+stage.key);
      error.complete_actual=raw;error.complete_expected=expected;throw error;
    }
    need(result.check_count===stage.checks&&result.status===stage.status,"fixed stage scope "+stage.key);
    stages.push({key:stage.key,status:result.status,checks:result.check_count,
      actual:U.identity(raw),expected:{bytes:stage.expected.bytes,sha256:stage.expected.sha256},complete_bytes_equal:true});
  }
  return {schema:"heptatorch.original35.independent-peer-complete-replay.v1",
    status:"PASS_ALL_COMPLETE_SOURCE_REPLAY_ONLY",
    source_stages:stages,checks:stages.reduce((n,x)=>n+x.checks,0),
    complete_fetch_roster:read_roster,complete_embedded_original_roster:originals,
    production_roster:P.production_roster,
    historical_interpreter_blocker_preserved_in_original_core:true,
    private_run_and_resource_source_repairs_separately_verified:true,
    actual_CPython_executed:false,actual_native_executed:false,Torch_executed:false,
    complete_original35_numerical_qualification:false,refs_modified:false};
}
