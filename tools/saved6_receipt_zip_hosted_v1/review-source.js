function reviewSaved6ReceiptZIPPreparation(I,U) {
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const id=x=>U.identity(x),equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const expectedOriginal={bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"};
 need(equal(id(I.original_codec),expectedOriginal),"entire fixed original5115 codec");
 const makeRaw=new Function("return ("+I.raw_deriver+");")(),derived=makeRaw(I.original_codec,U);
 need(derived.complete_current_codec===I.raw_codec&&equal(derived,JSON.parse(I.raw_derivation)),"entire exact raw codec derivation replay");
 need(derived.complete_edits.length===5&&derived.whole_original_codec_preserved&&derived.whole_original_inflater_inverse,"five complete edits and original function preservation");
 for(const e of derived.complete_edits)need(e.before.length>0&&e.after.length>0&&e.before_source&&e.after_source,"whole bounded source edit "+e.label);
 need(I.raw_codec.includes(I.original_codec),"complete original base64/zlib/ASCII functions embedded unchanged");
 const mkProfiles=new Function("return ("+I.profile_deriver+");")(),profiles=mkProfiles(JSON.parse(I.writer),I.selection,U);
 need(JSON.stringify(profiles,null,2)+"\n"===I.expected_profiles,"entire two fixed source-derived profiles replay");
 const writers=JSON.parse(I.writer);
 for(const p of profiles.profiles){
  need(p.expected_entry_count===2072&&p.expected_regular_file_count===2072&&p.expected_directories===0,"source-bound whole regular receipt population "+p.window);
  need(p.complete_expected_paths.length===2072&&new Set(p.complete_expected_paths).size===2072,"complete exact source path bijection "+p.window);
  need(Object.keys(p.complete_fixed_uncompressed_identities).length===2051,"every selected identity plus three fixed original metadata pins "+p.window);
  need(p.expected_metadata_files.length===24&&p.expected_original_window.file_count===2048,"twenty-one original metadata plus three complete saved products "+p.window);
  need(p.limits.maximum_member_bytes===67108864&&p.limits.maximum_total_expanded_bytes===402653184,"original source bounds retained "+p.window);
  need(p.actual_ZIP_structure_received===false&&p.actual_ZIP_member_bytes_decoded===false,"source profile never claims actual receipt "+p.window);
  for(const path of p.complete_expected_paths)need(!path.startsWith("/")&&!path.includes("\\")&&!path.split("/").some(c=>c===""||c==="."||c==="..")&&/^[\x20-\x7e]+$/.test(path),"whole source-bound safe original path "+p.window+"/"+path);
 }
 need(profiles.maximum_combined_expanded_bytes===402653184,"explicit conservative combined intake gate, not a source-inferred actual pass");
 const makeReview=new Function("return ("+I.fixture_reviewer+");")(),control=makeReview({utf8:I.utf8,codec:I.raw_codec,reader:I.reader,fixtures:I.fixtures},U);
 need(JSON.stringify(control,null,2)+"\n"===I.expected_controls,"whole bounded format controls replay byte equal");
 need(control.checks===81&&control.complete_positive_fixtures.length===8&&control.complete_negative_controls.length===9&&control.maximum_fixture_zip_bytes===273,"only the finite authorized tiny format population");
 need(control.actual_receipt_ZIP_received===false&&control.actual_receipt_member_bodies_decoded===false,"format controls separate from actual ZIP admission");
 for(const s of [
  'zip.length===profile.whole.bytes&&U.digest(zip)===profile.whole.sha256',
  'candidates.length===1',
  'centralOffset+centralBytes===trail',
  'cursor===centralOffset+centralBytes',
  'at===previousEnd&&at<centralOffset',
  'previousEnd===centralOffset',
  'hex(range(at+30,nl,"local name"))===row.name_hex',
  'wide.present||row.central_zip64_sizes',
  'size===plain||size===plain+4',
  'dc===row.crc32&&compressed===row.compressed_bytes&&uncompressed===row.uncompressed_bytes',
  'bytes.length===row.uncompressed_bytes&&codec.crc32(bytes)===row.crc32',
  'admitted.get(structure)===zip',
  'freeze(result);admitted.set(result,zip)'
 ])need(I.reader.includes(s),"complete structural source invariant "+s);
 need(!/\b(?:eval|fetch|require|importScripts|exec|extractall)\s*\(/.test(I.reader),"reader has no code execution, network, or filesystem extraction");
 need(writers.upload.compression_level===6&&writers.zip_encoding.actual_methods===null,"writer compression setting is not actual ZIP encoding evidence");
 return{schema:"heptatorch.saved6-receipt-zip.complete-source-preparation-review.v1",status:"PASS_SOURCE_AND_BOUNDED_FORMAT_PREPARATION_ONLY",checks:checks.length,complete_checks:checks,whole_original_codec:expectedOriginal,derived_raw_codec:id(I.raw_codec),whole_ZIP_reader:id(I.reader),complete_profiles:id(I.expected_profiles),complete_bounded_controls:id(I.expected_controls),format_checks:81,tiny_positive_archives:8,tiny_refusal_controls:9,largest_tiny_archive_bytes:273,whole_source_inverse_edits:5,actual_fixed_receipt_archives_received:false,actual_compression_methods:null,actual_flags:null,actual_zip64:null,actual_member_expanded_hashes_received:false,source_expected_regular_members:[2072,2072],native_executed:false,Python_executed:false,archived_code_executed:false,ref_written:false,qualification:"HOLD"};
}