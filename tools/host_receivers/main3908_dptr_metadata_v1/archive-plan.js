function createDptrArchivePlanReview(S,U) {
  "use strict";
  function identityOnly(fact) { return {bytes:fact.bytes,sha256:fact.sha256}; }
  function inputFact(row,pin,label) {
    S.keys(row,["bytes","sha256","mode","stat"],label);
    S.same(identityOnly(row),pin,label+" complete source identity");
    const p=S.physical(row.stat,pin.bytes,label+" physical");
    S.integer(row.mode,0,4095,label+" mode");
    S.need(BigInt(row.mode)===(p.st_mode&4095n),label+" permission mode");
  }
  function sourceInputs(archive,collection,admission,raws) {
    const native=admission.native_contract,windows=admission.window_contract;
    const actual=archive.complete_fixed_inputs;
    S.need(actual&&typeof actual==="object"&&!Array.isArray(actual),"whole archive fixed-input map");
    const contractSuffix="/"+native.namespace+"/contract.json",contractPin=U.identity(raws["native-contract.json"]);
    const matches=Object.keys(actual).filter(p=>p.endsWith(contractSuffix));
    S.need(matches.length===1,"one exact native contract source root in archived inputs");
    const root=matches[0].slice(0,-contractSuffix.length);
    S.absolute(root,"original native producer root");
    const baseNames=Object.keys(native.base_inputs),first=baseNames[0];
    const baseRoots=Object.keys(actual).filter(p=>p.endsWith("/"+first)).map(p=>p.slice(0,-first.length-1)).filter(base=>baseNames.every(name=>actual[base+"/"+name]&&S.canonical(identityOnly(actual[base+"/"+name]))===S.canonical(native.base_inputs[name])));
    S.need(baseRoots.length===1,"one complete original base input root");
    const base=baseRoots[0];S.absolute(base,"original base source root");
    const expected=Object.create(null);
    function add(path,pin,label) { S.absolute(path,label);if(Object.hasOwn(expected,path))S.same(expected[path],pin,label+" duplicate mapping agrees");else expected[path]=pin; }
    for(const[name,pin]of Object.entries(native.base_inputs))add(base+"/"+S.relative(name,"base input"),pin,"fixed base source");
    for(const[name,pin]of Object.entries(native.local_inputs))add(root+"/"+native.namespace+"/"+S.relative(name,"native local input"),pin,"fixed native source");
    for(const[name,pin]of Object.entries(native.repository_inputs))add(root+"/"+S.relative(name,"native repository input"),pin,"fixed current repository source");
    add(root+contractSuffix,contractPin,"original native contract");
    S.keys(actual,Object.keys(expected),"entire archive source input population");
    for(const[path,pin]of Object.entries(expected))inputFact(actual[path],pin,"archived source "+path);
    const windowActual=collection.complete_source_inputs,windowExpected=Object.create(null);
    function addWindow(path,pin) { if(Object.hasOwn(windowExpected,path))S.same(windowExpected[path],pin,"window source duplicate pin");else windowExpected[path]=pin; }
    addWindow(root+"/"+windows.namespace+"/contract.json",U.identity(raws["producer/original-window-contract.json"]));
    for(const[name,pin]of Object.entries(windows.local_inputs))addWindow(root+"/"+windows.namespace+"/"+S.relative(name,"window local input"),pin);
    for(const[name,pin]of Object.entries(windows.complete_repository_inputs))addWindow(root+"/"+S.relative(name,"window repository input"),pin);
    addWindow(root+contractSuffix,contractPin);
    S.keys(windowActual,Object.keys(windowExpected),"entire window source input population");
    for(const[path,pin]of Object.entries(windowExpected)) {
      inputFact(windowActual[path],pin,"window source "+path);
      if(Object.hasOwn(actual,path))S.same(windowActual[path],actual[path],"all shared archive/window source physical and identity fields "+path);
    }
    return {original_producer_root:root,original_base_root:base,archive_complete_source_rows:Object.keys(expected).length,window_complete_source_rows:Object.keys(windowExpected).length,archive_source_pin_maps:{base:Object.keys(native.base_inputs).length,local:Object.keys(native.local_inputs).length,repository:Object.keys(native.repository_inputs).length},window_source_pin_maps:{local:Object.keys(windows.local_inputs).length,repository:Object.keys(windows.complete_repository_inputs).length},complete_source_metadata_associated:true,source_input_bytes_reexecuted_or_read_here:false,source_image_qualified:false};
  }
  function intendedPaths() {
    const names=["run.json","admission/result.json","admission/source-processes.json","admission/wide-source/result.json","admission/wide-source/input-custody-before.json","admission/wide-source/historical-source-qualification.json","admission/wide-source/input-custody-after.json","admission/wide-source/prepared/report.json","admission/wide-source/prepared/source/source-admission.json","admission/wide-source/prepared/source/composition.json","admission/wide-source/prepared/partition/partition.json","admission/wide-source/prepared/partition/manifest.json","admission/wide-source/prepared/independent-check-only/build.json","admission/wide-source/prepared/source/source.failure.json","admission/wide-source/prepared/failure.json","admission/wide-source/prepared/parent-preparation/report.json","admission/wide-source/prepared/parent-preparation/source/composition.json","admission/wide-source/prepared/parent-preparation/source/source-admission.json","linker-source/result.json","linker-bind/result.json","cold/result.json","custody/result.json","streamed-linker/source/result.json","streamed-linker/toolchain/build.json"];
    for(const side of ["a","b"]) {
      for(const leaf of ["build.json","source-admission.json","driver-result.json","stream-build-derivation.json"])names.push("streamed-linker/cold-"+side+"/"+leaf);
      for(const leaf of ["build.json","complete-native-argument-derivation.json","relocation-audit.json"])names.push("cold/"+side+"/native/"+leaf);
      for(const leaf of ["manifest.json","partition.json"])names.push("cold/"+side+"/source/"+leaf);
    }
    return names;
  }
  function review(archive,plan,contract) {
    S.keys(archive,["schema","status","archive","complete_files","independent_every_payload_readback","all_original_payloads_unchanged","complete_fixed_inputs","earlier_failure_conclusions_changed","application_executed","Torch_executed","runtime_qualified","qualification"],"complete original archive report");
    S.need(archive.schema==="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"&&archive.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&archive.independent_every_payload_readback===true&&archive.all_original_payloads_unchanged===true&&archive.earlier_failure_conclusions_changed===false&&archive.application_executed===false&&archive.Torch_executed===false&&archive.runtime_qualified===false&&archive.qualification==="HOLD","all original archive predicates and unchanged HOLD");
    S.same(archive.archive,contract.original_gzip,"exact original whole gzip identity");
    S.need(Array.isArray(archive.complete_files)&&archive.complete_files.length===4616,"all4616 original archive members");
    const table=new Map(),groups=Object.create(null);let previous=null,total=0,applicationCount=0;
    for(const row of archive.complete_files) {
      S.keys(row,["path","identity","mode","physical"],"entire original archive member");
      S.relative(row.path,"original archive path");S.fact(row.identity,Number.MAX_SAFE_INTEGER,"original archive whole member");
      S.need(previous===null||S.compareStrings(previous,row.path)<0,"all original archive members sorted uniquely");previous=row.path;
      const p=S.physical(row.physical,row.identity.bytes,"original archive member physical");
      S.integer(row.mode,0,4095,"original archive permission mode");S.need(BigInt(row.mode)===(p.st_mode&4095n),"original mode matches complete physical record");
      table.set(row.path,row);total+=row.identity.bytes;S.integer(total,0,Number.MAX_SAFE_INTEGER,"complete declared archive raw total");
      const prefix="applications/step16x2/";
      if(row.path.startsWith(prefix)) {
        const group=row.path.slice(prefix.length).split("/")[0];
        if(!Object.hasOwn(groups,group))groups[group]={files:0,declared_bytes:0};
        groups[group].files++;groups[group].declared_bytes+=row.identity.bytes;applicationCount++;
      }
    }
    S.need(applicationCount>0,"original application subtree in full manifest");
    S.keys(plan,["schema","qualification","complete_files","missing_intended_reports","whole_selected_bytes","complete_part_streams","raw_part_bytes","original_raw_stream_cap","original_global_encoded_character_cap","original_chunk_characters","all_whole_file_bytes_retained","no_native_execution_in_export","no_qualification_promoted"],"complete original report export plan");
    S.need(plan.schema==="heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"&&plan.raw_part_bytes===900000&&plan.original_raw_stream_cap===1048576&&plan.original_global_encoded_character_cap===4194304&&plan.original_chunk_characters===16384&&plan.all_whole_file_bytes_retained===true&&plan.no_native_execution_in_export===true&&plan.no_qualification_promoted===true,"all original report-plan limits and scope");
    const intended=intendedPaths(),selected=new Set(intended.filter(p=>table.has(p)));
    for(const name of table.keys()) {
      const leaf=name.split("/").at(-1);
      if(leaf.endsWith("-failure.json")||leaf==="failure.txt"||leaf==="controller-failure.txt")selected.add(name);
      if(["processes/","admission/processes/","cold/processes/","streamed-linker/processes/"].some(p=>name.startsWith(p))&&["runner.json","runner.stdout","runner.stderr"].includes(leaf))selected.add(name);
    }
    const order=[...selected].sort(S.compareStrings);
    S.need(Array.isArray(plan.complete_files),"complete native report list");
    S.same(plan.complete_files.map(r=>r.path),order,"exact original exporter selected set reconstructed from all4616 manifest paths");
    S.same(plan.missing_intended_reports,intended.filter(p=>!selected.has(p)),"all original intended absences retained");
    const nativeFiles=[],streams=[];let bytes=0,encoded=0;
    for(const[fileIndex,row]of plan.complete_files.entries()) {
      S.keys(row,["path","complete_identity","complete_original_physical","complete_parts"],"complete native report row");
      const original=table.get(row.path);
      S.fact(row.complete_identity,16777216,"original bounded native report");
      S.same(row.complete_identity,original.identity,"native report whole archive identity");
      S.same(row.complete_original_physical,original.physical,"native report full physical archive identity");
      S.need(Array.isArray(row.complete_parts)&&row.complete_parts.length>0,"all native report ranges including empty");
      let at=0;
      for(const[index,part]of row.complete_parts.entries()) {
        S.keys(part,["member","role","part_index","start","end_exclusive","complete_identity","compressed_identity","encoded_characters"],"entire original native report part");
        S.fact(part.complete_identity,900000,"bounded original native report range");
        S.fact(part.compressed_identity,4194304,"bounded original native compressed range");
        S.need(part.part_index===index&&part.start===at&&part.end_exclusive===at+part.complete_identity.bytes&&part.member==="reports/"+row.path+".part-"+String(index).padStart(4,"0")+".utf8"&&part.role==="main3908-call-forwarders-complete-report-part","all native report part names and continuous ranges");
        S.need(part.compressed_identity.bytes>=6&&part.encoded_characters===4*Math.ceil(part.compressed_identity.bytes/3),"complete original declared zlib/base64 extent");
        if(row.complete_identity.bytes!==0)S.need(part.complete_identity.bytes>0,"nonempty original UTF8 range");
        if(index<row.complete_parts.length-1)S.need(part.complete_identity.bytes>=899997,"original UTF8 split is within three continuation bytes of900000");
        at=part.end_exclusive;encoded+=part.encoded_characters;
        streams.push({ordinal:streams.length,file_index:fileIndex,complete_part:part});
      }
      S.need(at===row.complete_identity.bytes,"entire native report through final EOF");
      if(row.complete_parts.length===1)S.same(row.complete_parts[0].complete_identity,row.complete_identity,"single-part original native identity");
      bytes+=row.complete_identity.bytes;S.need(bytes<=67108864,"unchanged64MiB native selection cap");
      nativeFiles.push({path:row.path,identity:row.complete_identity,physical:row.complete_original_physical});
    }
    S.need(bytes===plan.whole_selected_bytes&&streams.length===plan.complete_part_streams,"whole native report census and bytes");
    return {table,nativeFiles,streams,summary:{complete_original_archive_manifest_files:table.size,original_TAR_payload_bytes_declared:total,original_application_prefix:"applications/step16x2/",application_manifest_groups:groups,application_manifest_count:applicationCount,complete_original_native_files:nativeFiles,proposed_report_files:nativeFiles.length,proposed_report_parts:streams.length,proposed_report_raw_bytes:bytes,proposed_report_encoded_characters_without_plan:encoded,missing_intended_reports:plan.missing_intended_reports,original_report_selection_reconstructed_from_full_manifest:true,actual_TAR_payload_reports_received:false,actual_application_case_files_received:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false}};
  }
  return Object.freeze({review,sourceInputs,intendedPaths});
}
