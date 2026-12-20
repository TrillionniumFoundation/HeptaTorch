async function reviewExp6SourceParts(I,read,U,T,G,capture){
 const checks=[],reads=[];function need(v,label){checks.push({label,pass:!!v});if(!v){capture("failure",JSON.stringify({label,checks,reads},null,2)+"\n");throw Error(label);}}
 async function R(p,label){const raw=await read(p,label);need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole source "+label);reads.push({label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
 const index=JSON.parse(await R(I.source_index,"index")),prior=JSON.parse(await R(I.independent_metadata_result,"independent metadata"));
 need(prior.status==="PASS_COMPLETE_SOURCE_INTERFACE_ONLY"&&prior.phase==="facts-and-metadata"&&prior.checks===682,"complete prior metadata admission");
 need(JSON.stringify(index.source_parts)===JSON.stringify(prior.complete17_source_part_bindings),"all17 fixed prior source part records");
 let offset=0;const all=[];
 for(const[i,p]of index.source_parts.entries()){
  need(p.ordinal===i&&p.offset===offset&&p.bytes>0&&p.bytes<=800000,"source part contiguous bound "+i);
  const raw=await R(p,"part "+i);need(!/[^\x00-\x7f]/.test(raw),"complete ASCII source part "+i);all.push(raw);offset+=p.bytes;
 }
 const source=all.join(""),identity=U.identity(source),git=G.gitBlob(T.encode(source));
 capture("assembled-identity",JSON.stringify({identity,git,parts:reads.slice(2)},null,2)+"\n");
 need(all.length===17&&offset===12837451&&source.length===offset&&identity.bytes===index.source.bytes&&identity.sha256===index.source.sha256,"whole17 source parts equal independent aggregate identity");
 need(index.source.sha256===I.complete_independently_reconstructed_aggregate.sha256&&index.source.bytes===I.complete_independently_reconstructed_aggregate.bytes,"whole source aggregate bound to complete64 reconstruction");
 const out={schema:"heptatorch.main3908-exp.independent-source-parts-result.v1",status:"PASS_COMPLETE_SOURCE_COPY_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,complete_source_parts:index.source_parts,whole_source:{...identity,git_blob_sha:git},maximum_simultaneous_source_extent:12837451,old_or_new_native_executed:false,actual_source_CPython_executed:false,original_payload_or_log_read:false,refs:false,qualification:"HOLD"};
 const raw=JSON.stringify(out,null,2)+"\n";capture("result",raw);return raw;
}
