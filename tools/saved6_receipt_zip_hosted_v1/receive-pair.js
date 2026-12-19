function createSaved6FixedReceiptPairDecoder(createZIPReader,codec,UTF8,U) {
 "use strict";
 const need=(v,label)=>{if(!v)throw Error(label);};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const fixedProfiles={bytes:1488020,sha256:"799d2474e0443af0d7a91313cd9fbe0afddccde8e84ad9e8185a6f9c9b3941c0"};
 const fixedZIPs=[
  {window:0,artifact_id:17301292183,whole:{bytes:9209235,sha256:"e334c8daab0c1ca3e920225d0da01c3bf966ae02ec128f4a98bdb3ff1cb01c9c"}},
  {window:1,artifact_id:17301208625,whole:{bytes:7706927,sha256:"027ea34b42f648ac387721b7e0662927a7cafc1fcc702460fd049a71d9f6027b"}}
 ];
 async function receive(zipBytes,profilesRaw,onMember,onPhase) {
  need(equal(U.identity(profilesRaw),fixedProfiles),"whole fixed source-derived receipt profiles");
  const source=JSON.parse(profilesRaw);
  need(Array.isArray(zipBytes)&&zipBytes.length===2&&zipBytes.every(b=>b instanceof Uint8Array),"both entire fixed ZIP byte arrays");
  need(Array.isArray(source.profiles)&&source.profiles.length===2&&typeof onMember==="function","complete two profiles and complete member consumer");
  need(onPhase===undefined||typeof onPhase==="function","optional actual progress consumer");
  const reader=createZIPReader(codec,UTF8,U),structures=[],windows=[];
  let totalExpanded=0,decodedBytes=0,decodedMembers=0;
  for(let window=0;window<2;window++){
   const profile=source.profiles[window],fixed=fixedZIPs[window];
   need(profile.window===window&&profile.artifact_id===fixed.artifact_id&&equal(profile.whole,fixed.whole),"unchanged fixed original receipt identity "+window);
   const structure=reader.inspect(zipBytes[window],profile);
   need(structure.entry_count===profile.expected_entry_count&&structure.regular_files===profile.expected_regular_file_count&&structure.directories===profile.expected_directories,"whole original receipt regular population "+window);
   need(profile.complete_expected_paths.length===2072&&new Set(profile.complete_expected_paths).size===2072,"complete source path population "+window);
   const observed=new Map(structure.entries.map(r=>[r.name,r]));
   need(observed.size===2072&&profile.complete_expected_paths.every(path=>observed.has(path)),"all and only complete source-derived receipt paths "+window);
   need(Object.keys(profile.complete_fixed_uncompressed_identities).length===2051,"all source-known original member identities "+window);
   for(const [path,pin]of Object.entries(profile.complete_fixed_uncompressed_identities)){
    const row=observed.get(path);
    need(row&&row.uncompressed_bytes===pin.bytes,"exact declared original member length "+window+"/"+path);
   }
   totalExpanded+=structure.total_uncompressed_bytes;
   need(Number.isSafeInteger(totalExpanded)&&totalExpanded<=source.maximum_combined_expanded_bytes,"both whole directories obey explicit combined expanded bound");
   structures.push(structure);
   if(onPhase)await onPhase({phase:"complete-directory",window,artifact_id:fixed.artifact_id,whole:fixed.whole,entries:structure.entry_count,total_uncompressed_bytes:structure.total_uncompressed_bytes,actual_member_bytes_decoded:false});
  }
  for(let window=0;window<2;window++){
   const profile=source.profiles[window],structure=structures[window],members=[];
   let fixedMatches=0,expanded=0;
   for(const row of structure.entries){
    const got=reader.member(zipBytes[window],structure,row.ordinal),expected=profile.complete_fixed_uncompressed_identities[row.name];
    if(expected){need(equal(got.receipt.expanded,expected),"entire known original member bytes "+window+"/"+row.name);fixedMatches++;}
    const receipt={window,artifact_id:profile.artifact_id,whole_ZIP:profile.whole,...got.receipt,complete_original_identity_prebound:!!expected};
    await onMember(receipt,got.bytes);
    need(got.bytes.length===receipt.expanded.bytes&&U.digest(got.bytes)===receipt.expanded.sha256,"complete expanded member unchanged through consumer "+window+"/"+row.name);
    members.push(receipt);expanded+=got.bytes.length;decodedBytes+=got.bytes.length;decodedMembers++;
   }
   need(members.length===2072&&fixedMatches===2051&&expanded===structure.total_uncompressed_bytes,"complete window body census and original identities "+window);
   need(U.digest(zipBytes[window])===profile.whole.sha256&&zipBytes[window].length===profile.whole.bytes,"complete original ZIP unchanged through all member decoding "+window);
   windows.push({window,artifact_id:profile.artifact_id,whole_ZIP:profile.whole,complete_structure:structure,complete_member_receipts:members,decoded_members:members.length,decoded_bytes:expanded,known_original_identities_matched:fixedMatches,all_complete_original_member_bytes_decoded:true});
   if(onPhase)await onPhase({phase:"complete-window-bodies",window,artifact_id:profile.artifact_id,decoded_members:members.length,decoded_bytes:expanded,known_original_identities_matched:fixedMatches});
  }
  need(decodedMembers===4144&&decodedBytes===totalExpanded,"entire two receipt ZIP body population");
  return{schema:"heptatorch.saved6-fixed-two-receipt-ZIP.complete-byte-receive.v1",status:"PASS_FIXED_TWO_RECEIPT_ZIPS_COMPLETE_BYTES_ONLY",complete_profile_identity:fixedProfiles,complete_windows:windows,decoded_members:decodedMembers,decoded_bytes:decodedBytes,combined_expanded_limit:source.maximum_combined_expanded_bytes,all_whole_ZIP_hashes_verified:true,all_complete_member_CRC32_verified:true,all_complete_member_SHA256_recorded:true,all_source_known_original_file_identities_verified:true,whole_original_ZIP_bytes_preserved:true,complete_member_bytes_passed_to_consumer:true,receipt_application_semantics_recomputed:false,all_original_report_windows_received:false,archived_code_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD_PENDING_REPORT_SEMANTICS"};
 }
 return Object.freeze({receive,fixed_profiles:{...fixedProfiles}});
}
