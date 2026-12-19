function createMain3722ModuleDAGReviewReplay(){
 const need=(x,m)=>{if(!x)throw Error(m);};
 async function replay(packet,readBlob){
  const U=new Function(packet.complete_identity_utility)(),id=U.identity;
  const pins=[packet.normalized_facts,...packet.stages.map(x=>x.final)];
  const values=await Promise.allSettled(pins.map(x=>readBlob(x.blob)));
  const full=[];
  for(let i=0;i<values.length;i++){
   need(values[i].status==="fulfilled"&&typeof values[i].value==="string","complete immutable source evidence "+i);
   const raw=values[i].value,p=id(raw);need(p.bytes===pins[i].bytes&&p.sha256===pins[i].sha256,"whole evidence identity "+i);full.push(JSON.parse(raw));
  }
  const inputs={original_program:packet.complete_original_program,facts:full[0],config:packet.original_configuration,initial_groups:packet.initial_complete_groups,stages:full.slice(1)};
  const review=new Function("return ("+packet.complete_review_program+");")()(inputs,id),text=JSON.stringify(review,null,2)+"\n";
  need(JSON.stringify(review)===JSON.stringify(packet.complete_expected_review),"whole2876 replay result exact byte-object equality");
  need(id(text).bytes===packet.expected_review_identity.bytes&&id(text).sha256===packet.expected_review_identity.sha256,"whole frozen independent data-review output");
  return {complete_review:review,complete_review_identity:id(text),optimization_search_reexecuted:false,
   HIA_source_parsed:false,Python_executed:false,native_executed:false,qualification:"HOLD"};
 }
 return Object.freeze({replay});
}