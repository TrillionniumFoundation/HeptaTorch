function applyFixed1071FiniteBoundaryCorrections(input,U){
 const changes=[],outputs={...input.complete_sources};let ordinal=0;
 function edit(file,before,after,count=1){const raw=outputs[file],seen=raw.split(before).length-1;if(seen!==count)throw Error("exact boundary correction count "+file+" "+seen+"/"+count);const parts=[];let text=raw,at=0;for(let n=0;n<count;n++){const p=text.indexOf(before,at);parts.push({offset:p,before,after});text=text.slice(0,p)+after+text.slice(p+before.length);at=p+after.length;}let back=text;for(const e of parts.slice().reverse())back=back.slice(0,e.offset)+e.before+back.slice(e.offset+e.after.length);if(back!==raw)throw Error("entire correction inverse "+file);outputs[file]=text;changes.push({ordinal:ordinal++,file,complete_before:raw,complete_after:text,complete_edits:parts,before_identity:U.identity(raw),after_identity:U.identity(text),entire_inverse_equal:true});}
 edit("transport.py","MAX_SELECTED = 67108864\nMAX_ENCODED", "MAX_SELECTED = 67108864\nDATA_RAW_ALLOCATION = MAX_SELECTED - 2 * RAW_PART\nMAX_ENCODED");
 edit("transport.py",'current["raw_part_bytes"] + len(payload) > MAX_SELECTED','current["raw_part_bytes"] + len(payload) > DATA_RAW_ALLOCATION');
 edit("transport.py",'current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) > MAX_SELECTED','current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) > DATA_RAW_ALLOCATION');
 edit("transport.py",'current["raw_part_bytes"] + len(payload) <= MAX_SELECTED','current["raw_part_bytes"] + len(payload) <= DATA_RAW_ALLOCATION');
 edit("transport.py",'current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) <= MAX_SELECTED','current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) <= DATA_RAW_ALLOCATION');
 edit("transport.py",'"all original encoded, raw, whole-file-reference and file-count window bounds"','"all original bounds including two reserved complete metadata streams"');
 edit("transport.py",'        S.need(len(index_raw) <= RAW_PART, "whole window index stays within one675k raw interval")',
`        S.need(len(index_raw) <= RAW_PART
               and window["raw_part_bytes"] + len(index_raw) + RAW_PART <= MAX_SELECTED
               and window["complete_file_bytes_referenced"] + len(index_raw) + RAW_PART <= MAX_SELECTED,
               "whole index and reserved full delivery proof count in original64MiB raw and reference bounds")`);
 edit("transport.py","    planned, encoded_total, raw_total = [], 0, 0\n","    planned, encoded_total, raw_total, file_records = [], 0, 0, []\n    S.need(len(paths) <= MAX_FILES, \"all complete small metadata files count in original256-file cap\")\n");
 edit("transport.py","            start, i = 0, 0\n            while start < pin", "            start, i, whole = 0, 0, hashlib.sha256()\n            while start < pin");
 edit("transport.py","                raw = stream.read(min(RAW_PART, pin[\"bytes\"] - start))\n                records, encoded = encode_records",
`                raw = stream.read(min(RAW_PART, pin["bytes"] - start))
                S.need(len(raw) == min(RAW_PART, pin["bytes"] - start), "complete small metadata interval")
                whole.update(raw)
                records, encoded = encode_records`);
 edit("transport.py",'            S.need(start == pin["bytes"] and stream.read(1) == b"", "complete prepare metadata EOF")',
`            S.need(start == pin["bytes"] and stream.read(1) == b""
                   and dict(bytes=start, sha256=whole.hexdigest()) == pin,
                   "every complete prepare metadata identity independently rehashed through EOF")`);
 edit("transport.py",'        S.need(S.physical(path) == state, "same complete metadata before emission")\n    for name, i, records in planned:',
`        S.need(S.physical(path) == state, "same complete metadata before emission")
        file_records.append(dict(path=name, complete_identity=pin, complete_part_count=i))
    for name, i, records in planned:`);
 edit("transport.py","        complete_files=len(paths), complete_parts=len(planned),\n","        complete_files=len(paths), complete_parts=len(planned), complete_file_records=file_records,\n");
 edit("delivery.py",`    S.need(proof_encoded <= T.DELIVERY_ALLOCATION
           and proof_encoded + validated["complete_encoded_characters"] <= T.MAX_ENCODED,
           "all actual delivery metadata, all indices and every original part obey unchanged4MiB cap")`,
`    complete_raw = validated["complete_raw_part_bytes"] + len(index_raw) + len(proof_raw)
    complete_references = index["complete_window"]["complete_file_bytes_referenced"] + len(index_raw) + len(proof_raw)
    complete_files = len(index["complete_files"]) + 2
    S.need(proof_encoded <= T.DELIVERY_ALLOCATION
           and proof_encoded + validated["complete_encoded_characters"] <= T.MAX_ENCODED
           and complete_raw <= T.MAX_SELECTED and complete_references <= T.MAX_SELECTED
           and complete_files <= T.MAX_FILES,
           "all actual metadata and original parts obey complete4MiB/64MiB/256-file caps")`);
 edit("delivery.py",'        complete_raw_part_bytes=validated["complete_raw_part_bytes"],\n',`        complete_raw_part_bytes=validated["complete_raw_part_bytes"],
        complete_raw_bytes_including_index_and_proof=complete_raw,
        complete_whole_file_reference_bytes_including_index_and_proof=complete_references,
        complete_files_including_index_and_proof=complete_files,
`);
 edit("check.py","    assert len(files) == 1071 and len(intervals) == 1301\n",`    assert len(files) == 1071 and len(intervals) == 1301
    assert T.DATA_RAW_ALLOCATION + 2 * T.RAW_PART == T.MAX_SELECTED == 67108864
    assert T.DATA_ALLOCATION + T.INDEX_ALLOCATION + T.DELIVERY_ALLOCATION == T.MAX_ENCODED == 4194304
    assert T.MAX_FILES - 2 == 254 and T.RAW_PART <= T.MAX_STREAM == 1048576
`);
 const oldContract=outputs["contract.json"],c=JSON.parse(oldContract);
 c.limits.data_raw_allocation_per_window=65758864;
 c.limits.complete_metadata_raw_reserve_per_window=1350000;
 c.handoff.complete_raw_and_file_reference_caps_include_index_and_delivery_proof=true;
 edit("contract.json",oldContract,JSON.stringify(c,null,2)+"\n");
 edit("README.md","The 4 MiB includes all window indices and actual delivery proof.","The 4 MiB includes all window indices and actual delivery proof. The 64 MiB raw and whole-file-reference bounds reserve two complete 675,000-byte metadata streams; the final checks use the actual full index and delivery-proof lengths. Both metadata files also count in the 256-file cap.");
 edit("README.md","Always-run artifact steps preserve complete attempted results and available handoff files.","Always-run artifact steps preserve complete attempted results and available handoff files, including a partial spooled handoff after a preparation failure. If preparation fails before creating any handoff file, its attempted handoff upload may also fail; the separate evidence upload still preserves the original failure and available proof files.");
 edit("source-construction.js",'["RAW_PART = 675000","MAX_STREAM = 1048576"','["RAW_PART = 675000","DATA_RAW_ALLOCATION = MAX_SELECTED - 2 * RAW_PART","MAX_STREAM = 1048576"');
 edit("source-construction.js",'name:"Preserve the exact prepared same-run handoff",id:"handoff",if:"always() && steps.prepare.outcome == \'success\'"',
'name:"Preserve the complete or partial same-run handoff",id:"handoff",if:"always() && steps.source.outcome == \'success\' && steps.prepare.outcome != \'skipped\'"');
 return{complete_sources:outputs,complete_changes:changes,report:{schema:"heptatorch.main3908.fixed1071.finite-boundary-corrections.v1",status:"PASS_COMPLETE_SOURCE_BOUNDARY_CORRECTION_INVERSES_ONLY",source_edits:changes.reduce((n,r)=>n+r.complete_edits.length,0),complete_changed_files:[...new Set(changes.map(r=>r.file))],original64MiB_raw_limit:67108864,data_raw_allocation:65758864,complete_metadata_reserve:1350000,all_changes_inverted:true,actual_Python_or_archive_executed:false,earlier_source_only_construction_pass_retained:true}};
}