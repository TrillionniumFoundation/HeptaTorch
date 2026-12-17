function replayCompleteActualCase12(coreSource,dependencies,input) {
  const identity=new Function(dependencies.identity.source)().identity;
  const codec=new Function(dependencies.codec.source)();
  const parseJSON=new Function(dependencies.lossless_json.source)();
  const need=(ok,m)=>{if(!ok)throw Error("complete actual case12 replay: "+m);};
  need(identity(coreSource).bytes===22692&&identity(coreSource).sha256==="3f2f4e1249af48909f1e3d60adca10132979ca4716755aa2aa2e1f0922b397cd","whole independently reviewed host receiver");
  const receiver=new Function("return "+coreSource)()(identity,codec,parseJSON);
  need(input.run.id===50104055787&&input.run.head_sha==="5788da4702d195b3e9feae7cb87db2b8f4201fab"
       &&input.run.run_attempt===1&&input.run.status==="completed"&&input.run.conclusion==="success","whole completed original receiving run");
  need(input.jobs.total_count===7&&input.jobs.jobs.length===7&&input.artifacts.total_count===7&&input.artifacts.artifacts.length===7,"complete official jobs and artifacts");
  const binding={run:50104055787,attempt:1,head:input.run.head_sha};
  const preparation=receiver.receivePreparation({profile:"case12",source:input.source,run:input.run,
    job:input.jobs.jobs.find(j=>j.id===154483042801),binding:{...binding,job:154483042801},
    artifact:input.artifacts.artifacts.find(a=>a.id===17143815445),log:input.preparationLog});
  need(preparation.manifest.raw===input.manifestRaw,"same entire originally emitted preparation manifest");
  need(Object.keys(input.partLogs).sort().join(",")==="0,1,2,3,4,5","six original complete logs without omissions or extras");
  const parts=[];
  for(let index=0;index<6;index++){
    const job=input.jobs.jobs.find(j=>j.name==="complete-payload-part-"+index);
    parts.push(receiver.receivePart({profile:"case12",source:input.source,run:input.run,job,
      binding:{...binding,job:job.id},artifact:input.artifacts.artifacts.find(a=>a.name==="typed3104-payload-part-"+index+"-50104055787-1"),
      log:input.partLogs[index],manifestRaw:input.manifestRaw,index}));
  }
  const result=receiver.assemble({profile:"case12",source:input.source,binding,manifestRaw:input.manifestRaw,parts});
  need(result.proof.whole.bytes===5916036&&result.proof.whole.sha256==="5605c3655dd74c581fd51a8b0098dc4964c16bd6f991097ad313ed09ba4660f4"
       &&result.proof.complete_files.length===87,"whole original binary corpus and all original file intervals");
  return {hex:result.hex,proof:{preparation:preparation.proof,complete_payload:result.proof,
    full_raw_original_corpus_received:true,native_executed:false,original_failure_reclassified:false}};
}
