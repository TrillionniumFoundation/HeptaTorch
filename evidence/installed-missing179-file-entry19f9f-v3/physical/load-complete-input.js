(function materialize19f9fInput(U,manifest,completeTextByGit){
"use strict";
const required=["original_H_text","root_H_closure_text","before_root_text","before_master_text","controller_text","anchor_text","current_carrier_text","before_carrier_text","root_batch_texts","publication_batch_texts","unreturned_pre_reset_read_batch_status"].sort();
if(U.canon(Object.keys(manifest).sort())!==U.canon(required))throw Error("exact verifier input names");
function one(pin){const text=completeTextByGit[pin.git_blob_sha1];if(typeof text!=="string")throw Error("missing entire immutable input "+pin.git_blob_sha1);const actual=U.pin(text);if(U.canon(actual)!==U.canon(pin))throw Error("whole immutable input identity "+pin.git_blob_sha1);return text;}
const I={};for(const name of required){if(name==="unreturned_pre_reset_read_batch_status"){if(manifest[name]!=="UNKNOWN_NO_ORIGINAL_SDK_AVAILABLE")throw Error("honest original read reset boundary");I[name]=manifest[name];}else I[name]=Array.isArray(manifest[name])?manifest[name].map(one):one(manifest[name]);}
return I;
})