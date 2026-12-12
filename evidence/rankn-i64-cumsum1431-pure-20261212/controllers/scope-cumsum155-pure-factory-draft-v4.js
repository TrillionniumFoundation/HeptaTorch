(function makeCumsumPure(A){
const B="/home/qq/heptatorch-work/20261210-96be4b2d",T=B+"/HeptaTorch/tools/current_runtime",P=T+"/rankn_i64_prod_pure_v1",N=T+"/rankn_i64_cumsum_pure_v1";
const C=eval(load("scope-codec-source"));
const file=n=>{const f=load("scope-compare-file:"+P+"/"+n);if(!f||!f.eof)throw Error("missing full parent "+n);return f;};
const oldContract=JSON.parse(file("source-contract.json").text);
const FIXED=JSON.parse(JSON.stringify(oldContract));delete FIXED.local_inputs;
Object.assign(FIXED,{
 schema:"heptatorch.rankn-i64-cumsum1431.pure-contract.v1",
 producer_contract_sha256:"1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25",
 parent_pure_contract_sha256:file("source-contract.json").sha256,
 parent_source_root:P,parent_complete_files:16,parent_recursive_complete_files:80,
 producer_complete_files:133,candidate:{
 source_sha256:"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a",
 source_contract_sha256:"bfe5e4b2f974be8b923bc6991b6339a6ee8260c63475da3bd6e52b2eea2e1fc7",
 build_sha256:"f4243db0c6bdaaefeea19a7710e1eda497cfef046891693bbb7b7175a3c24e11",
 native_sha256:"380feee2d87cc256b748b2504f0a13447572feeb40013a74618a170531168502",
 functions:1431,units:27},
 cases:21422,geometries:1666,processes:1667,success:14758,rejected:6664,successful_batches:1666,
 protocol_refusals:140,reference_exception_to_abi:{IndexError:{count:6664,status:2}},
 native_job_id:A.job_id,native_report_sha256:A.report_sha256,
 native_actual_authority_sha256:A.authority_sha256,native_record_files:A.record_files,
 reviewed_native_intent_sha256:load("scope-cumsum-native-intent-v1").sha256,
 root_native_review_sha256:A.review_sha256,
 reference_observations_sha256:"95ba94b7d8c09e7947b3c028a15a9d0298ec205a5f10896992ef8dea9159fac6",
 native_record_directory:B+"/rankn-i64-cumsum1431-native-qualification-v1",
 authority_directory:B+"/rankn-i64-cumsum1431-native-authority-v1",
 predecessor_pure_results_transferred:false
});
function derive(n){
 const before=file(n).text;let text=before;const edits=[];
 function rep(a,b,count){if(a===b)return;const got=text.split(a).length-1;if(!a||!got||count!==undefined&&got!==count)throw Error(n+" replacement "+a+" count "+got);edits.push({before:a,after:b,count:got});text=text.split(a).join(b);}
 return {rep,finish(){let r=before;for(const e of edits){if(r.split(e.before).length-1!==e.count)throw Error("forward occurrence "+n);r=r.split(e.before).join(e.after);}if(r!==text)throw Error("whole forward "+n);return {before,text,semantic_edits:edits,edits:[{before,after:text,count:1}]};},get(){return text;}};
}
function common(d){
 for(const [a,b]of [
 ["rankn_i64_prod_qualification_v2","rankn_i64_cumsum_qualification_v1"],
 ["2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244",FIXED.producer_contract_sha256],
 ["6ac4940bbd42f5d572feff26dd0cf17b7abc85de06765cbe6884c37cb03c4147","61be420b2c0e02faddf4422e4d1cfdd974ee358fe3a71b2024edd34bde44fd1a"],
 ["prod154","cumsum155"],["rankn-i64-prod1425","rankn-i64-cumsum1431"]
 ])if(d.get().includes(a))d.rep(a,b);
}
const L=derive("lineage.py");
const oldFixed=L.get().match(/FIXED=json\.loads\(r'''([\s\S]*?)'''\)/)[0];
L.rep(oldFixed,"FIXED=json.loads(r'''"+JSON.stringify(FIXED)+"''')",1);
L.rep('PARENT=HERE.with_name("rankn_i64_argextrema_pure_v2")','PARENT=HERE.with_name("rankn_i64_prod_pure_v1")',1);
L.rep('PARENT_SHA="cc92f9b93d81ee0c683b0f1939bbeb6943b02e99ee9ada6cacc203b2f50cef28"','PARENT_SHA="'+file("source-contract.json").sha256+'"',1);
L.rep('PARENT_VERIFIER="78b120daa576b2dbbb55b30a95911f11a11beaafc40b15ee976a7531f1c469fe"','PARENT_VERIFIER="995847179a72c8fc506e365776c84a7081736e8f51b7dcf851d03181aa3774ac"',1);
L.rep('PRODUCER=HERE.with_name("rankn_i64_prod_qualification_v2")','PRODUCER=HERE.with_name("rankn_i64_cumsum_qualification_v1")',1);
L.rep('PRODUCER_SHA="2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244"','PRODUCER_SHA="'+FIXED.producer_contract_sha256+'"',1);
L.rep('len(result)==80','len(result)==16',1);L.rep('len(names)==80','len(names)==16',1);
L.rep('heptatorch.prod154.pure-complete-parent80-inverse.v1','heptatorch.cumsum155.pure-complete-parent16-inverse.v1',1);
L.rep('PARENT/"schema_lineage.py"','PARENT/"lineage.py"',1);
L.rep('report["pure_contract_sha256"]==PARENT_SHA','report["pure_contract_sha256"]=="cc92f9b93d81ee0c683b0f1939bbeb6943b02e99ee9ada6cacc203b2f50cef28"',1);
L.rep('len(producer_files)==120','len(producer_files)==133',1);
L.rep('continuation-inputs/launch-rankn-i64-prod1425-full43100-native-v1-intent.json','continuation-inputs/scope-cumsum1431-full21422-native-intent-v1.json',1);
L.rep('continuation-inputs/root-reviewed-prod154-native-v1.json',A.review_relative,1);
L.rep('review["authorized_unique_request"]','review['+JSON.stringify(A.review_request_key)+']',1);
L.rep('review["intent_sha256"]','review['+JSON.stringify(A.review_intent_key)+']',1);
L.rep('review["source_contract_sha256"]','review['+JSON.stringify(A.review_contract_key)+']',1);
L.rep('heptatorch.prod154.fixed-native-launch-intent.v1','heptatorch.cumsum155.fixed-native-launch-intent.v1',1);
L.rep('{"IndexError":11936,"TypeError":1492}','{"IndexError":6664}',1);
L.rep('{"IndexError":0,"TypeError":0}','{"IndexError":0}',1);
for(const [a,b]of [["43100","21422"],["1492","1666"],["29672","14758"],["13428","6664"],["3044","1666"]])L.rep(a,b);
for(const [a,b]of [["prod154","cumsum155"],["exact154","exact155"],["explicit154","explicit155"],["reviewed154","reviewed155"],["whole154","whole155"],["complete80 parent","complete16 parent"],["all80 predecessor","all16 predecessor"],["parent80 map","parent16 map"],["original80 contract","original16 contract"],["complete80 and","complete16 and"],["all80 whole","all16 whole"],["whole actual120","whole actual133"],["all120 actual","all133 actual"],["complete actual120","complete actual133"],["outside all19550","outside all"+String(A.record_files)]])if(L.get().includes(a))L.rep(a,b);
L.rep("def verify_batch_census(value):","def verify_code_derivation(originals,d):\n    need(type(d)is dict and set(d)=={\"schema\",\"files\",\"qualification_transferred\"}\n      and d[\"schema\"]==\"heptatorch.cumsum155.complete-three-code-inverse.v1\"\n      and d[\"qualification_transferred\"]is False and type(d[\"files\"])is dict\n      and set(d[\"files\"])=={\"lineage.py\",\"read_record.py\",\"source_controls.py\"},\"exact complete new code inverse\")\n    for name,row in d[\"files\"].items():\n        need(type(row)is dict and set(row)=={\"before_text\",\"after_text\",\"before_bytes\",\"after_bytes\",\n          \"before_sha256\",\"after_sha256\",\"mode\",\"semantic_edits\"},\"complete source inverse row\")\n        old=originals[name];raw,mode=read(HERE/name)\n        need(row[\"before_text\"]==old[\"text\"]and row[\"after_text\"].encode()==raw\n          and row[\"mode\"]==old[\"mode\"]==mode\n          and row[\"before_bytes\"]==len(old[\"text\"].encode())and row[\"after_bytes\"]==len(raw)\n          and row[\"before_sha256\"]==sha(old[\"text\"].encode())and row[\"after_sha256\"]==sha(raw),\n          \"every complete old/new source byte and mode: \"+name)\n        value=old[\"text\"]\n        need(type(row[\"semantic_edits\"])is list and row[\"semantic_edits\"],\"all explicit source edits\")\n        for edit in row[\"semantic_edits\"]:\n            need(type(edit)is dict and set(edit)=={\"before\",\"after\",\"count\"}\n              and type(edit[\"before\"])is type(edit[\"after\"])is str and edit[\"before\"]\n              and edit[\"before\"]!=edit[\"after\"]and type(edit[\"count\"])is int and edit[\"count\"]>0\n              and value.count(edit[\"before\"])==edit[\"count\"],\"exact explicit edit occurrence\")\n            value=value.replace(edit[\"before\"],edit[\"after\"])\n        need(value==row[\"after_text\"],\"full forward semantic edits\")\n        need(value.count(row[\"after_text\"])==1\n          and value.replace(row[\"after_text\"],row[\"before_text\"],1)==old[\"text\"],\n          \"full whole-file inverse restores original source\")\n    return True\n\ndef verify_batch_census(value):",1);
L.rep('    d=json.loads(read(HERE/"full-file-derivation.json")[0]);parent=recover_parent(originals,active,d)','    d=json.loads(read(HERE/"full-file-derivation.json")[0]);parent=recover_parent(originals,active,d)\n    verify_code_derivation(originals,json.loads(read(HERE/"successor-code-derivation.json")[0]))',1);
const l=L.finish();
const R=derive("read_record.py");common(R);
R.rep("995847179a72c8fc506e365776c84a7081736e8f51b7dcf851d03181aa3774ac",C.sha256(C.utf8(l.text)),1);
R.rep('{"IndexError":11936,"TypeError":1492}','{"IndexError":6664}',1);
for(const [a,b]of [["43100","21422"],["43099","21421"],["1493","1667"],["1492","1666"],["1491","1665"],["29672","14758"],["13428","6664"],["functions=1425","functions=1431"],['totals["protocol_refusals"]==154','totals["protocol_refusals"]==140'],["PRODUCT","CUMSUM"],["I64 argextrema","I64 cumulative sum"],["IndexError/status2 and TypeError/status7","IndexError/status2"],["complete_parent80_source_inverse_verified","complete_parent16_and_original80_source_inverse_verified"]])R.rep(a,b);
R.rep("unique154 actual native job","unique155 actual native job",1);
const r=R.finish();
const S=derive("source_controls.py");common(S);
S.rep('{"IndexError":0,"TypeError":0}','{"IndexError":0}');
S.rep('{"IndexError":2,"TypeError":7}','{"IndexError":2}',1);
for(const [a,b]of [["43100","21422"],["1492","1666"],["1493","1667"],["29672","14758"],["13428","6664"],["3044","1666"],["complete_parent_files=80","complete_parent_files=16"],["complete_producer_files=120","complete_producer_files=133"],["protocol_refusals=154","protocol_refusals=140"],["19550",String(A.record_files)],["19552",String(A.record_files+2)]])S.rep(a,b);
S.rep('    authority_path=Path(c["authority_directory"])/"actual-authority-raw-v1.json"',"    code=json.loads(L.read(HERE/\"successor-code-derivation.json\")[0])\n    L.verify_code_derivation(original,code)\n    for name in code[\"files\"]:\n        for key in(\"before_text\",\"after_text\",\"before_sha256\",\"after_sha256\"):\n            bad=copy.deepcopy(code);bad[\"files\"][name][key]+=\"x\"\n            refuse(\"whole-successor-\"+name+\"-\"+key,lambda b=bad:L.verify_code_derivation(original,b))\n        bad=copy.deepcopy(code);bad[\"files\"][name][\"semantic_edits\"][0][\"count\"]+=1\n        refuse(\"successor-edit-count-\"+name,lambda b=bad:L.verify_code_derivation(original,b))\n    bad=copy.deepcopy(code);bad[\"files\"].pop(\"lineage.py\")\n    refuse(\"missing-successor-source\",lambda:L.verify_code_derivation(original,bad))\n    bad=copy.deepcopy(code);bad[\"extra\"]=True\n    refuse(\"extra-successor-inverse-field\",lambda:L.verify_code_derivation(original,bad))\n    authority_path=Path(c[\"authority_directory\"])/\"actual-authority-raw-v1.json\"",1);
S.rep("Only new154 provenance","Only new155 provenance",1);
S.rep("PASS_NEW154_FULL_LINEAGE_REQUEST_AND_EXECUTION_BOUNDARY_SOURCE_ONLY","PASS_NEW155_FULL_LINEAGE_REQUEST_AND_EXECUTION_BOUNDARY_SOURCE_ONLY",1);
const s=S.finish();
return {fixed:FIXED,files:{"lineage.py":l,"read_record.py":r,"source_controls.py":s},parent:P,target:N};
})