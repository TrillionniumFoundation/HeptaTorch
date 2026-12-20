function deriveOriginal35ReceiptActivation(input, identity, gitBlob) {
  "use strict";
  const need = (ok, text) => { if (!ok) throw new Error("original35 receipt activation: " + text); };
  const id = raw => identity(raw);
  const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  const complete = (raw,pin,label) => {
    need(typeof raw === "string" && /^[\x00-\x7f]*$/.test(raw), label+" complete ASCII source");
    need(equal(id(raw), {bytes:pin.bytes,sha256:pin.sha256}) && gitBlob(raw) === pin.blob_sha,
         label+" whole bytes/SHA/Git");
    return JSON.parse(raw);
  };
  const parentGenerator = {blob_sha:"9068828bd5b05d3eef9d4439d3869989682e3298",
    bytes:41327,sha256:"4decd7ea8af55bdf1e6c049536239d019411cb61cbb97739b5d2f7eb5c81e14a"};
  const parentCoordinator = {blob_sha:"7491f9d6965f390247fc2c674c46315b8d0e097f",
    bytes:111707,sha256:"4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16"};
  const generatorPath = "tools/current_runtime/main3908_generator131_v1/contract.json";
  const coordinatorPath = "tests/main3908_original35_candidate_v1/coordinator-contract.json";
  const f64Path = "tests/main3908_original35_candidate_v1/f64_view.py";
  const parentF64 = {blob_sha:"be9095b5c6947a50614a95ef8daeaa5cbef79f07",
    bytes:16350,sha256:"64e9142b8780a365f3ef788a6d1bf528df928095966fd47094333f2ab80bd862"};
  const f64RepairPin = {blob_sha:"4a2d9d4dc08d0201b0faa92d9a3857d5a88fd659",
    bytes:35792,sha256:"1c1e3c5cbdc931c1f1f3afc36cce57efa46fe02b214b8e3841b89e79c147ce01"};
  const F = complete(input.complete_f64_boundary_repair,f64RepairPin,"whole F64 proof repair");
  need(F.schema==="heptatorch.main3908.original35.F64-complete-proof-comparison-derivation.v1" &&
    F.path===f64Path && equal(F.original,parentF64) && F.complete_edits.length===1 &&
    F.whole_forward===true && F.whole_reverse===true && F.whole_second_forward===true &&
    F.original_public_cases===1124 && F.original_native_sessions===1175 &&
    F.original_numerical_and_resource_predicates_changed===false &&
    F.physical_fields_removed===false && F.Python_executed===false && F.native_executed===false,
    "one explicitly preserved complete-proof JSON boundary repair; no runtime qualification");
  need(equal({blob_sha:gitBlob(F.complete_before),...id(F.complete_before)},parentF64) &&
    equal({blob_sha:gitBlob(F.complete_after),...id(F.complete_after)},F.current),
    "whole immutable F64 before and complete corrected source");
  const G = complete(input.complete_parent_generator_contract,parentGenerator,"Generator parent");
  const P = complete(input.complete_parent_coordinator_contract,parentCoordinator,"coordinator parent");
  need(input.parent14_publication === "31e2b01c57b1965f75beb2e89fbe2c5c35129cee",
       "actual frozen14 publication");
  const pending = input.original402_qualification === null ||
    input.Generator64_qualification === null || input.Generator64_semantic === null;
  if (pending) return {
    schema:"heptatorch.main3908.original35.receipt-activation-plan.v1",
    status:"HOLD_BOTH_COMPLETE_ACTUAL_SOURCE_RECEIPTS_REQUIRED",
    parent14_publication:input.parent14_publication,
    complete_before_contracts:{[generatorPath]:parentGenerator,[coordinatorPath]:parentCoordinator},
    complete_F64_boundary_repair:f64RepairPin, complete_parent_F64:parentF64,
    original402_qualification:input.original402_qualification,
    Generator64_qualification:input.Generator64_qualification,
    Generator64_semantic:input.Generator64_semantic,
    active_files:null,active_contract_identities:null,native_execution_enabled:false,
    missing_complete_receipts:[
      ...(input.original402_qualification===null?["original402"]:[]),
      ...(input.Generator64_qualification===null?["Generator64"]:[]),
      ...(input.Generator64_semantic===null?["Generator64 independent semantics"]:[])],
    native_or_Torch_executed:false
  };
  const Q = input.original402_qualification, R = input.Generator64_qualification;
  const pin = (row,label) => need(row && typeof row === "object" &&
    typeof row.path === "string" && row.path && !row.path.startsWith("/") &&
    row.path.split("/").every(x=>x && x!=="." && x!=="..") && !row.path.includes("\\") &&
    /^[0-9a-f]{40}$/.test(row.blob_sha) && Number.isSafeInteger(row.bytes) && row.bytes>=0 &&
    /^[0-9a-f]{64}$/.test(row.sha256),label+" complete published original pin");
  const parts = (entry,label) => {
    need(entry && entry.identity && Array.isArray(entry.parts) && entry.parts.length,
         label+" whole identity and all storage parts");
    let at=0; const paths=new Set();
    for (let i=0;i<entry.parts.length;i++) {
      const part=entry.parts[i];pin(part,label+" part "+i);
      need(part.index===i && part.byte_offset===at && part.bytes<=900000 &&
        !paths.has(part.path) && (part.bytes>0 || entry.parts.length===1),
        label+" contiguous bounded distinct original parts");
      paths.add(part.path);at+=part.bytes;
    }
    need(entry.identity.bytes===at && /^[0-9a-f]{64}$/.test(entry.identity.sha256),
         label+" complete part extent and whole SHA");
  };
  need(Q.schema==="heptatorch.main3908.original35.actual-source-receipt-input.v1" &&
    Q.source_publication===input.parent14_publication && Q.native_qualified===false &&
    /^[0-9a-f]{40}$/.test(Q.publication) &&
    ["run","job","workflow","attempt"].every(k=>Number.isSafeInteger(Q[k])&&Q[k]>0),
    "real original402 complete source qualification");
  need(R.schema==="heptatorch.main3908.generator131.actual-probe64-source-input.v1" &&
    R.native_qualified===false && /^[0-9a-f]{40}$/.test(R.publication) &&
    R.source_run_id===50569940649 && R.source_job_id===156039285540 &&
    R.source_publication==="f47a10a14a56d94739ee0e7d3570b08c2a1d01bf",
    "real original Generator64 source qualification");
  for (const [q,label] of [[Q,"original402"],[R,"Generator64"]]) {
    need(equal(Object.keys(q.official_files).sort(),["artifacts","jobs","run","whole_log"]),
         label+" complete official four");
    for(const [name,row] of Object.entries(q.official_files)) pin(row,label+" "+name);
  }
  pin(Q.complete_parent_contract,"original402 parent contract");
  need(equal({blob_sha:Q.complete_parent_contract.blob_sha,bytes:Q.complete_parent_contract.bytes,
              sha256:Q.complete_parent_contract.sha256},parentCoordinator),
       "original402 report refers to the unmodified complete parent");
  pin(Q.semantic_ready,"original402 semantic Ready");parts(Q.complete_report,"original402 report");
  const names=["syntax.json","input-custody-before.json","restoration.json","original-source.json",
    "composition.json","qualification-plan.json","controls.json","source-check.json",
    "input-custody-after.json","result.json","workflow-context.json"];
  need(equal(Object.keys(R.complete_original_files).sort(),names.slice().sort()),
       "all eleven complete original Generator64 reports");
  let total=0;
  for(const name of names){parts(R.complete_original_files[name],name);
    need(R.complete_original_files[name].identity.bytes<=16*1048576,"original16MiB whole bound");
    total+=R.complete_original_files[name].identity.bytes;}
  need(total<=64*1048576,"original64MiB complete report total");
  const S=input.Generator64_semantic;
  pin(S.report,"Generator64 complete independent semantic result");
  pin(S.root_admission,"Generator64 complete Root replay receipt");
  need(S.publication==="1c841c659a2c95dd944c1e2703ce4dea126af606",
       "actual published Generator64 source semantics");
  need(typeof S.required_schema==="string" && typeof S.required_status==="string" &&
    S.required_status.startsWith("PASS_"),"recorded real independent source-semantic outcome");
  need(G.native_execution_enabled===false && G.actual_source_qualification===null &&
    G.future_execution.enabled===false && G.qualification==="HOLD" && G.full_project_status==="HOLD",
    "complete before enablement fields");
  const ledgers=[];
  function derive(path,before,edits) {
    let raw=before;const records=[];
    for(const [label,oldText,newText] of edits) {
      const at=raw.indexOf(oldText);
      need(at>=0 && raw.indexOf(oldText,at+oldText.length)<0,label+" unique full before span");
      const previous=raw;raw=raw.slice(0,at)+newText+raw.slice(at+oldText.length);
      need(raw.slice(at,at+newText.length)===newText &&
        raw.slice(0,at)+oldText+raw.slice(at+newText.length)===previous,label+" whole inverse");
      records.push({label,character_offset:at,byte_offset:at,before:oldText,after:newText,
                    complete_input:id(previous),complete_output:id(raw)});
    }
    let reversed=raw;
    for(const e of records.slice().reverse()) {
      need(reversed.slice(e.character_offset,e.character_offset+e.after.length)===e.after,
           e.label+" reverse exact span");
      reversed=reversed.slice(0,e.character_offset)+e.before+
        reversed.slice(e.character_offset+e.after.length);
    }
    need(reversed===before,"whole ordered reverse");
    let replay=reversed;
    for(const e of records) replay=replay.slice(0,e.character_offset)+e.after+
      replay.slice(e.character_offset+e.before.length);
    need(replay===raw,"second whole forward");
    ledgers.push({path,complete_before:before,complete_after:raw,complete_edits:records,
      before:{blob_sha:gitBlob(before),...id(before)},after:{blob_sha:gitBlob(raw),...id(raw)},
      whole_forward:true,whole_reverse:true,whole_second_forward:true});
    return raw;
  }
  const qText=JSON.stringify(R,null,2).replace(/\n/g,"\n  ");
  const newGenerator=derive(generatorPath,input.complete_parent_generator_contract,[
    ["actual source admission enables preparation only",
      '"status": "SOURCE_DRAFT_NATIVE_DISABLED"',
      '"status": "ACTUAL_SOURCE_ADMITTED_NATIVE_PREPARATION_ENABLED"'],
    ["explicit native preparation enablement",'"native_execution_enabled": false',
      '"native_execution_enabled": true'],
    ["entire actual eleven-report qualification",'"actual_source_qualification": null',
      '"actual_source_qualification": '+qText],
    ["explicit future phase enablement",'"future_execution": {\n    "enabled": false',
      '"future_execution": {\n    "enabled": true']
  ]);
  const newG=JSON.parse(newGenerator);
  const reconstructed=JSON.parse(newGenerator);
  reconstructed.status=G.status;reconstructed.native_execution_enabled=false;
  reconstructed.actual_source_qualification=null;reconstructed.future_execution.enabled=false;
  need(equal(reconstructed,G),"every other Generator contract field preserved");
  const newF64=derive(f64Path,F.complete_before,F.complete_edits.map(e=>[e.label,e.before,e.after]));
  need(newF64===F.complete_after && equal(P.package_files[f64Path],parentF64),
       "the explicit one-expression repair is exactly the current manifest parent");
  const newF64Row={blob_sha:gitBlob(newF64),...id(newF64)};
  const row=P.package_files[generatorPath];
  need(equal(row,parentGenerator),"whole exact original Generator contract manifest row");
  const newRow={blob_sha:gitBlob(newGenerator),...id(newGenerator)};
  const oldBlock=JSON.stringify(row,null,2).replace(/\n/g,"\n    ");
  const newBlock=JSON.stringify(newRow,null,2).replace(/\n/g,"\n    ");
  const newBytes=P.complete_source_bytes-parentGenerator.bytes+newRow.bytes-parentF64.bytes+newF64Row.bytes;
  const activation={schema:"heptatorch.main3908.original35.receipt-and-proof-boundary-activation.v2",
    parent14_publication:input.parent14_publication,
    complete_parent_coordinator:parentCoordinator,complete_parent_Generator:parentGenerator,
    complete_active_Generator:newRow,original402_qualification:Q,
    Generator64_semantic:S,changed_Python_source_files:1,changed_HIA_source_files:0,
    complete_parent_F64:parentF64,complete_active_F64:newF64Row,
    complete_F64_boundary_repair:f64RepairPin,
    complete_other400_inputs_unchanged:true,
    old402_receipt_claims_active_contract_bytes:false,
    active402_CPython_source_preflight_required_before_native:true,
    original_native_and_numeric_qualification_transferred:false};
  const extra=JSON.stringify(activation,null,2).replace(/\n/g,"\n  ");
  const oldRepairs=P.complete_existing_boundary_repairs;
  need(Array.isArray(oldRepairs) && oldRepairs.length===1,"the original Resource7 repair remains complete");
  const newRepairs=oldRepairs.concat([{path:f64Path,original:parentF64,current:newF64Row,ledger:f64RepairPin}]);
  const f64OldBlock=JSON.stringify(parentF64,null,2).replace(/\n/g,"\n    ");
  const f64NewBlock=JSON.stringify(newF64Row,null,2).replace(/\n/g,"\n    ");
  const repairBlock=value=>JSON.stringify(value,null,2).replace(/\n/g,"\n  ");
  const newCoordinator=derive(coordinatorPath,input.complete_parent_coordinator_contract,[
    ["one complete Generator contract pin",
      '"'+generatorPath+'": '+oldBlock,'"'+generatorPath+'": '+newBlock],
    ["one complete F64 proof-boundary source pin",
      '"'+f64Path+'": '+f64OldBlock,'"'+f64Path+'": '+f64NewBlock],
    ["complete additional F64 repair ledger",
      '"complete_existing_boundary_repairs": '+repairBlock(oldRepairs),
      '"complete_existing_boundary_repairs": '+repairBlock(newRepairs)],
    ["complete actual updated source byte count",
      '"complete_source_bytes": '+P.complete_source_bytes,'"complete_source_bytes": '+newBytes],
    ["two explicit prior data/source changes",
      '"unchanged_existing_source_files": 105,\n  "explicitly_repaired_existing_source_files": 1,',
      '"unchanged_existing_source_files": 103,\n  "explicitly_repaired_existing_source_files": 2,\n  "explicitly_activated_existing_source_files": 1,'],
    ["whole reversible source-activation lineage",
      '"runtime_status": "HOLD_COMPLETE_GENERATOR_ACTUAL_SOURCE_AND_NINE_PREPARATIONS_REQUIRED",',
      '"runtime_status": "HOLD_FRESH_ACTIVE_SOURCE_AND_ACTUAL_NATIVE_NUMERICAL_QUALIFICATION",\n  "complete_source_activation": '+extra+","]
  ]);
  const newP=JSON.parse(newCoordinator);
  const restored=JSON.parse(newCoordinator);
  restored.package_files[generatorPath]=row;restored.package_files[f64Path]=parentF64;
  restored.complete_existing_boundary_repairs=P.complete_existing_boundary_repairs;
  restored.complete_source_bytes=P.complete_source_bytes;
  restored.unchanged_existing_source_files=105;restored.explicitly_repaired_existing_source_files=1;
  delete restored.explicitly_activated_existing_source_files;
  restored.runtime_status=P.runtime_status;delete restored.complete_source_activation;
  need(equal(restored,P),"every other coordinator manifest field preserved");
  need(Object.keys(newP.package_files).length===117 && Object.keys(newP.original_files).length===285 &&
    newP.complete_source_file_count===402 && Object.entries(newP.package_files)
      .filter(([name])=>name!==generatorPath && name!==f64Path).every(([name,value])=>equal(value,P.package_files[name])),
    "exact400 unchanged fixed inputs, one explicit proof repair, one source activation and402 total");
  return {schema:"heptatorch.main3908.original35.receipt-activation-result.v1",
    status:"COMPLETE_SOURCE_DERIVATION_REQUIRES_RUNTIME_RECEIPT_ADMISSION",
    complete_before_contracts:{[generatorPath]:parentGenerator,[coordinatorPath]:parentCoordinator},
    complete_active_files:{[generatorPath]:newGenerator,[f64Path]:newF64,[coordinatorPath]:newCoordinator},
    complete_active_identities:{[generatorPath]:newRow,[f64Path]:newF64Row,
      [coordinatorPath]:{blob_sha:gitBlob(newCoordinator),...id(newCoordinator)}},
    complete_derivations:ledgers,complete_source_activation:activation,
    native_or_Torch_executed:false,numerical_qualification_granted:false};
}
