function revalidateCompletePurePacket(files) {
 const get=n=>{if(!files[n]||typeof files[n].text!=="string")throw Error("missing complete file "+n);return files[n].text;};
 const h=Function(get("verification/binary-helper.js"))(),bh=Function(get("verification/bounded-hash.js"))(),verifyH=Function("return ("+get("verification/H-verifier.js")+")")(),verify=Function("return ("+get("verification/check.js")+")")();
 for(const [name,row]of Object.entries(files)){const raw=bh.utf8(row.text);if(raw.length!==row.bytes||h.sha256(raw)!==row.sha256||bh.gitBlob(raw)!==row.git_blob_sha1)throw Error("whole packet file identity "+name);}
 const metadata=h.losslessJson(get("verification/input-bindings.json")),root=h.losslessJson(get("frozen/native-root-closure.json"));
 const bodyTextMap=Object.fromEntries(metadata.names.map(n=>[n,get("actual/"+n)]));
 const historical={"source-proof.json":"source-proof.json","reference-binding.json":"reference-binding.json","reconstructed-native-report.json":"report.json","fresh-input-census.json":"inputs-before.json"};
 for(const [name,oldname]of Object.entries(historical)){const row=root.complete_root_outputs[oldname].body,raw=bh.utf8(bodyTextMap[name]);if(raw.length!==row.bytes||h.sha256(raw)!==row.sha256||bh.gitBlob(raw)!==row.git)throw Error("exact original native whole body binding "+name);}
 const input={payloadText:get("frozen/payload43.json"),exactRequest:metadata.exactRequest,nativeReportText:bodyTextMap["reconstructed-native-report.json"],nativeCatalogText:get("frozen/native-records.json"),sourceAuthorityText:get("frozen/pure-SOURCE-H.json"),sourceReportText:get("frozen/pure-SOURCE-report.json"),authorityText:get("original/H.json"),firstText:get("original/FIRST.json"),records:h.losslessJson(get("original/physical-read-records.json")),operations:[h.losslessJson(get("original/readonly-operation.json"))],bodyTextMap,knownBodyPins:metadata.knownBodyPins,nativeSourceProofText:bodyTextMap["source-proof.json"],nativeReferenceText:bodyTextMap["reference-binding.json"],nativeInputsText:bodyTextMap["fresh-input-census.json"]};
 const result=verify(input,{h,bh,verifyH}),text=JSON.stringify(result,null,2)+"\n";
 if(text!==get("verification/result.json"))throw Error("entire actual verifier result differs");
 return result;
}
