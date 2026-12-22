function createNestedBinaryFiniteReplayer(U) {
 async function run(inputRaw,readWhole,capture) {
  const I=JSON.parse(inputRaw),bindings=[],cache=new Map();
  const samePin=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  async function read(pin){
   if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
   const raw=await readWhole(pin);if(typeof raw!=="string"||!samePin(U.identity(raw),pin))throw Error("complete fixed input identity "+pin.blob_sha);
   cache.set(pin.blob_sha,raw);bindings.push({path:pin.path||null,...U.identity(raw)});return raw;
  }
  const P={};for(const[name,pin]of Object.entries(I.programs))P[name]=await read(pin);
  const u=new Function(P.U)(),git=new Function(P.Git+";return gitBlobSha;")(),boundU={...u,identity:raw=>({blob_sha:git(raw,u),...u.identity(raw)})};
  if(!samePin(boundU.identity(inputRaw),U.identity(inputRaw)))throw Error("independent identity wrapper");
  const T=new Function(P.T+";return createStateCopySourceTools;")()(boundU),Kraw=await read(I.component),K=JSON.parse(Kraw);
  const units={};for(const pin of I.source_units)units[pin.name]=await read(pin);
  const sourceReview=new Function(P.source_reviewer+";return reviewNestedBinarySource;")()(boundU,T,Kraw,units);
  const sourceRaw=JSON.stringify(sourceReview,null,2)+"\n";
  if(capture)await capture("complete-finite-source-result.json",sourceRaw);
  const actual={};for(const row of I.actual_functions){
   let body;
   if(row.origin==="exact component after/addition"){body=K.replacements.find(x=>x.name===row.name)?.after||K.additions.find(x=>x.name===row.name)?.body;}
   else{const whole=await read(row.source.unit);body=whole.slice(...row.source.range);if(body!==row.raw)throw Error("whole source span "+row.name);}
   if(typeof body!=="string"||!samePin(boundU.identity(body),row.identity))throw Error("complete actual function "+row.name);
   actual[row.name]=body;
  }
  const A=I.allocator_source_correspondence,allocatorUnit=await read(A.unit);
  if(allocatorUnit.slice(...A.range)!==A.raw||!samePin(boundU.identity(A.raw),A.identity)||!A.raw.includes('"function":"memory_fill"'))throw Error("actual allocator zero-fill source binding");
  const machine=new Function(P.machine+";return createBinaryDAGTextMachine;")(),model=new Function(P.model+";return createNestedBinaryBoundaryModel;")(),scenarios=new Function(P.scenarios+";return reviewNestedBinaryScenarios;")();
  const modelResult=scenarios(actual,machine,model),modelRaw=JSON.stringify(modelResult,null,2)+"\n";
  if(capture)await capture("complete-finite-model-result.json",modelRaw);
  return {schema:"f64-binary-dag-complete-finite-replay.v1",status:"PASS_FINITE_SOURCE_AND_EXPLICIT_NON_NATIVE",input:boundU.identity(inputRaw),source_result:boundU.identity(sourceRaw),model_result:boundU.identity(modelRaw),source_checks:sourceReview.check_count,model_cases:modelResult.scenario_count,model_assertions:modelResult.assertion_count,actual_bodies:Object.keys(actual).length,bindings,actual_Python:false,actual_native:false,actual_Torch:false,actual_Owner_allocator:false,full_graph:false};
 }
 return {run};
}
