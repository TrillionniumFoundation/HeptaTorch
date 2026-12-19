function assembleSaved6ReceiptZIPRelay(I,U){
"use strict";
const checks=[];function need(ok,s){if(!ok)throw Error("Saved6 relay assembly: "+s);checks.push(s);}
const id=x=>U.identity(x),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
const C=JSON.parse(I.complete_contract),B=JSON.parse(I.complete_basis_files["original-body-contract.json"]),S=JSON.parse(I.complete_basis_files["original-selected-files.json"]);
const ns="tools/saved6_native22_receipt_zip_relay_v1",wf=".github/workflows/hia-saved6-native22-receipt-zip-relay.yml";
need(I.schema==="heptatorch.saved6-receipt-zip-relay.complete-source-input.v1","exact complete source input");
need(C.schema==="heptatorch.saved6-receipt-zip-relay.contract.v1"&&C.namespace===ns&&C.workflow_path===wf,"exact isolated profile");
need(C.receipt_run===50466134902&&C.receipt_attempt===1&&C.receipt_head==="db4ea7d0f3695ec7448681a309d3b50885901c42","fixed original receipt tuple");
for(const[name,raw]of Object.entries(I.complete_basis_files))need(same(id(raw),I.complete_basis_pins[name]),"whole immutable source "+name);
need(Object.keys(I.complete_basis_files).length===9,"nine complete unchanged basis texts");
need(id(I.complete_basis_files["original_zip_receiver.py"]).sha256==="090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"&&id(I.complete_basis_files["original_download.py"]).sha256==="b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507","full original ZIP/downloader unchanged");
need(id(I.complete_basis_files["original-body-receive.py"]).sha256==="1e341f00dff58ce5f88ca8352ac0a560a886c386e09fa9436dbf57f0a2381f2c"&&id(I.complete_basis_files["original-body-source-lock.json"]).sha256==="247736ba7bea93162cbf2948a3cdeabfd51875a936f5e8f2b378d6bb0ec0038b","complete exact original writer/source lock");
need(id(I.complete_basis_files["original-body-contract.json"]).sha256==="9e2cd9872c30901738c0a7038cc780740ae85008a02b069eed6fe3aebafeffe7"&&id(I.complete_basis_files["original-body-workflow.json"]).sha256==="9375cf0aeff138b6647cf1093f30cb1f29148db23aa9a309025f0c2dbd1b0e7b","whole original contract/WF");
need(same(id(I.complete_basis_files["original-selected-files.json"]),B.fixed_actual_selection)&&S.chosen_files.length===4861,"whole independently received4861 selection");
need(JSON.stringify(S.failed_bounds)==='["original_member_bytes","selected_file_count"]'&&C.original_window2_received_by_this_relay===false,"original global failure/window2 excluded");
need(C.windows.length===2&&C.expected_original_metadata.length===21&&new Set(C.expected_original_metadata).size===21,"only two exact windows and all21 metadata");
const J=JSON.parse(I.complete_basis_files["original-receipt-jobs.json"]),A=JSON.parse(I.complete_basis_files["original-receipt-artifacts.json"]),windows=[],parts=[];
for(const w of C.windows){
 const expectedIndex=windows.length;need(w.index===expectedIndex,"fixed window order0 then1");
 need(JSON.stringify(J.jobs.find(j=>j.id===w.job_id))===JSON.stringify(w.complete_fixed_job),"complete original official job "+w.index);
 need(JSON.stringify(A.artifacts.find(a=>a.id===w.artifact_id))===JSON.stringify(w.complete_fixed_artifact),"complete original artifact metadata "+w.index);
 const current=S.chosen_files.slice(w.original_selection.start,w.original_selection.end),old=B.complete_body_windows[w.index];
 need(current.length===2048&&current.reduce((s,r)=>s+r.identity.bytes,0)===w.original_selection.file_bytes,"entire original selected population "+w.index);
 for(const k of ["index","start","end","file_count","file_bytes"])need(old[k]===w.original_selection[k],"original window coordinate "+w.index+" "+k);
 const names=[...C.expected_original_metadata,...current.map(r=>"selected/"+r.path),"body-export-inventory.json","body-export-inventory-root.json","result.json"];
 need(names.length===2072&&new Set(names).size===2072,"all exact2072 original receipt names "+w.index);
 need(current.every(r=>r.identity.bytes<=67108864),"all selected0/1 within unchanged ordinary bound "+w.index);
 const planned=[];for(let start=0,index=0;start<w.zip.bytes;start+=675000,index++){const bytes=Math.min(675000,w.zip.bytes-start);const row={index,start,end:start+bytes,raw_bytes:bytes,base64_characters:4*Math.ceil(bytes/3),actual_raw_sha256:null,actual_blob:null};need(row.base64_characters<=900000,"bounded exact ZIP part "+w.index+"/"+index);planned.push(row);}
 windows.push({index:w.index,artifact:w.artifact_id,job:w.job_id,zip:w.zip,expected_members:2072,preknown_complete_member_pins:2051,selected_files:2048,selected_bytes:w.original_selection.file_bytes,complete_expected_names:names});
 parts.push({window:w.index,whole:w.zip,parts:planned});
}

need(C.windows[0].artifact_id===17301292183&&C.windows[1].artifact_id===17301208625&&C.windows[0].zip.bytes===9209235&&C.windows[1].zip.bytes===7706927,"exact two fixed original receipt ZIPs");
need(C.limits.raw_zip_part_bytes===675000&&C.limits.maximum_base64_part_characters===900000&&C.limits.maximum_total_payload_text_bytes===33554432&&C.limits.maximum_combined_expanded_bytes===402653184&&C.limits.maximum_receipt_member_bytes===67108864,"all separate relay limits explicit");
const files={"relay.py":I.complete_driver,"relay-contract.json":I.complete_contract,...I.complete_basis_files,"README.md":I.complete_readme};
const lock={schema:"heptatorch.saved6-receipt-zip-relay.source-lock.v1",files:Object.fromEntries(Object.entries(files).sort(([a],[b])=>a.localeCompare(b)).map(([k,v])=>[k,id(v)])),scope:"Only fixed original receipt ZIP0/1; no original application/archive rerun.",qualification:"HOLD"};
files["source-lock.json"]=JSON.stringify(lock,null,2)+"\n";
const lockSHA=id(files["source-lock.json"]).sha256,entrySHA=id(files["relay.py"]).sha256;
const verify=["python3.12 -I -S -B - <<'PY'","import ast,hashlib,json","from pathlib import Path","p=Path('"+ns+"')",
"assert hashlib.sha256((p/'relay.py').read_bytes()).hexdigest() == '"+entrySHA+"'",
"assert hashlib.sha256((p/'source-lock.json').read_bytes()).hexdigest() == '"+lockSHA+"'",
"lock=json.loads((p/'source-lock.json').read_bytes())",
"for name,pin in lock['files'].items():","    f=p/name","    assert f.is_file() and not f.is_symlink()",
"    raw=f.read_bytes()","    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin",
"    if name.endswith('.py'):","        ast.parse(raw,filename=name)","        compile(raw,name,'exec',dont_inherit=True,optimize=0)",
"print(json.dumps({'status':'PASS_COMPLETE_FIXED_RECEIPT_RELAY_SOURCE_ONLY','files':len(lock['files']),'native_executed':False},sort_keys=True))","PY"].join("\n")+"\n";
const workflow={name:"Relay exact Saved6 receipt ZIP0 and ZIP1 to immutable blobs without replay",
on:{workflow_dispatch:{},push:{branches:["main","hia/continuation-20261215"],paths:[ns+"/**",wf]}},
permissions:{actions:"read",contents:"write"},
jobs:{relay:{name:"Complete fixed original two receipt ZIPs; no refs",
"runs-on":"ubuntu-24.04","timeout-minutes":90,steps:[
{name:"Checkout only complete immutable relay sources",uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",with:{ref:"$"+"{{ github.sha }}","persist-credentials":false,"fetch-depth":1,filter:"blob:none","sparse-checkout":ns+"\n.github/workflows"}},
{name:"Verify every whole source and compile-only Python entry",run:verify},
{name:"Relay the two complete fixed receipt ZIPs with full Git blob readback",env:{GH_TOKEN:"$"+"{{ github.token }}",RELAY_OUTPUT:"$"+"{{ runner.temp }}/hia-saved6-receipt-zip-relay",RELAY_CACHE:"$"+"{{ runner.temp }}/hia-saved6-receipt-zip-relay-cache"},
run:"set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "+ns+"/relay.py --source-lock-sha256 "+lockSHA+" --output \"$RELAY_OUTPUT\" --cache \"$RELAY_CACHE\"\n"},
{name:"Always preserve complete bounded relay evidence and failures",if:"always()",id:"receipt",uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",with:{name:"hia-saved6-receipt-zip-relay-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}",path:"$"+"{{ runner.temp }}/hia-saved6-receipt-zip-relay/","include-hidden-files":true,"if-no-files-found":"error","retention-days":30,"compression-level":6}},
{name:"Record bounded relay evidence artifact identity",if:"always() && steps.receipt.outcome == 'success'",env:{RECEIPT_ID:"$"+"{{ steps.receipt.outputs.artifact-id }}",RECEIPT_DIGEST:"$"+"{{ steps.receipt.outputs.artifact-digest }}"},
run:"python3.12 -I -S -B - <<'PY'\nimport json,os,re\nassert re.fullmatch('[1-9][0-9]*',os.environ['RECEIPT_ID'])\nassert re.fullmatch('[0-9a-f]{64}',os.environ['RECEIPT_DIGEST'])\nprint(json.dumps(dict(status='SAVED6_FIXED_RECEIPT_ZIP_RELAY_ARTIFACT',artifact_id=int(os.environ['RECEIPT_ID']),sha256=os.environ['RECEIPT_DIGEST']),sort_keys=True))\nPY\n"}]}}};
const full=Object.fromEntries(Object.entries(files).map(([k,v])=>[ns+"/"+k,v]));full[wf]=JSON.stringify(workflow,null,2)+"\n";
need(Object.keys(full).length===14&&Object.keys(lock.files).length===12,"all14 files and12 full locked sources");
const allBase64=parts.reduce((s,w)=>s+w.parts.reduce((q,p)=>q+p.base64_characters,0),0);
need(allBase64===22554884&&allBase64<33554432,"entire raw ZIP canonical base64 budget; remaining metadata UNKNOWN");
return{complete_files:full,report:{schema:"heptatorch.saved6-receipt-zip-relay.source-assembly.v1",status:"PASS_SOURCE_ASSEMBLY_ONLY",checks:checks.length,complete_checks:checks,complete_source_identities:Object.fromEntries(Object.entries(full).map(([k,v])=>[k,id(v)])),complete_expected_windows:windows,complete_original_binary_part_plan:parts,base64_zip_text_bytes:allBase64,remaining_metadata_and_index_budget:33554432-allBase64,actual_ZIP_members_received:false,actual_member_methods:null,actual_combined_expanded_bytes:null,actual_complete_text_payload_bytes:null,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_RECEIPT_AND_HOST_ADMISSION"}};
}
