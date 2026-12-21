function createTrainingCustodyRepairReplayer(U,G){
const json=value=>JSON.stringify(value,null,2)+"\n";
function identity(p,raw){
 if(!p||typeof p.blob_sha!=="string"||!/^[0-9a-f]{40}$/.test(p.blob_sha)
    ||!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>800000
    ||typeof p.sha256!=="string"||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("complete bounded immutable SOURCE pin");
 return typeof raw==="string"&&G(raw,U)===p.blob_sha&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256;
}
async function replay(fixed,readWhole,capture){
 if(fixed.schema!=="heptatorch.training-unified.reference-custody-repair-replay-input.v1")throw Error("fixed replay schema");
 const checks=[],reads=[],cache=new Map();
 function need(label,ok,evidence=null){checks.push({label,ok:ok===true,evidence});if(ok!==true)throw Error(label);}
 async function read(p){
  identity(p,"");
  if(cache.has(p.blob_sha)){
   const entry=cache.get(p.blob_sha);
   need("exact complete pin on shared immutable read "+p.path,entry.pin.bytes===p.bytes&&entry.pin.sha256===p.sha256);
   const raw=await entry.promise;
   need("whole shared immutable value "+p.path,identity(p,raw));return raw;
  }
  const index=reads.length;reads.push(null);
  const entry={pin:p,promise:null};
  entry.promise=(async()=>{const raw=await readWhole(p);if(!identity(p,raw))throw Error("whole SOURCE read "+p.path);
    reads[index]={...p,whole_read:true};return raw;})();
  cache.set(p.blob_sha,entry);return entry.promise;
 }
 const initial=await Promise.allSettled([fixed.generator,fixed.input,fixed.expected].map(read));
 for(let i=0;i<initial.length;i++)need("complete fixed replay entry "+i,initial[i].status==="fulfilled",
  initial[i].status==="rejected"?String(initial[i].reason):null);
 const [generatorRaw,inputRaw,expectedRaw]=initial.map(r=>r.value);
 const input=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw);
 need("exact SOURCE-only parent and expected result",input.parent_publication===fixed.parent_publication
  &&expected.parent_publication===fixed.parent_publication
  &&expected.actual_CPython===false&&expected.actual_Torch===false&&expected.actual_native===false);
 const wanted=new Map(expected.production.changed.map(r=>[r.path,r.after]));
 need("complete17 production population",wanted.size===17);
 const captured=[];
 const factory=new Function("return ("+generatorRaw+");")()(U,G);
 const actual=await factory.build(input,read,async(path,raw,pin)=>{
  await capture({label:"generated/"+path,pin,complete_utf8:raw});
  need("expected complete generated path "+path,wanted.has(path));
  const p=wanted.get(path);
  need("entire generated identity "+path,identity(p,raw));
  const stored=await read(p);
  need("generated entire production equals physical frozen body "+path,stored===raw);
  captured.push({path,generated:pin,physical:p,complete_byte_equal:true});
 });
 const actualRaw=json(actual);
 await capture({label:"complete-source-result-before-comparison",identity:{blob_sha:G(actualRaw,U),...U.identity(actualRaw)},complete_utf8:actualRaw});
 need("all17 output bodies captured",captured.length===17&&new Set(captured.map(x=>x.path)).size===17);
 need("whole original181 SOURCE result exact",actualRaw===expectedRaw&&actual.checks_count===181);
 const result={
  schema:"heptatorch.training-unified.reference-custody-repair-fresh.v1",
  status:"PASS_COMPLETE_FRESH_SOURCE_BYTES_ONLY",
  parent_publication:fixed.parent_publication,
  generator:fixed.generator,input:fixed.input,expected:fixed.expected,
  complete_result:actual,complete_output_readbacks:captured,
  complete_unique_reads:reads,whole_objects:reads.length,
  whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),
  checks,checks_count:checks.length,
  actual_CPython:false,actual_native:false,actual_Torch:false,actual_processes:0,refs_written:0
 };
 await capture({label:"complete-fresh-result",identity:{blob_sha:G(json(result),U),...U.identity(json(result))},complete_utf8:json(result)});
 return result;
}
return {replay};
}
