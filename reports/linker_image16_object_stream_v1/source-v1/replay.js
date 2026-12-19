function createObjectStreamedLinkerReplay(){
 return{replay:async function(packet,readBlobRawString){
  const need=(ok,message)=>{if(!ok)throw Error("complete streamed linker replay: "+message);};
  const identity=new Function(packet.complete_identity_utility)().identity,raws={};
  const entries=Object.entries(packet.dependencies),settled=await Promise.allSettled(entries.map(async([key,pin])=>{const raw=await readBlobRawString(pin.blob);need(typeof raw==="string","complete raw string "+key);const got=identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"entire dependency identity "+key);return{key,raw};}));
  for(let i=0;i<settled.length;i++){const r=settled[i];need(r.status==="fulfilled","dependency "+entries[i][0]+(r.status==="rejected"?": "+String(r.reason):""));raws[r.value.key]=r.value.raw;}
  const input=JSON.parse(raws.fixed_input),candidate=JSON.parse(raws.source_candidate),checker=JSON.parse(raws.original_checker),derivation=JSON.parse(raws.isolated_checker_derivation),contract=JSON.parse(raws.contract);
  const generate=new Function("return ("+raws.generator+");")(),rebuilt=generate(input,identity);
  need(JSON.stringify(rebuilt,null,2)+"\n"===raws.source_candidate,"whole source generator result exact equality");
  need(candidate.complete_candidate_HIA===raws.candidate_HIA,"full production literal same derived candidate");
  need(JSON.stringify(contract.capacity)===JSON.stringify(candidate.new_capacity_contract),"complete distinct capacity contract binding");
  need(contract.source_files.length===2&&contract.source_files.every(x=>{const raw=x.path==="candidate.hepta"?raws.candidate_HIA:x.path==="compose.py"?raws.composer:null;return raw!==null&&identity(raw).bytes===x.bytes&&identity(raw).sha256===x.sha256;}),"both production source files exact pins");
  const arch=new Function("return ("+raws.architecture_reviewer+");")()(input,identity);
  need(JSON.stringify(arch,null,2)+"\n"===raws.architecture_result,"full fixed architecture report byte equality");
  const stream=new Function("return ("+raws.candidate_reviewer+");")()(input,candidate,checker,derivation,identity);
  need(JSON.stringify(stream,null,2)+"\n"===raws.candidate_result,"full candidate semantic source report byte equality");
  need(arch.check_count===389&&stream.check_count===6676,"unchanged actual complete review censuses");
  need(!stream.execution.native_compiler&&!stream.execution.native_linker&&!stream.execution.HIA_interpreter&&!stream.execution.Python&&!stream.execution.Torch,"source-only execution boundary");
  return{schema:"heptatorch.linker-image16.object-streamed-complete-replay.v1",status:"PASS_COMPLETE_FIXED_SOURCE_AND_CANDIDATE_SOURCE_REPLAY_ONLY",dependencies:Object.fromEntries(entries.map(([key,pin])=>[key,{...pin,complete_raw_received:true}])),complete_generator_result_identity:identity(raws.source_candidate),complete_architecture_result_identity:identity(raws.architecture_result),complete_candidate_result_identity:identity(raws.candidate_result),architecture_checks:arch.check_count,candidate_checks:stream.check_count,candidate_source:candidate.candidate,all_42_unchanged_functions:42,complete_architecture_result:arch,complete_candidate_result:stream,execution:{hosted_JS_source_checks:true,Python:false,HIA_interpreter:false,native_compiler:false,native_linker:false,Torch:false},qualification:"HOLD_PENDING_NEW_PROFILE_NATIVE_VALIDATION"};
 }};
}