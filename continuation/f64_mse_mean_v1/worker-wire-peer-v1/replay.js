async function replayWorkerWirePeer(fixed,readRaw,U,Git,retain){
function same(raw,pin){const got={blob_sha:Git(raw,U),...U.identity(raw)};if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole input identity "+pin.blob_sha);return got;}
const reads=[];
async function get(pin,role){const raw=await readRaw(pin,role);reads.push({role,pin,computed:same(raw,pin)});return raw;}
const source=await get(fixed.reviewer,"reviewer");
const input=JSON.parse(await get(fixed.input,"input"));
const raws={};
for(const [role,pin]of Object.entries(input.sources))raws[role]=await get(pin,"source:"+role);
const program=new Function(source+";return createWorkerWirePeer;")()(U,Git);
let result;
try{result=program.run(input,raws);}catch(error){await retain({status:"THREW",complete_original_throw:{name:error.name,message:error.message,stack:error.stack},complete_reads:reads});throw error;}
const raw=JSON.stringify(result,null,2)+"\n";
await retain({status:"RETURNED_BEFORE_EQUALITY",complete_original_return:result,complete_original_raw:raw,complete_reads:reads});
const expected=await get(fixed.expected,"expected");
if(raw!==expected)throw Error("whole finite review return mismatch");
return {schema:"heptatorch.f64-mse.worker-wire-peer-fresh.v1",status:"PASS_EXACT_REPLAY_OF_FINITE_SOURCE_PEER",source_review_status:result.status,source_checks:result.source_checks,NON_NATIVE_classifier_models:result.NON_NATIVE_models.complete_models.length,whole_reads:reads,whole_read_count:reads.length,whole_read_bytes:reads.reduce((a,x)=>a+x.pin.bytes,0),complete_return_identity:same(raw,fixed.expected),complete_return_captured_before_equality:true,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
}
