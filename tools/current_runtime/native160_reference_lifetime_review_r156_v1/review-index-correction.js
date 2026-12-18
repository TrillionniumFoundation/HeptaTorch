function reviewReferenceIndexCorrection(I,requestText,S){
 const {need,pin,same,exactJSON}=S,R=exactJSON(requestText),pins={};
 for(const [n,r] of Object.entries(R.inputs)){pins[n]=pin(I[n]);need(same(pins[n],r.pin),"whole frozen input "+n);}
 const a=exactJSON(I.old_packet),b=exactJSON(I.new_packet),v=exactJSON(I.whole_inverse),prior=exactJSON(I.prior_report),keys=Object.keys(a.files).sort(),rows=[],changed=[];
 need(keys.length===74&&same(keys,Object.keys(b.files).sort()),"complete74 population");
 const filePin=r=>({bytes:r.bytes,sha256:r.sha256});
 for(const name of keys){const x=a.files[name],y=b.files[name];need(same(pin(x.text),filePin(x))&&same(pin(y.text),filePin(y)),"whole source "+name);if(x.text!==y.text)changed.push(name);else need(same(x,y),"whole unchanged file row "+name);rows.push({path:name,pin:filePin(y),byte_identical:x.text===y.text});}
 need(same(changed,["probe/source-index.json"]),"only source index changed");
 const x=a.files["probe/source-index.json"],y=b.files["probe/source-index.json"];
 need(same(v.original_index,x)&&same(v.effective_index,y)&&same(v.parent_packet.pin,pins.old_packet)&&same(v.effective_packet,pins.new_packet),"full before/after inverse and packet pins");
 need(same(a.source_manifest,filePin(x))&&same(b.source_manifest,filePin(y)),"both packet source manifests");
 const ax=exactJSON(x.text),by=exactJSON(y.text),newKeys=["original80_model_byte_identical","original80_engine_byte_identical","original80_engine_whole_inverse_preserved","reference_address_retirement_only_in_no_Saved_single_gradient_add_sub"];
 need(ax.original80_engine_and_model_byte_identical===true&&by.original80_engine_and_model_byte_identical===false,"old false whole engine byte identity corrected");
 need(by.original80_model_byte_identical===true&&by.original80_engine_byte_identical===false&&by.original80_engine_whole_inverse_preserved===true&&by.reference_address_retirement_only_in_no_Saved_single_gradient_add_sub===true,"accurate separate identities and scope");
 need(same(Object.keys(by).sort(),Object.keys(ax).concat(newKeys).sort()),"only four explicit added metadata fields");
 for(const k of Object.keys(ax))if(k!=="original80_engine_and_model_byte_identical")need(same(ax[k],by[k]),"all original index content retained "+k);
 need(same(v.changes,{original80_engine_and_model_byte_identical:[true,false],original80_model_byte_identical:true,original80_engine_byte_identical:false,original80_engine_whole_inverse_preserved:true,reference_address_retirement_only_in_no_Saved_single_gradient_add_sub:true}),"exact declared metadata edits");
 need(Object.keys(by.files).length===65,"complete65 source index");for(const [n,p] of Object.entries(by.files))need(same(pin(b.files["probe/"+n].text),p),"complete indexed source "+n);
 need(a.root==="/data/heptatorch-ng6-singlelinear160-native-r156-v2"&&b.root==="/data/heptatorch-ng6-singlelinear160-native-r156-v3","new create-only root");
 need(same(Object.keys(a).sort(),Object.keys(b).sort()),"same outer fields");
 for(const k of Object.keys(a))if(!["root","source_manifest","files"].includes(k))need(same(a[k],b[k]),"unchanged outer metadata "+k);
 function layout(o){return JSON.stringify(o,null,2).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";}
 need(layout(a)===I.old_packet&&layout(b)===I.new_packet,"complete actual serialization verified");
 const back=exactJSON(I.new_packet);back.files["probe/source-index.json"]=v.original_index;back.source_manifest=a.source_manifest;back.root=a.root;
 need(layout(back)===I.old_packet,"whole1083616-byte parent inverse");
 const forward=exactJSON(I.old_packet);forward.files["probe/source-index.json"]=v.effective_index;forward.source_manifest=b.source_manifest;forward.root=b.root;
 need(layout(forward)===I.new_packet,"whole1083853-byte forward reconstruction");
 need(prior.status==="PASS_PURE_SOURCE_AND_RECORDED_LIFETIME_REVIEW_WITH_METADATA_FINDING"&&same(prior.packets.current_packet,pins.old_packet)&&prior.metadata_findings.length===1&&prior.metadata_findings[0].id==="STALE_ENGINE_BYTE_IDENTITY_IN_SOURCE_INDEX","exact earlier independent finding");
 need(same(pin(b.files["probe/engine.py"].text),prior.correction_engine)&&same(pin(b.files["probe/preflight.py"].text),prior.correction_preflight),"same complete previously reviewed code");
 return {schema:"heptatorch.audit.singlelinear160.index-correction-review.r156.v1",status:"PASS_EXACT_INDEX_METADATA_CORRECTION_ONLY",input_pins:pins,whole_files:74,unchanged_files:73,indexed_files:65,files:rows,source_manifest:filePin(y),whole_packet_inverse:true,whole_packet_forward:true,closed_finding:"STALE_ENGINE_BYTE_IDENTITY_IN_SOURCE_INDEX",original_failed_native160_preserved:true,prior_pure_review:R.inputs.prior_report,only_materialization_root_changed:true,engine_preflight_native_source_reference_unchanged:true,repeated_large_reference_parse:false,subject_modules_imported:false,subject_observer_executed:false,native_executed:false,Torch_executed:false,native_owner_premises_proved_here:false,new_numeric_or_runtime_qualification:false,family_or_default_runtime_qualification:false,remaining_conditions:prior.remaining_conditions};
}