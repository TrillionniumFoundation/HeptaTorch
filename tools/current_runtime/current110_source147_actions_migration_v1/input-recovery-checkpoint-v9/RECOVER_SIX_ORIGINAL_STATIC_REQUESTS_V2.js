function(codec,sha256,sha1,sourceRaw,specRaw){
 const need=codec.need,start=Date.now(),pin=x=>sha256(codec.bytes(x));
 function git(raw){const b=codec.bytes(raw),h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 const expectedSource={bytes:735351,sha256:"206dc0f983066f69bde1b7c96871657b8f28ec7a16b949dd9cc57d38b61cd62a"},p=pin(sourceRaw);
 need(p.bytes===expectedSource.bytes&&p.sha256===expectedSource.sha256&&git(sourceRaw)==="fe010acfe39b8dc9824038c5c8079f6ae31b23e0","complete original v6 declarative request");
 const sp=pin(specRaw);need(sp.bytes===1175961&&sp.sha256==="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356","complete independent original fixed input census");
 const spec=JSON.parse(specRaw),parsed=JSON.parse(sourceRaw);
 function helperBlock(h){return '    "bytes": '+h.bytes+',\n    "path": '+JSON.stringify(h.path)+',\n    "sha256": '+JSON.stringify(h.sha256);}
 const left=helperBlock(parsed.helper);need(sourceRaw.split(left).length===2,"one exact original complete helper declaration");
 const all=[];
 for(const version of [8,9,10,11,12,13]){
  const helperSuffix="r56-current110-source147-controls-v"+version+"/CURRENT_TARGET_INTEGRATION.py";
  const helpers=spec.fixed_inputs.filter(x=>x.path.endsWith(helperSuffix));need(helpers.length===1&&helpers[0].bytes===96198&&helpers[0].sha256==="0a01b1998194f6e14c577083e7c921637025535bdf6c16d9d43f77dc5dd58307","complete independently fixed v8-through-v13 helper identity");
  const right=helperBlock(helpers[0]),raw=sourceRaw.replace(left,right),got=pin(raw),suffix="r56-current110-source147-controls-v"+version+"/CURRENT_STATIC_REQUEST.json";
  const target=spec.fixed_inputs.filter(x=>x.path.endsWith(suffix));need(target.length===1,"one independently fixed full original request");
  need(got.bytes===target[0].bytes&&got.sha256===target[0].sha256,"entire original historical declarative request identity");
  need(raw.split(right).length===2&&raw.replace(right,left)===sourceRaw,"complete literal byte inverse");
  JSON.parse(raw);all.push({name:"CURRENT_STATIC_REQUEST.original.v"+version+".json",version,...got,computed_git_blob_sha:git(raw),fixed_paths:[target[0].path],raw_utf8:raw,whole_before:expectedSource,literal_edit:{offset:codec.bytes(sourceRaw.slice(0,sourceRaw.indexOf(left))).length,before:left,after:right},entire_original_source_reconstructed_by_inverse:true});
 }
 return{schema:"heptatorch.source147.original-six-declarative-static-request-recovery.v2",status:"PASS_COMPLETE_ORIGINAL_FIXED_REQUEST_BYTES",original_v6_source:{...expectedSource,git_blob_sha:"fe010acfe39b8dc9824038c5c8079f6ae31b23e0"},fixed_original_spec:sp,recovered:all,new_original_unique_bodies:all.length,new_original_bytes:all.reduce((n,x)=>n+x.bytes,0),observed_cloud_elapsed_ms:Date.now()-start,layout_candidate_accepted_only_by_whole_original_fixed_hash:true,original_number_lexemes_preserved:true,historical_creation_event_observed:false,receipts_or_runtime_results_generated:false,original_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false};
}
